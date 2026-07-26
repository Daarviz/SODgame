"""
backend.py — FastAPI game engine for the character-draw game.

Runs standalone for local/self-hosted deployments:
    uvicorn backend:app --host 0.0.0.0 --port 8000

On Streamlit Community Cloud, app.py starts this same FastAPI app in a
background thread on localhost, since Community Cloud only exposes one
port per deployment.

Game logic:
  - "Shuffle bag" randomizer: every character is placed in a shuffled bag.
    Each draw pops one out. Nobody can repeat a role until every role in
    the bag has been drawn once, then the bag reshuffles for the next
    round (and we avoid immediately repeating the very last role drawn).
    This makes duplicate roles much less likely than plain random.choice,
    while still allowing them once the pool is exhausted.
  - History is stored by draw order only. The role for a given draw is
    hidden unless the caller supplies the 4-character code that was shown
    to the player at draw time — so people sharing one device can't see
    each other's role by scrolling the history list.
"""

import os
import random
import string
import threading

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

from characters import CHARACTERS

ADMIN_KEY = os.environ.get("ADMIN_KEY", "changeme")


class GameState:
    def __init__(self, characters):
        if not characters:
            raise ValueError("CHARACTERS list in characters.py is empty.")
        self.characters = {c["id"]: c for c in characters}
        self.lock = threading.Lock()
        self.bag = []
        self.history = []  # [{order, character_id, code}]
        self._refill_bag()

    def _refill_bag(self, avoid_id=None):
        ids = list(self.characters.keys())
        random.shuffle(ids)
        if avoid_id is not None and len(ids) > 1 and ids[-1] == avoid_id:
            # avoid the next draw immediately repeating the last role
            swap_at = random.randint(0, len(ids) - 2)
            ids[-1], ids[swap_at] = ids[swap_at], ids[-1]
        self.bag = ids

    def reset(self):
        with self.lock:
            self.history = []
            self._refill_bag()

    def draw(self):
        with self.lock:
            if not self.bag:
                last_id = self.history[-1]["character_id"] if self.history else None
                self._refill_bag(avoid_id=last_id)
            char_id = self.bag.pop()
            order = len(self.history) + 1
            code = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
            self.history.append({"order": order, "character_id": char_id, "code": code})
            return order, self.characters[char_id], code

    def history_public(self):
        with self.lock:
            return [{"order": h["order"]} for h in self.history]

    def reveal(self, order, code):
        with self.lock:
            for h in self.history:
                if h["order"] == order:
                    if h["code"].upper() == code.strip().upper():
                        return self.characters[h["character_id"]]
                    return None
            return None

    def stats(self):
        with self.lock:
            return {
                "total_characters": len(self.characters),
                "total_drawn": len(self.history),
                "remaining_in_round": len(self.bag),
            }


state = GameState(CHARACTERS)

app = FastAPI(title="Character Draw Backend")


class RevealRequest(BaseModel):
    order: int
    code: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/draw")
def draw_character():
    order, character, code = state.draw()
    return {"order": order, "character": character, "code": code}


@app.get("/history")
def get_history():
    return {"history": state.history_public()}


@app.post("/reveal")
def reveal_entry(req: RevealRequest):
    character = state.reveal(req.order, req.code)
    if character is None:
        raise HTTPException(status_code=404, detail="No match for that draw number and code.")
    return {"character": character}


@app.get("/stats")
def get_stats():
    return state.stats()


@app.post("/reset")
def reset_game(x_admin_key: str = Header(default="")):
    if x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key.")
    state.reset()
    return {"status": "reset"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

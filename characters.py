"""
Character pool for the role-draw game.

Each entry needs:
  - id:          short unique slug, no spaces (used internally, never shown)
  - name:        character's display name (leave "" if your roles don't
                  have a separate name — the role title is shown either way)
  - role:        their role (shown big, to the player)
  - description: what to do when the role triggers

Keep "id" unique across every entry. You can have as many characters as
you want. If you have fewer unique characters than players, the game
simply reshuffles a fresh round once everyone has had a different role
first (see backend.py) instead of repeating early.

This is the test batch M sent on 2026-07-26 — more to come.
"""

CHARACTERS = [
    {
        "id": "kindergarten_child",
        "name": "",
        "role": "Kindergarten Child",
        "description": 'Whenever anyone mentions a number, stand up and shout "6 7!"',
    },
    {
        "id": "misdirection",
        "name": "",
        "role": "Misdirection",
        "description": 'Whenever someone mentions a direction, run about 10 steps in any direction, then shout "Right here?"',
    },
    {
        "id": "polite",
        "name": "",
        "role": "Polite",
        "description": 'In Thai, whenever someone says "krub" or "kaa," repeat it 3 times.',
    },
    {
        "id": "h_guy",
        "name": "",
        "role": "H Guy",
        "description": 'Whenever someone says a word containing the letter "H," go on stage, do one jumping jack, and shout "Hey!"',
    },
]

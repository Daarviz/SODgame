"""
Character pool for the role-draw game.

>>> REPLACE THE LIST BELOW WITH YOUR REAL CHARACTERS <<<

Each entry needs:
  - id:          short unique slug, no spaces (used internally, never shown)
  - name:        character's display name
  - role:        their role/team (shown to the player)
  - description: what the role does / their goal

Keep "id" unique across every entry. You can have as many characters as
you want. If you have fewer unique characters than players, the game will
simply start a fresh shuffled round once everyone has had a different role
first (see backend.py) instead of repeating early.
"""

CHARACTERS = [
    {
        "id": "villager_1",
        "name": "Mira the Baker",
        "role": "Villager",
        "description": "An ordinary townsperson with no special powers. Survive the night and vote wisely.",
    },
    {
        "id": "villager_2",
        "name": "Tomas the Farmer",
        "role": "Villager",
        "description": "An ordinary townsperson with no special powers. Survive the night and vote wisely.",
    },
    {
        "id": "villager_3",
        "name": "Lena the Weaver",
        "role": "Villager",
        "description": "An ordinary townsperson with no special powers. Survive the night and vote wisely.",
    },
    {
        "id": "wolf_1",
        "name": "Kael the Hunter",
        "role": "Werewolf",
        "description": "Secretly eliminates a villager each night. Wins if wolves equal or outnumber villagers.",
    },
    {
        "id": "wolf_2",
        "name": "Sera the Trapper",
        "role": "Werewolf",
        "description": "Secretly eliminates a villager each night. Wins if wolves equal or outnumber villagers.",
    },
    {
        "id": "seer",
        "name": "Old Yara",
        "role": "Seer",
        "description": "Each night, may secretly learn the true role of one other player.",
    },
    {
        "id": "doctor",
        "name": "Dr. Finch",
        "role": "Doctor",
        "description": "Each night, may protect one player from elimination.",
    },
    {
        "id": "hunter",
        "name": "Boros the Bold",
        "role": "Hunter",
        "description": "If eliminated, may immediately take one other player down as well.",
    },
    {
        "id": "witch",
        "name": "Isolde",
        "role": "Witch",
        "description": "Holds one healing potion and one poison potion, each usable once per game.",
    },
    {
        "id": "mayor",
        "name": "Elder Thoms",
        "role": "Mayor",
        "description": "An ordinary villager whose vote counts twice during the day.",
    },
]

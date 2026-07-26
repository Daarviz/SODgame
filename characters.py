"""
Character pool for the role-draw game.

Each entry needs:
  - id:             short unique slug, no spaces (used internally, never shown)
  - name:           character's display name, English (leave "" if your
                    roles don't have a separate name)
  - role:           their role, English (shown big, to the player)
  - description:    what to do when the role triggers, English
  - name_th:        Thai display name (optional, falls back to name/"" )
  - role_th:        Thai role title (optional, falls back to role)
  - description_th: Thai description (optional, falls back to description)

Keep "id" unique across every entry. You can have as many characters as
you want. If you have fewer unique characters than players, the game
simply reshuffles a fresh round once everyone has had a different role
first (see backend.py) instead of repeating early.

The app's language toggle (English/Thai) reads the "_th" fields when set
to Thai. If you skip them for a new character, it just shows the English
text instead of breaking.

This is the test batch M sent on 2026-07-26 — more to come.
"""

CHARACTERS = [
    {
        "id": "kindergarten_child",
        "name": "",
        "role": "Kindergarten Child",
        "description": 'Whenever anyone mentions a number, stand up and shout "6 7!"',
        "role_th": "เด็กอนุบาล",
        "description_th": 'เมื่อมีใครพูดถึงตัวเลข ให้ลุกขึ้นยืนแล้วตะโกนว่า "6 7!"',
    },
    {
        "id": "misdirection",
        "name": "",
        "role": "Misdirection",
        "description": 'Whenever someone mentions a direction, run about 10 steps in any direction, then shout "Right here?"',
        "role_th": "หลงทิศ",
        "description_th": 'เมื่อมีใครพูดถึงทิศทาง ให้วิ่งไปทางไหนก็ได้ประมาณ 10 ก้าว แล้วตะโกนว่า "ตรงนี้หรือเปล่า?"',
    },
    {
        "id": "polite",
        "name": "",
        "role": "Polite",
        "description": 'In Thai, whenever someone says "krub" or "kaa," repeat it 3 times.',
        "role_th": "สุภาพชน",
        "description_th": 'เมื่อมีใครพูดคำว่า "ครับ" หรือ "ค่ะ" ให้พูดคำนั้นซ้ำ 3 ครั้ง',
    },
    {
        "id": "h_guy",
        "name": "",
        "role": "H Guy",
        "description": 'Whenever someone pronounces the "H" sound (English "H" or Thai "ฮ"), go on stage, do one jumping jack, and shout "Hey!"',
        "role_th": "นาย H",
        "description_th": 'เมื่อมีใครออกเสียง "H" หรือ "ฮ" ให้ขึ้นไปบนเวที กระโดดตบ (Jumping Jack) 1 ครั้ง พร้อมตะโกนว่า "Hey!"',
    },
    {
        "id": "ok_mai",
        "name": "",
        "role": "Ok Mai?",
        "description": 'Whenever someone asks "OK?" or "Is this OK?", run around the room, then come back and say "Maybe."',
        "role_th": "โอเคไหม?",
        "description_th": 'เมื่อมีใครถามว่า "โอเค?" หรือ "อันนี้โอเคไหม?" ให้วิ่งรอบห้อง แล้ววิ่งกลับมาพูดว่า "อาจจะ"',
    },
    {
        "id": "no_no_people",
        "name": "",
        "role": "No No People",
        "description": 'Whenever someone says "No," say "No no no" while crossing both index fingers back and forth in a denying gesture.',
        "role_th": "โน โน พีเพิล",
        "description_th": 'เมื่อมีใครพูดว่า "ไม่" ให้พูดว่า "ไม่ ไม่ ไม่" พร้อมทำท่าส่ายนิ้วชี้ทั้งสองข้างปฏิเสธ',
    },
    {
        "id": "phi_phi",
        "name": "",
        "role": "Phi Phi",
        "description": 'Whenever someone says "พี่" (phîi), shout "พี่หะ พี่หะ!"',
        "role_th": "พี่ๆ",
        "description_th": 'เมื่อมีใครพูดว่า "พี่" ให้ตะโกนว่า "พี่หะ พี่หะ"',
    },
    {
        "id": "waa",
        "name": "",
        "role": "Waa??",
        "description": 'Whenever someone says "คือว่า" (a Thai filler like "well..."), hold your breath and run around the room shouting "Waa!!!" until you run out of breath.',
        "role_th": "ว้าาา??",
        "description_th": 'เมื่อมีใครพูดคำว่า "คือว่า" ให้กลั้นหายใจแล้ววิ่งรอบห้องพร้อมตะโกนว่า "ว้าาา!!!" จนกว่าจะหายใจไม่ไหว',
    },
    {
        "id": "timer",
        "name": "",
        "role": "Timer",
        "description": 'Whenever the room clock shows a time (minutes) divisible by 5, shout "5 minutes!!!"',
        "role_th": "นาฬิกาจับเวลา",
        "description_th": 'เมื่อนาฬิกาในห้องแสดงเวลา (นาที) ที่หารด้วย 5 ลงตัว ให้ตะโกนว่า "5 นาที!!!"',
    },
    {
        "id": "soldier",
        "name": "",
        "role": "Soldier",
        "description": 'Whenever someone says "and" or "และ," act like it\'s a gunshot — point your hand like a gun and "shoot" someone.',
        "role_th": "ทหาร",
        "description_th": 'เมื่อมีใครพูดว่า "and" หรือ "และ" ให้ทำท่าเหมือนเสียงปืน ยกมือทำเป็นปืนแล้ว "ยิง" ใส่ใครสักคน',
    },
    {
        "id": "shy_people",
        "name": "",
        "role": "Shy People",
        "description": "You can only whisper for the whole game — though you're allowed to whisper loudly.",
        "role_th": "คนขี้อาย",
        "description_th": "คุณพูดได้แค่กระซิบตลอดเกม — แต่กระซิบดังๆ ได้",
    },
]

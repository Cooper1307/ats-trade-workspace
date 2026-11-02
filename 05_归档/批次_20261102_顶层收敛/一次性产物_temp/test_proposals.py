import sys, re
from pathlib import Path
sys.path.append(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\tools')
from check_long_lines import split_sentences, SENT_P0, SENT_LIMIT

proposals = [
    "Evelyn: Sir, you're looking for a woman, aren't you? Do you have a car? Can we go to your car?",
    "Falcone: Show me what you've got. However wild it gets, we'll be fine.",
    "Falcone: Evelyn. What number am I to make you feel this good?",
    "Matteo: Solid. Our people have watched this cargo a long time. If the Mafia sits on it much longer, they're stuck with it. Luca Falcone has never lost money on arms. He won't wreck his name now.",
    "Federal Marshal (blinking): Can't be. He came himself. Would he really bother setting a trap?",
    "Falcone: The moment you got in my car, Leo's men hit the docks. Without you keeping me occupied, how could he pull it off? You're his woman, not his wife. He can throw you away when he's bored. But the docks, he couldn't let go.",
    "Matteo (through his teeth): He's walking all over His Highness!",
    "Falcone: It's not about what it's worth. However precious, if you're willing, I'll trade.",
    "Leo: You have a gift. Even knowing you betrayed me, I can't bring myself to finish you.",
    "Evelyn (VO): This fight. I won the Godfather's heart. I lost His Highness's.",
    "Leo (laughing, looking at Falcone): Didn't she tell you? She's mine. The comfort you've been sleeping in, I built it. The note on the ship. The order to change route at the yard. All of it my woman, \"protecting\" you on my orders."
]

for p in proposals:
    body = re.sub(r'^[A-Za-z][A-Za-z \'.-]*\(?[^:]*\)?:\s*', '', p.strip())
    sents = split_sentences(body)
    max_len = max(len(s) for s in sents)
    status = "OK" if max_len < SENT_P0 else f"P0 FAIL ({max_len})"
    print(f"Max sent: {max_len:2d} | {status} | Line: {p[:60]}...")

import sys, re
from pathlib import Path
sys.path.append(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\tools')
from check_long_lines import split_sentences, SENT_P0

new_proposals = [
    # E01
    ("E01", 15, "Thug", "Thug (VO): Falcone! You're pulling that double-cross on me? I waited days for this. You're finally alone! Thought you were tough? I'll finish you tonight. Let's see how cocky you are then."),
    ("E01", 70, "Leo", "Leo: He takes the Port of San Carlo. Then he's the only king left down here."),
    # E02
    ("E02", 133, "Sonny", "Sonny: Whoa. A woman this fine, in this club? How have I never seen you? The manager's dead meat. Holding out on me."),
    ("E02", 177, "Matteo", "Matteo: Do you know whose woman she is? Who the hell do you think you are, trying to take her?"),
    ("E02", 206, "Leo", "Leo: Do you know why you've stayed beside me the longest?"),
    # E03
    ("E03", 265, "Enzo", "Enzo (low): That's His Highness Leo, from the Crown. Should we go over?"),
    # E04
    ("E04", 303, "Evelyn", "Evelyn (VO): If I hadn't come with Enzo, they wouldn't have let me go either."),
    ("E04", 324, "Evelyn", "Evelyn: I never crossed you."),
    ("E04", 386, "Evelyn", "Evelyn: Falcone. I answered what you were worried about."),
    # E05
    ("E05", 438, "Leo", "Leo: \"Looks like\"?"),
    # E07
    ("E07", 609, "Matteo", "Matteo: Solid. Our people have watched this cargo a long time. If the Mafia sits on it much longer, they're stuck with it. Luca Falcone has never lost money on arms. He won't wreck his name now."),
    # E08
    ("E08", 691, "Matteo", "Matteo (angry): Hand over His Highness's woman? You're insulting him!"),
    # E11
    ("E11", 883, "Hostess", "Hostess: He says stay in line. Don't bring misery on yourself. If you end up in the hospital, it'll blow up into a massive scandal."),
    # E12
    ("E12", 1009, "Falcone", "Falcone: I took care of you just now. Now it's your turn to take care of me."),
    # E14
    ("E14", 1122, "Falcone", "Falcone: Is your woman worth that much, Your Highness? (a pause) One warning. Squeeze that trigger, and a bullet flies. My life isn't so easy to take."),
    # E16
    ("E16", 1216, "Falcone", "Falcone (VO): Don't your eyelids hurt?"),
    # E17
    ("E17", 1251, "Matteo", "Matteo (VO): Thirty thousand tons of arms. Plus the gold he's saved up. Once it lands, he's emperor of the underworld. Whoever takes it holds the empire."),
    # E18
    ("E18", 1346, "Matteo", "Matteo (stops in front of her): Impossible. No target slips past me. Without that certainty, I wouldn't have lasted this long."),
    # E21
    ("E21", 1489, "Falcone", "Falcone: You don't cherish her. Am I not allowed to take her off your hands?"),
    # E23
    ("E23", 1573, "Leo", "Leo: I know. So I trust you won't be. (pinches her cheek) Any task I give you, you'll handle beautifully. Won't you?"),
    # E24
    ("E24", 1671, "Falcone", "Falcone: Does Leo know about his precious Miss Evelyn? That she throws herself at me like this?"),
    # E25
    ("E25", 1740, "Falcone", "Falcone: Out of line."),
    # E27
    ("E27", 1844, "Evelyn", "Evelyn: The street knows your faces. Show one and you're marked. I'm different. Leo's people know me. The Feds don't. If caught, I'll swear it was a woman's curiosity. No one can say otherwise."),
    # E29
    ("E29", 1950, "Evelyn", "Evelyn (VO): If I'd chosen profit that night, he'd be a wolf tied to Leo's post. His claws and fangs pulled out, one by one."),
    ("E29", 1958, "Falcone", "Falcone: Evelyn. I'm glad. The cargo is nothing compared to you coming back."),
    # E30
    ("E30", 1988, "Leo", "Leo (looking at Evelyn): You've played long enough. Time to come home. My Princess."),
    ("E30", 2035, "Falcone", "Falcone: Because I promised you. Whatever you do, I won't take your life. (smiles) Falcone keeps his word."),
    ("E30", 2047, "Falcone", "Falcone: Nothing I stole in my life ever stayed. (looks at her) Except one. She stayed of her own free will.")
]

print(f"Total new proposals: {len(new_proposals)}")
fail = False
for ep, ln, sp, p in new_proposals:
    body = re.sub(r'^[A-Za-z][A-Za-z \'.-]*\(?[^:]*\)?:\s*', '', p.strip())
    sents = split_sentences(body)
    max_len = max((len(s) for s in sents), default=0)
    if max_len >= SENT_P0:
        print(f"[FAIL] {ep} L{ln} max_len={max_len}: {p}")
        fail = True
    else:
        print(f"[OK] {ep} L{ln} max_len={max_len:2d}")

if not fail:
    print("ALL NEW PROPOSALS STRICTLY PASS < 60 CHAR CONSTRAINT!")

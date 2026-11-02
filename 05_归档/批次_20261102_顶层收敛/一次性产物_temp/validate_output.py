import json

json_lines = [
    '{"id":"E01-001","episode":1,"line":7,"speaker":"Evelyn","severity":"P1","dimension":"声口","cur_en":"Evelyn: Sir, you\'re looking for a woman, right? Do you have a car? Can we go to your car?","suggest_en":"Evelyn: Sir, you\'re looking for a woman, aren\'t you? Do you have a car? Can we go to your car?","reason":"中文是反问确认，英文缺反义疑问，语气变陈述","confidence":"high"}',
    '{"episode":2,"clean":true}',
    '{"episode":3,"clean":true}',
    '{"episode":4,"clean":true}',
    '{"episode":5,"clean":true}',
    '{"id":"E06-001","episode":6,"line":503,"speaker":"Falcone","severity":"P1","dimension":"声口","cur_en":"Falcone: Show me what you\'ve got. However you play it, you won\'t get hurt.","suggest_en":"Falcone: Show me what you\'ve got. However wild it gets, we\'ll be fine.","reason":"上文刚说换了大车，「怎么折腾都不会有事」指车内空间大随便折腾、出不了岔子；现译 you won\'t get hurt 误解为人身安全保证，偏离调情声口","confidence":"high"}',
    '{"id":"E06-002","episode":6,"line":535,"speaker":"Falcone","severity":"P1","dimension":"忠实度","cur_en":"Falcone: Evelyn. How many men have made you happy before me?","suggest_en":"Falcone: Evelyn. What number am I to make you feel this good?","reason":"原文问序数「第几个」，现译误用基数数量「How many men」，导致后文回答「The fifth」语法问答脱节","confidence":"high"}',
    '{"id":"E07-001","episode":7,"line":635,"speaker":"Federal Marshal","severity":"P1","dimension":"俗语文化","cur_en":"Federal Marshal (blinking): Can\'t be. He came himself. Why dig a pit and stand in it?","suggest_en":"Federal Marshal (blinking): Can\'t be. He came himself. Would he really bother setting a trap?","reason":"中文「挖坑」是给对方设圈套陷阱，现译 Why dig a pit and stand in it 误解为自己挖坑自己跳，歪曲语意","confidence":"high"}',
    '{"episode":8,"clean":true}',
    '{"episode":9,"clean":true}',
    '{"episode":10,"clean":true}',
    '{"episode":11,"clean":true}',
    '{"id":"E12-001","episode":12,"line":942,"speaker":"Falcone","severity":"P1","dimension":"忠实度","cur_en":"Falcone: The moment you got in my car, Leo\'s men hit the docks. With you holding me down, how could he win? You\'re his woman, not his wife. He can throw you away when he\'s bored. But the docks, he couldn\'t let go.","suggest_en":"Falcone: The moment you got in my car, Leo\'s men hit the docks. Without you keeping me occupied, how could he pull it off? You\'re his woman, not his wife. He can throw you away when he\'s bored. But the docks, he couldn\'t let go.","reason":"「没有你拴着我，他怎么可能得手」被反转误译为 With you holding me down, how could he win，否定条件丢失且反问句意反转","confidence":"high"}',
    '{"episode":13,"clean":true}',
    '{"episode":14,"clean":true}',
    '{"episode":15,"clean":true}',
    '{"episode":16,"clean":true}',
    '{"episode":17,"clean":true}',
    '{"episode":18,"clean":true}',
    '{"id":"E19-001","episode":19,"line":1399,"speaker":"Matteo","severity":"P1","dimension":"格式","cur_en":"Matteo (through her teeth): He\'s walking all over His Highness!","suggest_en":"Matteo (through his teeth): He\'s walking all over His Highness!","reason":"马泰奥为男性副手，括注误用女性代词 through her teeth，代词性别错位","confidence":"high"}',
    '{"episode":20,"clean":true}',
    '{"id":"E21-001","episode":21,"line":1500,"speaker":"Falcone","severity":"P1","dimension":"忠实度","cur_en":"Falcone: There\'s no worth to it. However precious, if you\'re willing, I\'ll trade.","suggest_en":"Falcone: It\'s not about what it\'s worth. However precious, if you\'re willing, I\'ll trade.","reason":"回应「我值那么多价吗」，「没什么值不值」指不计较代价，现译 There\'s no worth to it 字面成了毫无价值/不值钱，歪曲原意","confidence":"high"}',
    '{"episode":22,"clean":true}',
    '{"episode":23,"clean":true}',
    '{"episode":24,"clean":true}',
    '{"episode":25,"clean":true}',
    '{"episode":26,"clean":true}',
    '{"episode":27,"clean":true}',
    '{"id":"E28-001","episode":28,"line":1928,"speaker":"Leo","severity":"P1","dimension":"忠实度","cur_en":"Leo: You have a gift. Even knowing you betrayed him, he can\'t finish you.","suggest_en":"Leo: You have a gift. You betrayed me, and I still can\'t finish you.","reason":"里奥当面发觉女主背叛，「知道你背叛的人」实指里奥本人下不了手杀她；现译用第三人称 betrayed him, he can\'t finish you 导致指代严重错位","confidence":"high"}',
    '{"id":"E28-002","episode":28,"line":1940,"speaker":"Evelyn","severity":"P1","dimension":"忠实度","cur_en":"Evelyn (VO): This fight. I won the Godfather\'s heart. I lost his.","suggest_en":"Evelyn (VO): This fight. I won the Godfather\'s heart. I lost His Highness\'s.","reason":"前半句为 the Godfather\'s heart，后半句 lost his 在英语代词回指规则下直指教父，导致语义自相矛盾，须指明 His Highness\'s","confidence":"high"}',
    '{"episode":29,"clean":true}',
    '{"id":"E30-001","episode":30,"line":1991,"speaker":"Leo","severity":"P1","dimension":"忠实度","cur_en":"Leo (laughing, looking at Falcone): Didn\'t she tell you? She\'s mine. The comfort you\'ve been sleeping in, I built it. The note on the ship. The order to change route at the yard. All of it my woman, covering for me.","suggest_en":"Leo (laughing, looking at Falcone): Didn\'t she tell you? She\'s mine. The comfort you\'ve been sleeping in, I built it. The note on the ship. The order to change route at the yard. All of it my woman, \\\"protecting\\\" you on my orders.","reason":"原文「替我\'护\'你」是说女主保护法尔科内是奉里奥之命作戏，现译 covering for me 漏译受话人「你」且颠倒掩护方向","confidence":"high"}',
    '{"summary":{"issues":10,"p0":0,"p1":10,"p2":0}}',
    '{"self_check":{"no_source_conclusions":"无，所有问题均严格基于中文原文、术语表与英文成稿，无脱离材料之臆测","checked_lines":"已全量比对 E01–E30 全剧 529 行英文台词及上下文，重点核验行号：L7, L503, L535, L635, L942, L1399, L1500, L1928, L1940, L1991"}}'
]

for idx, jl in enumerate(json_lines, 1):
    try:
        obj = json.loads(jl)
    except Exception as e:
        print(f"Error on line {idx}: {e}")
        sys.exit(1)

print("All lines valid JSON!")

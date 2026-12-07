"""Step 4 of the Tagalog Tree: verbs.

(root, class, english, English regex, twig). Class is the actor-focus affix:
  um  -> k-um-ain, k-um-a-kain, ka-kain
  mag -> nag-, nag+CV-, mag+CV-   (hyphen before a vowel: nag-aral)
  ma  -> na-, na+CV-, ma+CV-      (matulog type)
make_verbs.py builds the three actor forms by rule and keeps a verb only if at least one
built form (not the bare root) appears in the vault's Tatoeba bank in a pair whose English
matches the regex. Object-focus forms are left out on purpose: their suffix and sound changes
(-in or -hin, dropped vowels) can't be built safely by rule.
"""
VERBS = [
 # 26.1 moving the body
 ("upo", "um", "sit (down)", r"sit|sat|seat", "26.1"),
 ("talon", "um", "jump", r"jump", "26.1"),
 ("lipad", "um", "fly", r"fl(y|ies|ew|own|ying)", "26.1"),
 ("lapit", "um", "come near, approach", r"approach|near|clos", "26.1"),
 ("layo", "um", "move away", r"away|far", "26.1"),
 ("ikot", "um", "turn, go around", r"turn|around|spin|rotat", "26.1"),
 ("tawid", "um", "cross (a street, river)", r"cross", "26.1"),
 ("lipat", "um", "move (house), transfer", r"mov(e|ed|ing)|transfer", "26.1"),
 ("higa", "um", "lie down", r"lie|lay|lying", "26.1"),
 ("bangon", "um", "get up (from bed)", r"get up|got up|rise|rose", "26.1"),
 ("luhod", "um", "kneel", r"kneel|knelt", "26.1"),
 ("lingon", "um", "look back", r"look(ed)? back|turn", "26.1"),
 ("gapang", "um", "crawl", r"crawl", "26.1"),
 # 26.2 handling things
 ("hila", "um", "pull", r"pull", "26.2"),
 ("tulak", "um", "push", r"push", "26.2"),
 ("hawak", "um", "hold", r"hold|held", "26.2"),
 ("pulot", "um", "pick up", r"pick(ed)? up", "26.2"),
 ("putol", "um", "cut (off)", r"cut", "26.2"),
 ("bitaw", "um", "let go", r"let go|release", "26.2"),
 ("lagay", "mag", "put, place", r"put|place", "26.2"),
 ("tapon", "mag", "throw away", r"throw|threw|thrown", "26.2"),
 ("dala", "mag", "bring, carry", r"bring|brought|carr", "26.2"),
 ("abot", "um", "reach", r"reach", "26.2"),
 ("gamit", "um", "use", r"use", "26.2"),
 # 27.1 thinking
 ("pili", "um", "choose", r"choose|chose|pick", "27.1"),
 ("isip", "mag", "think", r"think|thought", "27.1"),
 ("sanay", "mag", "practise, train", r"practi|train", "27.1"),
 ("plano", "mag", "plan", r"plan", "27.1"),
 ("aral", "mag", "study", r"stud(y|ies|ied|ying)", "27.1"),
 # 27.2 saying and asking
 ("sagot", "um", "answer", r"answer|repl", "27.2"),
 ("tanong", "mag", "ask", r"ask", "27.2"),
 ("salita", "mag", "speak", r"speak|spoke|talk", "27.2"),
 ("sabi", "mag", "say, tell", r"say|said|tell|told", "27.2"),
 ("kuwento", "mag", "tell a story", r"story|stories|tell|told", "27.2"),
 ("bulong", "um", "whisper", r"whisper", "27.2"),
 ("biro", "mag", "joke", r"jok", "27.2"),
 ("reklamo", "mag", "complain", r"complain", "27.2"),
 ("paliwanag", "mag", "explain", r"explain", "27.2"),
 ("bati", "um", "greet", r"greet|hello", "27.2"),
 ("paalam", "mag", "say goodbye", r"goodbye|bye|farewell|leave", "27.2"),
 ("sinungaling", "mag", "lie (tell a lie)", r"lie|lying|lied", "27.2"),
 # 31.1 waking to sleeping
 ("bihis", "mag", "get dressed", r"dress|change", "31.1"),
 ("suot", "mag", "wear, put on", r"wear|wore|put on", "31.1"),
 ("pahinga", "mag", "rest", r"rest", "31.1"),
 ("handa", "mag", "prepare", r"prepar|ready", "31.1"),
 ("ayos", "mag", "fix, tidy up", r"fix|repair|tidy|arrang", "31.1"),
 ("sipilyo", "mag", "brush (teeth)", r"brush", "31.1"),
 ("ligo", "ma", "bathe, take a bath", r"bath|shower", "31.1"),
 ("tulog", "ma", "sleep", r"sleep|slept|asleep", "31.1"),
 # 05 food
 ("lunok", "um", "swallow", r"swallow", "05.4"),
 ("timpla", "mag", "mix (a drink), season", r"mix|make|made", "05.4"),
 ("hiwa", "um", "slice", r"slice|cut", "05.4"),
 # 14 travel
 ("lakbay", "mag", "travel, journey", r"travel|journey|trip", "14.2"),
 ("maneho", "mag", "drive", r"driv|drove", "14.2"),
 ("biyahe", "mag", "travel", r"travel|trip", "14.2"),
 # 15-16 work and money
 ("bayad", "mag", "pay", r"pa(y|id)", "16.1"),
 ("benta", "mag", "sell", r"sell|sold", "16.2"),
 ("ipon", "mag", "save (money)", r"sav(e|ing)", "16.1"),
 ("gastos", "um", "spend", r"spen(d|t)", "16.1"),
 ("utang", "um", "borrow money, owe", r"borrow|owe|debt|loan", "16.1"),
 ("trabaho", "mag", "work", r"work", "15.2"),
 # 18 learning
 ("bilang", "um", "count", r"count", "18.1"),
 ("guhit", "um", "draw", r"draw|drew", "18.3"),
 ("kopya", "um", "copy", r"cop(y|ied)", "18.1"),
 ("turo", "mag", "teach", r"teach|taught", "18.1"),
 # 02 feelings
 ("galit", "ma", "get angry", r"angry|mad", "02.2"),
 ("takot", "ma", "be afraid", r"afraid|scared|fear", "02.2"),
 ("hiya", "ma", "feel shy, ashamed", r"shy|ashamed|embarrass", "02.2"),
 ("gulat", "ma", "be surprised", r"surpris|shock|startl", "02.2"),
 ("mahal", "mag", "love", r"love", "02.3"),
 ("halik", "um", "kiss", r"kiss", "02.3"),
 ("yakap", "um", "hug, embrace", r"hug|embrac", "02.3"),
 ("selos", "mag", "be jealous", r"jealous", "02.3"),
 ("tampo", "mag", "sulk", r"sulk|upset|hurt", "02.3"),
 # 19 arts and play
 ("tugtog", "um", "play (music)", r"play", "19.1"),
 ("awit", "um", "sing", r"sing|sang|sung", "19.1"),
 ("pinta", "mag", "paint", r"paint", "19.4"),
 # 20 faith
 ("dasal", "mag", "pray", r"pray", "20.1"),
 ("simba", "mag", "go to church", r"church|mass", "20.1"),
 # 21 life cycle
 ("laki", "um", "grow up, get bigger", r"grow|grew|big", "21.1"),
 ("tanda", "um", "grow old", r"old|age", "21.1"),
 ("buhay", "ma", "live, survive", r"live|living|surviv", "21.1"),
 # 23 war and peace
 ("away", "mag", "quarrel, fight", r"fight|quarrel|argu", "23.1"),
 ("suko", "um", "surrender, give up", r"surrender|give up|gave up|quit", "23.1"),
 ("tanggol", "mag", "defend", r"defend", "23.2"),
 ("kasundo", "mag", "reconcile, agree", r"agree|reconcil|get along", "23.2"),
 # 09 weather
 ("ulan", "um", "rain", r"rain", "09.1"),
 ("init", "um", "get hot", r"hot|warm", "09.1"),
 ("lamig", "um", "get cold", r"cold|cool", "09.1"),
 ("kidlat", "um", "flash with lightning", r"lightning", "09.1"),
 # 17 farm and sea
 ("dilig", "mag", "water (plants)", r"water", "17.1"),
 ("huli", "um", "catch", r"catch|caught", "17.2"),
 # 32 building
 ("tayo", "mag", "build, set up", r"build|built|set up", "32.1"),
 ("kumpuni", "mag", "repair", r"repair|fix", "32.1"),
 # 34 community
 ("ambag", "mag", "contribute", r"contribut|donat", "34.1"),
 ("tulong", "um", "help", r"help", "34.2"),
]

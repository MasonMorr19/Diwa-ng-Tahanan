"""Usapan: conversational Tagalog for the tree (fillers, quick reactions, short dialogues).

Rule: what a filler *does* needs two independent sources (SRC). Every example line is
copied from a source: a Tatoeba pair in the vault bank (`tt:<id>`) or one of the web
sources. The dialogues put Tatoeba lines together in an order of my own; each line keeps its id.
"""

SRC = {
    "kaiwa": ("Kaiwa, Filipino filler words natives use (2026)", "https://trykaiwa.com/blog/filipino-filler-words-natives-2026"),
    "fp101": ("FilipinoPod101, The Most Common Filipino Filler Words (2021)", "https://www.filipinopod101.com/blog/2021/09/09/filipino-filler-words/"),
    "tan2024": ("Briar Rose V. Tan, A Study on the Pragmatic Functions of Parang in Tagalog Utterances (University of the Philippines, 2024)",
                "https://journals.upd.edu.ph/index.php/archive/article/view/10054"),
    "anderbois": ("Scott AnderBois, Tagalog pala: an unsurprising case of mirativity", "https://anderbois.github.io/PDFs/AnderBois_Tagalog_pala.pdf"),
    "ttb": ("Tagalog Text Book, Essential Tagalog Particles", "https://tagalog-text-book.netlify.app/guide/particles/"),
    "reel": ("@tagalogtayoph reels (the user's screenshots, December 2026), see [[Interjections]]", ""),
    "inquirer": ("Inquirer Lifestyle, When Filipinos want to greet and check in on someone, they will always ask: Kumain ka na ba?",
                 "https://lifestyle.inquirer.net/?p=382914"),
    "uscfolk": ("USC Digital Folklore Archives, Kain na (come eat with us)", "https://folklore.usc.edu/kain-na-come-eat-with-us/"),
    "tatoeba": ("Tatoeba sentence pairs in the vault bank (CC BY 2.0 FR), ids given per line", "https://tatoeba.org"),
    "devos": ("Fiona De Vos and Frederik De Vos, Learning Tagalog course books 1-3 and Essential Tagalog Grammar, 2nd ed. (2022); read for facts only, summarised in my words",
              "https://learningtagalog.com"),
    "tgshort": ("Tagalog.com, Shortened Forms of Questions", "https://www.tagalog.com/lessons/questions-shortened-form.php"),
    "tgpolite": ("Tagalog.com, Politeness and Polite Expressions", "https://www.tagalog.com/lessons/polite-expressions.php"),
    "tgdict": ("Tagalog.com dictionary, alternate spellings of doon, bakit and mayroon", "https://tagalog.com/dictionary/doon"),
    "wikigram": ("Wikipedia, Tagalog grammar (contractions, po/ho, polite kayo)", "https://en.wikipedia.org/wiki/Filipino_grammar"),
    "wikitaglish": ("Wikipedia, Taglish", "https://en.wikipedia.org/wiki/Taglish"),
    "kaikki": ("Wiktionary entries read through kaikki.org (wag, ayoko, di, ba't, kelan, pano, nasan)", "https://kaikki.org/dictionary/Tagalog/"),
    "lingpolite": ("Ling, Polite Tagalog phrases", "https://ling-app.com/blog/polite-tagalog-phrases/"),
    "fp101hon": ("FilipinoPod101, Does Filipino have honorifics?", "https://www.filipinopod101.com/lesson/filipino-teachers-answer-your-questions-20-does-filipino-have-honorifics"),
}

# Fillers and discourse words: (word, what it does (my words), example tl, example en, example source, sources for the meaning, who says it to whom)
FILLERS = [
    ("ano", "Holds your place while you hunt for a word, like *um* or *what's-it*.",
     "Ano, ito pala ang nata de coco na pinag-uusapan ng lahat.", "So, this is the nata de coco everyone is talking about.", "tt:2091347",
     ["kaiwa", "fp101"], "Anyone, any age. Fine with elders too, as long as the rest of the sentence carries *po*."),
    ("kuwan", "Stands in for a name or thing you can't remember (or would rather not say): *whatchamacallit*.",
     "Kunin mo nga yung…yung kuwan…yung pitaka ko.", "Get me the… the thingy… my wallet.", "fp101",
     ["kaiwa", "fp101"], "Casual, between family and friends. FilipinoPod101 notes close friends use it as a little secret code."),
    ("kasi", "Literally *because*; in talk it opens an explanation or a gentle excuse, like *you see*.",
     "Pasensya na di ako nakapagreply sayo kaagad, busy kasi ako.", "Sorry I didn't reply to your message earlier, I was busy.", "tt:6574706",
     ["kaiwa", "fp101", "ttb"], "Everyday speech. Said a little defensively, it softens an apology."),
    ("parang", "*Like*, *sort of*, *it seems*: compares, guesses, softens an opinion, or fills a pause.",
     "Parang mas masigla ang pakiramdam ko 'pag gabi.", "For some reason I feel more alive at night.", "tt:756273",
     ["kaiwa", "fp101", "tan2024"], "Everyone; Tan (2024) found the filler use more common among younger speakers."),
    ("basta", "*Just*, *anyway*, *as long as*, or *I'd rather not say*: closes a topic firmly.",
     "Basta, nandito lang ako pag kailangan mo ako.", "Anyway, I'm right here whenever you need me.", "fp101",
     ["kaiwa", "fp101"], "Friends and family. Alone, *Basta!* can mean *don't ask*."),
    ("di ba", "Short for *hindi ba*: a tag that asks the listener to agree, *right?*, *isn't it?*",
     "Mainit dito, di ba?", "It's hot in here, right?", "tt:1789387",
     ["kaiwa", "fp101"], "Everyone. Rising tone at the end."),
    ("alam mo", "*You know*: pulls the listener in before you say what you think.",
     "Hindi nagbubunga ng pera ang puno, alam mo.", "Money doesn't grow on trees, you know.", "tt:2929874",
     ["kaiwa", "fp101"], "Friends and equals; to an elder say *alam n'yo po*."),
    ("pala", "Marks a sudden realisation: *oh, so…*, *it turns out*. *Nga pala* means *by the way*.",
     "Marunong pala lumangoy si Tom.", "Oh, so Tom can swim.", "tt:8665879",
     ["kaiwa", "anderbois", "ttb"], "Everyone. AnderBois argues it marks the sudden revelation, not surprise as such."),
    ("eh", "A soft *you see* or *well* at the end of a line; gives a reason and keeps the tone casual.",
     "Hoy, iwasan mo muna yung boss natin. Mukhang badtrip siya ngayon eh.", "Hey, steer clear of the boss today, he seems really ticked off.", "tt:743714",
     ["kaiwa", "ttb"], "Casual speech among friends; it can sound blunt to an elder."),
    ("naku", "*Oh no*, *oh my*: trouble, worry or dismay. *Hay naku* adds a sigh.",
     "Ay naku! Nauubusan tayo ng gasolina.", "Oh no! We're running out of gas.", "tt:1658716",
     ["fp101", "reel"], "Everyone; *Naku po!* is the polite form with an elder present."),
    ("ayun", "*There it is!* when you find something or remember; also *so… yeah* at the end of a story.",
     "Ayun!", "There it is!", "reel",
     ["fp101", "reel"], "Everyone, casual."),
]

# Quick reactions, every line from Tatoeba: (tl, en, id, when you say it)
REACTIONS = [
    ("Talaga?", "Really?", 5361471, "Surprise or doubt, as a friend tells you news."),
    ("Hindi nga?", "You don't say!", 2281467, "Playful disbelief."),
    ("Sabi ko na nga ba.", "I knew it.", 8660535, "When you turn out right."),
    ("Siyempre naman!", "Of course!", 8635245, "Warm, sure agreement."),
    ("Oo naman!", "Of course yes!", 4720047, "Happy yes."),
    ("Tama ka nga.", "You were right.", 8670394, "Giving the point to the other person."),
    ("Ayos lang sa akin.", "I don't mind.", 8665556, "Easy-going yes."),
    ("Sige lang.", "Go ahead.", 8660478, "Letting someone carry on."),
    ("Kalma lang.", "Relax.", 8660452, "Calming a friend down."),
    ("Ang galing naman!", "How wonderful!", 8660476, "Praise; *naman* makes it warm."),
    ("Ayan na naman!", "Oh no, not again!", 2281067, "Something annoying happens again."),
    ("Nagbibiro lang ako.", "I'm just joking.", 5361342, "Taking the sting out of teasing."),
    ("Medyo nagulat lang ako.", "I'm just a little surprised.", 8665892, "Polite surprise."),
    ("Gets mo ba?", "Does that make sense to you?", 8656304, "Checking a friend followed you (from English *get*)."),
    ("Sandali lang.", "Just a moment, please.", 2345516, "Asking someone to wait."),
    ("Pakiulit nga po?", "Say that again, please?", 1609906, "Polite, with *po*: to an elder or a stranger."),
    ("Eh ikaw?", "How about you?", 5361291, "Turning the question back."),
]

# Sets as notes: name -> (title, twig, intro)
NOTES = {
    "Usapan - Fillers": ("Fillers and talk words", "18.2",
                         "The little words that keep a conversation moving: *ano*, *kasi*, *parang*, *pala*, *di ba*. Textbooks skip them; people use them all the time."),
    "Usapan - Quick reactions": ("Quick reactions", "27.2",
                                 "Short replies for when a friend tells you something: *Talaga?*, *Hindi nga?*, *Sabi ko na nga ba.*"),
    "Usapan - Short dialogues": ("Short dialogues", "04.2",
                                 "Four tiny conversations made of real Tatoeba lines: meeting a friend, trading news, ordering food, asking a favour."),
    "Usapan - Short spoken forms": ("Short spoken forms", "18.2",
                                    "How Tagalog shrinks in real talk: *'to*, *'yan*, *'wag*, *'di*, *ba't*, *ayoko*. Books print the long form; people say the short one."),
    "Usapan - Po at opo": ("Po and opo, the respect ladder", "04.2",
                           "The same sentence said to a friend and to an elder: add *po* (or *ho*), say *opo* for yes, and *kayo* for you."),
    "Usapan - Taglish": ("Taglish, English inside Tagalog", "27.2",
                         "English words with Tagalog prefixes: *nag-enjoy*, *mag-shopping*, *magteteyk-awt*. Everyday talk in Manila and abroad."),
}
DIALOGUE_SRC = {"Kumusta?": ["inquirer", "uscfolk"]}

# Short dialogues: (title, setting, who speaks to whom, [(speaker, tl, en, tatoeba id)], what to notice)
DIALOGUES = [
    ("Kumusta?", "Two friends meet in the street.", "A and B are friends of the same age, so no *po*.",
     [("A", "Kumusta ka?", "How are you?", 2289513),
      ("B", "Mabuti naman, at ikaw?", "I am fine, and you?", 2116777),
      ("A", "Mabuti naman ako.", "I feel fine.", 2869356),
      ("B", "Kumain ka na ba?", "Have you eaten yet?", 1698714),
      ("A", "Oo naman!", "Of course!", 4720047)],
     "*Naman* in *Mabuti naman* softens the answer (fine, thanks). *Kumain ka na ba?* is often asked as a friendly greeting, a way of showing care, not only a real question about lunch."),
    ("Talaga?", "Friends trading news.", "Close friends.",
     [("A", "Narinig mo ba ang balita?", "Did you hear the news?", 2970699),
      ("B", "Ano ba talaga ang nangyari?", "What actually happened?", 8635007),
      ("A", "Tunay pala yung tsismis.", "The rumour turned out to be true.", 1719859),
      ("B", "Talaga?", "Really?", 5361471),
      ("A", "Sabi ko na nga ba.", "I knew it.", 8660535)],
     "*Ba* and *talaga* make B's question eager (*what really happened?*); *pala* marks A's realisation; *nga ba* in the last line is *I knew it*."),
    ("Sa kainan", "Ordering at a small eatery.", "A customer and the person serving. The customer adds *po* for politeness.",
     [("Server", "Kakain ba rito, o magteteyk-awt?", "Is that to eat here or take out?", 1889387),
      ("Customer", "Isang baso ng tubig, po.", "I'd like a glass of water, please.", 1611663),
      ("Server", "Ano pa ba?", "Anything else?", 8635188),
      ("Customer", "Iyan muna sa ngayon!", "That's all for now!", 2323951)],
     "*Magteteyk-awt* is English *take out* with a Tagalog verb prefix: everyday Taglish. *Muna* means *for now, first*."),
    ("Pakiusap", "Asking a favour at home.", "Family members; *nga* makes the request friendly.",
     [("A", "Pwede mo ba akong tulungan?", "Can you possibly help me?", 1020819),
      ("B", "Sige!", "Go ahead!", 8660479),
      ("A", "Pakiabot nga ng asin?", "Can you pass me the salt, please?", 1881316),
      ("B", "Sandali lang.", "Just a moment, please.", 2345516)],
     "*Paki-* turns a verb into a polite request (*pakiabot* = please pass), and *nga* adds a friendly push."),
]


# Short spoken forms: (full form, short form, example tl, example en, Tatoeba id or "", sources, note in my words)
SHORT_FORMS = [
    ("ito", "'to", "Sino 'to?", "Who's this?", 2223671, ["devos", "tgshort", "wikigram"], "*This.* The *i-* drops."),
    ("iyan", "'yan", "Sulit 'yan.", "It's a real bargain.", 743836, ["devos", "tgshort", "wikigram"], "*That* (near you). Also in *Ano ba 'yan!*, *what on earth!*"),
    ("iyon", "'yon / 'yun", "Sabi ni Tom sa 'kin, hindi 'yon totoo.", "Tom told me that wasn't true.", 8636041, ["devos", "tgshort", "wikigram"], "*That* (over there). The same line also shrinks *sa akin* to *sa 'kin*."),
    ("iyong", "'yung", "Dinala ko 'yung akin.", "I brought mine.", 8656288, ["devos", "wikigram"], "*That … / the one*: very common before a noun, almost like English *the* (my comparison)."),
    ("doon", "dun / don", "", "", "", ["devos", "tgdict"], "*There.* No Tatoeba line in the bank uses it yet."),
    ("noong", "nung", "Nagkita kami nung Linggo.", "We met on Sunday.", 1122415, ["devos", "tatoeba"], "*Back when / last …* for past time. One book source; the Tatoeba lines show it in use ⚠️."),
    ("huwag", "'wag", "Sinabi ko sayong wag silang kausapin.", "I told you not to talk to them.", "laser-995", ["wikigram", "kaikki"], "*Don't.* Often written without the apostrophe. The line also has *sayo* for *sa iyo*."),
    ("hindi", "'di", "Ang ganda niya, 'di ba?", "She's beautiful, isn't she?", 8634832, ["devos", "wikigram", "kaikki"],
     "*Not.* Counterexample worth knowing: Wiktionary reports Blust's view that *di* may be the OLDER word, not a clipped *hindi*."),
    ("bakit", "ba't", "Ba't di siya pumunta?", "Why didn't she come?", 1729601, ["kaikki", "tgdict"], "*Why.* Two short forms in one line: *ba't* and *di*."),
    ("ayaw ko", "ayoko", "Ayoko nang pag-usapan.", "I'm sick of talking about it.", 8656247, ["devos", "kaikki"],
     "*I don't want.* Compare the long form in Tatoeba 8656249: *Ayaw ko nang pag-usapan.*"),
    ("ano ang", "anong", "Anong oras na po?", "What time is it?", 2295287, ["devos", "lingpolite"], "*What (is the) …?* *Ang* shrinks to *-ng*."),
    ("sino ang", "sinong", "Sinong nag-antay?", "Who waited?", 8634952, ["devos", "tgshort"], "*Who …?* Same *-ng* trick."),
    ("ay", "'y", "Kami'y nanonood.", "We're watching.", 8954462, ["devos", "wikigram"], "After a vowel or *n* (and *w*): *kami ay* → *kami'y*. To my ear it sounds a little bookish ⚠️."),
    ("at", "'t", "Sige't magsalita.", "Go ahead and talk.", 1836778, ["devos", "wikigram"], "*And*, after a vowel or *n*. Fixed in *iba't iba* (various)."),
    ("mayroon", "meron", "Sana meron din ako.", "I wish I had one.", 2283161, ["devos", "tgdict"], "*There is / to have.*"),
    ("kailan", "kelan", "", "", "", ["devos", "kaikki"], "*When.*"),
    ("paano", "pano", "", "", "", ["devos", "kaikki"], "*How.*"),
    ("nasaan", "nasan / asan", "", "", "", ["devos", "kaikki"], "*Where is …?* (*asan* is in De Vos only ⚠️)."),
]

# Po ladder pairs: (plain tl, plain src, polite tl, polite src, English, what changed)
# src is a Tatoeba id (int or "laser-N") or a SRC key.
PO_PAIRS = [
    ("Kumusta ka?", 2289513, "Kumusta po kayo?", 513820, "How are you?", "*po* added and *ka* becomes *kayo*."),
    ("Nasaan ang banyo?", 2290850, "Nasaan po ang banyo?", 2290851, "Where is the toilet?", "*po* slips in after the first word."),
    ("Walang anuman.", 2114052, "Walang anuman po.", 5214248, "You're welcome.", "*po* at the end."),
    ("Salamat.", 2312095, "Salamat po.", "lingpolite", "Thank you.", "*po* at the end."),
    ("Ingat ka.", 2339336, "Ingat po kayo.", "lingpolite", "Take care.", "*po* plus *kayo*."),
    ("Puwede ba akong umupo sa likod mo?", 8664422, "Puwede po ba akong umupo sa likod?", 8638173, "May I sit behind (you)?",
     "*po* goes right after *Puwede*, before *ba*: it rides near the front like the other little words."),
    ("Pakiulit nga ang kasasabi mo?", 1386665, "Pakiulit po.", 8660471, "Say that again, please.", "The polite form is shorter: *po* does the work."),
    ("Magkano ang radyong ito?", 2852018, "Magkano ho ang limang ampalaya?", 1871407, "How much is …?", "*ho* instead of *po*, as at a market stall."),
]

# Po rules: (rule in my words, sources)
PO_RULES = [
    ("Say *po* (or *ho*) to older people, people above you (a boss, a teacher), and adult strangers and customers.", ["devos", "fp101hon", "tgpolite", "lingpolite"]),
    ("*Opo* (or *oho*) is the polite *yes*: *oo* + *po*. For a polite *no*, say *hindi po*.", ["devos", "fp101hon", "tgpolite", "lingpolite"]),
    ("Use plural *kayo* (and *ninyo/n'yo*) for one respected person, like French *vous*. *Ikaw/ka* is for friends, equals and younger people.", ["devos", "wikigram", "fp101hon"]),
    ("Before *ang*, *po* often becomes *pong*: *Ano pong pangalan mo?* (Ling) Tatoeba has *Huwag pong magsalita nang napakabilis* (2083637).", ["devos", "lingpolite"]),
    ("*Po?* is also the polite answer when an elder calls your name, where a friend would hear *O?* ⚠️ one source.", ["devos"]),
]
# Sources disagree on ho; the note says so.
HO_VIEWS = [("devos", "*ho* is used like *po*, side by side."), ("tgpolite", "*ho/oho* are variations of *po/opo* and interchangeable."),
            ("wikigram", "*ho* is the less respectful form."), ("fp101hon", "*ho* fits best with someone you don't know.")]

# Taglish: (tl, en, Tatoeba id, what to notice)
TAGLISH = [
    ("Nag-enjoy ba kayo?", "Did you guys have fun?", 8638168, "*nag-* (did) + English *enjoy*."),
    ("Nag-order ako ng pizza sa telepono.", "I ordered pizza by telephone.", 1399459, "*nag-* + *order*."),
    ("Tara, mag-burger tayo.", "Let's go grab a burger or something.", 2290788, "*mag-* + a food = have one; *tayo* makes it *let's*."),
    ("Kaaalis lamang ni Inay para mag-shopping.", "Mother has just gone out shopping.", 3233540, "*mag-* + *shopping*."),
    ("Kakain ba rito, o magteteyk-awt?", "Is that to eat here or take out?", 1889387, "Future: the first syllable doubles, *mag-te-teyk-awt*, spelled the Tagalog way."),
    ("Isip ko'y mag-aabrod ako.", "I am thinking of going abroad.", 1876637, "Future again: *mag-a-abrod*."),
    ("Ba't ka bisi ngayon?", "Why are you busy today?", 1708250, "English *busy* sound-spelled as *bisi*."),
    ("Libre ka ba nitong wik-end?", "Are you free this weekend?", 1653240, "*wik-end* for *weekend*."),
    ("Sori po, pero awt op stak na sila.", "I'm sorry, but they're out of stock.", 2038680, "A whole English phrase, sound-spelled, with *po*."),
    ("Magaling kang mag-ingles.", "You speak good English.", 1500142, "*mag-* + a language name = speak it."),
]
TAGLISH_RULES = [
    ("An English word can be a Tagalog verb root: put *mag-* (will/infinitive) or *nag-* (did) in front.", ["devos", "wikitaglish"]),
    ("For *doing now* and *will do*, double the first syllable of the English root: *mag-text, nag-text, nagte-text, magte-text*; *magda-drive* (will drive).", ["devos", "wikitaglish"]),
    ("Taglish started in Metro Manila and is now the normal casual style for many city and overseas Filipinos (one source ⚠️).", ["wikitaglish"]),
]

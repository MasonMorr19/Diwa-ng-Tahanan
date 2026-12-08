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

"""Bisaya (Cebuano) cousins for Tagalog leaves of the tree, from a public-domain 1905 phrasebook.

Two sources for every word: the 1905 book (spelling as printed) and Wiktionary's Cebuano entry
(read through kaikki.org on 8 December 2026), which gives the modern spelling and stress.
"""

BOOK = ("Gregorio de Santiago Vela, Mga Paquigpulong sa Iningles ug Binisaya (Manila, 1905), Project Gutenberg #41540",
        "https://www.gutenberg.org/cache/epub/41540/pg41540.txt")
WIKI = ("Wiktionary, Cebuano entries, read through kaikki.org on 8 December 2026", "https://kaikki.org/dictionary/Cebuano/")

# Sets of cousins: name -> (title, twig, intro, rows)
# row: (English, as printed in 1905, modern Cebuano with stress marks from Wiktionary, Tagalog leaf, note)
SETS = {
    "Pinsan - Ang lawas": (
        "Ang lawas · the body in Bisaya and Tagalog", "01.1",
        "Twenty-nine body words. Most are close cousins of Tagalog (*ulo*, *mata*, *ilong*, *dugo*, *tuhod*); "
        "a few are false friends that point at a different part of the body.",
        [
            ("body", "Ang lauas sa tao", "láwas", "katawan", ""),
            ("head", "Ang olo", "ulo", "ulo", ""),
            ("face", "Naong", "náwong", "mukha", "Also in [[bagag nawong (Bis)]]."),
            ("hair", "Buhoc", "buhók", "buhok", ""),
            ("eye", "Usa ca mata", "matá", "mata", ""),
            ("ear", "Ang dalonggan", "dalúnggan", "tenga", "Wiktionary marks *dalonggan* as the obsolete spelling."),
            ("nose", "Ang ilong", "ilong", "ilong", ""),
            ("mouth", "Ang baba", "bâbâ", "bibig", "False friend: Tagalog [[baba]] means down."),
            ("tooth", "Usa ca ngipon", "ngipon", "ngipin", ""),
            ("tongue", "Ang dilá", "dilà", "dila", ""),
            ("cheek", "Ang mga aping", "áping", "pisngi", ""),
            ("neck", "Ang li-og", "liog", "leeg", ""),
            ("shoulder", "Mga abaga", "abaga", "balikat", ""),
            ("throat", "Totonlan", "tutunlan", "lalamunan", ""),
            ("belly", "Tiyan", "tiyan", "tiyan", ""),
            ("back", "Ang boco boco", "bukòbukò", "likod", ""),
            ("waist", "Ang hauac", "hawak", "baywang", "False friend: Tagalog [[hawak]] means hold."),
            ("arm", "Usa ca bucton", "bukton", "braso", ""),
            ("hand", "Usa ca camot", "kamót", "kamay", ""),
            ("palm", "Ang palad", "palád", "palad", "In both languages *palad* is also fate."),
            ("thigh, leg", "Usa ca pa-a", "páa", "binti", "False friend: Tagalog [[paa]] is the foot."),
            ("knee", "Ang tohod", "túhod", "tuhod", ""),
            ("foot", "Usa ca ti-il", "tiíl", "paa", ""),
            ("skin", "Panit", "panit", "balat", ""),
            ("bone", "Ang mga bucog", "bukog", "buto", ""),
            ("heart", "Ang casing casing", "kásingkásing", "puso", "Also [[kasingkasing (Bis)]]."),
            ("lung", "Mga bag-a", "bagà", "baga", ""),
            ("blood", "Dugo", "dugó", "dugo", ""),
            ("nail", "Ang mga coco", "kukó", "kuko", ""),
        ]),
    "Pinsan - Ang balay": (
        "Ang balay · the house and the table in Bisaya and Tagalog", "06.3",
        "Thirteen house and table words. Over half are Spanish loans that Bisaya and Tagalog share (*kusina*, *kutsara*, *tasa*); "
        "the rest are old Austronesian cousins (*balay* and *bahay*) or different words for the same thing (*atop* and *bubong*).",
        [
            ("house", "Usa ca balay", "baláy", "bahay", "An old shared word: *baláy* and *bahay* are cousins."),
            ("door", "Pulta. Tacop", "pultáhan", "pinto", "*pulta* + *-an*, as Wiktionary gives it; *pulta* looks like Spanish *puerta* (my guess ⚠️). The 1905 book also gives *tacop*."),
            ("window", "Talamboan. Ventana", "bintanà", "bintana", "Spanish *ventana*; Wiktionary also lists the native *tamboanan*, like the 1905 *talamboan*."),
            ("roof", "Atop", "atóp", "bubong", "Different words. Tagalog *atip* is a thatched roof, a close cousin of *atop*."),
            ("stairs", "Hagdan", "hágdan", "hagdan", "Same word in both. Wiktionary's first sense is *ladder*."),
            ("kitchen", "Cocina", "kusina", "kusina", "Spanish *cocina*, shared."),
            ("table", "Usa ca lamesa", "lamesa", "mesa", "Bisaya kept the Spanish article: *la mesa* became *lamesa*."),
            ("plate", "Pinggan", "pinggan", "pinggan", "Same word in both."),
            ("spoon", "Usa ca cuchara", "kutsára", "kutsara", "Spanish *cuchara*, shared."),
            ("knife", "Usa ca cuchillo", "kutsílyo", "kutsilyo", "Spanish *cuchillo*, shared."),
            ("fork", "Usa ca tenedor", "tinidór", "tinidor", "Spanish *tenedor*, shared."),
            ("cup", "Taza. Copa", "tása", "tasa", "Spanish *taza*, shared."),
            ("sleeping mat", "Banig (the book's English: straw-bed)", "banig", "banig", "Same word; a mat woven from pandan or buri leaves. See [[Bugtong - Sa araw ay bungbong]]."),
        ],
    ),
}

# Kapampangan cousins. Two sources for every word: the ABVD wordlist by Eduardo John A. Balatbat and Wiktionary.
ABVD_KAP = ("Austronesian Basic Vocabulary Database (ed. Greenhill, Blust and Gray), Kapampangan wordlist by Eduardo John A. Balatbat",
            "https://abvd.eva.mpg.de/austronesian/language.php?id=1200")
WIKI_KAP = ("Wiktionary, Kapampangan entries, read through kaikki.org on 8 December 2026", "https://kaikki.org/dictionary/Kapampangan/")
# name -> (title, twig, intro, [(English, Kapampangan with stress as Wiktionary gives it, Tagalog leaf, note)])
KAP_SETS = {
    "Pinsan - Kapampangan na katawan": (
        "Ing katawan · the body in Kapampangan and Tagalog", "01.1",
        "Nine body words. One is the same as Tagalog (*mata*), a few look like cousins (*ípan* and *ngipin*), "
        "and many are quite different (*buntuk* for head, *asbuk* for mouth): Kapampangan is a sister language, not a dialect of Tagalog.",
        [
            ("head", "buntuk", "ulo", "A different word."),
            ("hair", "buak", "buhok", "They look like cousins (my guess ⚠️)."),
            ("eye", "mata", "mata", "The same word."),
            ("nose", "árung", "ilong", "A different word."),
            ("mouth", "asbuk", "bibig", "A different word."),
            ("tooth", "ípan", "ngipin", "They look like cousins: take *ng-* off *ngipin* (my guess ⚠️)."),
            ("ear", "balugbug", "tenga", "A different word; Wiktionary puts the stress on the last syllable."),
            ("hand", "gámat", "kamay", "A different word."),
            ("blood", "dáyâ", "dugo", "A different word."),
        ],
    ),
}

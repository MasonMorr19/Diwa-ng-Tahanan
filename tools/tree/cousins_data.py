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
}

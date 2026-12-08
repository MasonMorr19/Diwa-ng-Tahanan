"""Data for the seventh module, Gulong ng Loob (the wheel of the inner self).

The idea comes from Giordano Bruno's memory wheels, as Martin Faulks explains them in
"Giordano Bruno's Memory Wheels and How to Use Them" (YouTube talk, cited by title only):
a centre image, a ring of letters around it, and in each letter one vivid image about
the centre. Here the letters are the Baybayin letters, in the order of the vault's
baybayin/Baybayin note, each with its Tagalog-sound Major System digit.

Every sentence on the Rose wheel is my own; none is speaker-checked (marked ⚠️ in the
vault note). They praise, plan or ask; none invents a fact about Rose's life.
"""

# glyph, syllable, the sounds a word may start with, Major digit ("" = free letter)
LETTERS = [
    ("ᜀ", "a", ("a",), ""),
    ("ᜁ", "i", ("i", "e"), ""),
    ("ᜂ", "u", ("u", "o"), ""),
    ("ᜃ", "ka", ("k", "c", "q"), "7"),
    ("ᜄ", "ga", ("g",), "7"),
    ("ᜅ", "nga", ("ng",), "6"),
    ("ᜆ", "ta", ("t",), "1"),
    ("ᜇ", "da", ("d",), "4"),
    ("ᜈ", "na", ("n",), "2"),
    ("ᜉ", "pa", ("p", "f"), "9"),
    ("ᜊ", "ba", ("b", "v"), "9"),
    ("ᜋ", "ma", ("m",), "3"),
    ("ᜌ", "ya", ("y",), ""),
    ("ᜍ", "ra", ("r",), "4"),
    ("ᜎ", "la", ("l",), "5"),
    ("ᜏ", "wa", ("w",), ""),
    ("ᜐ", "sa", ("s", "z"), "0"),
    ("ᜑ", "ha", ("h", "j"), "8"),
]

# The Rose wheel: syllable -> (word note, Tagalog sentence, English, the image to see)
ROSE_WHEEL = {
    "a": ("alaga", "Aalagaan kita, Rose.", "I will take care of you, Rose.",
          "Rose's hands cupping a small rose plant, keeping it out of the wind"),
    "i": ("ilaw", "Ikaw ang ilaw ng tahanan ko, Rose.", "You are the light of my home, Rose.",
          "a lamp left on in the window, the one Rose leaves on in Caloocan"),
    "u": ("uwi", "Uuwi ako sa iyo, Rose.", "I will come home to you, Rose.",
          "the road bending back along the river to Pasig"),
    "ka": ("kapayapaan", "Kapayapaan ang dala mo, Rose.", "You bring peace, Rose.",
           "a dove asleep on the warm kalan"),
    "ga": ("galang", "Iginagalang kita, Rose.", "I respect you, Rose.",
           "a head bowed for the mano, an elder's hand lifted to the forehead"),
    "nga": ("ngiti", "Ang ganda ng ngiti mo, Rose.", "Your smile is beautiful, Rose.",
            "a smile so wide it lights the whole jeepney"),
    "ta": ("tahanan", "Nasa tahanan ang puso ko, kasama si Rose.", "My heart is at home, with Rose.",
           "a heart sitting at the head of the table, waiting for dinner"),
    "da": ("dasal", "Kasama ka sa dasal ko, Rose.", "You are in my prayers, Rose.",
           "a rosary with one bead shaped like a rose"),
    "na": ("natin", "Tahanan natin ito, Rose.", "This is our home, Rose.",
           "two names written together on one doorframe"),
    "pa": ("patawad", "Patawad, Rose, at salamat.", "Forgive me, Rose, and thank you.",
           "a knot in a rope loosening by itself (Bruno's forgiveness wheel)"),
    "ba": ("bulaklak", "May bulaklak ako para sa iyo, Rose.", "I have a flower for you, Rose.",
           "a whole jeepney filled to the roof with sampaguita"),
    "ma": ("mahal", "Mahal kita, Rose.", "I love you, Rose.",
           "the number 40 glowing in gold over the hearth"),
    "ya": ("yakap", "Gusto kitang yakapin, Rose.", "I want to hug you, Rose.",
           "two coats hanging so close on the hook they hug"),
    "ra": ("rosas", "Ikaw ang rosas ng buhay ko, Rose.", "You are the rose of my life, Rose.",
           "a single red rose growing out of the letter R"),
    "la": ("loob", "Magaan ang loob ko sa iyo, Rose.", "I feel at ease with you, Rose.",
           "a stone in the chest turning into a feather"),
    "wa": ("wika", "Natututo ako ng wika mo, Rose.", "I am learning your language, Rose.",
           "Baybayin letters climbing out of a book like vines"),
    "sa": ("salamat", "Salamat sa lahat, Rose.", "Thank you for everything, Rose.",
           "a thank-you note so long it rolls out of the door and down the street"),
    "ha": ("hawak", "Hawak ko ang kamay mo, Rose.", "I am holding your hand, Rose.",
           "two hands holding each other across a river"),
}

# Rose = 40 in both Major Systems: r (4) and s (0). These two letters are hers on the ring.
ROSE_PEG = "40"
ROSE_LETTERS = ("ra", "sa")

SOURCES = [
    ("Martin Faulks, *Giordano Bruno's Memory Wheels and How to Use Them* (YouTube talk, transcript read 2026-12-08)",
     "https://www.youtube.com/watch?v=i_ZWco1uLDA"),
    ("Baybayin letters and Major digits: [[Baybayin]] and [[Major System]] in this vault", ""),
]

# Pihit (two wheels): the inner ring of Net relations (keys on word notes, written by tools/tree/net.py;
# `opposite` is the older hand-made key and counts with kasalungat). key, label, English, question with {w}
RELATIONS = [
    ("kasalungat", "kasalungat", "opposite", "Ano ang kasalungat ng {w}?", ("kasalungat", "opposite")),
    ("kasingkahulugan", "kasingkahulugan", "same meaning", "Ano ang kasingkahulugan ng {w}?", ("kasingkahulugan",)),
    ("uri-ng", "uri ng", "a kind of", "Ang {w} ay uri ng ___.", ("uri-ng",)),
    ("bahagi-ng", "bahagi ng", "a part of", "Ang {w} ay bahagi ng ___.", ("bahagi-ng",)),
    ("gawa-sa", "gawa sa", "made from", "Ang {w} ay gawa sa ___.", ("gawa-sa",)),
    ("nasa", "nasa", "found at", "Ang {w} ay nasa ___.", ("nasa",)),
]

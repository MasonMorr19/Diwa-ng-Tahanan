"""The Tagalog Net: links between leaves, after BashkortNet's relation types.

Keys (Tagalog first, BashkortNet name in brackets):
  kasalungat       opposite            (ANT)        both ways
  kasingkahulugan  same meaning        (SYN)        both ways
  uri-ng           is a kind of        (ISA)        on the narrower word
  bahagi-ng        is a part of        (PART_OF)    on the part
  gawa-sa          is made from        (MADE_FROM)  on the thing made
  nasa             is found at         (LOCATED_AT) on the thing found
Every pair is plain dictionary knowledge or already stated in the vault note it touches
(kapre in the balete tree, from the kapre note). Pairs whose notes already carry a hand-made
`opposite::` line are skipped by net.py, so the Opposites map stays the master for those.
"""

def _pairs(s):
    return [tuple(p.split("/")) for p in s.split()]

KASALUNGAT = _pairs(
    "mahal/mura mayaman/mahirap mahirap/madali matamis/mapait init/lamig liwanag/dilim "
    "araw/gabi kaliwa/kanan silangan/kanluran harap/likod loob/labas puti/itim "
    "gising/tulog tanong/sagot bili/tinda gutom/busog tawa/iyak buhay/patay tag-init/taglamig "
    "matanda/bata sara/bukas kanayunan/lungsod digmaan/kapayapaan masaya/malungkot "
    "malapit/malayo lapit/layo simula/tapos kahapon/bukas")

KASINGKAHULUGAN = _pairs(
    "kuwento/kwento istasyon/estasyon pulo/isla plato/pinggan dasal/panalangin kanta/awit "
    "pulong/miting aklat/libro sulat/liham gubat/kagubatan daigdig/mundo agham/siyensiya "
    "pamilihan/palengke panauhin/bisita pangulo/presidente paaralan/eskuwela larawan/litrato "
    "pahayagan/dyaryo tito/tiyo tsuper/drayber ama/tatay ina/nanay tag-init/tag-araw "
    "tunay/totoo")

# narrower word -> wider word
URI_NG = {
    "hayop": "aso pusa kabayo baka daga kuneho kalabaw baboy manok ahas unggoy buwaya elepante oso "
             "tigre lobo palaka paniki pagong ibon isda lamok langaw langgam bubuyog paruparo "
             "alimango hipon dikya butiki",
    "aso": "tuta",
    "ibon": "uwak",
    "isda": "pating",
    "sasakyan": "kotse bus tren dyip taksi trak motorsiklo bisikleta eroplano barko bangka",
    "kulay": "pula asul berde puti itim dilaw kahel lila kayumanggi",
    "hugis": "bilog",
    "ulam": "adobo sinigang kare-kare",
    "kakanin": "bibingka",
    "prutas": "mangga saging dalandan ubas",
    "gulay": "ampalaya kalabasa kamote sitaw talong malunggay sibuyas",
    "bulaklak": "sampaguita rosas",
    "halaman": "kawayan damo puno bulaklak",
    "araw": "Lunes Martes Miyerkules Huwebes Biyernes Sabado Linggo",
    "buwan": "Oktubre Nobyembre",
}

# part -> whole
BAHAGI_NG = {
    "katawan": "kamay braso paa binti tuhod leeg balikat likod tiyan puso ulo mukha buhok balat "
               "baywang lalamunan baga",
    "mukha": "mata ilong bibig pisngi",
    "bibig": "ngipin dila",
    "kamay": "kuko palad",
    "bahay": "pinto pintuan bintana bubong pader hagdan kusina sala silid",
    "puno": "dahon bunga",
    "rosas": "tinik",
    "araw": "umaga tanghali hapon",
    "barangay": "purok sitio",
    "bayan": "barangay",
    "lalawigan": "bayan",
    "bansa": "lalawigan",
}

# thing -> what it is made from (one or more)
GAWA_SA = {
    "kubo": "kawayan", "tabla": "kahoy", "papel": "kahoy", "kanin": "bigas", "lugaw": "bigas",
    "bibingka": "bigas", "bigas": "palay", "gata": "niyog", "singsing": "ginto",
    "leche flan": "itlog gatas", "pinipig": "palay",
}

# thing -> where it is found
NASA = {
    "isda": "dagat", "pating": "dagat", "alon": "dagat", "dikya": "dagat", "mangingisda": "dagat",
    "kalabaw": "bukid", "palay": "bukid", "magsasaka": "bukid",
    "guro": "paaralan", "estudyante": "paaralan", "pari": "simbahan",
    "doktor": "ospital", "nars": "ospital", "pasyente": "ospital",
    "kalan": "kusina", "kusinero": "kusina", "kama": "silid", "libro": "silid-aklatan",
    "bituin": "langit", "ulap": "langit", "unggoy": "gubat", "tigre": "gubat", "kapre": "puno",
}

# Where a word has two senses, the Net line says which one the link is about.
SENSE = {
    ("mahal", "mura"): "price: dear vs cheap",
    ("mayaman", "mahirap"): "rich vs poor",
    ("mahirap", "madali"): "hard vs easy",
    ("sara", "bukas"): "shut vs open",
    ("kahapon", "bukas"): "yesterday vs tomorrow",
    ("araw", "gabi"): "day vs night",
    ("matanda", "bata"): "old vs young",
}

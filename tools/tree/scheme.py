"""The Tagalog Tree (Puno ng Tagalog): a category scheme for words, sentences and ideas.

Modelled on the Outline of Cultural Materials (OCM, Human Relations Area Files),
which the Bashkir palace used as culture codes, and cut down to what a learner
of Tagalog needs. Each branch (sanga) carries the OCM sections it borrows from,
so a note can be read either way. Each twig (sangay) has a few English keywords
used only to *count* Tatoeba sentences per twig, plus a target: how many core
words a confident everyday speaker would want there (a Fermi guess, see README).

Image: Rose is the root (ugat), grammar is the trunk (katawan), branches are
life areas, leaves (dahon) are words, fruit (bunga) are sentences, idioms and
proverbs. Rose binds everything.
"""

# code: (tagalog name, english name, OCM sections, [(twig code, tl, en, target, keywords)])
BRANCHES = {
 "01": ("Katawan at kalusugan", "Body and health", "140 Human biology, 750 Sickness", [
   ("01.1", "Bahagi ng katawan", "Body parts", 40, "head hand eye ear nose mouth hair foot leg arm heart face stomach back finger tooth teeth skin"),
   ("01.2", "Pandama", "The senses", 15, "see smell taste hear touch sound look"),
   ("01.3", "Sakit at lunas", "Illness and cure", 30, "sick ill doctor hospital medicine fever cold pain hurt cough headache nurse"),
   ("01.4", "Linis at ayos", "Hygiene and grooming", 15, "wash bath shower soap comb brush teeth clean"),
 ]),
 "02": ("Damdamin at loob", "Feelings and the inner self", "150 Behaviour processes, 820 Ideas about nature and people", [
   ("02.1", "Saya at lungkot", "Joy and sorrow", 25, "happy sad glad joy cry laugh smile lonely"),
   ("02.2", "Takot, galit, hiya", "Fear, anger, shame", 20, "afraid fear angry anger ashamed shy embarrassed jealous annoyed"),
   ("02.3", "Pag-ibig at pananabik", "Love and longing", 20, "love miss kiss hug darling dear sweetheart"),
   ("02.4", "Loob at pagkatao", "Inner self and character", 20, "kind honest brave proud patient lazy character"),
 ]),
 "03": ("Pamilya at kamag-anak", "Family and kin", "590 Family, 600 Kinship", [
   ("03.1", "Magulang at anak", "Parents and children", 15, "mother father mom dad parent child son daughter baby"),
   ("03.2", "Kapatid at pinsan", "Siblings and cousins", 12, "brother sister sibling cousin"),
   ("03.3", "Lolo, lola, angkan", "Elders and the wider clan", 15, "grandfather grandmother uncle aunt relative family"),
   ("03.4", "Ninong, ninang, kumpare", "Godparents and ritual kin", 10, "godfather godmother godparent"),
 ]),
 "04": ("Kapwa at pakikitungo", "Kapwa, manners and social life", "570 Interpersonal relations, 580 Marriage", [
   ("04.1", "Kaibigan at kapitbahay", "Friends and neighbours", 15, "friend neighbor neighbour guest visitor"),
   ("04.2", "Galang at po", "Respect and courtesy", 20, "please thank sorry excuse respect polite"),
   ("04.3", "Ligawan at kasal", "Courtship and marriage", 20, "marry married wedding wife husband girlfriend boyfriend date"),
   ("04.4", "Utang na loob at pakikisama", "Reciprocity and getting along", 15, "owe debt help favor favour together"),
 ]),
 "05": ("Pagkain at inumin", "Food and drink", "250 Food processing, 260 Food consumption, 270 Drink", [
   ("05.1", "Ulam at kanin", "Dishes and rice", 40, "rice dish soup meat chicken pork fish egg bread"),
   ("05.2", "Prutas at gulay", "Fruit and vegetables", 30, "fruit apple banana mango vegetable orange grape"),
   ("05.3", "Lasa", "Flavours", 10, "sweet sour salty bitter spicy delicious taste"),
   ("05.4", "Pagluluto", "Cooking", 20, "cook fry boil grill kitchen recipe bake"),
   ("05.5", "Inumin", "Drinks", 12, "water coffee tea milk beer wine juice drink"),
   ("05.6", "Kainan", "Meals and eating out", 15, "breakfast lunch dinner supper restaurant meal snack eat"),
 ]),
 "06": ("Bahay at gamit", "Home and household things", "340 Structures, 350 Equipment of buildings, 410 Tools", [
   ("06.1", "Bahagi ng bahay", "Parts of the house", 20, "house room door window roof wall floor stairs kitchen bedroom"),
   ("06.2", "Kasangkapan", "Furniture", 15, "table chair bed sofa cabinet shelf"),
   ("06.3", "Gamit sa bahay", "Household objects", 30, "cup glass plate spoon fork knife key box bag bottle"),
   ("06.4", "Gawaing bahay", "Housework", 15, "clean sweep wash laundry fold iron cook"),
 ]),
 "07": ("Damit at palamuti", "Clothing and adornment", "290 Clothing, 300 Adornment", [
   ("07.1", "Kasuotan", "Clothes", 25, "shirt dress pants shoes hat clothes jacket wear"),
   ("07.2", "Palamuti", "Jewellery and adornment", 10, "ring necklace earring flower beautiful"),
 ]),
 "08": ("Lupa at tubig", "Land, water and landscape", "130 Geography", [
   ("08.1", "Anyong lupa", "Landforms", 20, "mountain hill volcano field forest island cave"),
   ("08.2", "Anyong tubig", "Bodies of water", 20, "sea river lake ocean beach shore wave"),
   ("08.3", "Bato, lupa, likas-yaman", "Earth and natural resources", 15, "stone rock sand earth soil gold wood"),
 ]),
 "09": ("Panahon at langit", "Weather, sky and seasons", "130 Geography (climate)", [
   ("09.1", "Panahon", "Weather", 25, "rain sun wind storm typhoon hot cold weather cloud snow"),
   ("09.2", "Langit at bituin", "Sky, sun, moon and stars", 12, "sky sun moon star rainbow"),
   ("09.3", "Tag-ulan at tag-araw", "Seasons and disasters", 15, "season summer rainy flood earthquake drought"),
 ]),
 "10": ("Hayop at halaman", "Animals and plants", "130 Geography (fauna, flora), 230 Animal husbandry", [
   ("10.1", "Alagang hayop", "Farm animals and pets", 20, "dog cat pig chicken cow horse carabao goat"),
   ("10.2", "Hayop sa gubat at dagat", "Wild and sea creatures", 25, "bird fish snake monkey frog butterfly bat crab"),
   ("10.3", "Halaman at puno", "Plants, trees and flowers", 25, "tree flower plant leaf rose grass seed"),
 ]),
 "11": ("Oras at kalendaryo", "Time and the calendar", "800 Numbers and measures (calendar)", [
   ("11.1", "Bahagi ng araw", "Parts of the day", 12, "morning noon afternoon evening night dawn"),
   ("11.2", "Araw, linggo, buwan", "Days, weeks and months", 25, "monday tuesday sunday week month year january december"),
   ("11.3", "Noon at mamaya", "Before, now and later", 20, "yesterday today tomorrow now later soon already ago"),
   ("11.4", "Gaano kadalas", "How often", 10, "always often sometimes never usually rarely"),
 ]),
 "12": ("Bilang at sukat", "Numbers and measures", "800 Numbers and measures", [
   ("12.1", "Bilang", "Counting", 25, "one two three four five ten hundred thousand number"),
   ("12.2", "Sukat at dami", "Size, amount and measures", 20, "many few much more less half kilo meter big small"),
 ]),
 "13": ("Lugar at direksyon", "Places and directions", "360 Settlements, 130 Geography", [
   ("13.1", "Direksyon at posisyon", "Directions and position", 20, "left right near far up down inside outside front behind"),
   ("13.2", "Bayan at lungsod", "Town, city and village", 20, "town city village country province street barangay"),
   ("13.3", "Mga gusali", "Public buildings and places", 25, "school church hospital office market store bank station park"),
 ]),
 "14": ("Sasakyan at paglalakbay", "Transport and travel", "480 Travel and transportation, 490 Land transport, 500 Water and air transport", [
   ("14.1", "Sasakyan", "Vehicles", 20, "car bus train jeep jeepney tricycle bicycle taxi plane boat ship"),
   ("14.2", "Pagbiyahe", "Travelling", 20, "travel trip ride drive fly airport ticket passenger fare"),
   ("14.3", "Daan at tulay", "Roads and routes", 12, "road street bridge way corner traffic"),
 ]),
 "15": ("Trabaho at hanapbuhay", "Work and livelihood", "460 Labour, 470 Business, (occupations)", [
   ("15.1", "Mga hanapbuhay", "Occupations", 30, "teacher doctor farmer driver worker nurse engineer job"),
   ("15.2", "Sa trabaho", "At work", 20, "work boss office salary wage meeting busy"),
   ("15.3", "Paggawa at unyon", "Labour and unions", 15, "union strike worker labor labour"),
 ]),
 "16": ("Pera at kalakalan", "Money, market and trade", "430 Exchange, 440 Marketing, 450 Finance", [
   ("16.1", "Pera", "Money", 15, "money peso dollar pay price cost cheap expensive"),
   ("16.2", "Pamimili", "Shopping and the market", 20, "buy sell shop store market sale"),
   ("16.3", "Ekonomiya", "Economy", 12, "economy capital profit tax poor rich"),
 ]),
 "17": ("Bukid at dagat", "Farm and sea", "240 Agriculture, 220 Food quest (fishing)", [
   ("17.1", "Pagsasaka", "Farming", 25, "farm farmer rice plant harvest field seed"),
   ("17.2", "Pangingisda", "Fishing", 15, "fish fisherman net boat catch"),
 ]),
 "18": ("Pag-aaral at wika", "Learning, language and writing", "190 Language, 200 Communication, 870 Education", [
   ("18.1", "Paaralan", "School", 20, "school student teacher class lesson exam homework"),
   ("18.2", "Wika at salita", "Language and words", 20, "language word speak english tagalog sentence grammar"),
   ("18.3", "Pagbasa at pagsulat", "Reading and writing", 15, "read write book letter pen paper"),
 ]),
 "19": ("Sining at libangan", "Arts, play and sport", "520 Recreation, 530 Arts, 540 Entertainment", [
   ("19.1", "Musika at sayaw", "Music and dance", 15, "song sing music dance guitar"),
   ("19.2", "Laro at palakasan", "Games and sport", 15, "play game basketball ball sport swim"),
   ("19.3", "Pista at handaan", "Fiestas and parties", 15, "party festival fiesta christmas birthday celebrate"),
   ("19.4", "Kuwento at sining", "Stories, film and art", 15, "story movie film picture paint poem"),
 ]),
 "20": ("Pananampalataya at paniniwala", "Faith, ritual and belief", "770 Religious beliefs, 780 Religious practices", [
   ("20.1", "Simbahan at dasal", "Church and prayer", 20, "god church pray prayer priest mass heaven"),
   ("20.2", "Espiritu at pamahiin", "Spirits and superstitions", 15, "ghost spirit luck superstition"),
 ]),
 "21": ("Siklo ng buhay", "Life cycle", "840 Reproduction, 850 Infancy, 860 Socialisation, 760 Death", [
   ("21.1", "Pagsilang at paglaki", "Birth and growing up", 15, "born birth baby child young grow old age"),
   ("21.2", "Kamatayan at pag-alala", "Death and remembrance", 15, "die dead death funeral grave remember"),
 ]),
 "22": ("Pamahalaan at batas", "Government and law", "640 State, 650 Government, 660 Political behaviour, 670 Law, 680 Offences", [
   ("22.1", "Pamahalaan", "Government", 20, "government president mayor vote election law"),
   ("22.2", "Batas at krimen", "Law, crime and police", 15, "police steal thief crime court judge prison"),
 ]),
 "23": ("Digmaan at kapayapaan", "War and peace", "700 Armed forces, 720 War, 660 Political behaviour", [
   ("23.1", "Digmaan", "War and conflict", 15, "war soldier army fight enemy gun weapon battle"),
   ("23.2", "Kapayapaan at pagkakasundo", "Peace and reconciliation", 15, "peace forgive agreement treaty calm"),
 ]),
 "24": ("Kasaysayan at lipunan", "History and society", "170 History and culture change, 560 Social stratification", [
   ("24.1", "Kasaysayan", "History", 15, "history war independence revolution hero"),
   ("24.2", "Uri at kilusan", "Class and movements", 15, "people class poor rich society movement"),
 ]),
 "25": ("Teknolohiya at balita", "Technology and media", "200 Communication, 410 Tools", [
   ("25.1", "Teknolohiya", "Phones, computers and machines", 15, "phone computer internet email machine television tv"),
   ("25.2", "Balita at media", "News and media", 10, "news newspaper radio message"),
 ]),
 "26": ("Galaw", "Movement and action verbs", "(linguistic)", [
   ("26.1", "Galaw ng katawan", "Moving the body", 30, "walk run sit stand jump climb swim go come"),
   ("26.2", "Hawak at bigay", "Handling things", 30, "give take bring carry hold put open close throw"),
 ]),
 "27": ("Isip at pananalita", "Thinking and speaking verbs", "150 Behaviour processes, 200 Communication", [
   ("27.1", "Pag-iisip", "Thinking", 20, "think know understand remember forget believe decide"),
   ("27.2", "Pananalita", "Saying and asking", 20, "say tell ask answer call talk shout"),
 ]),
 "28": ("Katangian", "Qualities and descriptions", "(linguistic)", [
   ("28.1", "Kulay at hugis", "Colour and shape", 15, "red blue green white black yellow colour color round"),
   ("28.2", "Ugali ng bagay", "Qualities of things", 40, "big small long short new old fast slow easy hard good bad"),
 ]),
 "29": ("Mga salitang pandugtong", "Function words", "(linguistic)", [
   ("29.1", "Tanong", "Question words", 12, "who what where when why how which"),
   ("29.2", "Panghalip", "Pronouns", 25, "i you he she we they"),
   ("29.3", "Pang-ugnay at partikula", "Linkers and particles", 30, "and but because if so"),
 ]),
 "30": ("Agham-tao", "Anthropology: studying people", "100-120 Orientation and methods, 180 Total culture, 550 Individuation", [
   ("30.1", "Kultura at kaugalian", "Culture and custom", 20, "culture custom tradition ritual native"),
   ("30.2", "Pagkakakilanlan", "Identity and belonging", 15, "identity filipino nation heritage community"),
   ("30.3", "Mga konseptong Pilipino", "Filipino value concepts", 20, "kapwa shame trust honour honor dignity"),
 ]),
 "31": ("Araw-araw", "Daily routines", "510 Living standards and routines", [
   ("31.1", "Gising hanggang tulog", "From waking to sleeping", 20, "wake sleep tired rest brush dress breakfast late early"),
   ("31.2", "Lakad at bilin", "Errands and plans", 15, "errand appointment plan busy free schedule meet"),
 ]),
 "32": ("Gawaan at enerhiya", "Making, building and power", "320 Basic materials, 330 Building, 370 Energy, 400 Machines", [
   ("32.1", "Paggawa ng bahay", "Building and repair", 15, "build repair fix hammer nail cement wood"),
   ("32.2", "Kuryente at makina", "Electricity, fuel and machines", 12, "electricity power light fuel gas engine battery"),
 ]),
 "33": ("Agham at kaalaman", "Science and knowledge", "810 Sciences and humanities", [
   ("33.1", "Agham", "Science and nature study", 15, "science experiment planet earth animal body research"),
   ("33.2", "Kaalaman", "Knowledge and ideas", 12, "idea knowledge truth reason wisdom"),
 ]),
 "34": ("Pamayanan at kapakanan", "Community, welfare and migration", "160 Demography, 620 Community, 730 Social problems, 740 Health and welfare", [
   ("34.1", "Barangay at pamayanan", "Community life", 15, "community neighbor neighbour meeting volunteer"),
   ("34.2", "Tulong at sakuna", "Welfare and disaster aid", 15, "help poor relief disaster rescue evacuate"),
   ("34.3", "Pandarayuhan at OFW", "Migration and work abroad", 15, "abroad overseas migrant immigrant send home"),
 ]),
}

TWIGS = {t[0]: (code, t) for code, b in BRANCHES.items() for t in b[3]}

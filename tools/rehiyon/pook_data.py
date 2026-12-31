"""Language pook: one place inside each cousin-language locus where the rooms teach that language.

Each pook hangs from the locus's seventh station (stair VII) and its rooms carry on round the
stairs: VII, then I and II. Facts are in two sources each (listed per pook).
Room: (room key, regional word note, Tagalog word, meaning, sentence tl, sentence en, imago, statue, action)
"""

STAIRS = [("VII", "To Intend"), ("I", "To Be"), ("II", "To Live")]
ROOMS = [("Pintuan", "pintuan (door) · the way in (*pasukan*)"), ("Sala", "sala (main room) · the centre (*gitna*)"),
         ("Bintana", "bintana (window) · the view (*tanaw*)")]

POOK = [
    {
        "name": "Catbalogan", "lang": "Waray", "locus": "Tacloban", "station": 91, "peg": "*bato* (stone)",
        "kind": "nayon", "unit": "lalawigan ng Samar", "lat": 11.78, "lon": 124.88,
        "summary": "The port capital of Samar, across the strait from Leyte: a Waray town for Waray words.",
        "nasa": ("Nasa lalawigan ng Samar ang Catbalogan.", "Catbalogan is in the province of Samar."),
        "facts": [
            "The capital of Samar province. It was the capital of the whole island of Samar until 1965, when the island was split into three provinces (Wikipedia, \"Catbalogan\"; Samar State University's page calls it the *cabecera*, the centre, of Samar).",
            "Jesuits arrived in October 1596 (both sources). A port town: by 1893, steamships from Luzon called every fifteen days (Samar State University page).",
            "Wikipedia lists Waray and Tagalog as its languages. Tacloban, across the San Juanico Strait on Leyte, is the [[Tacloban]] locus: this pook takes the walk over to the Samar side.",
        ],
        "sources": [("Wikipedia, \"Catbalogan\" (read 20 December 2026)", "https://en.wikipedia.org/wiki/Catbalogan"),
                    ("Samar State University, \"About Catbalogan City\" (IPOVCON 2023 page)", "https://ipovcon2023.ssu.edu.ph/?p=100")],
        "rooms": [
            ("sangkay (War)", "kaibigan", "friend", "Sangkay ang tawag ng mga Waray sa kaibigan.", "Waray speakers call a friend *sangkay*.",
             "two friends meeting at the pier", "a boatman waving", "he calls out *sangkay!*"),
            ("balay (War)", "bahay", "house", "Balay ang tawag ng mga Waray sa bahay.", "Waray speakers call a house *balay*.",
             "houses climbing the hill above the port", "a grandmother at her door", "she invites you into her *balay*"),
            ("lawod (War)", "laot", "the open sea", "Lawod ang tawag ng mga Waray sa laot.", "Waray speakers call the open sea *lawod*.",
             "the window to the sea, boats far out", "a fisher mending a net", "he points to the *lawod* and then home"),
        ],
    },
    {
        "name": "Carbon Market", "lang": "Bisaya", "locus": "Cebu", "station": 119, "peg": "*tubo* (tube) wearing a *korona* (crown)",
        "kind": "nayon", "unit": "lungsod ng Cebu", "lat": 10.2914, "lon": 123.8991,
        "summary": "Cebu City's old public market, named after a coal depot: buy, ask the price, smell the flowers, all in Bisaya.",
        "nasa": ("Nasa lungsod ng Cebu ang Carbon Market.", "Carbon Market is in Cebu City."),
        "facts": [
            "On M.C. Briones Avenue, Barangay Ermita, Cebu City. Named after coal (*carbón*): the site was a coal depot for the old Cebu railway (Wikipedia; Manila Bulletin, 2024, which gives 1909 for the depot).",
            "Called the oldest market in Central Visayas (Wikipedia) and one of the largest and busiest in the country (Manila Bulletin). It sells fish, meat, fruit, vegetables, flowers, native crafts and rice cakes (*kakanin*).",
            "Being rebuilt under a 50-year agreement between the city and a private developer, signed in 2020 (Wikipedia) or January 2021 (Manila Bulletin): the sources give different years.",
        ],
        "sources": [("Wikipedia, \"Carbon Market\" (read 20 December 2026)", "https://en.wikipedia.org/wiki/Carbon_Market"),
                    ("Manila Bulletin, \"Cebu's Carbon Market transformation\" (18 March 2024, an opinion piece)", "https://mb.com.ph/2024/3/18/cebu-s-carbon-market-transformation")],
        "rooms": [
            ("palit (Bis)", "bili", "buy", "Palit ang sabi ng mga Bisaya kapag bibili sila.", "Bisaya speakers say *palit* when they buy.",
             "the gate of the market, baskets everywhere", "a vendor with a scale", "she weighs the fish you want to *palit*"),
            ("bili (Bis)", "presyo", "price", "Sa Bisaya, presyo ang ibig sabihin ng bili.", "In Bisaya, *bili* means the price.",
             "the centre aisle, cardboard price signs", "a shopper and a vendor", "they agree on the *bili*, and both smile"),
            ("bulak (Bis)", "bulaklak", "flower", "Bulak ang tawag ng mga Bisaya sa bulaklak.", "Bisaya speakers call a flower *bulak*.",
             "the flower stalls by the window", "a girl carrying roses", "she buys one red *bulak* for Rose"),
        ],
    },
    {
        "name": "Angeles", "lang": "Kapampangan", "locus": "Pampanga", "station": 112, "peg": "*tanaw* (view) wearing a *korona* (crown)",
        "kind": "nayon", "unit": "lalawigan ng Pampanga", "lat": 15.145, "lon": 120.585,
        "summary": "The city where Aling Lucing made sizzling sisig famous: a Kapampangan kitchen for Kapampangan words.",
        "nasa": ("Nasa lalawigan ng Pampanga ang Angeles.", "Angeles is in the province of Pampanga."),
        "facts": [
            "Lucia Cunanan, *Aling Lucing*, ran a carinderia in Angeles; her sizzling sisig dates from the 1970s (GMA News; Wikipedia gives mid-1974).",
            "The word *sisig* is in Fray Diego Bergaño's Kapampangan dictionary of 1732, as a salad of green papaya or guava with salt, pepper, garlic and vinegar (both sources).",
            "Wikipedia says the Department of Tourism called Angeles the \"Sisig Capital of the Philippines\"; the GMA article does not use that title, so it rests on one source.",
        ],
        "sources": [("Wikipedia, \"Sisig\" (read 20 December 2026)", "https://en.wikipedia.org/wiki/Sisig"),
                    ("GMA News, \"Sisig: where did this gastronomic sizzler come from?\"", "https://www.gmanetwork.com/news/lifestyle/food/381328/sisig-where-did-this-gastronomic-sizzler-come-from/story/")],
        "rooms": [
            ("mangan (Kap)", "kain", "eat", "Mangan ang sabi ng mga Kapampangan kapag kakain sila.", "Kapampangan speakers say *mangan* when they eat.",
             "the door of a carinderia, smoke from the grill", "a cook in an apron", "she waves you in to *mangan*"),
            ("asan (Kap)", "ulam", "fish; the dish eaten with rice", "Asan ang tawag ng mga Kapampangan sa isda at sa ulam.", "Kapampangan speakers call fish, and the dish eaten with rice, *asan*.",
             "a long table, rice and a sizzling plate", "a family sharing food", "they pass the *asan* round the table"),
            ("bale (Kap)", "bahay", "house", "Bale ang tawag ng mga Kapampangan sa bahay.", "Kapampangan speakers call a house *bale*.",
             "the window onto old houses with wooden walls", "an elder on a bench", "he points to his *bale* and smiles"),
        ],
    },
]

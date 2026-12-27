"""Fixed traditional tables. Where each comes from is listed in architecture/VEDIC-PROFILE.md."""
from app.domains.astronomy.chart import SIGN_LORDS

SIGN_SANSKRIT = ("Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
                 "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena")
ELEMENTS = ("Fire", "Earth", "Air", "Water")
MODALITIES = ("Movable", "Fixed", "Dual")
# Class by Moon sign, as used in matching. It follows the element.
VARNAS = ("Kshatriya", "Vaishya", "Shudra", "Brahmin")

# Used in matching (general practice). Sagittarius and Capricorn change at 15 degrees.
_VASHYA = ("Chatushpada", "Chatushpada", "Manava", "Jalachara", "Vanachara", "Manava", "Manava", "Keeta",
           ("Manava", "Chatushpada"), ("Chatushpada", "Jalachara"), "Manava", "Jalachara")


def vashya_of(longitude: float) -> str:
    group = _VASHYA[int(longitude // 30) % 12]
    return group if isinstance(group, str) else group[int(longitude % 30 >= 15)]


# The metal foot of the birth star. Lists in use disagree on seven stars, which show each answer.
_PAYA = {**dict.fromkeys((26, 0, 1), ("Gold",)), **dict.fromkeys((2, 3, 4), ("Gold", "Iron")),
         **dict.fromkeys(range(5, 15), ("Silver",)), **dict.fromkeys((15, 16), ("Copper", "Silver")),
         **dict.fromkeys(range(17, 24), ("Copper",)), **dict.fromkeys((24, 25), ("Copper", "Iron"))}


def paya_of(star: int) -> list[str]:
    return list(_PAYA[star])


# Month, lunar days, weekday, star, karana and eighth of the day held unfavourable for each Moon sign
# (general practice). Lists in use disagree on the yoga, so it is left out.
_GHATAK = """
Kartika|1, 6, 11|Sunday|Magha|Bava|1
Margashirsha|5, 10, 15|Saturday|Hasta|Shakuni|4
Ashadha|2, 7, 12|Monday|Swati|Kaulava|3
Pausha|2, 7, 12|Wednesday|Anuradha|Naga|1
Jyeshtha|3, 8, 13|Saturday|Mula|Bava|1
Bhadrapada|5, 10, 15|Saturday|Shravana|Kaulava|1
Magha|4, 9, 14|Thursday|Shatabhisha|Taitila|4
Ashwina|1, 6, 11|Friday|Revati|Garaja|1
Shravana|3, 8, 13|Friday|Bharani|Taitila|1
Vaishakha|4, 9, 14|Tuesday|Rohini|Shakuni|4
Chaitra|3, 8, 13|Thursday|Ardra|Kimstughna|3
Phalguna|5, 10, 15|Friday|Ashlesha|Chatushpada|4
"""
GHATAK = tuple(dict(zip(("lunar_month", "tithis", "weekday", "nakshatra", "karana", "prahar"), line.split("|")))
               for line in _GHATAK.strip().splitlines())

PLANET_SANSKRIT = {"Sun": "Surya", "Moon": "Chandra", "Mars": "Mangala", "Mercury": "Budha",
                   "Jupiter": "Guru", "Venus": "Shukra", "Saturn": "Shani", "Rahu": "Rahu", "Ketu": "Ketu"}
NODES = ("Rahu", "Ketu")

# Deity, symbol, gana, yoni and element of each nakshatra, from Ashwini.
_NAKSHATRA = """
Ashwini Kumaras|Horse's head|Deva|Horse|Air
Yama|Yoni|Manushya|Elephant|Fire
Agni|Blade or flame|Rakshasa|Sheep|Fire
Brahma (Prajapati)|Cart|Manushya|Serpent|Earth
Soma (Chandra)|Deer's head|Deva|Serpent|Air
Rudra|Teardrop or gem|Manushya|Dog|Water
Aditi|Bow and quiver|Deva|Cat|Air
Brihaspati|Cow's udder or lotus|Deva|Sheep|Fire
Sarpas (serpents)|Coiled serpent|Rakshasa|Cat|Water
Pitris (ancestors)|Throne|Rakshasa|Rat|Fire
Bhaga|Front legs of a bed|Manushya|Rat|Fire
Aryaman|Back legs of a bed|Manushya|Cow|Air
Savitar (Surya)|Hand|Deva|Buffalo|Air
Tvashtar (Vishvakarma)|Bright jewel|Rakshasa|Tiger|Air
Vayu|Young shoot in the wind|Deva|Buffalo|Air
Indra and Agni|Triumphal arch|Rakshasa|Tiger|Fire
Mitra|Lotus or staff|Deva|Deer|Earth
Indra|Earring or umbrella|Rakshasa|Deer|Earth
Nirriti|Bunch of roots|Rakshasa|Dog|Water
Apas (waters)|Fan or tusk|Manushya|Monkey|Water
Vishvadevas|Elephant's tusk|Manushya|Mongoose|Earth
Vishnu|Ear or three footprints|Deva|Monkey|Earth
Vasus|Drum|Rakshasa|Lion|Earth
Varuna|Empty circle|Rakshasa|Horse|Water
Aja Ekapada|Front legs of a funeral cot|Manushya|Lion|Fire
Ahir Budhnya|Back legs of a funeral cot|Manushya|Cow|Water
Pushan|Fish|Deva|Elephant|Water
"""
NAKSHATRA_FACTS = tuple(dict(zip(("deity", "symbol", "gana", "yoni", "element"), line.split("|")))
                        for line in _NAKSHATRA.strip().splitlines())
_NADI = ("Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi")


def nadi_of(star: int) -> str:
    return _NADI[star % 6]


TITHIS = ("Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami", "Ashtami",
          "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi")
YOGAS = ("Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma", "Dhriti",
         "Shula", "Ganda", "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata",
         "Variyana", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti")
KARANAS = ("Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti")
# From Sunday.
WEEKDAYS = (("Sunday", "Ravivara", "Sun"), ("Monday", "Somavara", "Moon"), ("Tuesday", "Mangalavara", "Mars"),
            ("Wednesday", "Budhavara", "Mercury"), ("Thursday", "Guruvara", "Jupiter"),
            ("Friday", "Shukravara", "Venus"), ("Saturday", "Shanivara", "Saturn"))
MONTHS = ("Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada",
          "Ashwina", "Kartika", "Margashirsha", "Pausha", "Magha", "Phalguna")
RITUS = (("Vasanta", "Spring"), ("Grishma", "Summer"), ("Varsha", "Rains"),
         ("Sharad", "Autumn"), ("Hemanta", "Early winter"), ("Shishira", "Late winter"))
SAMVATSARAS = (
    "Prabhava", "Vibhava", "Shukla", "Pramoda", "Prajapati", "Angirasa", "Shrimukha", "Bhava", "Yuva", "Dhatri",
    "Ishvara", "Bahudhanya", "Pramathi", "Vikrama", "Vrisha", "Chitrabhanu", "Svabhanu", "Tarana", "Parthiva",
    "Vyaya", "Sarvajit", "Sarvadhari", "Virodhi", "Vikriti", "Khara", "Nandana", "Vijaya", "Jaya", "Manmatha",
    "Durmukhi", "Hemalambi", "Vilambi", "Vikari", "Sharvari", "Plava", "Shubhakrit", "Shobhakrit", "Krodhi",
    "Vishvavasu", "Parabhava", "Plavanga", "Kilaka", "Saumya", "Sadharana", "Virodhikrit", "Paridhavi",
    "Pramadi", "Ananda", "Rakshasa", "Nala", "Pingala", "Kalayukta", "Siddharthi", "Raudra", "Durmati",
    "Dundubhi", "Rudhirodgari", "Raktakshi", "Krodhana", "Akshaya")

# Bhava name, meaning, and the planets that signify it (Parashara 32.31-34).
HOUSES = (
    ("Tanu", "Self and physical constitution", ("Sun",)),
    ("Dhana", "Wealth and family", ("Jupiter",)),
    ("Sahaja", "Siblings and initiative", ("Mars",)),
    ("Sukha", "Home, mother and comforts", ("Moon",)),
    ("Putra", "Children, creativity and intelligence", ("Jupiter",)),
    ("Ari", "Debts, disease and obstacles", ("Mars",)),
    ("Kalatra", "Marriage and partnerships", ("Venus",)),
    ("Ayu", "Longevity and transformation", ("Saturn",)),
    ("Bhagya", "Fortune, dharma and higher learning", ("Jupiter",)),
    ("Karma", "Career and actions", ("Mercury",)),
    ("Labha", "Gains and fulfilment", ("Jupiter",)),
    ("Vyaya", "Expenditure, isolation and liberation", ("Saturn",)))

# Houses each planet aspects in full, counted from its own sign (Parashara 26.2-5).
ASPECTS = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}


def owned_signs(planet: str) -> tuple[int, ...]:
    return tuple(s for s, lord in enumerate(SIGN_LORDS) if lord == planet)

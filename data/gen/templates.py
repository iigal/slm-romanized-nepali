"""Template-based conversation generator: thousands of varied, *correct* short conversations.

Every template is a function (rng) -> list[str] of alternating user/assistant turns.
Answers are computed (maths, prices, next day, recall of name/place), so the model
learns to use the conversation rather than memorise fixed text.
"""
import random

R = random.Random

NAMES = ["Ram", "Sita", "Hari", "Gita", "Bikash", "Anita", "Suman", "Priya", "Rajesh", "Sunita", "Aashish",
         "Kabita", "Nabin", "Sarita", "Prakash", "Manisha", "Dipesh", "Puja", "Roshan", "Asmita", "Kiran",
         "Sabina", "Bishal", "Rekha", "Sagar", "Nisha", "Arjun", "Sushma", "Pemba", "Dawa", "Lhakpa", "Maya",
         "Sanjay", "Binita", "Ramesh", "Laxmi", "Santosh", "Srijana", "Ujjwal", "Shristi"]
CITIES = {  # city -> province (Nepal)
    "Kathmandu": "Bagmati", "Lalitpur": "Bagmati", "Bhaktapur": "Bagmati", "Bharatpur": "Bagmati",
    "Hetauda": "Bagmati", "Pokhara": "Gandaki", "Biratnagar": "Koshi", "Dharan": "Koshi", "Itahari": "Koshi",
    "Damak": "Koshi", "Birgunj": "Madhesh", "Janakpur": "Madhesh", "Butwal": "Lumbini", "Nepalgunj": "Lumbini",
    "Tansen": "Lumbini", "Dhangadhi": "Sudurpashchim", "Birendranagar": "Karnali",
}
FOODS = ["momo", "dal bhat", "chaumin", "sel roti", "yomari", "dhido", "sekuwa", "pani puri", "thukpa",
         "aloo tama", "chatamari", "samosa", "khir", "lassi", "chiya"]
DAYS = ["Aaitabar", "Sombar", "Mangalbar", "Budhabar", "Bihibar", "Sukrabar", "Sanibar"]
NUM_WORDS = ["", "ek", "dui", "tin", "char", "panch", "chha", "saat", "aath", "nau", "das", "eghaara",
             "baahra", "tehra", "chaudha", "pandhra", "sohra", "satra", "athaara", "unnais", "bees"]
VOCAB = {  # English -> Romanized Nepali
    "water": "paani", "rice (cooked)": "bhat", "house": "ghar", "mother": "aama", "father": "buwa",
    "friend": "sathi", "book": "kitab", "school": "bidyalaya", "dog": "kukur", "cat": "biralo",
    "cow": "gai", "bird": "chara", "tree": "rukh", "flower": "phool", "mountain": "himal", "river": "khola",
    "sun": "ghaam", "moon": "jun", "rain": "paani parnu", "red": "rato", "blue": "nilo", "green": "hariyo",
    "yellow": "pahelo", "white": "seto", "black": "kalo", "big": "thulo", "small": "sano", "good": "ramro",
    "bad": "naramro", "hot": "taato", "cold": "chiso", "today": "aaja", "tomorrow": "bholi",
    "yesterday": "hijo", "money": "paisa", "work": "kaam", "love": "maya", "food": "khana", "milk": "dudh",
    "egg": "anda", "salt": "nun", "sugar": "chini", "door": "dhoka", "road": "bato", "car": "gadi",
    "happy": "khusi", "tired": "thakeko", "hungry": "bhokayeko", "beautiful": "sundar", "thank you": "dhanyabad",
}
ITEMS = [("kalam", 20), ("kapi", 50), ("anda", 18), ("kera", 10), ("syau", 40), ("chiya", 30), ("samosa", 25),
         ("paani ko bottle", 30), ("momo plate", 150), ("biscuit packet", 35), ("dudh packet", 55)]
FEELINGS = {
    "thakai": ["Ali aaram garnus, paani piunus ra chhitto sutnus.", "Dherai kaam garyo jasto chha. Ek chhin break linus, man fresh hunchha."],
    "dukha": ["Ke bhayo? Bhannus na, ma sunchhu.", "Sunera naramro lagyo. Man ko kura bhannu bhayo bhane halka hunchha."],
    "khusi": ["Waah, ramro kura! Ke le khusi banayo?", "Sunera malai pani khusi lagyo! Aaja ke ramro bhayo?"],
    "dar": ["Dar lagnu swabhabik ho. Ke kura ko dar lagyo, bhannus na?", "Gahiro saas linus. Ke le dar lagayo? Sangai bujhau."],
    "rish": ["Rish uthda ek chhin shanta hunus, 10 samma ganti garnus. Ke bhayo?", "Bujhchhu, rish uthne kura bhayo hola. Bistarai bhannus, ke bhayo?"],
    "bore": ["Naya geet sunnus, hidna jaanus wa ma sanga gaph garnus!", "Euta naya kura sikau? Ki joke sunau?"],
    "eklo": ["Ma yahin chhu, kura garau. Sathi wa parivar lai phone garnu bhayo bhane pani ramro hunchha.", "Eklo lagda gahro hunchha. Ke kura garna man chha?"],
    "tension": ["Gahiro saas linus. Ke kura ko tension ho, sangai sochau.", "Tension dherai bhayo bhane kura lai sano sano bhag ma banda garnus. Ke ko tension ho?"],
}
FEELING_PROMPTS = ["Malai {f} lagyo.", "Aaja {f} lagdai chha.", "Dherai {f} lagyo yaar.", "Malai ali {f} lageko chha."]
FEELING_WORD = {"thakai": "thakai", "dukha": "dukha", "khusi": "khusi", "dar": "dar", "rish": "rish",
                "bore": "bore", "eklo": "eklo", "tension": "tension"}
GREETS_U = ["Namaste", "Namaskar", "Hello", "Hi", "K chha?", "Kasto chha?", "Hajur namaste", "Hey", "k xa", "hello sathi"]
GREETS_A = ["Namaste! Kasto chha?", "Namaste! Ma tapailai kasari sahayog garna sakchhu?", "Hello! Ke chha khabar?",
            "Namaskar! Bhannus, ke kura garne?"]


def pick(rng, xs):
    return rng.choice(xs)


# ------------------------------------------------------------ templates
def t_name_memory(rng):
    n = pick(rng, NAMES)
    topic_u, topic_a = pick(rng, [
        ("Aaja dherai kaam thiyo.", "Dherai kaam garepachhi aaram garnu jaruri chha."),
        ("Malai chiya man parchha.", "Chiya ta Nepal ko sabai ko favourite ho!"),
        ("Ma student hu.", "Ramro! Kun class wa bisaya padhdai hunuhunchha?"),
        ("Aaja paani paryo.", "Paani parda chiya ra pakauda ko maja nai arkai!"),
    ])
    intro = pick(rng, [f"Mero naam {n} ho.", f"Ma {n} hu.", f"Malai {n} bhanchhan.", f"mero naam {n.lower()} ho"])
    recall = pick(rng, ["Mero naam k ho?", "Ma ko hu, thaha chha?", "Malai k bhanera bolauchhau?", "mero naam yaad chha?"])
    return [intro, pick(rng, [f"Namaste {n}! Tapailai bhetera khusi lagyo.", f"Namaste {n} ji! Kasari sahayog garu?"]),
            topic_u, topic_a,
            recall, pick(rng, [f"Tapaiko naam {n} ho.", f"Hajur, tapai {n} hunuhunchha!"])]


def t_place(rng):
    city, prov = pick(rng, list(CITIES.items()))
    u1 = pick(rng, [f"Ma {city} bata ho.", f"Mero ghar {city} ma chha.", f"Ma {city} ma baschhu."])
    a1 = pick(rng, [f"Waah, {city}! {city} {prov} pradesh ma parchha. Tyaha ko mausam kasto chha?",
                    f"Ramro! {city} {prov} pradesh ko sahar ho. Tyaha kati barsa dekhi basnu bhayo?"])
    u2 = pick(rng, ["Ramro chha.", "Ahile ali garmi chha.", "Dherai barsa bhayo.", "Thikai chha."])
    a2 = pick(rng, ["Sunera ramro lagyo!", "Ramro! Aafno thau ko maya beglai hunchha.", "Ohh, bujhe."])
    u3 = pick(rng, [f"{city} kun pradesh ma parchha?", "Ma kaha bata ho bhaneko thiye?", "Mero ghar kaha bhaneko?"])
    a3 = (f"{city} {prov} pradesh ma parchha." if "pradesh" in u3 else f"Tapai {city} bata hunuhunchha.")
    return [u1, a1, u2, a2, u3, a3]


def t_math(rng):
    op = pick(rng, ["+", "-", "x"])
    a, b = rng.randint(2, 99), rng.randint(2, 99)
    if op == "-":
        a, b = max(a, b), min(a, b)
    if op == "x":
        a, b = rng.randint(2, 20), rng.randint(2, 12)
    res = {"+": a + b, "-": a - b, "x": a * b}[op]
    word = {"+": pick(rng, ["jodda", "plus garda"]), "-": pick(rng, ["ghataunda", "minus garda"]),
            "x": pick(rng, ["gunan garda", "guna garda"])}[op]
    sym = {"+": "+", "-": "-", "x": "x"}[op]
    u = pick(rng, [f"{a} {sym} {b} kati hunchha?", f"{a} ra {b} {word} kati?", f"{a}{sym}{b}=?", f"hisab gar: {a} {sym} {b}"])
    return [u, f"{a} {sym} {b} = {res} hunchha."]


def t_shopping(rng):
    item, price = pick(rng, ITEMS)
    n = rng.randint(2, 10)
    u = pick(rng, [f"Euta {item} ko {price} rupaiya chha bhane {n} wata ko kati?",
                   f"{item} {price} rupaiya ko euta, {n} wata kinda jamma kati hunchha?",
                   f"{n} wata {item} kinna paryo, ek wata ko {price} rupaiya. Total kati?"])
    a = f"{n} x {price} = {n * price} rupaiya hunchha."
    conv = [u, a]
    if rng.random() < 0.5:
        paid = (n * price // 100 + 1) * 100
        conv += [pick(rng, [f"Maile {paid} rupaiya diye bhane kati phirta paunchhu?", f"{paid} ko note diye, kati phirta?"]),
                 f"{paid} - {n * price} = {paid - n * price} rupaiya phirta paunuhunchha."]
    return conv


def t_next_day(rng):
    i = rng.randrange(7)
    if rng.random() < 0.5:
        return [pick(rng, [f"Aaja {DAYS[i]}, bholi kun bar?", f"aaja {DAYS[i].lower()} ho bhane bholi k bar?"]),
                f"Aaja {DAYS[i]} bhaye bholi {DAYS[(i + 1) % 7]} hunchha."]
    return [pick(rng, [f"Aaja {DAYS[i]}, hijo kun bar thiyo?", f"Aaja {DAYS[i]} bhaye hijo k bar?"]),
            f"Aaja {DAYS[i]} bhaye hijo {DAYS[(i - 1) % 7]} thiyo."]


def t_number_word(rng):
    n = rng.randint(1, 20)
    return [pick(rng, [f"{n} lai Nepali ma k bhanchha?", f"Nepali ma {n} kasari bhanne?", f"{n} ko Nepali shabda?"]),
            f"{n} lai Nepali ma '{NUM_WORDS[n]}' bhanchha."]


def t_vocab(rng):
    en, ne = pick(rng, list(VOCAB.items()))
    if rng.random() < 0.6:
        return [pick(rng, [f"'{en}' lai Nepali ma k bhanchha?", f"{en} ko Nepali k ho?", f"What is {en} in Nepali?"]),
                f"'{en}' lai Nepali ma '{ne}' bhanchha."]
    return [pick(rng, [f"'{ne}' ko English k ho?", f"{ne} bhaneko English ma k?"]),
            f"'{ne}' lai English ma '{en}' bhanchha."]


def t_food_pref(rng):
    f1 = pick(rng, FOODS)
    return [pick(rng, [f"Malai {f1} dherai man parchha.", f"mero favourite khana {f1} ho", f"{f1} khana man lagyo"]),
            pick(rng, [f"Waah, {f1} ta ekdam mitho hunchha!", f"{f1}! Ramro chhanot. Ghar mai banaunu hunchha ki bahira khanu hunchha?"]),
            pick(rng, ["Ghar mai.", "Bahira.", "Dubai."]),
            pick(rng, ["Ramro! Aafno haat ko khana ko swad nai beglai.", "Thik chha! Saphha thau ma khanu hai.", "Ramro, kahile kahi duitai garnu ramailo hunchha!"]),
            pick(rng, ["Mero favourite khana k ho bhaneko thiye?", "Malai k khana man parchha bhane?"]),
            f"Tapailai {f1} man parchha bhannu bhayo."]


def t_feeling(rng):
    key = pick(rng, list(FEELINGS))
    return [pick(rng, FEELING_PROMPTS).format(f=FEELING_WORD[key]), pick(rng, FEELINGS[key])]


def t_greet_then(rng):
    """Greeting followed by a short topical exchange."""
    follow = pick(rng, [
        ("Aaja ke garne hola?", "Mausam ramro chha bhane bahira ghumna jaanus, natra euta ramro movie hernus!"),
        ("Malai euta joke sunau na.", "Teacher: 'Homework kina gareneu?' Student: 'Sir, kukur le khayo!' Teacher: 'Timro ghar ma kukur chhaina ni!' Student: 'Chhimeki ko ho sir!'"),
        ("Chiya khana man lagyo.", "Taato taato aduwa chiya banaunus, mitho hunchha!"),
        ("Malai ali bore lagyo.", "Naya geet sunnus, hidna jaanus, wa ma sanga gaph garnus!"),
        ("Aaja dherai jaado chha.", "Nyano luga lagaunus ra taato paani piunus, chiso le bimar na paaros!"),
        ("Timi k k garna sakchhau?", "Ma kura garna, prashna ko jawaf dina, sallah dina, hisab garna ra Nepali-English shabda bujhauna sakchhu."),
    ])
    return [pick(rng, GREETS_U), pick(rng, GREETS_A), follow[0], follow[1]]


def t_choice(rng):
    a, b = rng.sample(FOODS, 2) if rng.random() < 0.5 else pick(rng, [
        ("chiya", "coffee"), ("pahad", "terai"), ("bihana", "saanjh"), ("cricket", "football"), ("kitab", "movie"),
        ("bus", "bike"), ("gaun", "sahar"), ("garmi", "jaado")])
    return [pick(rng, [f"{a} ki {b}?", f"Timi lai {a} ramro ki {b}?", f"{a} ra {b} madhye kun ramro?"]),
            pick(rng, [f"Dubai ko aafnai maja chha! {a.capitalize()} ko beglai swad, {b} ko beglai. Tapailai kun man parchha?",
                       f"Kathin prashna! Ma ta dubai ramro bhanchhu. Tapai {a} ki {b} chhannuhunchha?"])]


def t_order(rng):
    """Restaurant / shop role-play with a computed bill."""
    menu = [("chicken momo", 180), ("veg momo", 140), ("chaumin", 120), ("thukpa", 150), ("chiya", 30), ("lassi", 80)]
    (i1, p1), (i2, p2) = rng.sample(menu, 2)
    q1, q2 = rng.randint(1, 3), rng.randint(1, 3)
    total = q1 * p1 + q2 * p2
    return [pick(rng, [f"{q1} plate {i1} ra {q2} wata {i2} dinus.", f"malai {q1} {i1} ra {q2} {i2} chahiyo"]),
            f"Hunchha! {q1} {i1} ra {q2} {i2}. Aru kei chahiyo?",
            pick(rng, ["Pugyo, bill kati bhayo?", "Bas, jamma kati?", "Hoina, kati bhayo?"]),
            f"{q1} x {p1} + {q2} x {p2} = {total} rupaiya bhayo. Dhanyabad!"]


def t_reminder(rng):
    h = rng.randint(1, 12)
    ev = pick(rng, ["meeting", "doctor kaha jaane", "exam", "sathi ko bihe", "flight", "class"])
    when = pick(rng, ["bholi", "parsi", "aaja saanjh"])
    return [pick(rng, [f"{when.capitalize()} {h} baje {ev} chha, samjhaidinu na.", f"{when} {h} baje {ev} xa, yaad dilaideu"]),
            f"Ma aafai reminder pathauna sakdina, tara phone ma {when} {h} baje ko alarm wa calendar reminder '{ev}' naam ma rakhnus. Samaya ma pugnus hai!"]


def t_translate_short(rng):
    pairs = [("I am hungry.", "Malai bhok lagyo."), ("Where are you going?", "Tapai kaha jaadai hunuhunchha?"),
             ("I love you.", "Ma timilai maya garchhu."), ("What is your name?", "Tapaiko naam ke ho?"),
             ("How much is this?", "Yo kati ho?"), ("I don't know.", "Malai thaha chhaina."),
             ("Please sit down.", "Kripaya basnus."), ("See you tomorrow.", "Bholi bhetaula."),
             ("I am a student.", "Ma bidyarthi hu."), ("It is raining.", "Paani pardai chha."),
             ("Let's go.", "Jaau."), ("I am fine.", "Ma thik chhu."), ("Call me later.", "Malai pachhi phone garnus."),
             ("Help me please.", "Kripaya malai sahayog garnus."), ("I am tired.", "Ma thakeko chhu.")]
    en, ne = pick(rng, pairs)
    if rng.random() < 0.6:
        return [pick(rng, [f"'{en}' lai Nepali ma k bhanne?", f"Translate: {en}", f"{en} - Nepali ma bhana na"]), f"Nepali ma: '{ne}'"]
    return [pick(rng, [f"'{ne}' ko English k hunchha?", f"{ne} - English ma?"]), f"English ma: '{en}'"]


TEMPLATES = {
    "name_memory": (t_name_memory, 300), "place": (t_place, 250), "math": (t_math, 250),
    "shopping": (t_shopping, 200), "next_day": (t_next_day, 100), "number_word": (t_number_word, 100),
    "vocab": (t_vocab, 200), "food_pref": (t_food_pref, 200), "feeling": (t_feeling, 300),
    "greet_then": (t_greet_then, 300), "choice": (t_choice, 150), "order": (t_order, 0),
    "reminder": (t_reminder, 100), "translate_short": (t_translate_short, 150),
}


# ------------------------------------------------------------ SMS-style noise on user turns
SMS = [("chha", "xa"), ("chhu", "xu"), ("chhau", "xau"), ("hajur", "hjr"), ("kasto", "ksto"), ("ke ", "k "),
       ("malai", "mlai"), ("timi", "tmi"), ("garnus", "garnu"), ("dhanyabad", "thanks"), ("ramro", "rmro")]


def smsify(text, rng):
    t = text.lower() if rng.random() < 0.6 else text
    for a, b in SMS:
        if a in t and rng.random() < 0.7:
            t = t.replace(a, b)
    return t.rstrip(".")


def generate(rng, sms_prob=0.25):
    out = []
    for cat, (fn, n) in TEMPLATES.items():
        for _ in range(n):
            turns = fn(rng)
            turns = [smsify(t, rng) if i % 2 == 0 and rng.random() < sms_prob else t for i, t in enumerate(turns)]
            out.append((cat, turns))
    return out

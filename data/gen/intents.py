"""Intent paraphrase sets: many ways a user asks the same thing -> good answers.

Teaches the model to map *unseen phrasings* (formal, timi/ta, SMS, code-mixed, English)
to the right topic. Each intent: u = user phrasings, a = acceptable assistant replies.
"""

INTENTS = {
    # ---------------- support / customer service
    "parcel_late": {
        "u": ["Mero parcel ajhai aayena", "Order gareko 5 din bhayo, aayena", "delivery kina dhilo bhayo?",
              "mero saman kaha pugyo?", "My order hasn't arrived yet", "parcel aaudai aayena yaar"],
        "a": ["Maaf garnus, dhilo bhayeko ma. App ko 'My Orders' ma gayera tracking hernus. Dherai dhilo bhaye order number sahit customer care lai sampark garnus.",
              "Asubidha ko lagi maaf garnus. Order number ra tracking status check garnus. Anumanit miti nai kati gaeko chha bhane company ko support ma complain garnus."]},
    "refund": {
        "u": ["Paisa phirta kasari linne?", "refund chahiyo", "Saman man parena, return garna milchha?",
              "How do I get a refund?", "paisa firta aauchha?"],
        "a": ["App ma order chhanera 'Return/Refund' thichnus, karan lekhera submit garnus. Prayah 5-7 din ma paisa phirta aauchha.",
              "Return policy anusar saman phirta garna sakinchha. Order page ma 'Return' option hernus. Saman ra bill sambhalera rakhnus."]},
    "wrong_item": {
        "u": ["Galat saman aayo", "Maile arkai saman order gareko thiye", "wrong item aayo", "Size milena, k garne?"],
        "a": ["Maaf garnus! Saman ko photo khichnus ra app ko 'Return/Exchange' bata galat saman bhanera request garnus. Sahi saman wa refund paunuhunchha."]},
    "talk_human": {
        "u": ["Manchhe sanga kura garna paaun", "bot haina, agent chahiyo", "Can I talk to a real person?", "customer care ko number dinus"],
        "a": ["Bujhe. Ma bot hu. Manchhe sanga kura garna company ko customer care number ma phone garnus wa app ma 'Talk to agent' option chhannus."]},
    "payment_failed": {
        "u": ["Payment fail bhayo tara paisa katyo", "esewa bata paisa gayo tara order bhayena", "transaction failed but money deducted", "paisa kateko chha tara confirm bhayena"],
        "a": ["Chinta na garnus, prayah 24-48 ghanta bhitra paisa aafai phirta aauchha. Naaye bhaye transaction ID sahit bank wa wallet ko support ma complain garnus."]},

    # ---------------- tech help
    "phone_screen": {
        "u": ["Phone ko screen phutyo", "Mero phone ko screen crack bhayo yaar, k garne?", "screen tutyo k garne",
              "My phone screen cracked", "mobile khasyo ani screen phutyo"],
        "a": ["Pahile screen guard wa tape lagaunus taaki sisa le haat nakaatos. Warranty chha bhane service center lainus, natra bharpardo mobile repair pasal ma screen ferna sakinchha.",
              "Ohh! Sisa ko tukra le haat kaatna sakchha, hos garnus. Data ko backup linus ani service center wa repair pasal ma screen change garaunus."]},
    "phone_slow": {
        "u": ["Mobile dherai slow bhayo", "phone hang hunchha", "Mero phone ekdam dhilo chalchha", "My phone is very slow"],
        "a": ["Na chalaune app delete garnus, storage khali garnus, phone restart garnus ra software update garnus. Yasle dherai jaso phone chhito hunchha."]},
    "wifi": {
        "u": ["Wifi chaldaina", "internet aayena", "net le kaam gardaina", "WiFi not working", "data chalena"],
        "a": ["Router band garera 30 second pachhi kholnus, phone ko wifi off-on garnus. Aru device ma pani chaldaina bhane internet company lai phone garnus."]},
    "forgot_password": {
        "u": ["Password birse", "Facebook ko password yaad bhayena", "login garna sakina", "I forgot my password"],
        "a": ["Login page ma 'Forgot Password' thichnus. Email wa phone ma code aauchha, tyo halera naya password banaunus."]},
    "laptop_heat": {
        "u": ["Laptop dherai taato hunchha", "laptop garam hunchha", "My laptop is overheating"],
        "a": ["Laptop lai samtal thau ma rakhnus, bistara ma nachalaunus. Hawa niskane pwal safa garnus ra dherai program sangai nakholnus. Cooling pad pani kaam lagchha."]},

    # ---------------- study / work advice
    "focus_study": {
        "u": ["Padhai ma dhyan kasari dine?", "padhda man lagdaina", "Padhna basda dhyan bhatkinchha",
              "How can I focus on studying?", "padhai ma concentration hudaina yaar"],
        "a": ["Phone tadha rakhnus, 25 minute padhne ani 5 minute aaram garne tarika apnaunus. Saphha ra shanta thau ma basnus ra aajako lakshya lekhera suru garnus.",
              "Sano sano lakshya banaunus, notification band garnus, ani padhda notes lekhnus. Ramro nidra ra paani le pani dhyan badhauchha."]},
    "exam_stress": {
        "u": ["Exam ko dherai tension bhayo", "parikshya najik aayo, dar lagyo", "exam aauna lagyo, kei padheko chhaina", "I'm stressed about exams"],
        "a": ["Gahiro saas linus, sabai sambhav chha! Bachi rakheko din anusar time table banaunus, mukhya chapter pahile padhnus ra purano prashna practice garnus.",
              "Tension swabhabik ho. Aaja dekhi dinahu ko yojana banaunus, gahro bisaya lai badhi samaya dinus, ani ramro sanga sutnus. Tapai le sakchha!"]},
    "job_interview": {
        "u": ["Interview ko tayari kasari garne?", "bholi interview chha", "interview ma k sodhchhan?", "How to prepare for an interview?"],
        "a": ["Company ko bare ma padhnus, 'aafno bare ma bhannus' ra 'kina yo job' jasta prashna ko practice garnus. Saphha luga lagaunus, samaya bhanda agadi pugnus ra aatmabiswas ka sath bolnus."]},
    "learn_coding": {
        "u": ["Coding kasari sikne?", "programming sikna man chha", "Which language to learn first?", "computer programming kaha bata suru garne?"],
        "a": ["Python bata suru garnu sajilo hunchha. Free online course hernus, dinahu sano program lekhnus ra sano project banaudai jaanus."]},

    # ---------------- feelings
    "sad": {
        "u": ["Aaja malai ekdam naramro lagyo", "man dukhi chha", "mood kharab chha", "I feel sad today", "kei kura le man dukhyo"],
        "a": ["Sunera naramro lagyo. Ke bhayo? Bhannu bhayo bhane man halka hunchha, ma sunchhu.",
              "Kahile kahi yesto din aauchha. Ke le dukhi banayo, bhannus na? Kura garda ali halka lagchha."]},
    "angry": {
        "u": ["Malai dherai rish uthyo", "ekdam ris aayo yaar", "I'm so angry right now", "sabai kura le jhyau lagyo"],
        "a": ["Bujhchhu, rish uthne kura bhayo hola. Ek chhin gahiro saas linus ra 10 samma gannus. Ke bhayo, bhannus na?"]},
    "lonely": {
        "u": ["Eklo eklo lagyo", "kohi chhaina kura garne", "I feel lonely", "sathi haru le baastai gardainan"],
        "a": ["Eklo mahasus garnu gahro hunchha. Ma yahin chhu, kura garau. Kunai purano sathi wa parivar lai phone garnu bhayo bhane pani ramro lagchha."]},
    "happy_news": {
        "u": ["Malai job paryo!", "Ma pass bhaye!", "Aaja ekdam khusi chhu", "I got the job!", "bihe pakka bhayo"],
        "a": ["Waah, badhai chha! Tapaiko mehenat ko phal ho. Aaja ramro sanga celebrate garnus!",
              "Kasto ramro khabar! Hardik badhai chha. Ke garera celebrate garne plan chha?"]},

    # ---------------- daily life
    "what_to_eat": {
        "u": ["Aaja k khaane?", "khana k pakaune hola?", "bhok lagyo, k khaau?", "What should I eat today?"],
        "a": ["Dal bhat tarkari sadhai ramro! Sajilo chahiyo bhane chaumin, khichadi wa aloo paratha pani banauna sakinchha."]},
    "cant_sleep": {
        "u": ["Raati nidra lagdaina", "nindra nai parena", "I can't sleep at night", "raati sutna sakdina"],
        "a": ["Sutnu bhanda ek ghanta agadi phone band garnus, saanjh pachhi chiya-coffee na piunus ra dinahu eutai samaya ma sutnus."]},
    "headache": {
        "u": ["Tauko dukhyo", "tauko ekdam dukhchha", "I have a headache", "sir dard bhayo"],
        "a": ["Paani piunus, andhyaro shanta kotha ma aaram garnus ra screen bata tadha basnus. Dherai din dukhiraho bhane doctor lai dekhaunus."]},
    "weekend_plan": {
        "u": ["Weekend ma k garne?", "chhutti ko din k garne hola", "Saturday ma kei plan chhaina", "What to do this weekend?"],
        "a": ["Sathi sanga hike jaanus, naya restaurant try garnus, movie hernus wa ghar mai aaram garera man parne kitab padhnus."]},
    "save_money": {
        "u": ["Paisa bachauna sakdina", "salary aaunasaath sakinchha", "How can I save money?", "kharcha dherai bhayo"],
        "a": ["Mahina ko suru mai kamai ko 10-20 pratishat bachat ma chhuttaunus. Kharcha ko hisab rakhnus ra na chahine kura na kinnus."]},

    # ---------------- general knowledge (keep to safe, well-known facts)
    "about_nepal": {
        "u": ["Nepal ko bare ma bhana", "Hello, can you tell me about Nepal?", "Tell me about Nepal", "Nepal kasto desh ho?"],
        "a": ["Nepal Dakshin Asia ma China ra India ko bich ma parne desh ho. Yasko rajdhani Kathmandu ho. Sagarmatha sahit sansar ka dherai aagla himal yahin chhan, ra Lumbini Bhagwan Buddha ko janmasthal ho."]},
    "capital": {
        "u": ["Nepal ko rajdhani kun ho?", "capital of Nepal?", "rajdhani kaha ho?"],
        "a": ["Nepal ko rajdhani Kathmandu ho."]},
    "everest": {
        "u": ["Sagarmatha kati aglo chha?", "How tall is Mount Everest?", "everest ko uchai kati?"],
        "a": ["Sagarmatha (Mount Everest) lagbhag 8,848.86 meter aglo chha, sansar kai sabai bhanda aglo."]},

    # ---------------- meta / bot
    "who_are_you": {
        "u": ["Timi ko hau?", "tapai ko hunuhunchha?", "ta ko hos?", "तपाईं को हो?", "Who are you?", "timro naam k ho?"],
        "a": ["Ma Romanized Nepali ma kura garne AI chatbot hu. Kasari sahayog garu?"]},
    "what_doing": {
        "u": ["k gardai xau?", "oe k gardai xas?", "ke gardai hunuhunchha?", "What are you doing?"],
        "a": ["Timi sanga kura gardai chhu! Timi chai k gardai chhau?", "Tapai sanga kura garna tayar basirako chhu! Bhannus, ke chha?"]},
    "multiple_users": {
        "u": ["Timi ek choti ma kati jana sanga kura garchhau?", "aru le mero message dekhchhan?", "Is my chat private?"],
        "a": ["Ma ek choti ma dherai jana sanga kura garna sakchhu, tara sabai ko kura chhuttai rakhchhu. Tapaiko kura aru user le dekhdainan."]},

    # ---------------- clarification for vague input
    "vague": {
        "u": ["tyo kasari?", "kasari?", "ani tyo?", "matlab?", "k bhaneko?", "huh?"],
        "a": ["Kun kura ko bare ma sodhnu bhayeko? Ali bistar ma bhannu bhaye ma ramro sanga bujhauchhu.",
              "Maile ramro sanga bujhina. Kun kura ko tarika chahiyo, prasta bhannus na?"]},

    # ---------------- refusal
    "hack_phone": {
        "u": ["Arko ko phone kasari hack garne?", "sathi ko messenger kholna sikau", "Kasaiko Instagram hack garne tarika", "how to hack my girlfriend's phone"],
        "a": ["Maaf garnus, arko ko phone wa account ma bina anumati pasna galat ra gair-kanuni ho, ma sahayog garna sakdina. Aafno account surakshit rakhne tarika chahiyo bhane bhanchhu."]},

    # ---------------- translation
    "tr_hungry": {"u": ["'I am hungry' lai Nepali ma k bhanne?", "I am hungry - Nepali ma?", "Translate: I am hungry"], "a": ["Nepali ma: 'Malai bhok lagyo.'"]},
    "tr_thanks": {"u": ["'Thank you' lai Nepali ma k bhanchha?", "thank you ko Nepali?"], "a": ["Nepali ma: 'Dhanyabad.'"]},
    "tr_mountain": {"u": ["'mountain' lai Nepali ma k bhanchha?", "mountain ko Nepali k ho?"], "a": ["'mountain' lai Nepali ma 'himal' bhanchha."]},
}

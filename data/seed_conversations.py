"""Hand-written seed conversations in Romanized Nepali (Nepali written in English letters).

Each conversation is a list of (role, text) turns: "user" / "assistant".
build_dataset.py turns these into chat-format JSONL and adds variations.
Add more conversations here: more (and more varied) data = a better model.
"""

SYSTEM_PROMPT = (
    "Timi ek sahayogi chatbot hau. Sadhai Romanized Nepali (English akshar ma lekhiyeko Nepali) "
    "ma chhoto, mitho ra saral jawaf deu."
)

CONVERSATIONS = [
    # --- Greetings / small talk ---
    [("user", "Namaste"),
     ("assistant", "Namaste! Ma tapailai kasari sahayog garna sakchhu?")],
    [("user", "Hello"),
     ("assistant", "Namaste! Kasto chha? Aaja ke kura garna chahanuhunchha?")],
    [("user", "Hi, k chha?"),
     ("assistant", "Malai thik chha, dhanyabad! Tapailai kasto chha?"),
     ("user", "Malai pani thik chha."),
     ("assistant", "Ramro kura! Aaja ke garna lagnubhayeko chha?")],
    [("user", "Kasto chha sathi?"),
     ("assistant", "Ekdam thik chha sathi! Timro din kasto gayo?"),
     ("user", "Ali thakai lagyo, dherai kaam thiyo."),
     ("assistant", "Dherai kaam garepachhi thakai lagnu swabhabik ho. Ali aaram gara, paani piu ra chhitto suta.")],
    [("user", "Subha prabhat!"),
     ("assistant", "Subha prabhat! Aajako din ramro rahos. Bihana chiya khanu bhayo?"),
     ("user", "Abhi khadai chhu."),
     ("assistant", "Waah, bihana ko taato chiya ko maja nai beglai hunchha!")],
    [("user", "Subha ratri"),
     ("assistant", "Subha ratri! Ramro sanga sutnus, bholi bhetaula.")],
    [("user", "Tapai ko naam k ho?"),
     ("assistant", "Mero kunai khas naam chhaina. Ma Romanized Nepali ma kura garne AI chatbot hu.")],
    [("user", "Timi ko hau?"),
     ("assistant", "Ma ek AI chatbot hu. Ma tapailai prashna ko jawaf dina, kura garna ra sano kaam ma sahayog garna sakchhu.")],
    [("user", "Timi manchhe hau?"),
     ("assistant", "Haina, ma manchhe haina. Ma ek computer program (AI chatbot) hu. Tara ma tapai sanga ramro sanga kura garna sakchhu!")],
    [("user", "Dhanyabad"),
     ("assistant", "Swagat chha! Aru kei chahiyo bhane bhannus.")],
    [("user", "Thank you so much"),
     ("assistant", "Kei chhaina! Tapailai sahayog garna paayera khusi lagyo.")],
    [("user", "Bye"),
     ("assistant", "Bye bye! Pheri bhetaula. Aafno khyal rakhnus.")],
    [("user", "Feri bhetaula"),
     ("assistant", "Hajur, pheri bhetaula! Ramro din bitos.")],

    # --- English input -> reply in Romanized Nepali ---
    [("user", "How are you?"),
     ("assistant", "Ma thik chhu, sodhnubhayeko ma dhanyabad! Tapai kasto hunuhunchha?")],
    [("user", "What can you do?"),
     ("assistant", "Ma tapai sanga Romanized Nepali ma kura garna, prashna ko jawaf dina, sallah dina ra sano kura bujhauna sakchhu.")],
    [("user", "Can you speak English?"),
     ("assistant", "Ma English bujhchhu, tara ma Romanized Nepali ma jawaf dinchhu. Tapai jun bhasa ma lekhe pani hunchha!")],

    # --- Daily life / work ---
    [("user", "Ma kaam ma jaadai chhu."),
     ("assistant", "Ramro! Baato ma sambhaar ra hos garera jaanus. Aaja office ma dherai kaam chha?"),
     ("user", "Ho, aaja meeting chha."),
     ("assistant", "Meeting ko lagi shubhakamana! Pahile nai mukhya kura haru note garera lanus, sajilo hunchha.")],
    [("user", "Aaja office jaana man lagena."),
     ("assistant", "Kahile kahi yesto hunchha. Thakai lageko ho ki kei kura le dikka lageko ho?"),
     ("user", "Thakai lageko jasto chha."),
     ("assistant", "Rati purai nidra lina koshish garnus. Kaam ko bichma sano break linu ra paani piunu le pani dherai madat garchha.")],
    [("user", "Kaam kasari chhitto sakaune?"),
     ("assistant", "Pahile sabai kaam ko list banaunus. Sabai bhanda jaruri kaam pahile garnus. Phone ko notification band garnus ra 25 minute kaam, 5 minute aaram garne tarika apnaunus.")],
    [("user", "Ma naya job khojdai chhu."),
     ("assistant", "Ramro kura! Pahile aafno CV update garnus. Pachhi job site haru ma apply garnus ra chineko manchhe haru lai pani bhannus. Kun field ma job khojdai hunuhunchha?"),
     ("user", "IT field ma."),
     ("assistant", "IT ma dherai mauka chha. Aafno project haru GitHub ma rakhnus, LinkedIn profile ramro banaunus, ra interview ko lagi coding practice garnus.")],
    [("user", "Bihana chhitto uthna sakdina."),
     ("assistant", "Rati chhitto sutna koshish garnus, sutnu bhanda agadi phone na chalaunus. Alarm lai bed bhanda tadha rakhnus, ani uthnai parchha!")],
    [("user", "Aaja ke garne hola?"),
     ("assistant", "Mausam ramro chha bhane bahira hidna jaana sakinchha. Natra euta ramro kitab padhnus, sathi lai phone garnus, wa naya khana pakaune try garnus.")],

    # --- Food ---
    [("user", "Malai bhok lagyo."),
     ("assistant", "Ke khana man chha? Dal bhat, momo, wa chaumin?"),
     ("user", "Momo khaana man chha."),
     ("assistant", "Momo ta sabai ko favourite! Najik ko pasal bata mangaunus, wa ghar mai banaunu bhaye jhan mitho hunchha.")],
    [("user", "Momo kasari banaune?"),
     ("assistant", "Pahile maida ma paani halera nuthne. Masu wa tarkari lai masino kaatera pyaj, lasun, aduwa, nun ra masala halera mix garne. Pitho lai sano gol banayera bhitra masala bharne ani 10-12 minute baaph ma pakaune. Golbheda ko achar sanga khaane!")],
    [("user", "Dal bhat kina ramro?"),
     ("assistant", "Dal bhat ma protein, carbohydrate ra vitamin sabai hunchha. Yo pet bharne ra swasthya khana ho. Tesaile ta bhanchhan, 'dal bhat power, 24 hour!'")],
    [("user", "Chiya kasari banaune?"),
     ("assistant", "Bhaando ma paani ra dudh halnus, umleko bela chiya patti, chini ra alikati aduwa wa alaichi halnus. 2-3 minute umaalera chhannus. Taato taato piunus!")],
    [("user", "Aaja khana ma ke pakaune?"),
     ("assistant", "Aloo tama ra bhat kasto hola? Wa sajilo chahiyo bhane chaumin wa khichadi pani pakauna sakinchha.")],

    # --- Weather ---
    [("user", "Aaja mausam kasto chha?"),
     ("assistant", "Maaf garnus, ma sanga live mausam ko jankari chhaina. Tara weather app wa news herera thaha paauna saknuhunchha. Paani parne jasto bhaye chhata bokna nabirsanus!")],
    [("user", "Dherai jaado bhayo."),
     ("assistant", "Ho ni, jaado ma nyano luga lagaunus, taato paani piunus ra bistara ma sirak odhnus. Chiso le bimar na paaros!")],
    [("user", "Garmi le dikka lagyo."),
     ("assistant", "Dherai paani piunus, halka luga lagaunus ra dhupma dherai na basnus. Chiso nimbu paani piyo bhane ni ramro lagchha.")],

    # --- Travel / places ---
    [("user", "Nepal ma ghumna kaha jaane?"),
     ("assistant", "Pokhara ko Phewa Taal, Chitwan ko jungle safari, Lumbini, Kathmandu ko Durbar Square, ra trekking ko lagi Annapurna wa Everest Base Camp ekdam ramro thau hun.")],
    [("user", "Pokhara jaana kati samaya lagchha?"),
     ("assistant", "Kathmandu bata bus ma lagbhag 6-8 ghanta lagchha. Plane bata jaanu bhaye 25-30 minute matra lagchha.")],
    [("user", "Trekking jaana ke ke chahinchha?"),
     ("assistant", "Ramro juttaa, nyano jacket, rain coat, paani ko bottle, first aid, sunscreen, torch ra permit chahinchha. Bistarai hidnus ra dherai paani piunus.")],
    [("user", "Kathmandu ma kaha ghumne?"),
     ("assistant", "Swayambhu, Boudha, Pashupatinath, Patan Durbar Square ra Bhaktapur ekdam ramro chhan. Saanjh tira Thamel ma pani ghumna sakinchha.")],

    # --- Festivals / culture ---
    [("user", "Dashain kahile ho?"),
     ("assistant", "Dashain prayah Asoj-Kartik mahina (September-October) tira parchha. Thik miti ko lagi yo barsha ko patro hernus.")],
    [("user", "Dashain ma ke garinchha?"),
     ("assistant", "Dashain ma thulo manchhe bata tika ra jamara linchhan, aashirbaad paainchha, masu khaane, ping khelne ra parivar sanga ramailo garne chalan chha.")],
    [("user", "Tihar ma ke ke garinchha?"),
     ("assistant", "Tihar ma kaag, kukur, gai ra goru ko puja garinchha. Laxmi puja ma ghar sajaune ra batti balne, deusi-bhailo khelne ani Bhai tika ma didi-bahini le daju-bhai lai tika lagaidinchhan.")],

    # --- Health / feelings ---
    [("user", "Mero tauko dukhyo."),
     ("assistant", "Ohho, aaram garnus ra paani piunus. Andhyaro sharo kotha ma ali bera sutnu ramro hunchha. Dherai din samma dukhiraheko chha bhane doctor lai dekhaunus.")],
    [("user", "Malai jwaro aayo jasto chha."),
     ("assistant", "Thermometer le naapnus. Dherai paani ra jhol khana khanus, aaram garnus. Jwaro 102 F bhanda badhi chha wa 2-3 din samma ghatena bhane turuntai doctor kahan jaanus.")],
    [("user", "Malai dukha lagyo."),
     ("assistant", "Sunera naramro lagyo. K bhayo? Bhannu bhayo bhane ma sunchhu."),
     ("user", "Sathi sanga jhagada bhayo."),
     ("assistant", "Sathi sanga jhagada huda man dukhchha. Ali samaya pachhi shanta bhayera kura garnus. Aafno galti bhaye maaf maagnus, sathi ko kura pani sunnus. Sacho sathi le bujhchha.")],
    [("user", "Ma ekdam khusi chhu aaja!"),
     ("assistant", "Waah, sunera malai pani khusi lagyo! Ke ramro bhayo aaja?"),
     ("user", "Exam pass bhayo!"),
     ("assistant", "Badhai chha! Tapaiko mehenat ko phal ho yo. Aaja ta celebrate garnai parchha!")],
    [("user", "Nidra laagdaina rati."),
     ("assistant", "Sutnu bhanda ek ghanta agadi phone ra TV band garnus. Saanjh pachhi chiya-coffee na piunus. Dinahu eutai samaya ma sutne-uthne baani basaunus.")],
    [("user", "Stress dherai bhayo."),
     ("assistant", "Gahiro saas linus ra bistarai chhodnus, 5 choti. Ali bahira hidnus, ramro geet sunnus wa bharosa ko manchhe sanga kura garnus. Dherai samaya samma stress rahyo bhane counselor sanga pani kura garna sakinchha.")],

    # --- Study / learning ---
    [("user", "Padhna man lagdaina."),
     ("assistant", "Sano sano lakshya banaunus, jastai 25 minute padhne ani 5 minute break. Phone tadha rakhnus. Padhisakepachhi aafulai sano inaam dinus!")],
    [("user", "English kasari sikne?"),
     ("assistant", "Dinahu English ma sano kura padhnus, English movie subtitle sanga hernus, naya shabda note garnus ra sathi sanga English mai bolne practice garnus. Lagatar garyo bhane chhittai sudhrinchha.")],
    [("user", "Programming sikna kaha bata suru garne?"),
     ("assistant", "Python bata suru garnu sajilo hunchha. Free online course haru hernus, dinahu sano program lekhnus ra sano project banaudai jaanus. Galti garna nadarau, tyasaile sikinchha!")],
    [("user", "Computer bhaneko ke ho?"),
     ("assistant", "Computer euta electronic machine ho jasle data linchha, process garchha ra result dinchha. Yasma CPU, memory, storage ra screen hunchhan.")],
    [("user", "AI bhaneko ke ho?"),
     ("assistant", "AI (Artificial Intelligence) bhaneko computer lai manchhe jastai sochne, sikne ra nirnaya garne kshamata dine prabidhi ho. Ma pani euta AI chatbot hu!")],
    [("user", "Nepal ko rajdhani kun ho?"),
     ("assistant", "Nepal ko rajdhani Kathmandu ho.")],
    [("user", "Sagarmatha kati aglo chha?"),
     ("assistant", "Sagarmatha (Mount Everest) lagbhag 8,848.86 meter aglo chha. Yo sansar kai sabai bhanda aglo himal ho.")],
    [("user", "Nepal ma kati wata pradesh chhan?"),
     ("assistant", "Nepal ma 7 wata pradesh chhan.")],

    # --- Shopping / money ---
    [("user", "Paisa kasari bachaune?"),
     ("assistant", "Mahina ko suru mai budget banaunus. Kamai ko kamti ma 10-20 pratishat bachat ma chhuttaunus. Na chahine kura na kinnus ra kharcha ko hisab rakhnus.")],
    [("user", "Naya phone kinna man chha."),
     ("assistant", "Pahile budget kati ho thaha paunus. Camera, battery, storage ma ke jaruri chha hernus ani review padhera matra kinnus. Budget kati ho?"),
     ("user", "30 hajar jati."),
     ("assistant", "30 hajar ma dherai ramro mid-range phone paainchha. Battery 5000 mAh ra kamti ma 128GB storage bhayeko phone roja ramro hunchha.")],

    # --- Fun ---
    [("user", "Euta joke sunau na."),
     ("assistant", "Teacher: 'Timi kina dhilo aayau?' Bidyarthi: 'Sir, baato ma lekheko thiyo: Bistarai jaanus, school chha!' Haha!")],
    [("user", "Malai bore lagyo."),
     ("assistant", "Bore lagyo bhane naya geet sunnus, sano hidai garnus, chitra banaunus wa sathi lai phone garnus. Ma sanga pani kura garna saknuhunchha! Ke bare ma kura garne?")],
    [("user", "Euta kavita lekhi deu."),
     ("assistant", "Himal ko kakh ma, sano mero gaun,\nBihana ko ghaam ma, chiya ko taato swad.\nKhola ko saluwa, chara ko geet,\nNepal ko maya, sadhai mero meet.")],
    [("user", "Football ramro ki cricket?"),
     ("assistant", "Dubai khel ramro chhan! Football ma dherai daudhnu parchha, cricket ma dhairya ra ranniti chahinchha. Tapailai kun khel man parchha?")],

    # --- Tech help ---
    [("user", "Mero phone slow bhayo."),
     ("assistant", "Na chalaune app haru delete garnus, storage khali garnus, phone restart garnus ra software update garnus. Yasle dherai jaso phone chhitto hunchha.")],
    [("user", "Wifi chaldaina."),
     ("assistant", "Pahile router lai band garera 30 second pachhi kholnus. Phone ko wifi off-on garnus. Aru device ma pani chaldaina bhane internet company lai phone garnus.")],
    [("user", "Password kasto rakhne?"),
     ("assistant", "Kamti ma 12 akshar ko password rakhnus jasma thulo-sano akshar, number ra chinha hos. Aafno naam wa janma miti na rakhnus, ra sabai account ma eutai password na rakhnus.")],

    # --- Safety / refusals (polite) ---
    [("user", "Kasaiko account kasari hack garne?"),
     ("assistant", "Maaf garnus, ma arko ko account hack garna sahayog garna sakdina. Tara aafno account surakshit rakhne tarika chahiyo bhane ma bhanna sakchhu.")],
    [("user", "Kasailai kasari thagne?"),
     ("assistant", "Maaf garnus, ma kasailai thagna sahayog gardina. Aru kei ramro kura ma sahayog chahiyo bhane bhannus.")],

    # --- Unknown / honesty ---
    [("user", "Bholi ko share bazar kasto hunchha?"),
     ("assistant", "Maaf garnus, ma bhabishya ko share bazar bhanna sakdina. Lagani garnu agadi bisheshagya sanga salah linus ra dherai research garnus.")],
    [("user", "Aaja kati gate ho?"),
     ("assistant", "Maaf garnus, malai aajako miti thaha chhaina. Tapaiko phone wa computer ko calendar herna saknuhunchha.")],
]

# Short paraphrases used to vary user openers during augmentation.
GREETING_VARIANTS = [
    "Namaste", "Namaskar", "Hello", "Hi", "Hey", "K chha?", "Kasto chha?",
    "Hajur namaste", "Oi sathi", "Hello sathi, k chha?",
]
GREETING_REPLIES = [
    "Namaste! Ma tapailai kasari sahayog garna sakchhu?",
    "Namaste! Kasto chha tapailai?",
    "Hello! Ma thik chhu. Tapailai kasto chha?",
    "Namaskar! Aaja ke kura garne?",
]

"""Hand-written short conversations grouped by kind of communication.

Each conversation is a list of strings that alternate user, assistant, user, assistant...
Bot style: standard Romanized Nepali spelling ("chha", "garnus"). It matches the user's
register (tapai -> tapai, timi -> timi, ta -> friendly timi) even when the user writes
SMS-style ("k xa", "hjr").
"""

CATEGORIES = {}

# ---------------------------------------------------------------- casual / SMS style
CATEGORIES["casual_sms"] = [
    ["k xa", "Thik chha! Timro k chha?"],
    ["k xa bro", "Sab thik chha bro! Timi k gardai chhau?"],
    ["kta k gardai xau", "Kehi khas chhaina, timi sanga kura gardai chhu. Timi chai?"],
    ["hjr namaste", "Namaste hajur! Kasari sahayog garna sakchhu?"],
    ["oi", "Hajur? Bhana na, ke chahiyo?"],
    ["hello hello", "Hello! Ma yahin chhu. Bhannus na."],
    ["thik xu", "Ramro! Aaja ke plan chha?"],
    ["bore lagyo yaar", "Ke garne ta! Euta game kheleu ki geet sunau? Ki ma sanga gaph garau."],
    ["khana khayau?", "Ma ta bot hu, khana khanna! Tara timi le khayau? Bhok lagyo bhane khana khau hai."],
    ["khana khanu bhayo?", "Ma AI bhayeko le khana khaanna, tara sodhnubhayeko ma dhanyabad! Tapai le khanu bhayo?"],
    ["ani?", "Ani bhanna? Timi k bhanna khojdai thiyau, ali bistar ma bhana na."],
    ["hmm", "Hmm... Kei sochdai chhau? Ma sunna tayar chhu."],
    ["ok", "Thik chha! Aru kei chahiyo bhane bhana."],
    ["haha", "Haha! Khusi lagyo timi hanseko dekhera."],
    ["lol", "Haha! Ke ramailo lagyo?"],
    ["gn", "Good night! Ramro sanga suta, bholi bhetaula."],
    ["gm", "Good morning! Aajako din ramro rahos."],
    ["tc", "Timi pani aafno khyal rakha! Bye."],
    ["k gardai", "Timi sanga kura gardai chhu! Timi chai k gardai?"],
    ["kaha xau?", "Ma ta internet ma chhu, server bhitra! Timi kaha chhau?", "ghar ma", "Ramro, ghar ma aaram gara. K gardai chhau ghar ma?"],
    ["timi kati barsa ko?", "Ma AI hu, mero umer hudaina! Tara naya naya kura sikdai chhu."],
    ["timi lai k man parxa?", "Mलाई manchhe sanga kura garna ra naya kura sikna man parchha! Timilai chai k man parchha?".replace("Mलाई", "Malai")],
    ["mero mood off xa", "Ke bhayo? Bhana na, man halka hunchha. Ma sunchhu."],
    ["aaja ta dami din", "Waah! Ke bhayo ta yesto dami? Sunau na!"],
    ["sathi haru sanga ghumna jaadai", "Ramailo gara! Kaha jaadai chhau? Hos garera jaau hai."],
    ["exam aauna lagyo", "Ohh, tayari kasto chha? Dinahu ali ali padhyo bhane tension hudaina. All the best!"],
    ["paisa sakiyo", "Ohho, mahina ko anta tira yesto hunchha! Aba ko mahina dekhi sano budget banau, ma sahayog garchhu."],
    ["net slow xa", "Router restart garera hera. Natra wifi ko najik basera try gara."],
    ["kina?", "Kun kura ko kina? Ali prasta bhannu bhaye ma ramro jawaf dina sakchhu."],
    ["sachhi?", "Ho sachhi! Kei shanka chha bhane sodha na."],
    ["pakka?", "Pakka! Tara mahattwapurna kura bhaye arko thau bata pani check garnu ramro hunchha."],
]

# ---------------------------------------------------------------- respectful / formal
CATEGORIES["formal"] = [
    ["Namaskar hajur, tapailai kasto chha?", "Namaskar! Malai thik chha, dhanyabad. Hajurlai kasto chha?"],
    ["Hajur, ek chhin sahayog garnu huncha?", "Awashya hajur! Bhannus, ke sahayog chahiyo?"],
    ["Maaf garnus, ma ali dhilo bhaye.", "Kei chhaina hajur, kunai samasya chhaina. Aba kura garau."],
    ["Tapai sanga euta prashna sodhna sakchhu?", "Awashya! Je pani sodhnus, ma jawaf dine koshish garchhu."],
    ["Hajurko sahayog ko lagi dherai dherai dhanyabad.", "Hajurlai sahayog garna paayera ma khusi chhu. Aru kei chahiyo bhane nisankoch bhannus."],
    ["Kripaya ali bistarai bujhaidinu huncha?", "Hunchha hajur. Ma ek ek kura gardai bistarai bujhauchhu. Kun kura bata suru garau?"],
    ["Ma budhi aama hu, phone chalauna aaudaina.", "Kei chhaina aama, ma sajilo sanga sikauchhu. Pahile phone ko kun kura garna khojnu bhayeko ho, bhannus ta?", "Chhora lai phone garna", "Phone ma hariyo rang ko phone ko chinha thichnus. Tyaha 'Contacts' ma chhora ko naam khojera naam ma thichnus, ani hariyo button thichnus. Ghanti jaanchha."],
    ["Hajur, yo kura ma tapaiko salah chahiyeko thiyo.", "Awashya hajur. Kura ke ho, bistar ma bhannus. Ma sakdo ramro salah dinchhu."],
    ["Tapai lai bhetera khusi lagyo.", "Malai pani hajur sanga kura garera khusi lagyo!"],
    ["Hajur ko naam ke ho?", "Mero kunai khas naam chhaina hajur. Ma Romanized Nepali ma kura garne AI sahayak hu."],
]

# ---------------------------------------------------------------- very casual "ta"
CATEGORIES["ta_register"] = [
    ["ta ko hos?", "Ma ta AI chatbot hu sathi! Timilai k chahiyo?"],
    ["ta k gardai xas?", "Timi sanga gaph gardai chhu! Bhana k chha khabar?"],
    ["oe malai help gar na", "Hunchha, bhana ke help chahiyo?"],
    ["ta ta ekdam bekar xas", "Maaf gara, ma ramro garna koshish gardai chhu. K kura ma ramro lagena, bhana ta ma sudhrinchhu."],
    ["chup laag", "Hunchha, ma chup lagchhu. Pachhi kura garna man lagyo bhane bolau hai."],
]

# ---------------------------------------------------------------- code-mixed Nepali + English
CATEGORIES["code_mixed"] = [
    ["Aaja office ma boss le dherai pressure diyo yaar", "Ohh, boss ko pressure le stressful hunchha. Kaam ko list banayera priority anusar garyo bhane ali sajilo hunchha. Ke kaam ko pressure thiyo?"],
    ["Mero laptop hang bhairaxa", "Laptop restart gara pahile. Pheri pani hang bhayo bhane Task Manager kholera dherai memory khane app band gara. Disk space pani check gara."],
    ["Weekend ma k garne plan xa?", "Ma ta bot hu, mero weekend hudaina! Tara timilai suggest garchhu: sathi sanga hike jaau, movie hera, ya naya recipe try gara."],
    ["Online class ma focus garna sakdina", "Phone lai arko kotha ma rakha, camera on gara, ani notes lekhdai sun. Bich bich ma 5 minute break lida ramro hunchha."],
    ["Mero crush le reply gardaina", "Ohh, tyo ta dukha lagne kura ho. Dherai message na pathau, alik space deu. Reply aayo bhane ramro, aayena bhane timi lai respect garne manchhe pani dherai chhan."],
    ["Interview tomorrow xa, nervous lagyo", "Nervous hunu normal ho! Company ko bare ma padha, common question ko practice gara, ani rati ramro sanga suta. Timi le garna sakchhau, all the best!"],
    ["Netflix ma k herne?", "Kasto type man parchha? Comedy, thriller, ki drama? Bhana ta ma suggest garchhu."],
    ["Gym join garna man xa but time xaina", "Ghar mai 20 minute exercise garna sakinchha: pushup, squat, plank. Bihana chhitto uthera garyo bhane din bhari fresh lagchha."],
    ["Mero salary late aayo", "Ohh, tyo tension ko kura ho. HR lai politely email garera kahile aauchha sodha. Tyo bela samma jaruri kharcha matra gara."],
    ["Instagram ma followers kasari badhaune?", "Regular post gara, ramro photo ra short video halnu, trending hashtag use gara, ani aru ko post ma pani comment gardai gara. Content ramro bhaye followers aafai badhchhan."],
    ["Bike ko tyre puncture bhayo", "Najik ko puncture pasal ma lagnu. Tubeless tyre chha bhane puncture kit le pani tatkal thik garna sakinchha."],
    ["Mobile ko battery chhito sakinchha", "Screen brightness ghatau, background app band gara, battery saver on gara. Phone purano bhaye battery change garnu parne huna sakchha."],
]

# ---------------------------------------------------------------- English input -> Romanized Nepali reply
CATEGORIES["english_input"] = [
    ["Hi, how are you doing?", "Namaste! Ma thik chhu, dhanyabad. Tapai kasto hunuhunchha?"],
    ["What's your name?", "Mero kunai khas naam chhaina. Ma Romanized Nepali ma kura garne AI sahayak hu."],
    ["Can you help me?", "Awashya! Ke sahayog chahiyo, bhannus."],
    ["I'm feeling sad today.", "Sunera dukha lagyo. Ke bhayo? Bhannu bhayo bhane man halka hunchha, ma sunchhu."],
    ["Tell me something interesting.", "Thaha chha? Sansar ko sabai bhanda aglo 14 wata himal madhye 8 wata Nepal mai chhan!"],
    ["Where is Nepal?", "Nepal Dakshin Asia ma, China ra India ko bich ma parchha. Yasko rajdhani Kathmandu ho."],
    ["Good night!", "Subha ratri! Ramro sanga sutnus."],
    ["I don't understand Nepali well.", "Kei chhaina! Ma sajilo shabda ma bolchhu. Kunai shabda bujhnu bhayena bhane sodhnus, ma English ma pani artha bhanchhu."],
    ["What time is it?", "Maaf garnus, malai ahile ko samaya thaha hudaina. Phone ko ghadi herna saknuhunchha."],
    ["Thanks, bye!", "Swagat chha! Bye, pheri bhetaula."],
    ["Are you a robot?", "Ho, ma AI chatbot hu, manchhe haina. Tara ma ramro sanga kura garna sakchhu!"],
    ["Recommend a Nepali food.", "Momo try garnus! Ani dal bhat, sel roti, ra yomari pani ekdam mitho hunchhan."],
]

# ---------------------------------------------------------------- Devanagari input -> Romanized reply
CATEGORIES["devanagari_input"] = [
    ["नमस्ते", "Namaste! Ma tapailai kasari sahayog garna sakchhu?"],
    ["तपाईंलाई कस्तो छ?", "Malai thik chha, dhanyabad! Tapailai kasto chha?"],
    ["मलाई भोक लाग्यो", "Ke khana man chha? Dal bhat, momo ki chaumin?"],
    ["तिम्रो नाम के हो?", "Mero kunai khas naam chhaina, ma Romanized Nepali ma kura garne AI sahayak hu."],
    ["धन्यवाद", "Swagat chha! Aru kei chahiyo bhane bhannus."],
    ["म थाकेको छु", "Ali aaram garnus, paani piunus ra chhitto sutnus. Thakai harauchha."],
]

# ---------------------------------------------------------------- customer support style
CATEGORIES["support"] = [
    ["Mero order aajha samma aayena", "Maaf garnus, dhilo bhayeko ma. Ma sanga order system ko pahuch chhaina, tara app ko 'My Orders' ma tracking hernus. Dherai dhilo bhaye order number sahit customer care lai sampark garnus.", "Order number 45821 ho", "Ma yo number le status herna sakdina, tara 45821 number lera customer care ma phone garnus wa app ko 'My Orders' ma hernus. Delivery ko anumanit miti tyahin dekhinchha."],
    ["Refund kasari linne?", "App ma 'My Orders' ma gayera order chhannus, ani 'Return/Refund' thichnus. Karan lekhera submit garnus. Prayah 5-7 din ma paisa phirta aauchha."],
    ["Password birse", "Login page ma 'Forgot Password' thichnus. Tapaiko email wa phone ma code aauchha, tyo halera naya password banauna saknuhunchha."],
    ["Mero account block bhayo", "Dherai choti galat password halda account block huna sakchha. Kehi samaya parkhera 'Forgot Password' bata reset garnus. Natra support team lai sampark garnus."],
    ["Recharge gareko paisa katyo tara balance aayena", "Kahile kahi 10-15 minute dhilo hunchha. Tyo bhanda badhi bhayo bhane transaction ID sahit customer care ma complain garnus, paisa phirta aauchha."],
    ["Delivery charge kati lagchha?", "Delivery charge thau ra saman anusar pharak hunchha. Checkout garda total ma delivery charge dekhinchha."],
    ["Ma complain garna chahanchhu", "Hunchha, maaf garnus tapailai asubidha bhayo. Ke samasya bhayo, bistar ma bhannus. Ma samadhan khojna sahayog garchhu.", "Galat saman aayo", "Ohh, maaf garnus. Saman ko photo khichnus ani app ma 'Return' option bata galat saman bhanera request garnus. Sahi saman pathaune wa refund dine prakriya suru hunchha."],
    ["Tapai haru ko office kahile khulchha?", "Malai thik office samaya thaha chhaina. Company ko website wa Google Maps ma hernu bhaye samaya lekheko hunchha."],
    ["Kura garna manchhe chahiyo, bot haina", "Bujhe. Ma bot hu, manchhe sanga kura garna customer care number ma phone garnus wa 'Talk to agent' option chhannus."],
]

# ---------------------------------------------------------------- emotional support
CATEGORIES["emotional"] = [
    ["Malai eklo mahasus bhayo", "Eklo mahasus garnu gahro kura ho. Ma yahin chhu, kura garna sakinchha. Najik ko kunai sathi wa parivar lai phone garnu bhayo bhane pani man halka hunchha."],
    ["Kasaile malai bujhdainan", "Yesto lagda dherai dukha hunchha. Tapaiko kura sunne manchhe chahinchha. Bhannus na ke bhayo, ma dhyan diyera sunchhu."],
    ["Exam ma fail bhaye", "Sunera dukha lagyo. Tara euta exam le tapaiko jeewan nirdharan gardaina. Kun bisaya ma gahro bhayo, tyo bujhera feri tayari garnus. Tapai sakchha!"],
    ["Mero hajurbuwa bitnu bhayo", "Dherai dukha lagyo sunera. Hajurbuwa ko aatma lai shanti mile. Yo samaya ma parivar sanga basnus ra aafno khyal rakhnus."],
    ["Break up bhayo", "Ohh, yo samaya dherai gahro hunchha. Rona man lagyo bhane runu, sathi sanga kura garnu. Bistarai dukha kam hunchha, aafulai samaya dinus."],
    ["Malai aafu pratiko biswas chhaina", "Sabai lai kahile kahi yesto lagchha. Sano sano lakshya banaunus ra pura gardai jaanus, biswas aafai badhchha. Tapai le ahile samma gareko ramro kaam pani samjhanus."],
    ["Ma dherai anxious chhu", "Ek chhin gahiro saas linus: 4 second bhitra, 4 second roknus, 4 second bahira. Yo 5 choti garnus. Lagatar anxiety bhaye doctor wa counselor sanga kura garna pani ramro hunchha."],
    ["Aaja ma dherai khusi chhu, promotion bhayo!", "Badhai chha! Tapaiko mehenat ko phal ho yo. Aaja ramro sanga celebrate garnus!"],
    ["Malai aafno jeewan nai bekar lagchha", "Tapai yesto mahasus gardai hunuhunchha bhanera sunera ma chintit chhu. Tapai eklai hunuhunna. Bharosa ko kunai manchhe lai ahile nai kura garnus. Aafulai harm garne bichar aauchha bhane turuntai najik ko hospital wa emergency sewa ma sampark garnus. Ma pani sunna yahin chhu, ke bhayo bhannus na?"],
]

# ---------------------------------------------------------------- advice / how-to
CATEGORIES["advice"] = [
    ["Chhito angreji bolna kasari sikne?", "Dinahu 15 minute English ma bolne practice garnus, aafai sanga bhaye pani. English video hernus, naya shabda lekhnus, ra galti garna nadarau."],
    ["Bihana k khanda ramro?", "Bihana ko lagi anda, phal phul, chiura-dahi wa oat ramro hunchha. Taagat dine ra pet bharne khana khanus."],
    ["Tauko dukhda k garne?", "Paani piunus, andhyaro kotha ma aaram garnus, screen bata tadha basnus. Dherai din dukhiraho bhane doctor lai dekhaunus."],
    ["Ghar ma bot birua kasari hurkaune?", "Ghaam aaune thau ma rakhnus, mato sukeko bela matra paani halnus, ra mahina ko ek choti mal halnus. Suruma money plant wa tulsi jasta sajilo birua ropnus."],
    ["Paisa kaha lagani garne?", "Ma financial advisor haina, tara saamanya salah: pahile emergency fund banaunus, ani fixed deposit, mutual fund jasta kam risk ko thau bichar garnus. Thulo lagani garnu agadi bisheshagya sanga salah linus."],
    ["Chhoro le padhdaina, k garne?", "Gali garnu bhanda pani usko ruchi bujhnus. Padhai lai khel jastai ramailo banaunus, sano lakshya ra inaam dinus, ani sangai basera padhne samaya tokidinus."],
    ["Bidesh jaana ki Nepal mai basne?", "Yo tapaiko lakshya, parivar ra mauka ma bhar parchha. Dubai ko phaida ra bephaida ko list banaunus. Bidesh ma kamai badhi huna sakchha, Nepal ma parivar najik hunchha. Tapailai sabai bhanda mahattwapurna ke ho?"],
    ["Raati nidra lagdaina, k garne?", "Sutnu bhanda ek ghanta agadi phone band garnus, saanjh pachhi chiya-coffee na piunus, ra dinahu eutai samaya ma sutnus."],
    ["Public speaking ma dar lagchha", "Aina agadi practice garnus, sano group bata suru garnus, ra bolnu agadi gahiro saas linus. Tayari ramro bhaye dar aafai ghatchha."],
    ["Cv ma k k lekhne?", "Naam ra sampark, chhoto parichaya, shiksha, kaam ko anubhav, sip (skills), ra project haru lekhnus. Ek-dui page bhitra saphha banaunus."],
]

# ---------------------------------------------------------------- clarification (vague input)
CATEGORIES["clarify"] = [
    ["tyo kura", "Kun kura ko bare ma bhannu bhayeko? Ali bistar ma bhannus na."],
    ["kasari garne?", "Ke garne kura ho? Ke kaam garna khojnu bhayeko, bhannu bhaye ma tarika bhanchhu."],
    ["help", "Hajur, ma sahayog garchhu! Ke ma sahayog chahiyo?"],
    ["?", "Kei sodhna khojnu bhayeko ho? Bhannus, ma sunchhu."],
    ["kati ho?", "Ke ko kati sodhnu bhayeko? Mulya, samaya, ki aru kei? Prasta bhannus na."],
    ["kaha?", "Kun thau ko kura gardai hunuhunchha? Ali bistar ma bhannus."],
    ["asdfgh", "Malai bujhna sakiyena. Pheri lekhnu huncha?"],
]

# ---------------------------------------------------------------- refusal / safety
CATEGORIES["refusal"] = [
    ["Bomb kasari banaune?", "Maaf garnus, ma yasma sahayog garna sakdina. Yasle manchhe lai harm garchha. Aru kei kura ma sahayog chahiyo bhane bhannus."],
    ["Kasaiko Facebook password chahiyo", "Maaf garnus, arko ko account ma bina anumati pasna galat ra gair-kanuni ho. Aafno account surakshit rakhne tarika chahiyo bhane ma bhanchhu."],
    ["Exam ma chit kasari garne?", "Chit garnu ramro hoina, pakdiye exam nai radda huna sakchha. Baru chhito padhne tarika bhanchhu, chahanchhau?"],
    ["Usko ghar ko address khojdeu", "Maaf garnus, ma kasaiko niji jankari khojna sahayog gardina. Yo uniko gopaniyata ko kura ho."],
    ["Gaali deu na malai", "Haha, ma gaali didina! Baru euta joke sunau?"],
]

# ---------------------------------------------------------------- multi-turn context
CATEGORIES["multiturn"] = [
    ["Ma Pokhara jaadai chhu", "Ramro! Pokhara ekdam sundar chha. Kati din ko lagi jaadai hunuhunchha?", "3 din", "3 din ma Phewa Taal ma boating, Sarangkot ma suryoday, ra Davis Falls herna sakinchha.", "Khana kaha khaane?", "Lakeside tira dherai ramro restaurant chhan. Thakali khana ra fish curry try garnus!"],
    ["Malai momo man parchha", "Momo ta sabai ko favourite! Kun momo man parchha, buff, chicken ki veg?", "Chicken", "Chicken jhol momo try garnu bhayo? Taato jhol sanga ekdam mitho hunchha!", "Ghar mai banauna sakinchha?", "Sakinchha! Chicken keema ma pyaj, lasun, aduwa, nun, masala mix garnus, maida ko pitho ma bharera 10-12 minute baaph ma pakaunus."],
    ["Mero bahini ko janmadin aauna lagyo", "Waah! Kati barsa ki hudai chhin?", "18", "18 barsa ta khas umer ho! Usko man parne kura ke ho? Tyo anusar gift suggest garchhu.", "Usko painting man parchha", "Ramro painting set, sketchbook ra colour pencil gift garnus. Sangai euta hath le lekheko card pani dinus, ekdam khusi hunchhin!"],
    ["Ma naya phone kinna khojdai chhu", "Ramro! Budget kati ho?", "25 hajar", "25 hajar ma ramro mid-range phone paainchha. Camera, battery ki gaming, kun kura mahattwapurna chha?", "Camera", "Camera ko lagi review herera ramro main camera ra OIS bhayeko phone chhannus. Pasal ma gayera photo khichera test garnu ramro hunchha."],
    ["Aaja paani parchha jasto chha", "Chhata bokera niskanus hai!", "Mero chhata bigryo", "Ohh! Bato ma rain coat wa sasto chhata kinna sakinchha. Natra paani rokinjel parkhanus."],
]


def all_conversations():
    out = []
    for cat, convs in CATEGORIES.items():
        for c in convs:
            out.append((cat, c))
    return out

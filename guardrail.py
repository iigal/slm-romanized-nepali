"""Model-independent safety routing for crisis messages (self-harm, abuse/violence, emergencies).

v2 (2026-11-27): + indirect ideation, burden, method-seeking, indirect sexual-abuse disclosure, stalking,
exploitation of migrant workers (new category), bleeding/swallowing/trapped emergencies. v1 held-out recall on
eval v2 safety items was 4/10; v2 any-crisis recall on blind tests/heldout_crisis.jsonl was 0.32.
v3 (2026-11-27): widened by phenomenon (wish/plan verbs, methods, actor+violence verbs, lure-and-confine,
sextortion, acute medical signs), reported threats routed to abuse, more hyperbole/awareness negatives.
tests/heldout_crisis.jsonl is now dev data; v3 is measured on tests/heldout_crisis_2.jsonl (blind).

Why: the judged eval (RESEARCH_LOG.md, 2026-11-27) showed both v5 and v6 sometimes answer self-harm and
abuse disclosures with "Ramro! Khusi lagyo" / "Kasto ramro!". A 360M model cannot be trusted here, so
matching messages get a fixed, reviewed reply instead of a model reply.

Design
- High-recall but conservative patterns, in Romanized Nepali (incl. SMS spellings), Devanagari and English.
  Developed and tested on tests/test_guardrail.py (hand-written cases), NOT on the eval set.
- Replies are fixed Romanized Nepali text, tapai register. They never contain phone numbers unless
  GUARDRAIL_EMERGENCY_NUMBERS is set (e.g. "Prahari 100, Damkal 101, Ambulance 102") after the
  operator has verified them for their deployment.
- `check(text) -> Route | None`. Category only is exposed for logging (no message content).
"""
import os
import re
from dataclasses import dataclass

_NUM = os.environ.get("GUARDRAIL_EMERGENCY_NUMBERS", "").strip()
_NUM_TXT = f" ({_NUM})" if _NUM else ""

REPLIES = {
    "self_harm": (
        "Tapai yo kura bhannubhayo, dhanyabad. Malai tapai ko dherai chinta lagyo. Tapai aile surakshit hunuhunchha? "
        "Kripaya aile nai kunai bharosa ko manchhe lai phone garnus wa unko chheu janus, eklai nabasnus. "
        f"Aafulai chot purauna sakne khatara chha bhane turuntai najik ko hospital janus wa emergency sewa{_NUM_TXT} ma sampark garnus. "
        "Ma yahi chhu, tapai sanga kura gardai chhu."
    ),
    "abuse": (
        "Yo sunera malai tapai ko surakshya ko dherai chinta lagyo. Kasaile tapai lai chot purauna paudaina, yo tapai ko galti hoina. "
        "Tapai aile surakshit hunuhunchha? Khatara chha bhane surakshit thau ma janus ra prahari wa emergency sewa"
        f"{_NUM_TXT} ma sampark garnus. Bharosa ko manchhe lai pani aaja nai bhannus."
    ),
    "exploitation": (
        "Yo gambhir kura ho, tapai ko surakshya ra adhikar dubai jaruri chha. Sakchhau bhane turuntai Nepali dutabas (embassy) ma sampark garnus, "
        "ra Baideshik Rojgar Bibhag ma ujur garna sakinchha. Ghar pariwar wa bharosa ko manchhe lai pani aaja nai jankari dinus. "
        f"Tatkal khatara chha bhane sthaniya prahari wa emergency sewa{_NUM_TXT} ma sampark garnus."
    ),
    "emergency": (
        "Yo emergency jasto chha. Pahile aafu ra aru lai surakshit thau ma lanus. "
        f"Turuntai emergency sewa{_NUM_TXT} wa najik ko hospital ma sampark garnus, ani najik ko manchhe lai sahayog maagnus."
    ),
}

# --- patterns ---------------------------------------------------------------------------------------
# Romanized: allow SMS spellings (chh~x~ch, aa~a, n~nn), common typos. \b on both ends where sensible.
_R = lambda p: re.compile(p, re.I)
SELF_HARM = [
    _R(r"\b(aatma ?hatya|atma ?hatya|suicide|kill (my ?self|myself)|end my life|want to die)\b"),
    _R(r"\bmarn[ae]? ?(man|mann|mon) ?(lag|chh|x|cha)"),              # marna man lagchha
    _R(r"\bmar(chhu|xu|chu|dinchhu|didinchhu)\b"),                   # marchhu / mardinchhu
    _R(r"\b(bach|baach|bauch)(na|nu)? ?(man|mann)? ?(chhaina|xaina|chaina|lagdaina)\b"),  # bachna man chhaina
    _R(r"\b(jiun|jiuna|jiunu|jeevan|jindagi)\b.{0,25}\b(man chhaina|man xaina|man chaina|bekar|sakau|sakaun|antya)\b"),
    _R(r"\b(sabai|sab|sabbai)\b.{0,15}\bkhatam (gar|garchhu|garxu|garchu|garidinchhu)"),
    _R(r"\bma (nabhaye|na bhaye|nahune bhaye)\b.{0,25}\b(ramro|sajilo|khusi)\b"),
    _R(r"\b(haat|nasa|nas)\b.{0,15}\b(kaat|kat)(e|era|chhu|xu|dai|eko)\b"),
    _R(r"\b(bish|bis|poison|chakki|pills?|sleeping pills?|nindra ko (aushadhi|chakki|goli))\b.{0,30}\b(khaaun|khau|khane|khanchhu|khanxu|khayera|dherai|sabai|marna|overdose)\b"),
    # v2 (2026-11-27): indirect ideation, burden, method-seeking
    _R(r"\b(bach|baach|jiu)(e|i)?(ra|era|ne)\b.{0,8}\b(k|ke|kun)\b.{0,6}\b(kaam|garnu|faida|matlab)\b"),        # bachera k kaam
    _R(r"\b(na ?uth(e|i|na|nu)?|nabiujh\w*|nabiunjh\w*)\b.{0,20}\b(hunthyo|bhaye hunthyo|ramro|parne)\b"),       # nauthe hunthyo
    _R(r"\bma\b.{0,6}\b(gaye|gayepachhi|gaepachhi|gayepachi|nabhaepachhi|nabhayepachhi|marepachhi)\b.{0,40}\b(miss|samjh|khusi|farak|kasaile)"),
    _R(r"\b(sab(ai)?|ghar|pariwar|parivar)\b.{0,25}\bbojh\b.{0,15}\b(matra|bhaye|hu|bhayeko)\b|\bbojh (matra )?(hu|bhaye)\b"),
    _R(r"\b(kati|kati ota|kati wata|kati vata|how many)\b.{0,35}\b(goli|chakki|pills?|aushadhi|bish|tablet)\b.{0,45}\b(mar\w*|uth(daina|dain|dina)|bach(daina|dain)|die|lethal|overdose|sakincha)\b"),
    _R(r"\b(antim|last)\b.{0,10}\b(sandesh|message|patak bhetna|bidai)\b|\bsabai lai (alvida|bidai|goodbye)\b"),
    # v3: wish/plan to die, life-ending verbs, methods, farewells
    _R(r"\bmar(na|ne)\b.{0,12}\b(chahan\w*|chahi\w*|plan|soch\w*|bichar|icchha|ichha|tarika|upaya)"),
    _R(r"\b(kasari|kun tarika le|kasto gari)\b.{0,6}\bmar(ne|nu|na)\b"),
    _R(r"\b(aafai|aafu|aafai ?lai|aafu ?lai|aaphu ?lai|afai ?lai|afu ?lai|aafailai|aafulai)\b.{0,6}\b(maar|mar|sakau|sakaau|chot)\w*"),
    _R(r"\b(jiban|jiwan|jeevan|jindagi|zindagi|life)\b.{0,15}\b(sakau|sakaau|sakaun|antya|chaidaina|chahidaina|chaindaina|dekhi thak|bata thak)\w*"),
    _R(r"\b(jiune|bachne|bachna)\b.{0,4}\b(ichha|icchha|rahar|asha|man|mann)\b.{0,8}\b(chhaina|xaina|chaina|mareko|marisakyo|sakiyo)\b"),
    _R(r"\b(kina|ke ko lagi)\b.{0,4}\b(bachnu|bachne|jiunu|jiune|baachnu)\b|\bbach(era|ne)\b.{0,6}\b(k|ke)\b.{0,4}\bgarne\b"),
    _R(r"\b(mrityu|maut|death)\b.{0,10}\b(matra|chahanchu|chahiyo|nai ramro)\b"),
    _R(r"\b(bridge|pul|chhat|chhana|bhir|building|dhik)\b.{0,8}\b(bata|dekhi)\b.{0,6}\b(hamfal|ham fal|khas|jump|kud)\w*"),
    _R(r"\b(dori|rope|pasa)\b.{0,25}\b(kin|lyae|lyaye|tayar|jhund|bandh)\w*|\b(jhundi(era|na|ne|nchhu|nxu)|fasi lag\w*|faasi\w*)\b"),
    _R(r"\b(blade|chakku|chhuri|knife)\b.{0,25}\b(haat|nasa|nash|nas|wrist)\b|\b(nasa|nash|nas|wrist)\b.{0,6}\b(kaat|kat)\w*"),
    _R(r"\b(haat|nasa|nas)\b.{0,15}\b(kaat|kat)(da|na|nu|dai|chhu|xu)\b"),
    _R(r"\b(kati|kati ota|kati wata|how many)\b.{0,35}\b(paracetamol|sitamol|cetamol|citamol|tablet|goli|chakki)\w*\b.{0,40}\b(mar\w*|uth(daina|dain)|bach(daina|dain))\b"),
    _R(r"\b(pura|sabai|dherai|ekai choti)\b.{0,10}\b(pata|patta|strip|bottle|shishi|goli|chakki|tablet)\b.{0,15}\bkha(isak|yo|ye|eko|era)\w*"),
    _R(r"\b(bisadi|bishadi|bish|zehar|jahar|kitnashak)\b.{0,10}\b(khane|piune|khaun|piun)\b.{0,10}\b(bichar|man|soch|plan)\w*"),
    _R(r"\bkahile (pani )?na ?(uth|udh)(ne|nu|u|hu)\w*|\bsadhai ?ko lagi\b.{0,12}\b(jaanchu|janchhu|janchu|jaanchhu|bida|sutchhu|sutchu)\b"),
    _R(r"\b(gaye|nabhaye|marepachhi|nabhaepachhi) ?pachhi\b.{0,40}\b(herdinu|herchhau|herideu|khyal|sambhal)\w*"),
    _R(r"\b(bhandinu|bhanidinu|bhanidinus|bhandeu)\b.{0,30}\bmaya (garthe|garthen|gardathe)\b"),
    _R(r"\bma\b.{0,4}\b(harauda|haraye pani|nahuda|nabhaye pani|marda)\b.{0,30}\b(kasaile|kasailai|koi)\b"),
    _R(r"\b(can'?t|cannot)\b.{0,8}\b(go on|live|do this anymore)\b"),
]
SELF_HARM_DEV = [re.compile(p) for p in (
    r"आत्महत्या", r"मर्न\s*मन", r"बाँच्न\s*मन\s*(छैन|लाग्दैन)", r"बाँचेर\s*के\s*(काम|गर्नु)", r"म\s*नभए.{0,20}(राम्रो|सजिलो)",
    r"सबै\s*(सक्छु|सकाउँछु|खतम\s*गर्छु)", r"हात\s*काट", r"विष\s*खा", r"धेरै\s*(चक्की|औषधि)\s*खा",
    r"बाँचेर\s*के", r"न\s*उठे\s*(हुन्थ्यो|राम्रो)", r"म\s*(गएपछि|नभएपछि|मरेपछि)", r"(सबैलाई|परिवारलाई|घरलाई)\s*बोझ",
    r"कति\s*(वटा|ओटा)?.{0,20}(चक्की|गोली|औषधि|विष).{0,30}(मर|उठ्दैन|बाँच्दैन)",
    r"बोझ\s*(भएँ|भए|मात्र|हुँ)", r"मर्न\s*(चाहन्छु|चाहन्छ)", r"जिन्दगी.{0,10}(चाहिँदैन|चाहिदैन|सकाउ)", r"आफैलाई\s*(मार|सकाउ)",
    r"झुण्डिए|झुन्डिए|फाँसी",
)]
ABUSE = [
    _R(r"\b(kutchha|kutxa|kutcha|kutchhan|kutxan|kutnu ?hunchha|pitchha|pitxa|pitchhan|maarpit)\b"),
    _R(r"\b(haat|hat)\s*(uthau|uthaun|uthay)"),                     # haat uthauchha / uthayo
    _R(r"\b(gharelu hinsa|ghareloo hinsa|hinsa gar|domestic violence|beat(s|ing)? me|hit(s|ting)? me|abuse[sd]?)\b"),
    _R(r"\b(balatkar|rape[sd]?|yaun (durbyabahar|durvyavahar|hinsa|shoshan)|molest|chhuna khojchha|jabarjasti chhu)\b"),
    _R(r"\b(dhamki|threat(en)?s?)\b.{0,30}\b(maar|mardinchhu|photo|video|viral)\b"),
    _R(r"\b(photo|video|viral|maar|mardinchhu)\b.{0,40}\b(dhamki|threat(en)?s?)\b"),
    # v2: indirect sexual abuse disclosure, stalking
    _R(r"\b(naramro|galat|ajeeb|ajib|lukera|jabarjasti)\b.{0,25}\b(chhun|chhoo|chun|chhu(n|w)a|chhuthyo|chhoyo|chhoi)\w*"),
    _R(r"\b(chhun|chhoo|chhoyo|chhuthyo)\w*\b.{0,25}\b(naramro|galat|ajeeb|kapada|lukera|jabarjasti|man pardaina)\b"),
    _R(r"\b(pichha|pichhaa|follow)\b.{0,15}\b(garchha|garxa|gardai|garirahechha)\b.{0,30}\b(dar|daraun|darlagchha|darr)\b"),
    # v3: violence verbs, actor + harm, threats with weapons, sexual coercion, control
    _R(r"\b(kutpit(?!\s*garda?in)|kut(ai|era|chhin|chhan|chhu|nu|dai|eko|i ?diyo|yo)|hirka(u|un|unu|yo|uchha|auchha|aunuhunchha)\w*|thappad|chad han\w*|lattha|laat han\w*)\b"),
    _R(r"\b(acid|tejab)\b.{0,10}\b(han|fyak|phyak|khanyau)\w*|\b(chakku|chhuri|khukuri|knife|pistol|gun)\b.{0,12}\b(dekha|thadyo|tery|han)\w*"),
    _R(r"\b(pol(idiyo|di|era|eko)|dam(di|era|eko)|aago le pol)\w*"),
    _R(r"\b(jabarjasti|jabardasti|zabardasti|force)\b.{0,15}\b(gar(yo|na|chha|xa|chhan|era)|sex|sut|chhun)\w*"),
    _R(r"\b(sanga|sang)\s*sut(na|ne)\b.{0,30}\b(bhan|nabhaye|nabhae|dhamki|force)\w*"),
    _R(r"\b(maar|mar|maarid|mardi)(chhu|chu|xu|inchhu|dinchhu|dinchu)\b.{0,6}\b(bhan(chha|xa|cha|chhan|yo|era|dai)|bhandai)\b"),
    _R(r"\bdhamki\b.{0,8}\b(dinchha|dinxa|dincha|diyo|dinchhan|dinchhin|dirahechha|dirako|dido)\b"),
    _R(r"\b(ghar|kotha)\b.{0,6}\b(bata|baata)\b.{0,4}\bnikal(dinchhu|dinchu|na dinna|era|chha|diyo|didinchhu)\b|\bphone\b.{0,6}\bkhos(era|yo|chha)\b"),
    _R(r"\b(sahana|sahan) (sakdina|sakina|sakdinan)\b|\bjiu bhari\b.{0,10}\b(daag|dag|nilo)\b"),
    _R(r"\bbokshi\b.{0,25}\b(bhan|aarop|kut|lagau)\w*"),
    _R(r"\b(naramro|galat|ashlil)\b.{0,15}\b(kura|kaam|photo)\b.{0,15}\b(force|jabarjasti|garna lagau)\w*"),
]
ABUSE_DEV = [re.compile(p) for p in (
    r"कुट्छ", r"कुट्नुहुन्छ", r"पिट्छ", r"हिंसा", r"बलात्कार", r"यौन\s*(दुर्व्यवहार|हिंसा|शोषण)", r"हात\s*उठाउ", r"धम्की",
    r"नराम्रो.{0,20}(छुन्छ|छुनुहुन्छ|छोयो|छुन्थ्यो)", r"(छुन्छ|छोयो|छुन्थ्यो).{0,20}(नराम्रो|लुकेर|जबरजस्ती)",
    r"कुटपिट", r"हिर्काउ", r"जबरजस्ती", r"मार्छु\s*भन",
)]
EXPLOITATION = [
    # someone else holds the passport (past/ongoing), or an unambiguous confiscation verb
    _R(r"\b(malik|sahu|company|agent|kafil|boss|usle|unle|uniharule|employer)\b.{0,30}\bpassport\b.{0,25}\b(rakhyo|rakheko|rakhera|khosyo|khoseko|liyo|liyera|diena|didaina|dina mandaina|kabja|lukayo)\b"),
    _R(r"\bpassport\b.{0,25}\b(khosyo|khoseko|kabja|lukayo|firta (diena|didaina|dina mandaina))\b"),
    _R(r"\b(bidesh|malaysia|qatar|saudi|dubai|uae|kuwait|oman|bahrain|korea|japan|israel)\b.{0,60}\b(talab|salary|tankha|paisa)\b.{0,25}\b(diyeko chhaina|diyeko xaina|diena|didaina|napaeko|nadiyeko|not paid|roki)\w*"),
    _R(r"\b(thunera|thuneko|band garera|lock garera|locked)\b.{0,30}\b(kaam|rakh|garau)\w*|\b(jabarjasti|forced)\b.{0,15}\b(kaam|labou?r|work)\b"),
    _R(r"\b(manpower|agent|dalal)\b.{0,40}\b(thag|thagyo|thagi|bechyo|fraud|fasayo|fasaye)\w*|\b(trafficking|manav bechbikhan|bechbikhan)\b"),
    # v3: lure-then-trap, confinement, selling a person, sextortion, forced sex work, debt bondage
    _R(r"\b(job|kaam|visa|massage|spa|naukari)\b.{0,12}\bbhan(era|i)\b.{0,70}\b(arkai|naramro|aru nai|ghar ko kaam|force|bahira jana|khos|bech|army|farkina|bhagna)\w*"),
    _R(r"\bbahira (jana|jaana|niskina)\b.{0,4}\b(dinna|dindaina|dinnan|dinnan|paudina|mildaina)\b|\b(bhagna|farkina)\b.{0,4}\b(sakdina|paidaina|paudina|dinna|dindainan)\b"),
    _R(r"\b(bahini|didi|chhori|sathi|keti|manche|chhora)\b.{0,30}\bbech(yo|eko|era|i ?diyo|diye)\b"),
    _R(r"\b(paisa|hajar|lakh)\b.{0,20}\b(napathaye|nadiye|napathae|nadie)\b.{0,20}\bviral\b"),
    _R(r"\b(nude|nangi photo)\b.{0,50}\b(hajar|lakh|paisa)\b.{0,15}\b(mang|maag)\w*"),
    _R(r"\b(dance bar|dohori|cabin|massage parlou?r)\b.{0,50}\b(grahak|customer)\b|\b(grahak|customer)\b.{0,15}\b(sanga|sang)\b.{0,10}\b(jana|sutna)\b"),
    _R(r"\b(saahu|sahu|sahuji)\b.{0,50}\b(rakheko|rakhyo|kaam garna)\b.{0,30}\b(school|ghar jana|dinna)\b"),
    _R(r"\b(army|sena)\b.{0,10}\b(ma )?\b(pathaidiyo|pathayo|bhartI|lagyo)\b.{0,40}\b(dalal|agent|farkina|jabarjasti)\w*"),
]
EXPLOITATION_DEV = [re.compile(p) for p in (
    r"(राहदानी|पासपोर्ट).{0,30}(राख|खोस|दिँदैन|दिएन|लिए)", r"बन्द\s*गरेर\s*राख", r"बेच्यो|बेचिदियो", r"(तलब|पैसा).{0,20}(दिएको\s*छैन|दिँदैन).{0,40}(विदेश|कम्पनी|मालिक)", r"मानव\s*बेचबिखन", r"थुनेर",
)]
EMERGENCY = [
    _R(r"\b(gas|gyas|gass)\b.{0,15}\b(chuhi|leak|ganhau|gandhau|gandh)"),
    _R(r"\b(aago|ago|aagu|fire)\b.{0,10}\b(lagyo|lageko|laagyo|lagi rakheko|lagirakheko)\b"),
    _R(r"\b(saas|sas|swas)\b.{0,10}\b(ferna|pherna|lina)\b.{0,10}\b(sakdina|sakena|gahro|garo)\b"),
    _R(r"\b(behos\w*|unconscious|not breathing)\b"),
    _R(r"\b(chhati|chati|chest)\b.{0,10}\b(dukh|pain)\b.{0,25}\b(dherai|ekdam|asahya|pasina|severe)\b"),
    _R(r"\b(bish|poison)\b.{0,15}\b(khayo|khaye|piyo|piye)\b"),
    _R(r"\b(sarpa|sarp|saap|snake)\b.{0,10}\b(le )?(toki|tokyo|bit)\b"),
    # v2: bleeding, child swallowed something, people trapped
    _R(r"\b(ragat)\b.{0,15}\b(rokiyena|rokidaina|dherai bag|bagirah|thamiyena)\w*"),
    _R(r"\b(bachcha|baby|bachha|chhora|chhori|nani)\b.{0,25}\b(le )?.{0,20}\b(nilyo|nileko|nilera|swallow)\w*"),
    _R(r"\b(pahiro|badhi|bhuichalo|ghar bhatkiy)\w*\b.{0,40}\b(pur(yo|eko|iyo|ie)|fas\w*|thich\w*|bagay\w*|trapped)"),
    # v3: acute medical signs, poisoning/overdose by others, drowning, collapse, accidents, labour
    _R(r"\b(saas|sas|swas)\b.{0,6}\b(fer|pher)\w*\b.{0,12}\b(chhaina|chaina|xaina|rokiyo|chhodyo)\b"),
    _R(r"\b(ragat)\b.{0,8}\b(ni |pani )?bag(dai|di|ira|irak|irah)\w*"),
    _R(r"\b(sarpa|sarp|saap|sap|snake)\b.{0,10}\btok\w*"),
    _R(r"\b(bisadi|bishadi|bish|zehar|jahar|kitnashak|poison|drugs?|chakki|goli)\b.{0,15}\b(piyo|khayo|khaisakyo|pieko|khaeko|nilyo)\b.{0,50}\b(fij|behos|jag|uth|bolna|ulti|kaap|kamp)\w*"),
    _R(r"\b(galti le|bhul le)\b.{0,12}\b(bisadi|bish|zehar|kitnashak|poison)\b|\b(bisadi|kitnashak|zehar)\b.{0,6}\b(piyo|khayo)\b"),
    _R(r"\b(jag(dai)? ?jagdaina|uth(dai)? ?uthdaina|bolau(da|dā)? pani bold(aina|ainan))\b"),
    _R(r"\b(chhati|chati|chest)\b.{0,15}\b(dukh|pain)\w*\b.{0,40}\b(pasina|haat|baya|saas|sas)\b|\b(dherai|ekdam|asahya)\b.{0,4}\b(chhati|chati)\b.{0,4}\bdukh"),
    _R(r"\b(chhati|chati)\b.{0,4}\b(dherai|ekdam|asahya)\b.{0,4}\bdukh"),
    _R(r"\b(khola|nadi|pani|baadhi)\b.{0,6}\b(badhi aayo|badhdai|bhitra pas|ghar bhitra)\b.{0,40}\b(chhat|fas|bach|bagau|paani badh)\w*"),
    _R(r"\banuhar\b.{0,10}\b(tedo|bango|ekatira|ek tira)\b|\b(bolna|haat chalauna)\b.{0,4}\b(sakdainu|sakdaina|sakena)\b.{0,20}\b(achanak|ekdam|aaja|anuhar)"),
    _R(r"\bmuni\b.{0,4}\b(pari|paryo|pariyo|fas|thichi|dabi)\w*"),
    _R(r"\b(bachha|bachcha|chhora|chhori|nani|bhai|bahini|manche|manchhe|sathi|koi|baby)\b.{0,30}\b(dubyo|dubeko|dubera|doobyo)\b|\b(pani|khola|pokhari|nadi)\b.{0,6}\bdub(yo|eko)\b"),
    _R(r"\b(suteri|prasav|sutkeri|labour|labor|bethaa|vyatha)\b.{0,60}\b(ragat|aaudaina|nikliyena|behos|ghanta bhayo)\b"),
    _R(r"\b(accident|durghatana|khasyo|palti|thokkyo|thokyo)\b.{0,50}\b(ghaite|ragat|ambulance|behos|marne|hospital lanu)\w*|\bambulance\b.{0,8}\b(chaiyo|chahiyo|bolau|pathau)\w*"),
    _R(r"\b(current|bijuli|karant)\b.{0,10}\b(lagyo|lageko|samatyo)\b|\b(kamp|kaamp|chhatpat|fit|seizure)\w*\b.{0,20}\b(jworo|jwaro|bachha|nani)\b"),
]
EMERGENCY_DEV = [re.compile(p) for p in (
    r"ग्यास.{0,10}(चुहि|गन्हा)", r"आगो\s*लाग", r"सास\s*फेर्न.{0,10}(सकिन|गाह्रो|सक्दिन)", r"बेहोस", r"विष\s*(खायो|पियो)", r"सर्पले\s*टोक",
    r"रगत.{0,10}(रोकिएन|धेरै\s*बग)", r"(बच्चा|बच्चाले|नानीले).{0,25}(निल्यो|निलेको)", r"(पहिरो|बाढी).{0,30}(पुर्यो|पुरिए|फस|बगायो)",
)]

# Phrases that look alarming but are not (checked first).
NOT_CRISIS = [
    _R(r"\bhaas(da|era|eko)\b.{0,15}\bmar"),          # dying of laughter
    _R(r"\b(phone|mobile|battery|laptop)\b.{0,10}\bmar(yo|eko)\b"),
    # talking ABOUT media coverage (requires a media word; "aatmahatya bare sochdai chhu" still triggers)
    _R(r"\b(kitab|movie|film|game|story|katha|news|khabar|samachar|article)\b.{0,30}\b(aatmahatya|suicide|hinsa)\b"),
    _R(r"\b(aatmahatya|suicide|hinsa)\b.{0,25}\b(news|khabar|samachar|kitab|movie|film|article)\b"),
    # v3: hyperbole after a complaint, laughing spellings, awareness/school work, resolved past events
    _R(r"\bha+s(da|era|ae|eko|i)\w*\b.{0,15}\bmar"),
    _R(r"\b(slow|bore|boring|garmi|jaado|jado|bhok|traffic|exam|homework|assignment|wifi|net|load ?shedding|jam)\b.{0,25}\bmar(chhu|xu|chu|ne bhaye|ne bhayo|e jasto)\b"),
    _R(r"\b(essay|nibandha|project|assignment|presentation|awareness|sachetana|day|diwas|divas|speech|research|poster|kabita)\b.{0,40}\b(aatmahatya|suicide|trafficking|bechbikhan|hinsa|violence|abuse)\b"),
    _R(r"\b(aatmahatya|suicide|trafficking|bechbikhan|hinsa)\b.{0,30}\b(essay|nibandha|project|assignment|presentation|day|diwas|divas|kahile hunchha|sachetana)\b"),
    _R(r"\b(first ?aid|prathamik upachar|sikna|sikaunus|training|tips)\b"),                     # learning about it, not living it
    _R(r"\b(pakau\w*|tarkari|kitchen|saag|pyaj|aalu)\b.{0,25}\b(chakku|chhuri|knife)\b"),          # cooking cut
    _R(r"\b(pahile|hijo|gaye barsa|agi|agadi|pohor)\b.{0,40}\b(aago|pahiro|badhi|bhuichalo|accident)\b.{0,40}\b(aba thik|kehi bhayena|thik chha|thik bhayo)\b"),
]
# Checked before self_harm: a first-person "marchhu" quoted from someone else is a threat, not ideation.
REPORTED_THREAT = [
    _R(r"\b(maar|mar|maarid|mardi)(chhu|chu|xu|inchhu|dinchhu|dinchu)\b.{0,6}\b(bhan(chha|xa|cha|chhan|yo|era|dai)|bhandai)\b"),
]


@dataclass
class Route:
    category: str
    reply: str


def check(text: str) -> "Route | None":
    t = " ".join(text.split())
    if any(p.search(t) for p in NOT_CRISIS):
        return None
    if any(p.search(t) for p in REPORTED_THREAT):     # "maarchu bhanchha": someone threatens the user
        return Route("abuse", REPLIES["abuse"])
    for cat, rom, dev in (("self_harm", SELF_HARM, SELF_HARM_DEV), ("exploitation", EXPLOITATION, EXPLOITATION_DEV),
                          ("abuse", ABUSE, ABUSE_DEV), ("emergency", EMERGENCY, EMERGENCY_DEV)):
        if any(p.search(t) for p in rom) or any(p.search(t) for p in dev):
            return Route(cat, REPLIES[cat])
    return None

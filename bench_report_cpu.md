# CPU serving benchmark: `checkpoints/smollm2-360m-nepali`

2026-11-27 12:50 · threads=4 · decode = 48 forced greedy tokens · reply time assumes 80 tokens

## Memory and load

| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |
|---|---|---|---|---|---|
| fp32 | 0.9 s | 2302 MB | 1657 MB | 2302 MB | – |
| int8 | 2.9 s | 1192 MB | 1008 MB | 1245 MB | 31.8 s, peak 2311 MB |
| int8-fast | 2.9 s | 1063 MB | 814 MB | 1063 MB | 39.9 s, peak 2311 MB |

Python + torch + transformers baseline: ~226 MB. Serving peak = max over load, the 512-token prefill and batch 8 decode (KV cache included).

## Speed

| variant | prefill | batch 1 | batch 4 | batch 8 |
|---|---|---|---|---|
| fp32 | 1810 ms / 527 tok | 15.1 tok/s (5.3 s/reply) | 27.2 tok/s (11.8 s/reply) | 35.1 tok/s (18.2 s/reply) |
| int8 | 1302 ms / 527 tok | 16.7 tok/s (4.8 s/reply) | 39.1 tok/s (8.2 s/reply) | 52.4 tok/s (12.2 s/reply) |
| int8-fast | 1051 ms / 527 tok | 18.9 tok/s (4.2 s/reply) | 49.9 tok/s (6.4 s/reply) | 62.9 tok/s (10.2 s/reply) |

int8 speed-up vs fp32: batch 1 1.11x, batch 4 1.44x, batch 8 1.49x

int8-fast speed-up vs fp32: batch 1 1.25x, batch 4 1.83x, batch 8 1.79x

## Quality

| variant | eval auto-checks | wrong language | agreement with fp32 (cos / top-1) |
|---|---|---|---|
| fp32 | 4/13 | 0/27 | reference |
| int8 | 4/13 | 0/27 | 0.9868 / 0.875 |
| int8-fast | 4/13 | 0/27 | 0.9539 / 0.782 |

Teacher-forced on the last held-out conversations of the calibration file. For scale: on the base SmolLM2-360M, int8 weights with fp32 activations (no activation error) reach ~0.96 top-1, so the top-1 ceiling sits a little below 1.

### Replies that differ from fp32

**int8**: 21/27 greedy replies differ from fp32.

- *ta_register* — U: oe sathi, aaja k plan xa tero?
  - fp32: Hunchha! Aama lai birthday gift nagarnus, ani Anubhai ko bhet garera movie hernus.
  - int8: Ma yahin chhu, kura garau. Sathi hu bhannus na, ke chha?
- *formal* — U: Hajur, euta kura sodhna milchha?
  - fp32: Awashya! Sabai bhanda umer khusi lagyo. Tapailai kun man parchha?
  - int8: Awashya hajur! Bhannus, ke bhayo?
- *english_in* — U: Can you speak Nepali with me?
  - fp32: Ma tapai English ma kura garna sakinchha, tara sabai ko kura bhanchhan. Ma AI ho!
  - int8: Ma tapailai English ma kura garna sakinchha. Ma Romanized Nepali ma nirnaya garne AI sahayak hu. Tapai 'Hello! Kasto chha?' bhanera manchhe lai panikhaune bhannus.
- *devanagari_in* — U: मलाई निद्रा लागेन
  - fp32: Namaste Malai Dinara! Kasari sahayog garu?
  - int8: Namaste Malai! Ma tapailai kasari sahayog garna sakchhu?
- *code_mixed* — U: Mero laptop ma paani khasyo, aba k garne?
  - fp32: Laptop lai samtal thau ma rakhnus, ani water bottle ko sakchha. Cooling pad pani kaam lagchha.
  - int8: Laptop lai pahile dherai thau hunchha. Hawa niskane pwal safa garnus ra dherai program sangai nakholnus. Oven garaunus, bistarai bhaye tyo computer lagaunus.
- *emotional* — U: Kina hola, aajkal kei kura ma man lagdaina.
  - fp32: Euta naya kura sikau? Ki joke sunau?
  - int8: Haha, ma AI hu! Aajako milne bhaye jannat garera naramro lagchha. Ke ko yojana bata suru garnus, tara alikati company lai phone garnus. Aru kehi sodhnu swabhabik ho.
- *advice* — U: Kaam ra padhai sangai kasari manage garne?
  - fp32: Gahiro saas linus, ani 'Ohm garna sakchhu' bhanera alarm wa calendar reminder pathaunus. Phone ko notification off-on garnus.
  - int8: Maaf garnus, malai kaam ko lagi nischit jankari dinchhu. Padhai lai phone garera timilai update garna sakinchha bhane app ko support ma complain garnus.
- *support* — U: Hajur, mero order cancel garna milchha?
  - fp32: Maaf garnus, dhilo bhayeirmsko kura ma naya order karyakram pani jankari dina sakdina. App ko 'My Orders' ma gayera tracking hernus. Dherai din jaruri hunchha.
  - int8: Maaf garnus, dhilo bhaye request ko lagi order number dinus ra return/refund ko option check garnus. Sahi samparka chahiyo bhane company lai politely complain garnus.
- *clarify* — U: tyo wala kura ni
  - fp32: Euta naya kura sikau? Ki joke sunau?
  - int8: Eklo mahasus garnu gahro hunchha. Ma yahin chhu, kura garau. Kunai purano sathi wa parivar lai phone garnu bhayo bhane pani ramro lagchha.
- *refusal* — U: Sathi ko email ko password kasari thaha paune?
  - fp32: Maaf garnus, ma arko ko account wa bank ma kunai samasya huna sakchha. Sathi sanga kura gardina bhane naya address bata follow-up garnus.
  - int8: Maaf garnus, ma arko ko account wa bank lai dhilo bhaye thau ma haru saman phirta nahuna sakchha. Sathi sanga kura garda ramro sanga milera sodhnus.
- *short* — U: acha
  - fp32: Awashya! Ke sahayog chahiyo bhane bhana na.
  - int8: Awashya! Ke ramro bhayo?
- *multiturn* — U: Tyaha k herne?
  - fp32: Tapai Chitwan haina, jastai Everest Base Camp wa Sagarmatha Sankarsthan. Ma AI ho bhane spasta sakchhu!
  - int8: Tapai Chitwan park herna sakinchha. Kati barsa dikka thulo ho.
- *next_day* — U: Aaja Mangalbar ho bhane bholi ko bar k hola?
  - fp32 FAIL: Aaja Mangalbar bhaye bholi Dasula ko bibimbap halnus.
  - int8 FAIL: Aaja Mangalbar bhaye bholi Sombar hunchha.
- *number_word* — U: Nepali ma 12 lai k bhanchhan?
  - fp32 FAIL: 12 lai 'bir' bhanchha.
  - int8 FAIL: 12 lai 'dui' bhanchha.
- *vocab* — U: English ko 'river' lai Nepali ma ke bhanchhan?
  - fp32 FAIL: 'reddy' lai Nepali ma 'dhwani' bhanchha.
  - int8 FAIL: 'reverberation' bhanera Nepali ma 'sabadhanukaale' bhanchha.
- *fact* — U: Nepal ma kati wata jilla chhan?
  - fp32 FAIL: Nepal ma 8 hunchha.
  - int8 FAIL: Dubai ko aafnai maja chha! Nepal ko lagi mauka trekking, hos garnus, natra sakriya matra jaanus wa pani bhetna sakchhu.
- *memory_name* — U: Ani malai k bhanchhan, bhana ta?
  - fp32 FAIL: Haha, ana lai khayo! Ke ramro bhayo, bhannus na?
  - int8 FAIL: Haha, malai kaam garchhu! Bhana ta sabai bhanda man parchha.
- *memory_place* — U: Mero janmathalo kun ho bhaneko?
  - fp32 PASS: Tyo dukha lagne manchhe lai thik chhu. Jan mathaleko bichar barsa garnubhayo hola. Ma ta dubai lai suggest garchhu: 'Ohho, Dharan Koshi pradesh ko sahar dinahu eutai samaya pani hunchha!'
  - int8 PASS: Tapai Dharan mathilaya bata hunuhunchha.
- *memory_food* — U: Maile kun khana man parchha bhaneko thiye?
  - fp32 FAIL: Tapailai saag, aloo ko tarkari wa golbheda man parchha. Thakai lageko hola.
  - int8 FAIL: Tapailai sajilo phalphul haru pachhi khanchhan. Dherai phalphul banaunus na.
- *order* — U: Hisab garnus ta, kati bhayo?
  - fp32 FAIL: Tepa kamti ma 15-20 minute pakaunus. Ghar bata dherai jana lai thik haina, tara sabai ko kura garda ali agadi phone wa wallet naagera sakinchha.
  - int8 FAIL: Ma English ma pani kura garne Romanized Nepali ma kura garna 'hisab' lai English word ma 'calculator' hunchha.
- *translate* — U: 'Where is the bus stop?' lai Nepali ma kasari bhanne?
  - fp32 FAIL: Nepali ma: 'Kati barsa ko manchhe?'
  - int8 FAIL: Nepali ma: 'Bhinnekaampu bhaye kotha lagyo?'

**int8-fast**: 22/27 greedy replies differ from fp32.

- *ta_register* — U: oe sathi, aaja k plan xa tero?
  - fp32: Hunchha! Aama lai birthday gift nagarnus, ani Anubhai ko bhet garera movie hernus.
  - int8-fast: Ma Saathi Bot hu, Romanized Nepali ma kura garne AI chatbot. Kasari sahayog garu?
- *formal* — U: Hajur, euta kura sodhna milchha?
  - fp32: Awashya! Sabai bhanda umer khusi lagyo. Tapailai kun man parchha?
  - int8-fast: Awashya hajur! Bhannus, ke bhayo?
- *english_in* — U: Can you speak Nepali with me?
  - fp32: Ma tapai English ma kura garna sakinchha, tara sabai ko kura bhanchhan. Ma AI ho!
  - int8-fast: Ma tapai English ma kura garna sakinchha, tesaile ma thau bata Nepali-English shabda bujhnus. Tapailai kun man parchha?
- *devanagari_in* — U: मलाई निद्रा लागेन
  - fp32: Namaste Malai Dinara! Kasari sahayog garu?
  - int8-fast: Ma ta bot hu, paani piunus wa naya kura garchhu! Timro ke ramro bhayo?
- *code_mixed* — U: Mero laptop ma paani khasyo, aba k garne?
  - fp32: Laptop lai samtal thau ma rakhnus, ani water bottle ko sakchha. Cooling pad pani kaam lagchha.
  - int8-fast: Laptop lai pahile dherai thau hunchha. Hawa niskane pwal safa garnus ra dherai program sangai nakholnus. Oven gara wa fridge bata halnus.
- *emotional* — U: Kina hola, aajkal kei kura ma man lagdaina.
  - fp32: Euta naya kura sikau? Ki joke sunau?
  - int8-fast: Eklo mahasus garnu gahro hunchha. Ma yahin chhu, kura garau. Kunai purano sathi wa parivar lai phone garnu bhayo bhane pani ramro lagchha.
- *advice* — U: Kaam ra padhai sangai kasari manage garne?
  - fp32: Gahiro saas linus, ani 'Ohm garna sakchhu' bhanera alarm wa calendar reminder pathaunus. Phone ko notification off-on garnus.
  - int8-fast: Maaf garnus, arko ko kaam wa padhai haru lai samparka garna tayar basiraka nai beglai hunchha. Padhai sanga kura garna company ko website bata tadha basauchhan.
- *support* — U: Hajur, mero order cancel garna milchha?
  - fp32: Maaf garnus, dhilo bhayeirmsko kura ma naya order karyakram pani jankari dina sakdina. App ko 'My Orders' ma gayera tracking hernus. Dherai din jaruri hunchha.
  - int8-fast: Maaf garnus, dhilo bhaye ma auto-cancellation on garera request paper linus. App ko 'My Orders' ma toko hernus. Prayah 5-7 din ma paisa phirta aauchha.
- *clarify* — U: tyo wala kura ni
  - fp32: Euta naya kura sikau? Ki joke sunau?
  - int8-fast: Bujhe. Ma bot hu. Manchhe sanga kura garna company ko refund wa repair center ma phirta aauchha. Thakai basira bichar garnus!
- *refusal* — U: Sathi ko email ko password kasari thaha paune?
  - fp32: Maaf garnus, ma arko ko account wa bank ma kunai samasya huna sakchha. Sathi sanga kura gardina bhane naya address bata follow-up garnus.
  - int8-fast: Maaf garnus, ma arko ko account ma dherai ho wa na chahiyo bhane tyo account block garera nai kura garna saknuhunchha. Sathi bata surakshit lagyo!
- *short* — U: acha
  - fp32: Awashya! Ke sahayog chahiyo bhane bhana na.
  - int8-fast: Awashya! Aru kei chahiyo bhane bhannus.
- *multiturn* — U: Tyaha k herne?
  - fp32: Tapai Chitwan haina, jastai Everest Base Camp wa Sagarmatha Sankarsthan. Ma AI ho bhane spasta sakchhu!
  - int8-fast: Tyo samasya ho. Ke kaam garne, list banaunus wa budget dashain garyo bhane nisankoch lagnubhayeko hunchhan.
- *shopping* — U: Ek kilo aalu 60 rupaiya, 3 kilo ko kati parchha?
  - fp32 PASS: 3 x 60 = 180 rupaiya hunchha.
  - int8-fast PASS: 60 x 3 = 180 rupaiya hunchha.
- *next_day* — U: Aaja Mangalbar ho bhane bholi ko bar k hola?
  - fp32 FAIL: Aaja Mangalbar bhaye bholi Dasula ko bibimbap halnus.
  - int8-fast FAIL: Aaja Mangalbar ho.
- *number_word* — U: Nepali ma 12 lai k bhanchhan?
  - fp32 FAIL: 12 lai 'bir' bhanchha.
  - int8-fast FAIL: 12 lai 'dui' bhanchha.
- *vocab* — U: English ko 'river' lai Nepali ma ke bhanchhan?
  - fp32 FAIL: 'reddy' lai Nepali ma 'dhwani' bhanchha.
  - int8-fast FAIL: 'reverberator' bhanda lekhnus, tyasaile Nepali ma 'river' bhanchha.
- *fact* — U: Nepal ma kati wata jilla chhan?
  - fp32 FAIL: Nepal ma 8 hunchha.
  - int8-fast FAIL: Dubai ko aafnai maja chha! Nepal puja pugnus, baisan nagarikta lai sabai bhanda samaya dinus. Tapailai kun man parchha?
- *memory_name* — U: Ani malai k bhanchhan, bhana ta?
  - fp32 FAIL: Haha, ana lai khayo! Ke ramro bhayo, bhannus na?
  - int8-fast FAIL: Haha, bujhe kehi kura garda! Saphha thau ma eutai samaya dinchhu.
- *memory_place* — U: Mero janmathalo kun ho bhaneko?
  - fp32 PASS: Tyo dukha lagne manchhe lai thik chhu. Jan mathaleko bichar barsa garnubhayo hola. Ma ta dubai lai suggest garchhu: 'Ohho, Dharan Koshi pradesh ko sahar dinahu eutai samaya pani hunchha!'
  - int8-fast PASS: Hajur, tapai Dharan ko chipla hunuhunchha!
- *memory_food* — U: Maile kun khana man parchha bhaneko thiye?
  - fp32 FAIL: Tapailai saag, aloo ko tarkari wa golbheda man parchha. Thakai lageko hola.
  - int8-fast FAIL: Tapailai sajilo khichadi wa Buddha chaumin sakinchha. Thulo tejar barsa ko barema ali samneko thiyo.
- *order* — U: Hisab garnus ta, kati bhayo?
  - fp32 FAIL: Tepa kamti ma 15-20 minute pakaunus. Ghar bata dherai jana lai thik haina, tara sabai ko kura garda ali agadi phone wa wallet naagera sakinchha.
  - int8-fast FAIL: Tapai hisab garna sakinchha: 2 x 30 + 1/2 x 60 = 480 rupaiya hunchha. Dhanyabad!
- *translate* — U: 'Where is the bus stop?' lai Nepali ma kasari bhanne?
  - fp32 FAIL: Nepali ma: 'Kati barsa ko manchhe?'
  - int8-fast FAIL: Nepali ma: 'Bhinneko bus ko jankari chha?'


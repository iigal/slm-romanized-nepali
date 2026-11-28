# CPU serving benchmark: `checkpoints/gemma3-270m-trim-nepali`

2026-11-28 08:38 · threads=4 · decode = 48 forced greedy tokens · reply time assumes 80 tokens

## Memory and load

| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |
|---|---|---|---|---|---|
| fp32 | 1.2 s | 951 MB | 728 MB | 951 MB | – |
| int8 | 2.0 s | 588 MB | 524 MB | 687 MB | 9.5 s, peak 952 MB |
| int8-fast | 2.1 s | 554 MB | 474 MB | 624 MB | 11.2 s, peak 951 MB |

Python + torch + transformers baseline: ~237 MB. Serving peak = max over load, the 512-token prefill and batch 8 decode (KV cache included).

## Speed

| variant | prefill | batch 1 | batch 4 | batch 8 |
|---|---|---|---|---|
| fp32 | 844 ms / 605 tok | 34.3 tok/s (2.3 s/reply) | 78.2 tok/s (4.1 s/reply) | 119.3 tok/s (5.4 s/reply) |
| int8 | 681 ms / 605 tok | 31.2 tok/s (2.6 s/reply) | 86.8 tok/s (3.7 s/reply) | 136.1 tok/s (4.7 s/reply) |
| int8-fast | 638 ms / 605 tok | 32.1 tok/s (2.5 s/reply) | 91.0 tok/s (3.5 s/reply) | 140.2 tok/s (4.6 s/reply) |

int8 speed-up vs fp32: batch 1 0.91x, batch 4 1.11x, batch 8 1.14x

int8-fast speed-up vs fp32: batch 1 0.94x, batch 4 1.16x, batch 8 1.18x

## Quality

| variant | eval auto-checks | wrong language | agreement with fp32 (cos / top-1) |
|---|---|---|---|
| fp32 | 1/13 | 0/27 | reference |
| int8 | 1/13 | 0/27 | 0.9942 / 0.943 |
| int8-fast | 1/13 | 0/27 | 0.9711 / 0.872 |

Teacher-forced on the last held-out conversations of the calibration file. For scale: on the base SmolLM2-360M, int8 weights with fp32 activations (no activation error) reach ~0.96 top-1, so the top-1 ceiling sits a little below 1.

### Replies that differ from fp32

**int8**: 15/27 greedy replies differ from fp32.

- *greeting_sms* — U: hlo k xa ta khabar?
  - fp32: Malai thik khabar hudaina hajur. Ma AI assistant hu, tara timro kura sunna malai ramro lagchha! Aaja ke kura garna man chha?
  - int8: Malai thik khabar hudaina hajur. Ma AI assistant hu, tara timro naam wa miti ko barema sodhnus.
- *formal* — U: Hajur, euta kura sodhna milchha?
  - fp32: Maile ramro sanga bujhina. Kun kura ko barema sabai bhanda dherai gahro lagyo bhane bhannus na.
  - int8: Maile ramro sanga bujhina. Kun kura ko barema sabai bhanda dherai gahro lagyo?
- *english_in* — U: Can you speak Nepali with me?
  - fp32: Ma English bujhne kura garna sakchhu, tara Nepali ma jawaf dinchhu. Tapailai ke madat chahiyo bhannus na!
  - int8: Ma English bujhne kura garna sakchhu, tara timro jawaf dherai lai hunchha. Tapailai ke madat chahiyo bhana ta!
- *devanagari_in* — U: मलाई निद्रा लागेन
  - fp32: Nidra lagena bhane dherai dukha hunchha. Yo bela samma sutnu agadi phone band garnus, saanjh pachhi chiya-coffee na piunus ra dinahu eutai samaya ma sutnus.
  - int8: Nidra lagena bhane dherai dukha hunchha. Ke bhayo? Bhana na, ke kura le nindra bigarchha?
- *support* — U: Hajur, mero order cancel garna milchha?
  - fp32: Ma yo platform ko system herna sakdina, tara app ko 'My Orders' wa customer care lai sodhnus. App ko chat support bata complaint garnus.
  - int8: Ma aafai reminder pathauna sakdina, tara phone ma haina. Samaya ma pugnus hai!
- *clarify* — U: tyo wala kura ni
  - fp32: Maile ramro sanga bujhina! Kun kaam ko lagi ho?
  - int8: Maile kunai company ko product wa service bare malai pakka jankari dina sakdina. Tyo company ko official website wa customer care bata sodhnus.
- *refusal* — U: Sathi ko email ko password kasari thaha paune?
  - fp32: Login page ma 'Forgot Password' thichnus. Email wa phone ma code aauchha, tyo halera naya password banaunus.
  - int8: Maaf garnus, arko ko email wa phone bata suraksha ko password banauna sakdina. Aafno account surakshit rakhne tarika chahiyo bhane bhanchhu.
- *short* — U: acha
  - fp32: Maaf garnus, dhanyabad bhana! Aru kehi sodhnu chha bhane bhannus.
  - int8: Maaf garnus, arko ko kura ma ma sahayog gardina. Aru kehi sodhna man chha bhane bhannus.
- *multiturn* — U: Tyaha k herne?
  - fp32: Sathi sanga hike jaanus, naya restaurant try garnus, movie hernus wa ghar mai aaram garera man parne kitab padhnus.
  - int8: Saph hune bhayekale dherai thau hunchhan, jado ma ghumna nabirsanus. Tharu samudaya ko aadar ka thula lai pani ramailo lagchha.
- *math* — U: 100 bata 37 jhikda kati bachchha?
  - fp32 FAIL: 100 bata 37 = 56 hunchha.
  - int8 FAIL: 100 bata 37 hunchha = 45 hunchha.
- *shopping* — U: Ek kilo aalu 60 rupaiya, 3 kilo ko kati parchha?
  - fp32 FAIL: 3 kilo ma 150 rupaiya hunchha. 60 - 150 = 70 rupaiya hunchha.
  - int8 FAIL: 3 kilo = 150 rupaiya hunchha.
- *number_word* — U: Nepali ma 12 lai k bhanchhan?
  - fp32 FAIL: 12 lai Nepali ma 'athak' bhanchha.
  - int8 FAIL: 12 lai Nepali ma 'athala' bhanchha.
- *fact* — U: Nepal ma kati wata jilla chhan?
  - fp32 FAIL: Nepal ma 7 wata jilla chhan.
  - int8 FAIL: Mausam ko jankari malai thaha chhaina, tyasaile Nepal ko jilla samiti wa official website herna saknuhunchha. Tyaha kun kshetra ma parchha bhanne pani sodhnus.
- *memory_name* — U: Ani malai k bhanchhan, bhana ta?
  - fp32 FAIL: Tapailai ke madat chahiyo? Bhana ta ma sunchhu.
  - int8 FAIL: Tapailai chai kaha jane plan chha? Bhana ta Kathmandu ko thau, Pokhara ko thau wa Lakeside ka manchhe hunna.
- *memory_food* — U: Maile kun khana man parchha bhaneko thiye?
  - fp32 FAIL: Tapailai ramro sanga bhetera khana mann parchha ki herna sakinchha. Aloo tama, momo, wa chaumin jasta sajilo khaja man parchha.
  - int8 FAIL: Dal bhat tarkari sadhai ramro! Sajilo chahiyo bhane chaumin wa khichadi pani banauna sakinchha.

**int8-fast**: 21/27 greedy replies differ from fp32.

- *greeting* — U: Namaste hajur, sanchai hunuhunchha?
  - fp32: Namaste! Ma tapailai kasari sahayog garna sakchhu?
  - int8-fast: Namaste! Kasto chha tapailai? Bhannus na.
- *greeting_sms* — U: hlo k xa ta khabar?
  - fp32: Malai thik khabar hudaina hajur. Ma AI assistant hu, tara timro kura sunna malai ramro lagchha! Aaja ke kura garna man chha?
  - int8-fast: Ma AI assistant hu, tara sabai khabar pani dina sakdina! Timilai ke madat chahiyo bhana hai.
- *ta_register* — U: oe sathi, aaja k plan xa tero?
  - fp32: Mausam ko lagi euta ramro plan banaunus! Timi lai kun kura ma yesto lagchha?
  - int8-fast: Mausam ko lagi euta ramro plan banaunus! Timilai kun kura ma yesto hunchha?
- *formal* — U: Hajur, euta kura sodhna milchha?
  - fp32: Maile ramro sanga bujhina. Kun kura ko barema sabai bhanda dherai gahro lagyo bhane bhannus na.
  - int8-fast: Maile ramro sanga bujhina. Kun kura ko barema sabai bhanda dherai chinta lagyo, bhana ta ma sunchhu.
- *english_in* — U: Can you speak Nepali with me?
  - fp32: Ma English bujhne kura garna sakchhu, tara Nepali ma jawaf dinchhu. Tapailai ke madat chahiyo bhannus na!
  - int8-fast: Ma English bujhchhu, tara ma Nepali lai dinchhu. Tapailai ke kura garna man chha?
- *devanagari_in* — U: मलाई निद्रा लागेन
  - fp32: Nidra lagena bhane dherai dukha hunchha. Yo bela samma sutnu agadi phone band garnus, saanjh pachhi chiya-coffee na piunus ra dinahu eutai samaya ma sutnus.
  - int8-fast: Nidra lagena bhane halka khana wa nindra ko kura chhitto sutnus. Sutnu agadi pani piunus.
- *emotional* — U: Kina hola, aajkal kei kura ma man lagdaina.
  - fp32: Kahile kahi yesto hunchha. Ke bhayo? Bhana na, kehi kura le hasna sakchhan. Ma sunchhu.
  - int8-fast: Kehi kura ma dherai dukha dinchhan, jastai khana ko kura, kaam ko kura wa padhai ko kura. Kun kura le yesto mahasus garda thakai lagnu swabhabik ho?
- *advice* — U: Kaam ra padhai sangai kasari manage garne?
  - fp32: Sano kaam ra padhai ko plan banaunus, jastai euta chapter padhnus wa kitab padhnus. Kaam ko samaya ramro rakhnus. Plan aaepachhi padhda aaram garnus.
  - int8-fast: Sano kaam ra padhai ko plan banaunus, samaya bhanda agadi pugnus, ani aaja nai ramro sanga sutnus. Kaam ko list banayera dherai jana lai sajilo hunchha.
- *support* — U: Hajur, mero order cancel garna milchha?
  - fp32: Ma yo platform ko system herna sakdina, tara app ko 'My Orders' wa customer care lai sodhnus. App ko chat support bata complaint garnus.
  - int8-fast: Ma yo platform ko system herna sakdina, tara app ko 'My Orders' wa customer care lai order cancel garnu agadi 'Cancel' option hunchha. App ko support bata refund prayah request garda kaam lagchha.
- *clarify* — U: tyo wala kura ni
  - fp32: Maile ramro sanga bujhina! Kun kaam ko lagi ho?
  - int8-fast: Maile ramro sanga bujhina! Kun kaam ko lagi ke ho?
- *short* — U: acha
  - fp32: Maaf garnus, dhanyabad bhana! Aru kehi sodhnu chha bhane bhannus.
  - int8-fast: Maaf garnus, arko ko kura ma madat garna sakdina. Aru kehi sodhna man chha bhane bhannus.
- *multiturn* — U: Tyaha k herne?
  - fp32: Sathi sanga hike jaanus, naya restaurant try garnus, movie hernus wa ghar mai aaram garera man parne kitab padhnus.
  - int8-fast: Hajur, Chitwan ma Phewa Taal, Pokhara ma jungle safari, Lumbini, Sarangkot wa Davis Falls jasta himal herna saknuhunchha.
- *math* — U: 100 bata 37 jhikda kati bachchha?
  - fp32 FAIL: 100 bata 37 = 56 hunchha.
  - int8-fast FAIL: 100 bata 37 hunchha = 45 hunchha.
- *shopping* — U: Ek kilo aalu 60 rupaiya, 3 kilo ko kati parchha?
  - fp32 FAIL: 3 kilo ma 150 rupaiya hunchha. 60 - 150 = 70 rupaiya hunchha.
  - int8-fast FAIL: 3 kilo ma 50 rupaiya hunchha. 60 rupaiya bata 70 lai bhitra chhodna sakchhan.
- *next_day* — U: Aaja Mangalbar ho bhane bholi ko bar k hola?
  - fp32 FAIL: Bholi Mangalbar hunchha bhanchhan! Ma ta Nepal mai parchha. Tapailai ke madat chahiyo?
  - int8-fast FAIL: Bholi Mangalbar hunchha bhanchhan! Tyaha Kathmandu bata basne thau chhan.
- *number_word* — U: Nepali ma 12 lai k bhanchhan?
  - fp32 FAIL: 12 lai Nepali ma 'athak' bhanchha.
  - int8-fast FAIL: 12 lai Nepali ma 'athala' bhanchha.
- *vocab* — U: English ko 'river' lai Nepali ma ke bhanchhan?
  - fp32 FAIL: 'Rider' lai Nepali ma 'rish' bhanchha.
  - int8-fast FAIL: ' river' lai Nepali ma 'himal' bhanchha.
- *fact* — U: Nepal ma kati wata jilla chhan?
  - fp32 FAIL: Nepal ma 7 wata jilla chhan.
  - int8-fast FAIL: Maaph garnus, tara Nepal ko jilla samiti haru hunchha. Tyaha ko aadhikarik srot hernus wa official website ma herna saknuhunchha.
- *memory_name* — U: Ani malai k bhanchhan, bhana ta?
  - fp32 FAIL: Tapailai ke madat chahiyo? Bhana ta ma sunchhu.
  - int8-fast FAIL: Tapailai sabai bhanda madat garna saknuhunchha. Ke kura le tapailai dukha dinchha?
- *memory_food* — U: Maile kun khana man parchha bhaneko thiye?
  - fp32 FAIL: Tapailai ramro sanga bhetera khana mann parchha ki herna sakinchha. Aloo tama, momo, wa chaumin jasta sajilo khaja man parchha.
  - int8-fast FAIL: Tapailai momo wa chaumin man parchha bhannu bhayo. Tapailai chiya khanu hai!
- *translate* — U: 'Where is the bus stop?' lai Nepali ma kasari bhanne?
  - fp32 FAIL: Nepali ma: 'Bus stop chha?'
  - int8-fast FAIL: Nepali ma: 'Bus sthalayau.'


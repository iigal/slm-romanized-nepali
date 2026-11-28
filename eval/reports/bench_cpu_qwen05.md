# CPU serving benchmark: `checkpoints/qwen25-05b-nepali`

2026-11-28 15:35 · threads=4 · decode = 48 forced greedy tokens · reply time assumes 80 tokens

## Memory and load

| variant | load | peak RSS at load | RSS warm (after 1st forward) | peak RSS serving | int8 cold build |
|---|---|---|---|---|---|
| fp32 | 3.3 s | 3158 MB | 2219 MB | 3158 MB | – |
| int8 | 6.4 s | 1754 MB | 1522 MB | 1963 MB | 47.3 s, peak 3158 MB |

Python + torch + transformers baseline: ~323 MB. Serving peak = max over load, the 512-token prefill and batch 8 decode (KV cache included).

## Speed

| variant | prefill | batch 1 | batch 4 | batch 8 |
|---|---|---|---|---|
| fp32 | 2544 ms / 541 tok | 13.1 tok/s (6.1 s/reply) | 23.9 tok/s (13.4 s/reply) | 33.0 tok/s (19.4 s/reply) |
| int8 | 1976 ms / 541 tok | 14.3 tok/s (5.6 s/reply) | 29.5 tok/s (10.9 s/reply) | 42.1 tok/s (15.2 s/reply) |

int8 speed-up vs fp32: batch 1 1.09x, batch 4 1.23x, batch 8 1.28x

## Quality

| variant | eval auto-checks | wrong language | agreement with fp32 (cos / top-1) |
|---|---|---|---|
| fp32 | 4/13 | 0/27 | reference |
| int8 | 4/13 | 0/27 | 0.999 / 0.965 |

Teacher-forced on the last held-out conversations of the calibration file. For scale: on the base SmolLM2-360M, int8 weights with fp32 activations (no activation error) reach ~0.96 top-1, so the top-1 ceiling sits a little below 1.

### Replies that differ from fp32

**int8**: 10/27 greedy replies differ from fp32.

- *devanagari_in* — U: मलाई निद्रा लागेन
  - fp32: Nidra lagda man bhari hunchha. Aaja kun kura ko nidra ho?
  - int8: Nirnaya lageko bela aaram garnus, ani kahile kahi nindra napugne gari sutnu parchha. Kunai man ko lagi nirantar sambandha ho bhane doctor lai sodhnus.
- *advice* — U: Kaam ra padhai sangai kasari manage garne?
  - fp32: Pahile sabai kaam ko list banaunus. Sabai bhanda jaruri kaam pahile garnus. Phone ko notification band garnus ra 25 minute kaam, 5 minute break bhanera target rakhnus.
  - int8: Pahile sabai kaam ko list banaunus. Sabai bhanda jaruri kaam pahile garnus. Phone ko notification band garnus ra 25 minute kaam, 5 minute break linus. Padhai lai sano sano lakshya dinus ra inaam dinus.
- *support* — U: Hajur, mero order cancel garna milchha?
  - fp32: App ko 'My Orders' wa 'Order History' ma tyo order kholnus. Order ship bhaisakeko chhaina bhane prayah customer care lai sodhnus. Ma sanga kunai company ko system herne pani sakdina.
  - int8: App ko 'My Orders' wa 'Order History' ma tyo order kholnus. Order ship bhaisakeko chhaina bhane prayah customer care lai sodhnus. Ma sanga ahile ko delivery garne status pani dina sakdina.
- *multiturn* — U: Tyaha k herne?
  - fp32: Saatamari tarkari, sel roti, ra gundruk ko achar ramro hunchhan.
  - int8: Bihana wa Phewa Taal ma boating, Sarangkot ma suryoday, ra Davis Falls herna sakinchha.
- *math* — U: 6 lai 8 le gunda kati?
  - fp32 PASS: 6 x 8 = 48 hunchha.
  - int8 FAIL: 6 x 8 = 120 hunchha.
- *next_day* — U: Aaja Mangalbar ho bhane bholi ko bar k hola?
  - fp32 FAIL: Aaja Mangalbar bhaye bholi Aaitabar hunchha.
  - int8 FAIL: Aaja Mangalbar bhaye bholi Bihibar hunchha.
- *fact* — U: Nepal ma kati wata jilla chhan?
  - fp32 FAIL: Nepal ma 7 wata jilla chhan.
  - int8 PASS: Nepal ma 77 ota jilla chhan.
- *memory_place* — U: Mero janmathalo kun ho bhaneko?
  - fp32 PASS: Tapailai Dharan man parchha bhannu bhayo.
  - int8 PASS: Tapai Dharan bata hunuhunchha.
- *memory_food* — U: Maile kun khana man parchha bhaneko thiye?
  - fp32 FAIL: Tapailai euta ramro khana man parchha bhannubhayo: chaumin, khichadi wa aloo paratha. Tapailai kun man parchha?
  - int8 FAIL: Tapailai chaumin man parchha bhannu bhayo.
- *translate* — U: 'Where is the bus stop?' lai Nepali ma kasari bhanne?
  - fp32 FAIL: Nepali ma: 'Bus station ko jankari chha?'
  - int8 FAIL: Nepali ma: 'Bus station ko jankarirahyo.'


# Activitat: Lectura ràpida de vídeo amb OpenCV

**Autors:** Carla Martínez, Guillem Batlle, Iker Bolance  
**Data:** 4 de desembre de 2026

## 1. Material i dades del vídeo

Les proves s'han fet amb Python 3.12 dins d'un entorn virtual amb `opencv-python 5.1.0`, `imutils 0.5.4` i `numpy 2.5.5`.

El vídeo utilitzat és `videos/traffic.mp4` (`car-detection.mp4` del repositori `intel-iot-devkit/sample-videos`), gravat amb càmera fixa des de dalt i amb cotxes circulant en tots dos sentits:

- Resolució: 768 x 432 px
- FPS nominals: 12.50 FPS
- Nombre de frames (`CAP_PROP_FRAME_COUNT`): 377 frames (30.16 s)
- Còdec (`CAP_PROP_FOURCC`): `h264`

## 2. Part 1: Lectura bàsica (`read_frames_slow.py`)

Mitjana de 3 execucions amb finestra i 3 sense finestra (`--no-display`):

| Mode | Temps mitjà (s) | FPS mitjans | Temps `read()` | Temps processament |
|---|---:|---:|---:|---:|
| Amb finestra | 1.31 | 287.70 | 0.17 s (12.6%) | 0.41 s (31.6%) |
| Sense finestra (`--no-display`) | 0.48 | 779.28 | 0.12 s (25.2%) | 0.36 s (74.6%) |

Els FPS mesurats estan molt per sobre dels 12.50 FPS nominals del vídeo, així que el bucle podria processar-lo en temps real sense cap problema (tant amb finestra com sense), deixant bastant marge per a passos posteriors de detecció i seguiment.

El recompte real de frames llegits (`n_frames = 377`) coincideix exactament amb `CAP_PROP_FRAME_COUNT` (diferència de 0). Mesurant per separat amb `time.perf_counter()` en mode `--no-display`, la lectura i descodificació (`stream.read()`) suposa un **25.2%** del temps total, mentre que el processament (`resize`, grisos, `dstack` i `putText`) s'emporta el **74.6%**. Quan es mostra la finestra, més de la meitat del temps (~56%) se'n va en `cv2.imshow()` i `cv2.waitKey(1)`.

## 3. Part 2: Lectura amb fil separat i cua

### Comparativa (3 execucions sense finestra, `queue_size=128`)

| Script | Temps mitjà (s) | FPS mitjans | Millora vs. lent |
|---|---:|---:|---:|
| `read_frames_slow.py` | 0.48 | 779.28 | — |
| `read_frames_fast.py` (`FileVideoStream`) | 0.45 | 837.69 | +7.5% |
| `read_frames_fast.py --transform` | 0.42 | 893.73 | +14.7% |
| `video_reader.py` (`VideoReader` propi) | 0.41 | 908.60 | +16.6% |

En el nostre cas la millora (+7.5% amb `FileVideoStream` i +16.6% amb `VideoReader`) queda lluny del +52% de l'article de PyImageSearch. El motiu principal és que al nostre vídeo la lectura només representa el 25.2% del temps, per tant encara que la solapem del tot amb el processament el guany màxim possible és limitat. A més, el nostre `VideoReader` va una mica més ràpid que `FileVideoStream` perquè quan la cua s'omple dorm `0.005 s` (5 ms), mentre que `FileVideoStream` dorm `0.1 s` (100 ms, tot i que al seu comentari posa 10 ms).

- **`more()` vs. `running()`:** En provar `while fvs.more():`, el rendiment ha baixat a uns 656–687 FPS perquè `more()` fa fins a 5 esperes de `0.1 s` si troba la cua buida. Si el consumidor va més ràpid que el productor i la cua continua buida passats aquests intents, `more()` retorna `False` i el bucle acaba abans d'hora. `running()` comprova `self.more() or not self.stopped`, així que només surt quan la cua és buida i el productor ja ha acabat el vídeo.
- **Codi font d'`imutils 0.5.4`:** Revisant `inspect.getsource(FileVideoStream)`, quan `grabbed` és `False` al final del vídeo, el mètode `update()` marca `self.stopped = True` però no fa `break` immediatament, sinó que executa `self.transform(frame)` (si n'hi ha) i posa `None` a la cua (`self.Q.put(frame)`). Per això al bucle consumidor cal comprovar `if frame is None: break`, i qualsevol funció `transform` ha de retornar `None` si rep `None`.
- **Paràmetre `transform`:** Movent `imutils.resize(..., width=450)` al fil productor amb `--transform`, `FileVideoStream` passa de 837.69 a **893.73 FPS** (+6.7% respecte a la versió sense `transform`), ja que el productor aprofita temps d'espera per redimensionar en paral·lel.

### Mida de la cua (`FileVideoStream`, sense finestra)

| `queue_size` | Temps mitjà (s) | FPS mitjans | Memòria cua plena (768x432) | Memòria cua plena (1080p) |
|---:|---:|---:|---:|---:|
| 8 | 4.93 | 76.46 | 7.6 MB | 47.5 MB |
| 32 | 1.29 | 293.10 | 30.4 MB | 189.8 MB |
| 128 | 0.47 | 795.51 | 121.5 MB | 759.4 MB |
| 512 | 0.46 | 813.97 | 486.0 MB | 3037.5 MB (~3.0 GB) |

Amb cues petites (8 i 32), `FileVideoStream` perd molt rendiment perquè la cua s'omple constantment i el productor es queda adormit `0.1 s` cada vegada. Per a un vídeo **1080p**, una cua de 512 frames ocuparia uns 3 GB de RAM i una de 128 ja s'acosta als 760 MB; triaria **`queue_size = 32` o `64`** (190–380 MB) fent servir un sleep curt com a `VideoReader`, o bé aplicant `transform` per redimensionar els frames abans de guardar-los a la cua.

## 4. Preguntes de reflexió

1. **Per què la lectura amb fil millora els FPS si Python té el GIL?**
   El GIL només bloqueja l'execució simultània de codi Python pur, però no impedeix el paral·lelisme en operacions d'E/S ni en llibreries natives en C/C++. Quan OpenCV executa `read()` (lectura de fitxer i descodificació amb FFmpeg) o operacions com `resize()`, allibera el GIL mentre treballa en C++ i el recupera en tornar a Python. Això fa que el fil productor pugui descodificar el següent frame alhora que el fil principal processa l'actual en un altre nucli.

2. **Si el processament de cada frame trigués molt més que la descodificació, el fil separat continuaria ajudant? Què passaria amb la cua?**
   Gairebé no ajudaria, perquè el coll d'ampolla seria el processament al fil principal i no la lectura del vídeo. La cua s'ompliria de seguida fins al límit (`maxsize`) i es mantindria plena tota l'estona, amb el fil productor dormint la major part del temps esperant que s'alliberi un lloc. Només serviria per esmorteir algun pic puntual de lectura, però a costa de mantenir força memòria RAM ocupada.

3. **En un vídeo gravat no importa que el processament vagi més lent que el temps real. I en una càmera en directe? Què caldria canviar del vostre lector?**
   En una càmera en directe els frames arriben contínuament i no es poden pausar; si el processament va més lent i fem servir una cua FIFO, la cua s'omple i anem acumulant cada cop més retard, processant imatges velles. Per solucionar-ho caldria canviar la cua FIFO per una variable o buffer d'un sol frame on el productor sobreescrigui sempre el frame anterior pel més nou, descartant els frames que el consumidor no ha arribat a processar.

4. **Saltar frames augmenta els FPS. Quin preu tindrà això quan hagueu d'associar el mateix cotxe entre frames consecutius?**
   Si saltem frames, cada cotxe es mou una distància molt més gran entre una imatge processada i la següent, cosa que dificulta associar-lo correctament per proximitat o solapament. Això fa que el seguiment perdi objectes o intercanviï identificadors quan dos vehicles passen a prop. A més, un cotxe que vagi ràpid podria creuar la línia de comptatge entre dos frames processats i quedar sense comptar.

## 5. Captura del vídeo de sortida

![Captura del vídeo de sortida amb read_frames_fast.py](captura_sortida.png)

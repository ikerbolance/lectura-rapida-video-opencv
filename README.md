# Lectura ràpida de vídeo amb OpenCV

**Autors:** Carla Martínez, Guillem Batlle, Iker Bolance

Scripts de la pràctica de lectura de vídeo amb `cv2.VideoCapture`, mesura de FPS i lectura asíncrona amb fil productor i cua (`threading.Thread`, `queue.Queue` i `imutils.video.FileVideoStream`).

## Fitxers

- `read_frames_slow.py`: lectura bàsica en un sol fil (Part 1).
- `video_reader.py`: classe pròpia `VideoReader` amb fil i cua (Part 2a).
- `read_frames_fast.py`: lectura amb `FileVideoStream` d'`imutils` (Part 2b).
- `videos/traffic.mp4`: vídeo de trànsit utilitzat a les proves (`768x432`, `12.50 FPS`, `377` frames, `30.16 s`, `h264`).
- `informe.md` / `informe.docx`: informe amb les taules de FPS, respostes a les preguntes i captura de sortida (`captura_sortida.png`).

## Instal·lació

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install opencv-python imutils numpy
```

## Execució

Lectura lenta (Part 1):

```bash
python read_frames_slow.py -v videos/traffic.mp4
python read_frames_slow.py -v videos/traffic.mp4 --no-display
```

Lectura amb la classe pròpia `VideoReader` (Part 2a):

```bash
python video_reader.py -v videos/traffic.mp4 --no-display
```

Lectura amb `FileVideoStream` (Part 2b):

```bash
python read_frames_fast.py -v videos/traffic.mp4 --no-display
python read_frames_fast.py -v videos/traffic.mp4 --no-display -q 32
python read_frames_fast.py -v videos/traffic.mp4 --no-display --transform
```

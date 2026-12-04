import argparse
import time
import cv2
import imutils
import numpy as np
from imutils.video import FPS

ap = argparse.ArgumentParser()
ap.add_argument("-v", "--video", required=True, help="camí al vídeo")
ap.add_argument("--no-display", action="store_true", help="no mostrar finestra")
args = ap.parse_args()

stream = cv2.VideoCapture(args.video)
total_frames_meta = int(stream.get(cv2.CAP_PROP_FRAME_COUNT))

fps = FPS().start()
n_frames = 0
t_read = 0.0
t_proc = 0.0

while True:
    t0 = time.perf_counter()
    grabbed, frame = stream.read()
    t1 = time.perf_counter()

    if not grabbed:
        break

    t_read += t1 - t0

    t2 = time.perf_counter()
    frame = imutils.resize(frame, width=450)
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame = np.dstack([frame, frame, frame])
    cv2.putText(
        frame,
        "Metode lent",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
    )
    t_proc += time.perf_counter() - t2

    if not args.no_display:
        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    n_frames += 1
    fps.update()

fps.stop()
elapsed = fps.elapsed()
print(f"[INFO] frames: {n_frames} (metadades: {total_frames_meta})")
print(f"[INFO] temps: {elapsed:.2f} s")
print(f"[INFO] FPS:   {fps.fps():.2f}")
print(f"[INFO] read:  {t_read:.2f} s ({t_read / elapsed * 100:.1f}%)")
print(f"[INFO] proc:  {t_proc:.2f} s ({t_proc / elapsed * 100:.1f}%)")

stream.release()
cv2.destroyAllWindows()

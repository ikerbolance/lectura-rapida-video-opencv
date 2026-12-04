import argparse
import time
import cv2
import imutils
import numpy as np
from imutils.video import FPS, FileVideoStream


def resize_frame(frame):
    if frame is None:
        return None
    return imutils.resize(frame, width=450)


ap = argparse.ArgumentParser()
ap.add_argument("-v", "--video", required=True, help="camí al vídeo")
ap.add_argument("--no-display", action="store_true", help="no mostrar finestra")
ap.add_argument("-q", "--queue-size", type=int, default=128, help="mida de la cua")
ap.add_argument("--transform", action="store_true", help="fer el resize dins del fil productor")
args = ap.parse_args()

transform_fn = resize_frame if args.transform else None
fvs = FileVideoStream(args.video, transform=transform_fn, queue_size=args.queue_size).start()
time.sleep(1.0)  # deixa que la cua s'ompli

fps = FPS().start()
n_frames = 0

while fvs.running():
    frame = fvs.read()
    if frame is None:
        break

    if not args.transform:
        frame = imutils.resize(frame, width=450)

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame = np.dstack([frame, frame, frame])
    cv2.putText(
        frame,
        f"Mida cua: {fvs.Q.qsize()}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
    )

    if not args.no_display:
        cv2.imshow("Frame", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    n_frames += 1
    fps.update()

fps.stop()
print(f"[INFO] frames: {n_frames}")
print(f"[INFO] temps: {fps.elapsed():.2f} s")
print(f"[INFO] FPS:   {fps.fps():.2f}")

fvs.stop()
cv2.destroyAllWindows()

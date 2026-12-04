import argparse
import queue
import threading
import time
import cv2
import imutils
import numpy as np
from imutils.video import FPS


class VideoReader:
    def __init__(self, path, queue_size=128):
        self.stream = cv2.VideoCapture(path)
        self.stopped = False
        self.Q = queue.Queue(maxsize=queue_size)
        self.thread = threading.Thread(target=self._update, daemon=True)

    def start(self):
        self.thread.start()
        return self

    def _update(self):
        while not self.stopped:
            if not self.Q.full():
                grabbed, frame = self.stream.read()
                if not grabbed:
                    self.stopped = True
                    self.Q.put(None)  # sentinella de final de vídeo
                    break
                self.Q.put(frame)
            else:
                time.sleep(0.005)

    def read(self):
        return self.Q.get()

    def running(self):
        return not self.Q.empty() or not self.stopped

    def stop(self):
        self.stopped = True
        self.thread.join()
        self.stream.release()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", "--video", required=True, help="camí al vídeo")
    ap.add_argument("--no-display", action="store_true", help="no mostrar finestra")
    ap.add_argument("-q", "--queue-size", type=int, default=128, help="mida de la cua")
    args = ap.parse_args()

    reader = VideoReader(args.video, queue_size=args.queue_size).start()
    time.sleep(1.0)

    fps = FPS().start()
    n_frames = 0

    while reader.running():
        frame = reader.read()
        if frame is None:
            break

        frame = imutils.resize(frame, width=450)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame = np.dstack([frame, frame, frame])
        cv2.putText(
            frame,
            f"Mida cua: {reader.Q.qsize()}",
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

    reader.stop()
    cv2.destroyAllWindows()

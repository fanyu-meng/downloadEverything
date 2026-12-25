import json
import sys

import cv2
import numpy as np

Y0, Y1, X0, X1 = 790, 945, 150, 1770
STEP = 0.2


def score(frame):
    band = frame[Y0:Y1, X0:X1]
    hsv = cv2.cvtColor(band, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] >= 245) & (hsv[..., 1] <= 25)).astype(np.uint8)
    dark = (hsv[..., 2] < 200).astype(np.uint8)
    near_dark = cv2.dilate(dark, np.ones((7, 7), np.uint8))
    return int((white & near_dark).sum())


def main(video, out):
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    every = max(1, round(fps * STEP))
    scores, i = [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % every == 0:
            _, frame = cap.retrieve()
            scores.append((i / fps, score(frame)))
        i += 1
    json.dump(scores, open(out, "w"))
    print(f"{len(scores)} samples")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

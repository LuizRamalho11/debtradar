"""Gera uma miniaula sem áudio, com três transições conhecidas."""
from pathlib import Path
import cv2
import numpy as np

SCENES = [
    ((58, 35, 22), (255, 255, 255), "TECHNICAL DEBT", ["A shortcut today can increase", "the cost of future changes."]),
    ((240, 245, 251), (58, 35, 22), "EXAMPLE: DUPLICATION", ["Two copies of the same rule.", "One change now requires two edits."]),
    ((93, 68, 30), (255, 255, 255), "PRIORITIZATION", ["How often does this code change?", "What is the cost of keeping the debt?"]),
    ((240, 245, 251), (58, 35, 22), "REPAYMENT", ["Extract the shared rule.", "Cover the behavior with a test."]),
]

destination = Path(__file__).resolve().parent / "demo.avi"
writer = cv2.VideoWriter(str(destination), cv2.VideoWriter_fourcc(*"MJPG"), 12, (960, 540))
if not writer.isOpened():
    raise RuntimeError("Não foi possível criar o AVI.")
try:
    for number, (background, foreground, title, lines) in enumerate(SCENES, 1):
        frame = np.full((540, 960, 3), background, dtype=np.uint8)
        cv2.putText(frame, f"DEBTRADAR   /   {number:02d}", (64, 82), 0, .8, foreground, 2, cv2.LINE_AA)
        cv2.putText(frame, title, (64, 230), 0, 1.65, foreground, 3, cv2.LINE_AA)
        for offset, line in enumerate(lines):
            cv2.putText(frame, line, (64, 320 + offset * 50), 0, .85, foreground, 2, cv2.LINE_AA)
        for _ in range(72):
            writer.write(frame)
finally:
    writer.release()

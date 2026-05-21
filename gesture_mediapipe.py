import math
import cv2
import mediapipe as mp

from gesture_provider import GestureProvider

class MediaPipeGestureProvider(GestureProvider):

    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._hands = self._mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )
        self._cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

        self._states = [
            {"x": 0.25, "angle": 90.0, "fire": False},
            {"x": 0.75, "angle": 90.0, "fire": False},
        ]
        self._frame = None

    def update(self):
        ret, frame = self._cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand_lm in result.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand_lm, self._mp_hands.HAND_CONNECTIONS
                )

        self._frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        if not result.multi_hand_landmarks:
            return

        # x 위치 기준 정렬 — 작은 쪽이 P1(왼쪽), 큰 쪽이 P2(오른쪽)
        hands = sorted(
            result.multi_hand_landmarks,
            key=lambda h: h.landmark[0].x
        )

        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]

        for i, hand_lm in enumerate(hands[:2]):
            lm = hand_lm.landmark
            self._states[i]["x"] = lm[0].x
            fire = all(lm[t].y > lm[p].y + 0.02 for t, p in zip(tips, pips))
            self._states[i]["fire"] = fire
            if not fire:
                dx = lm[8].x - lm[5].x
                dy = lm[8].y - lm[5].y
                self._states[i]["angle"] = math.degrees(math.atan2(-dy, dx))

    def get_frame(self):
        return self._frame

    def get_gestures(self) -> list:
        return [dict(s) for s in self._states]

    def release(self):
        self._cap.release()
        cv2.destroyAllWindows()
        self._hands.close()

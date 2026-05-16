import math
import cv2
import mediapipe as mp

from gesture_provider import GestureProvider


class MediaPipeGestureProvider(GestureProvider):

    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._hands = self._mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )
        self._cap = cv2.VideoCapture(0)

        self._x = 0.5
        self._angle = 90.0
        self._fire = False

    def update(self):
        ret, frame = self._cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb)

        if not result.multi_hand_landmarks:
            return

        lm = result.multi_hand_landmarks[0].landmark

        # 손 x 위치 (손목 기준)
        self._x = lm[0].x

        # 조준 각도 — 검지 MCP(5) → TIP(8)
        dx = lm[8].x - lm[5].x
        dy = lm[8].y - lm[5].y
        self._angle = math.degrees(math.atan2(-dy, dx))

        # 주먹 판정 — 4개 손가락 끝이 PIP 관절보다 아래(y 큰 쪽)면 주먹
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        self._fire = all(lm[t].y > lm[p].y for t, p in zip(tips, pips))

    def get_gesture(self) -> dict:
        return {
            "x": self._x,
            "angle": self._angle,
            "fire": self._fire,
        }

    def release(self):
        self._cap.release()
        cv2.destroyAllWindows()
        self._hands.close()

import math
from collections import deque

import cv2
import mediapipe as mp

from gesture_provider import GestureProvider

_TIPS = [8, 12, 16, 20]
_PIPS = [6, 10, 14, 18]
_SMOOTH = 4   # 위치/각도 이동평균 윈도우
_FIRE_W = 6   # 주먹 판정 다수결 윈도우


class MediaPipeGestureProvider(GestureProvider):

    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._hands    = self._mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.75,
            min_tracking_confidence=0.65,
            model_complexity=1,
        )
        self._cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

        self._states = [
            {'x': 0.25, 'angle': 90.0, 'fire': False},
            {'x': 0.75, 'angle': 90.0, 'fire': False},
        ]
        self._frame = None

        # 스무딩 히스토리
        self._x_hist     = [deque([0.25], maxlen=_SMOOTH), deque([0.75], maxlen=_SMOOTH)]
        self._ang_hist   = [deque([90.0], maxlen=_SMOOTH), deque([90.0], maxlen=_SMOOTH)]
        self._fire_hist  = [deque([False] * _FIRE_W, maxlen=_FIRE_W),
                            deque([False] * _FIRE_W, maxlen=_FIRE_W)]

    def update(self):
        ret, frame = self._cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand_lm in result.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand_lm, self._mp_hands.HAND_CONNECTIONS
                )

        self._frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        if not result.multi_hand_landmarks:
            # 손이 안 보이면 fire 히스토리에 False 누적
            for i in range(2):
                self._fire_hist[i].append(False)
                self._states[i]['fire'] = False
            return

        # x 위치 기준 정렬 — 작은 쪽 P1(왼쪽), 큰 쪽 P2(오른쪽)
        hands = sorted(
            result.multi_hand_landmarks,
            key=lambda h: h.landmark[0].x,
        )

        for i, hand_lm in enumerate(hands[:2]):
            lm = hand_lm.landmark

            # --- 주먹 판정 ---
            # 네 손가락 끝이 PIP보다 아래면 접힌 것
            fingers_curled = all(
                lm[t].y > lm[p].y + 0.015
                for t, p in zip(_TIPS, _PIPS)
            )
            # 엄지: tip(4)가 IP(3)보다 손 안쪽에 있으면 접힌 것
            # (거울 반전 없이) x 기준 — 오른손은 4.x < 3.x, 왼손은 반대
            # 단순화: tip(4)와 MCP(5) 거리가 짧으면 접힌 것으로 간주
            thumb_near = (
                abs(lm[4].x - lm[5].x) + abs(lm[4].y - lm[5].y) < 0.12
            )
            raw_fire = fingers_curled and thumb_near

            self._fire_hist[i].append(raw_fire)
            # 다수결로 떨림 억제
            self._states[i]['fire'] = (
                sum(self._fire_hist[i]) > _FIRE_W // 2
            )

            # --- 위치 스무딩 ---
            self._x_hist[i].append(lm[0].x)
            self._states[i]['x'] = sum(self._x_hist[i]) / len(self._x_hist[i])

            # --- 각도 스무딩 ---
            # fire 히스토리에 신호가 하나라도 있으면 각도 동결
            # (검지 끝 대신 손목→검지MCP 벡터 사용 — 주먹 쥐어도 안정적)
            if sum(self._fire_hist[i]) == 0:
                dx = lm[5].x - lm[0].x
                dy = lm[5].y - lm[0].y
                raw_angle = math.degrees(math.atan2(-dy, dx))
                self._ang_hist[i].append(raw_angle)
                self._states[i]['angle'] = (
                    sum(self._ang_hist[i]) / len(self._ang_hist[i])
                )

        # 두 번째 손이 사라진 경우 fire 억제
        if len(hands) < 2:
            self._fire_hist[1].append(False)
            self._states[1]['fire'] = False

    def get_frame(self):
        return self._frame

    def get_gestures(self) -> list:
        return [dict(s) for s in self._states]

    def release(self):
        self._cap.release()
        cv2.destroyAllWindows()
        self._hands.close()

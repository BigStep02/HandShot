from abc import ABC, abstractmethod


class GestureProvider(ABC):
    """
    손 인식 모듈의 공통 인터페이스.
    gesture_mock.py (키보드) 또는 gesture_mediapipe.py (실제 손 인식) 로 구현.
    """

    @abstractmethod
    def update(self):
        """매 프레임 호출 — 내부 상태 갱신"""
        pass

    @abstractmethod
    def get_gestures(self) -> list:
        """
        Returns list of 2 gesture dicts (index 0 = P1 왼쪽, index 1 = P2 오른쪽):
            {
                "x":     float,  # 손 x 위치 (0.0 ~ 1.0)
                "angle": float,  # 조준 각도 (도, 우측=0, 위=90)
                "fire":  bool,   # True 이면 발사
            }
        """
        pass

    @abstractmethod
    def release(self):
        """웹캠 등 리소스 해제"""
        pass

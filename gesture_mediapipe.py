from gesture_provider import GestureProvider


class MediaPipeGestureProvider(GestureProvider):
    """
    주재웅 담당 — MediaPipe 기반 실제 손 인식 모듈.
    이 파일의 get_gesture() 반환 형식을 GestureProvider 인터페이스에 맞춰 구현할 것.
    """

    def __init__(self):
        # TODO: MediaPipe Hands, OpenCV 웹캠 초기화
        raise NotImplementedError("gesture_mediapipe.py 아직 구현 전")

    def update(self):
        # TODO: 웹캠 프레임 읽기 + 랜드마크 분석
        raise NotImplementedError

    def get_gesture(self) -> dict:
        # TODO: x, angle, fire 반환
        raise NotImplementedError

    def release(self):
        # TODO: cap.release(), cv2.destroyAllWindows()
        raise NotImplementedError

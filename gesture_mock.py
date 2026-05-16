import pygame
from gesture_provider import GestureProvider


class MockGestureProvider(GestureProvider):
    """
    키보드로 손 제스처를 흉내내는 개발용 Mock.
    실제 MediaPipe 모듈 완성 전까지 게임 로직 개발/테스트에 사용.

    조작법:
        A / D       — 캐릭터 좌우 이동
        방향키 ←/→  — 조준 각도 조절
        Space       — 발사
    """

    def __init__(self):
        self._x = 0.5
        self._angle = 90.0
        self._fire = False

    def update(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]:
            self._x = max(0.0, self._x - 0.01)
        if keys[pygame.K_d]:
            self._x = min(1.0, self._x + 0.01)

        if keys[pygame.K_LEFT]:
            self._angle = (self._angle + 3) % 360
        if keys[pygame.K_RIGHT]:
            self._angle = (self._angle - 3) % 360

        self._fire = bool(keys[pygame.K_SPACE])

    def get_gesture(self) -> dict:
        return {
            "x": self._x,
            "angle": self._angle,
            "fire": self._fire,
        }

    def release(self):
        pass

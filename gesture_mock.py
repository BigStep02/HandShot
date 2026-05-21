import pygame
from gesture_provider import GestureProvider

class MockGestureProvider(GestureProvider):
    """
    키보드로 두 플레이어의 손 제스처를 흉내내는 개발용 Mock.

    P1 (왼쪽):  A/D 이동 | ←/→ 각도 | Space 발사
    P2 (오른쪽): J/L 이동 | ↑/↓ 각도 | Enter 발사
    """

    def __init__(self):
        self._states = [
            {"x": 0.25, "angle": 90.0, "fire": False},
            {"x": 0.75, "angle": 90.0, "fire": False},
        ]

    def update(self):
        keys = pygame.key.get_pressed()

        s0 = self._states[0]
        if keys[pygame.K_a]:
            s0["x"] = max(0.0, s0["x"] - 0.01)
        if keys[pygame.K_d]:
            s0["x"] = min(1.0, s0["x"] + 0.01)
        if keys[pygame.K_LEFT]:
            s0["angle"] = (s0["angle"] + 3) % 360
        if keys[pygame.K_RIGHT]:
            s0["angle"] = (s0["angle"] - 3) % 360
        s0["fire"] = bool(keys[pygame.K_SPACE])

        s1 = self._states[1]
        if keys[pygame.K_j]:
            s1["x"] = max(0.0, s1["x"] - 0.01)
        if keys[pygame.K_l]:
            s1["x"] = min(1.0, s1["x"] + 0.01)
        if keys[pygame.K_UP]:
            s1["angle"] = (s1["angle"] + 3) % 360
        if keys[pygame.K_DOWN]:
            s1["angle"] = (s1["angle"] - 3) % 360
        s1["fire"] = bool(keys[pygame.K_RETURN])

    def get_gestures(self) -> list:
        return [dict(s) for s in self._states]

    def release(self):
        pass

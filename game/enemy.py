import math
import random
import pygame


class Enemy(pygame.sprite.Sprite):
    SIZE = 36
    BASE_SPEED = 1.5
    PALETTE = [
        (220,  60,  80),
        (200,  60, 220),
        (220, 110,  40),
        ( 60, 200, 220),
    ]

    def __init__(self, screen_w: int, level: int = 1):
        super().__init__()
        color = random.choice(self.PALETTE)
        self.image = self._build(color)
        self.rect = self.image.get_rect(
            midtop=(random.randint(self.SIZE, screen_w - self.SIZE), -self.SIZE)
        )
        self.speed = self.BASE_SPEED + (level - 1) * 0.45
        self._fy = float(self.rect.y)

    @classmethod
    def _build(cls, color):
        s = cls.SIZE
        surf = pygame.Surface((s, s), pygame.SRCALPHA)
        cx, cy = s // 2, s // 2
        r = s // 2 - 2

        pts = [
            (cx + r * math.cos(math.radians(60 * i - 90)),
             cy + r * math.sin(math.radians(60 * i - 90)))
            for i in range(6)
        ]

        dark = (color[0] // 4, color[1] // 4, color[2] // 4)
        pygame.draw.polygon(surf, dark, pts)
        pygame.draw.polygon(surf, color, pts, 2)

        glow = pygame.Surface((s, s), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 70), (cx, cy), r // 2)
        surf.blit(glow, (0, 0))
        pygame.draw.circle(surf, color, (cx, cy), 4)

        return surf

    def update(self):
        self._fy += self.speed
        self.rect.y = int(self._fy)

    @staticmethod
    def spawn_count(level: int) -> int:
        return 3 + (level - 1) * 2

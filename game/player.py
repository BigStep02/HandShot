import math
import pygame
from game.bullet import Bullet


class Player(pygame.sprite.Sprite):
    W, H = 44, 52
    FIRE_COOLDOWN = 15

    def __init__(self, screen_w: int, screen_h: int, init_x: float = 0.5):
        super().__init__()
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.image = self._build()
        self.rect = self.image.get_rect(midbottom=(int(screen_w * init_x), screen_h - 20))
        self.angle = 90.0
        self._cooldown = 0

    @classmethod
    def _build(cls):
        w, h = cls.W, cls.H
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        body = [
            (w // 2,          2),
            (w - 2,      h - 8),
            (w * 3 // 4, h - 20),
            (w // 2,     h - 6),
            (w // 4,     h - 20),
            (2,          h - 8),
        ]
        pygame.draw.polygon(surf, (40, 120, 200), body)
        pygame.draw.polygon(surf, (100, 190, 255), body, 2)

        cockpit = [
            (w // 2,      8),
            (w // 2 + 9,  h // 3),
            (w // 2 - 9,  h // 3),
        ]
        pygame.draw.polygon(surf, (170, 235, 255), cockpit)

        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        for r in range(4, 14, 2):
            alpha = max(0, 160 - r * 12)
            pygame.draw.circle(glow, (255, 140, 60, alpha), (w // 2, h - 8), r)
        surf.blit(glow, (0, 0))

        return surf

    def update(self, gesture: dict, bullet_group: pygame.sprite.Group):
        self.rect.centerx = int(gesture["x"] * self.screen_w)
        self.rect.centerx = max(self.W // 2, min(self.screen_w - self.W // 2, self.rect.centerx))
        self.angle = gesture["angle"]
        if self._cooldown > 0:
            self._cooldown -= 1
        if gesture["fire"] and self._cooldown == 0:
            bullet_group.add(Bullet(self.rect.centerx, self.rect.top, self.angle))
            self._cooldown = self.FIRE_COOLDOWN

    def draw_aim(self, surface: pygame.Surface):
        ox, oy = self.rect.centerx, self.rect.top
        rad = math.radians(self.angle)
        dx, dy = math.cos(rad), -math.sin(rad)
        pos = 0
        while pos < 80:
            end = min(pos + 10, 80)
            pygame.draw.line(
                surface, (255, 80, 80),
                (int(ox + dx * pos), int(oy + dy * pos)),
                (int(ox + dx * end), int(oy + dy * end)), 2,
            )
            pos += 16

import math
import pygame
from game.bullet import Bullet
from game.item import RAPID, MULTI, HEAL, DURATION

_STYLES = [
    {'body': (40, 120, 200), 'rim': (100, 190, 255), 'cockpit': (170, 235, 255), 'engine': (255, 140, 60)},
    {'body': (180, 70,  30), 'rim': (255, 160,  80), 'cockpit': (255, 220, 160), 'engine': ( 60, 220, 255)},
]


class Player(pygame.sprite.Sprite):
    W, H = 44, 52
    FIRE_COOLDOWN = 15

    def __init__(self, screen_w: int, screen_h: int, init_x: float = 0.5, player_id: int = 0):
        super().__init__()
        self.screen_w  = screen_w
        self.screen_h  = screen_h
        self.player_id = player_id
        self.image     = self._build(player_id)
        self.rect      = self.image.get_rect(midbottom=(int(screen_w * init_x), screen_h - 20))
        self.angle     = 90.0
        self._cooldown = 0
        self.rapid_timer = 0
        self.multi_timer = 0

    @classmethod
    def _build(cls, player_id: int = 0):
        st   = _STYLES[player_id % len(_STYLES)]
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
        pygame.draw.polygon(surf, st['body'], body)
        pygame.draw.polygon(surf, st['rim'],  body, 2)

        cockpit = [(w // 2, 8), (w // 2 + 9, h // 3), (w // 2 - 9, h // 3)]
        pygame.draw.polygon(surf, st['cockpit'], cockpit)

        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        ec   = st['engine']
        for r in range(4, 14, 2):
            alpha = max(0, 160 - r * 12)
            pygame.draw.circle(glow, (*ec, alpha), (w // 2, h - 8), r)
        surf.blit(glow, (0, 0))
        return surf

    def apply_item(self, kind: str) -> int:
        """아이템 효과 적용. HEAL은 HP 증가분(+20)을 반환, 나머지는 0."""
        if kind == RAPID:
            self.rapid_timer = DURATION
        elif kind == MULTI:
            self.multi_timer = DURATION
        elif kind == HEAL:
            return 20
        return 0

    @property
    def has_rapid(self) -> bool:
        return self.rapid_timer > 0

    @property
    def has_multi(self) -> bool:
        return self.multi_timer > 0

    def update(self, gesture: dict, bullet_group: pygame.sprite.Group):
        self.rect.centerx = int(gesture['x'] * self.screen_w)
        self.rect.centerx = max(
            self.W // 2,
            min(self.screen_w - self.W // 2, self.rect.centerx)
        )
        self.angle = gesture['angle']

        if self.rapid_timer > 0:
            self.rapid_timer -= 1
        if self.multi_timer > 0:
            self.multi_timer -= 1

        cooldown = self.FIRE_COOLDOWN // 2 if self.has_rapid else self.FIRE_COOLDOWN
        if self._cooldown > 0:
            self._cooldown -= 1
        if gesture['fire'] and self._cooldown == 0:
            if self.has_multi:
                for da in (-12, 0, 12):
                    bullet_group.add(Bullet(self.rect.centerx, self.rect.top, self.angle + da))
            else:
                bullet_group.add(Bullet(self.rect.centerx, self.rect.top, self.angle))
            self._cooldown = cooldown

    def draw_aim(self, surface: pygame.Surface):
        ox, oy = self.rect.centerx, self.rect.top
        rad    = math.radians(self.angle)
        dx, dy = math.cos(rad), -math.sin(rad)
        color  = _STYLES[self.player_id % len(_STYLES)]['rim']
        pos    = 0
        while pos < 80:
            end = min(pos + 10, 80)
            pygame.draw.line(
                surface, color,
                (int(ox + dx * pos), int(oy + dy * pos)),
                (int(ox + dx * end), int(oy + dy * end)), 2,
            )
            pos += 16

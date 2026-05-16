import math
import pygame
from game.bullet import Bullet


class Player(pygame.sprite.Sprite):
    WIDTH = 40
    HEIGHT = 60
    COLOR = (100, 180, 255)
    FIRE_COOLDOWN = 15  # 프레임 수

    def __init__(self, screen_w: int, screen_h: int):
        super().__init__()
        self.screen_w = screen_w
        self.screen_h = screen_h

        self.image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(self.image, self.COLOR, (0, 0, self.WIDTH, self.HEIGHT), border_radius=8)
        self.rect = self.image.get_rect(midbottom=(screen_w // 2, screen_h - 20))

        self.angle = 90.0
        self._cooldown = 0

    def update(self, gesture: dict, bullet_group: pygame.sprite.Group):
        # 좌우 이동
        self.rect.centerx = int(gesture["x"] * self.screen_w)
        self.rect.centerx = max(self.WIDTH // 2, min(self.screen_w - self.WIDTH // 2, self.rect.centerx))

        self.angle = gesture["angle"]

        # 발사 쿨다운
        if self._cooldown > 0:
            self._cooldown -= 1

        if gesture["fire"] and self._cooldown == 0:
            bullet = Bullet(self.rect.centerx, self.rect.top, self.angle)
            bullet_group.add(bullet)
            self._cooldown = self.FIRE_COOLDOWN

    def draw_aim(self, surface: pygame.Surface):
        """조준선 표시"""
        rad = math.radians(self.angle)
        length = 60
        end_x = self.rect.centerx + math.cos(rad) * length
        end_y = self.rect.top - math.sin(rad) * length
        pygame.draw.line(surface, (255, 80, 80), self.rect.center, (int(end_x), int(end_y)), 2)

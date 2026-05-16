import random
import pygame


class Enemy(pygame.sprite.Sprite):
    WIDTH = 40
    HEIGHT = 40
    COLOR = (220, 60, 60)
    BASE_SPEED = 1.5

    def __init__(self, screen_w: int, level: int = 1):
        super().__init__()
        self.image = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(self.image, self.COLOR, (0, 0, self.WIDTH, self.HEIGHT), border_radius=6)
        self.rect = self.image.get_rect(
            midtop=(random.randint(self.WIDTH, screen_w - self.WIDTH), -self.HEIGHT)
        )
        self.speed = self.BASE_SPEED + (level - 1) * 0.3

    def update(self):
        self.rect.y += self.speed

    @staticmethod
    def spawn_count(level: int) -> int:
        """레벨별 한 웨이브에 등장하는 적 수"""
        return 3 + (level - 1) * 2

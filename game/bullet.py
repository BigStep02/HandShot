import math
import pygame


class Bullet(pygame.sprite.Sprite):
    SPEED = 10
    COLOR = (255, 255, 0)
    RADIUS = 5

    def __init__(self, x: float, y: float, angle: float):
        super().__init__()
        rad = math.radians(angle)
        self.vx = math.cos(rad) * self.SPEED
        self.vy = -math.sin(rad) * self.SPEED

        self.image = pygame.Surface((self.RADIUS * 2, self.RADIUS * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.COLOR, (self.RADIUS, self.RADIUS), self.RADIUS)
        self.rect = self.image.get_rect(center=(x, y))

        self._x = float(x)
        self._y = float(y)

    def update(self):
        self._x += self.vx
        self._y += self.vy
        self.rect.center = (int(self._x), int(self._y))

        screen = pygame.display.get_surface()
        if not screen.get_rect().colliderect(self.rect):
            self.kill()

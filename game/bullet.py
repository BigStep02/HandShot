import math
import pygame


class Bullet(pygame.sprite.Sprite):
    SPEED = 12
    CORE_COLOR = (200, 240, 255)
    GLOW_COLOR = (80, 150, 255)

    def __init__(self, x: float, y: float, angle: float):
        super().__init__()
        rad = math.radians(angle)
        self.vx = math.cos(rad) * self.SPEED
        self.vy = -math.sin(rad) * self.SPEED

        size = 20
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        for r in range(9, 2, -1):
            alpha = int(200 * (r / 9) ** 2)
            pygame.draw.circle(self.image, (*self.GLOW_COLOR, alpha), (cx, cy), r)
        pygame.draw.circle(self.image, self.CORE_COLOR, (cx, cy), 3)

        self.rect = self.image.get_rect(center=(x, y))
        self._x, self._y = float(x), float(y)

    def update(self):
        self._x += self.vx
        self._y += self.vy
        self.rect.center = (int(self._x), int(self._y))
        if not pygame.display.get_surface().get_rect().colliderect(self.rect):
            self.kill()

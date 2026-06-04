import random
import pygame

RAPID = 'rapid'
MULTI = 'multi'
HEAL  = 'heal'

DURATION    = 300    # 5초 @ 60fps
DROP_CHANCE = 0.30

_COLORS = {RAPID: (255, 220, 50), MULTI: (60, 210, 255), HEAL: (60, 255, 110)}
_LABELS = {RAPID: 'R',            MULTI: 'M',            HEAL: 'H'}
_DESCS  = {RAPID: 'RAPID FIRE',   MULTI: 'MULTI SHOT',   HEAL: 'HEAL +20'}

_font_cache = None


def _font():
    global _font_cache
    if _font_cache is None:
        _font_cache = pygame.font.SysFont('Consolas', 11, bold=True)
    return _font_cache


class Item(pygame.sprite.Sprite):
    SIZE  = 22
    SPEED = 1.6

    def __init__(self, x: int, y: int, kind: str | None = None):
        super().__init__()
        self.kind  = kind or random.choice([RAPID, MULTI, HEAL])
        color      = _COLORS[self.kind]
        self.image = self._build(color, _LABELS[self.kind])
        self.rect  = self.image.get_rect(center=(x, y))
        self._fy   = float(y)

    @classmethod
    def _build(cls, color, label):
        s    = cls.SIZE
        surf = pygame.Surface((s, s), pygame.SRCALPHA)
        pts  = [(s // 2, 1), (s - 1, s // 2), (s // 2, s - 1), (1, s // 2)]
        dark = tuple(max(0, c // 3) for c in color)
        pygame.draw.polygon(surf, dark, pts)
        pygame.draw.polygon(surf, color, pts, 2)
        lbl = _font().render(label, True, color)
        surf.blit(lbl, lbl.get_rect(center=(s // 2, s // 2)))
        return surf

    def update(self):
        self._fy += self.SPEED
        self.rect.y = int(self._fy)
        if self.rect.top > pygame.display.get_surface().get_height():
            self.kill()

    @staticmethod
    def maybe_spawn(x: int, y: int) -> 'Item | None':
        if random.random() < DROP_CHANCE:
            return Item(x, y)
        return None

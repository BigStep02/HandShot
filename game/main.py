import sys
import math
import random
import pygame

sys.path.insert(0, ".")
from gesture_mediapipe import MediaPipeGestureProvider

from game.player import Player
from game.enemy import Enemy

WIDTH, HEIGHT = 800, 600
FPS = 60
ENEMY_SPAWN_INTERVAL_INIT = 90
ENEMY_SPAWN_INTERVAL_MIN = 16

BG_COLOR = (8, 8, 20)
TEXT_COLOR = (210, 225, 255)

class Star:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = float(random.randint(0, HEIGHT))
        self._randomize()

    def _randomize(self):
        self.speed = random.uniform(0.3, 1.4)
        self.bright = random.randint(120, 255)
        self.r = 1 if random.random() < 0.8 else 2

    def _respawn(self):
        self.x = random.uniform(0, WIDTH)
        self.y = -2.0
        self._randomize()

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self._respawn()

    def draw(self, surf):
        b = self.bright
        pygame.draw.circle(surf, (b, b, min(b + 30, 255)), (int(self.x), int(self.y)), self.r)

class Particle:
    def __init__(self, x, y, color):
        a = random.uniform(0, math.tau)
        s = random.uniform(2, 5)
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s
        self.life = random.randint(18, 32)
        self.max_life = self.life
        self.color = color
        self.sz = random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 1

    def draw(self, surf):
        t = self.life / self.max_life
        r = max(1, int(self.sz * t))
        c = tuple(int(ch * t) for ch in self.color)
        pygame.draw.circle(surf, c, (int(self.x), int(self.y)), r)

    @property
    def dead(self):
        return self.life <= 0


def _blit_cx(surf, text_surf, cx, y):
    surf.blit(text_surf, text_surf.get_rect(centerx=cx, top=y))


def draw_hud(surf, font, big_font, score, hp, level):
    # 점수 / 레벨 패널 (왼쪽 상단)
    panel = pygame.Surface((175, 58), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 20, 50, 160), (0, 0, 175, 58), border_radius=10)
    pygame.draw.rect(panel, (60, 130, 220, 120), (0, 0, 175, 58), 1, border_radius=10)
    surf.blit(panel, (8, 8))
    surf.blit(big_font.render(f"{score:06d}", True, (120, 220, 255)), (16, 12))
    surf.blit(font.render(f"LEVEL  {level}", True, (160, 200, 255)), (16, 40))

    # HP 바 (오른쪽 상단)
    bx, by, bw, bh = WIDTH - 175, 8, 165, 18
    hp_panel = pygame.Surface((bw + 10, bh + 28), pygame.SRCALPHA)
    pygame.draw.rect(hp_panel, (0, 20, 50, 160), (0, 0, bw + 10, bh + 28), border_radius=10)
    pygame.draw.rect(hp_panel, (60, 130, 220, 120), (0, 0, bw + 10, bh + 28), 1, border_radius=10)
    surf.blit(hp_panel, (bx - 5, by - 4))

    pygame.draw.rect(surf, (50, 12, 12), (bx, by + 4, bw, bh), border_radius=4)
    ratio = hp / 100
    if ratio > 0:
        hc = (50, 210, 80) if ratio > 0.5 else (230, 180, 40) if ratio > 0.25 else (220, 55, 55)
        pygame.draw.rect(surf, hc, (bx, by + 4, int(bw * ratio), bh), border_radius=4)
    surf.blit(font.render(f"HP  {hp}%", True, TEXT_COLOR), (bx, by + bh + 8))


def draw_game_over(surf, title_font, font, score, level):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    surf.blit(overlay, (0, 0))

    pw, ph = 420, 260
    px, py = (WIDTH - pw) // 2, (HEIGHT - ph) // 2
    panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
    pygame.draw.rect(panel, (5, 8, 28, 230), (0, 0, pw, ph), border_radius=18)
    pygame.draw.rect(panel, (90, 140, 255, 200), (0, 0, pw, ph), 2, border_radius=18)
    surf.blit(panel, (px, py))

    cx = WIDTH // 2
    _blit_cx(surf, title_font.render("GAME OVER", True, (255, 75, 75)), cx, py + 28)
    _blit_cx(surf, font.render(f"SCORE  {score:06d}", True, (120, 220, 255)), cx, py + 115)
    _blit_cx(surf, font.render(f"LEVEL  {level}", True, TEXT_COLOR), cx, py + 155)
    _blit_cx(surf, font.render("press ESC to quit", True, (90, 115, 160)), cx, py + 210)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("HandShot")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("Consolas", 22, bold=True)
    big_font = pygame.font.SysFont("Consolas", 30, bold=True)
    title_font = pygame.font.SysFont("Consolas", 52, bold=True)

    gesture = MediaPipeGestureProvider()
    player = Player(WIDTH, HEIGHT)
    player_group = pygame.sprite.GroupSingle(player)
    bullet_group = pygame.sprite.Group()
    enemy_group = pygame.sprite.Group()

    stars = [Star() for _ in range(130)]
    particles = []

    score = 0
    hp = 100
    level = 1
    kills = 0
    kills_to_next = 10
    spawn_timer = 0
    shake = 0
    game_over = False
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        if not game_over:
            gesture.update()
            player.update(gesture.get_gesture(), bullet_group)
            bullet_group.update()
            enemy_group.update()
            for s in stars:
                s.update()

            spawn_interval = max(ENEMY_SPAWN_INTERVAL_MIN, ENEMY_SPAWN_INTERVAL_INIT - (level - 1) * 7)
            spawn_count = 1 + (level - 1) // 4
            spawn_timer += 1
            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                for _ in range(spawn_count):
                    enemy_group.add(Enemy(WIDTH, level))

            hits = pygame.sprite.groupcollide(enemy_group, bullet_group, True, True)
            for e in hits:
                score += 10 * level
                kills += 1
                burst = [(255, 120, 60), (255, 200, 80), (255, 80, 100)]
                for _ in range(18):
                    particles.append(Particle(e.rect.centerx, e.rect.centery, random.choice(burst)))

            if kills >= kills_to_next:
                level += 1
                kills = 0
                kills_to_next += 5

            for e in list(enemy_group):
                if e.rect.top > HEIGHT:
                    e.kill()
                    hp -= 10
                    shake = 14

            for p in particles:
                p.update()
            particles = [p for p in particles if not p.dead]

            if hp <= 0:
                hp = 0
                game_over = True

        # 화면 흔들림 오프셋
        dx = random.randint(-4, 4) if shake > 0 else 0
        dy = random.randint(-4, 4) if shake > 0 else 0
        if shake > 0:
            shake -= 1

        game_surf = pygame.Surface((WIDTH, HEIGHT))
        game_surf.fill(BG_COLOR)
        for s in stars:
            s.draw(game_surf)
        enemy_group.draw(game_surf)
        bullet_group.draw(game_surf)
        player_group.draw(game_surf)
        player.draw_aim(game_surf)
        for p in particles:
            p.draw(game_surf)
        draw_hud(game_surf, font, big_font, score, hp, level)

        # 웹캠 오버레이 (우하단 160×120)
        if hasattr(gesture, "get_frame"):
            cam_frame = gesture.get_frame()
            if cam_frame is not None:
                cam_w, cam_h = 160, 120
                cam_surf = pygame.transform.scale(
                    pygame.surfarray.make_surface(cam_frame.swapaxes(0, 1)),
                    (cam_w, cam_h)
                )
                ox = WIDTH - cam_w - 8
                oy = HEIGHT - cam_h - 8
                pygame.draw.rect(game_surf, (60, 130, 220), (ox - 2, oy - 2, cam_w + 4, cam_h + 4), 2)
                game_surf.blit(cam_surf, (ox, oy))

        screen.blit(game_surf, (dx, dy))
        if game_over:
            draw_game_over(screen, title_font, font, score, level)

        pygame.display.flip()

    gesture.release()
    pygame.quit()
    print(f"Game Over — Score: {score}  Level: {level}")


if __name__ == "__main__":
    main()

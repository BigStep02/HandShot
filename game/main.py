import sys
import math
import random
import pygame

sys.path.insert(0, '.')

from game.player import Player
from game.enemy  import Enemy
from game.item   import Item
from game.sound  import SoundManager

WIDTH, HEIGHT = 800, 600
FPS           = 60
SPAWN_INIT    = 90
SPAWN_MIN     = 16

BG_COLOR   = (8, 8, 20)
TEXT_COLOR = (210, 225, 255)


# ─── 유틸 스프라이트 ────────────────────────────────────────────────────────────

class Star:
    def __init__(self):
        self.x = random.uniform(0, WIDTH)
        self.y = float(random.randint(0, HEIGHT))
        self._rand()

    def _rand(self):
        self.speed  = random.uniform(0.3, 1.4)
        self.bright = random.randint(120, 255)
        self.r      = 1 if random.random() < 0.8 else 2

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.x = random.uniform(0, WIDTH)
            self.y = -2.0
            self._rand()

    def draw(self, surf):
        b = self.bright
        pygame.draw.circle(surf, (b, b, min(b + 30, 255)), (int(self.x), int(self.y)), self.r)


class Particle:
    def __init__(self, x, y, color):
        a = random.uniform(0, math.tau)
        s = random.uniform(2, 5)
        self.x, self.y   = float(x), float(y)
        self.vx, self.vy = math.cos(a) * s, math.sin(a) * s
        self.life = self.max_life = random.randint(18, 32)
        self.color = color
        self.sz    = random.randint(2, 4)

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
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


# ─── 제스처 로더 ───────────────────────────────────────────────────────────────

def _make_gesture(use_gesture: bool):
    if use_gesture:
        try:
            from gesture_mediapipe import MediaPipeGestureProvider
            return MediaPipeGestureProvider()
        except Exception:
            pass
    from gesture_mock import MockGestureProvider
    return MockGestureProvider()


# ─── HUD 드로어 ────────────────────────────────────────────────────────────────

def _blit_cx(surf, ts, cx, y):
    surf.blit(ts, ts.get_rect(centerx=cx, top=y))


def _hp_color(ratio):
    if ratio > 0.5:
        return (50, 210, 80)
    if ratio > 0.25:
        return (230, 180, 40)
    return (220, 55, 55)


def _draw_panel(surf, x, y, w, h):
    p = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(p, (0, 20, 50, 160), (0, 0, w, h), border_radius=10)
    pygame.draw.rect(p, (60, 130, 220, 120), (0, 0, w, h), 1, border_radius=10)
    surf.blit(p, (x, y))


def _draw_hp_bar(surf, font, hp, bx, by, bw=165, bh=14, label='HP', color=(210, 225, 255)):
    _draw_panel(surf, bx - 5, by - 4, bw + 10, bh + 26)
    pygame.draw.rect(surf, (50, 12, 12), (bx, by + 4, bw, bh), border_radius=4)
    ratio = max(0, hp / 100)
    if ratio > 0:
        pygame.draw.rect(surf, _hp_color(ratio), (bx, by + 4, int(bw * ratio), bh), border_radius=4)
    surf.blit(font.render(f'{label}  {hp}%', True, color), (bx, by + bh + 8))


def _draw_buff(surf, font, player, bx, by):
    tags = []
    if player.has_rapid:
        tags.append(('RAPID', (255, 220, 50)))
    if player.has_multi:
        tags.append(('MULTI', (60, 210, 255)))
    for j, (tag, col) in enumerate(tags):
        t = font.render(tag, True, col)
        surf.blit(t, (bx + j * 72, by))


def draw_hud_1p(surf, font, big_font, score, hp, level, player):
    # 좌상단: 점수/레벨
    _draw_panel(surf, 8, 8, 175, 58)
    surf.blit(big_font.render(f'{score:06d}', True, (120, 220, 255)), (16, 12))
    surf.blit(font.render(f'LEVEL  {level}', True, (160, 200, 255)), (16, 40))
    # 우상단: HP
    _draw_hp_bar(surf, font, hp, WIDTH - 175, 8)
    # 버프 표시
    _draw_buff(surf, font, player, WIDTH - 175, 34)


def draw_hud_2p(surf, font, big_font, score, hp1, hp2, level, p1, p2):
    # 중앙 상단: 점수/레벨
    _draw_panel(surf, WIDTH // 2 - 90, 8, 180, 58)
    surf.blit(big_font.render(f'{score:06d}', True, (120, 220, 255)), (WIDTH // 2 - 82, 12))
    surf.blit(font.render(f'LEVEL  {level}', True, (160, 200, 255)), (WIDTH // 2 - 82, 40))
    # P1 HP (좌)
    _draw_hp_bar(surf, font, hp1, 8, 8, label='P1', color=(100, 190, 255))
    _draw_buff(surf, font, p1, 8, 34)
    # P2 HP (우)
    _draw_hp_bar(surf, font, hp2, WIDTH - 175, 8, label='P2', color=(255, 160, 80))
    _draw_buff(surf, font, p2, WIDTH - 175, 34)


def draw_game_over(surf, title_font, font, score, level):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    surf.blit(overlay, (0, 0))

    pw, ph = 420, 270
    px, py = (WIDTH - pw) // 2, (HEIGHT - ph) // 2
    panel  = pygame.Surface((pw, ph), pygame.SRCALPHA)
    pygame.draw.rect(panel, (5, 8, 28, 230),  (0, 0, pw, ph), border_radius=18)
    pygame.draw.rect(panel, (90, 140, 255, 200), (0, 0, pw, ph), 2, border_radius=18)
    surf.blit(panel, (px, py))

    cx = WIDTH // 2
    _blit_cx(surf, title_font.render('GAME OVER', True, (255, 75, 75)),     cx, py + 28)
    _blit_cx(surf, font.render(f'SCORE  {score:06d}', True, (120, 220, 255)), cx, py + 115)
    _blit_cx(surf, font.render(f'LEVEL  {level}',     True, TEXT_COLOR),       cx, py + 155)
    _blit_cx(surf, font.render('ENTER  restart   ESC  quit', True, (90, 115, 160)), cx, py + 215)


# ─── 메뉴 ──────────────────────────────────────────────────────────────────────

def run_menu(screen, clock, stars, fonts):
    _, big_font, title_font = fonts
    small = pygame.font.SysFont('Consolas', 17)

    options = [
        ('1 PLAYER',     1, True),
        ('2 PLAYERS',    2, True),
        ('1P  KEYBOARD', 1, False),
        ('2P  KEYBOARD', 2, False),
    ]
    sel = 0

    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_UP:
                    sel = (sel - 1) % len(options)
                if event.key == pygame.K_DOWN:
                    sel = (sel + 1) % len(options)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    _, num_p, use_g = options[sel]
                    return num_p, use_g

        screen.fill(BG_COLOR)
        for s in stars:
            s.update()
            s.draw(screen)

        title = title_font.render('HAND  SHOT', True, (120, 220, 255))
        screen.blit(title, title.get_rect(centerx=WIDTH // 2, top=80))

        sub = small.render('Hand-Tracking Space Shooter', True, (70, 100, 150))
        screen.blit(sub, sub.get_rect(centerx=WIDTH // 2, top=152))

        for i, (label, _, _) in enumerate(options):
            y = 230 + i * 58
            if i == sel:
                box = pygame.Surface((320, 44), pygame.SRCALPHA)
                pygame.draw.rect(box, (20, 50, 100, 200), (0, 0, 320, 44), border_radius=8)
                pygame.draw.rect(box, (60, 130, 220, 200), (0, 0, 320, 44), 2, border_radius=8)
                screen.blit(box, box.get_rect(centerx=WIDTH // 2, top=y - 4))
                col    = (200, 240, 255)
                prefix = '► '
            else:
                col    = (80, 110, 155)
                prefix = '  '
            txt = big_font.render(prefix + label, True, col)
            screen.blit(txt, txt.get_rect(centerx=WIDTH // 2, top=y))

        hint = small.render('↑ ↓  select     ENTER  start     ESC  quit', True, (50, 70, 105))
        screen.blit(hint, hint.get_rect(centerx=WIDTH // 2, bottom=HEIGHT - 18))

        pygame.display.flip()


# ─── 게임 루프 ────────────────────────────────────────────────────────────────

def run_game(screen, clock, num_players: int, use_gesture: bool,
             snd: SoundManager, fonts):
    font, big_font, title_font = fonts

    gesture = _make_gesture(use_gesture)

    players      = []
    bullet_groups = []
    init_xs = [0.25, 0.75] if num_players == 2 else [0.5]
    for i in range(num_players):
        p = Player(WIDTH, HEIGHT, init_xs[i], player_id=i)
        players.append(p)
        bullet_groups.append(pygame.sprite.Group())

    enemy_group = pygame.sprite.Group()
    item_group  = pygame.sprite.Group()
    stars       = [Star() for _ in range(130)]
    particles   = []

    score         = 0
    hps           = [100] * num_players
    level         = 1
    kills         = 0
    kills_to_next = 10
    spawn_timer   = 0
    shake         = 0
    game_over     = False

    try:
        while True:
            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None          # 종료 신호
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'menu'
                    if game_over and event.key == pygame.K_RETURN:
                        return 'menu'

            if not game_over:
                gesture.update()
                gestures = gesture.get_gestures()

                for i, (p, bg) in enumerate(zip(players, bullet_groups)):
                    before = len(bg)
                    p.update(gestures[i], bg)
                    if len(bg) > before:
                        snd.play('shoot')
                    bg.update()

                enemy_group.update()
                item_group.update()
                for s in stars:
                    s.update()

                # 스폰
                interval = max(SPAWN_MIN, SPAWN_INIT - (level - 1) * 7)
                spawn_timer += 1
                if spawn_timer >= interval:
                    spawn_timer = 0
                    for _ in range(1 + (level - 1) // 4):
                        enemy_group.add(Enemy(WIDTH, level))

                # 총알 ↔ 적 충돌
                all_bullets = pygame.sprite.Group()
                for bg in bullet_groups:
                    all_bullets.add(*bg.sprites())

                hits = pygame.sprite.groupcollide(enemy_group, all_bullets, True, True)
                for e in hits:
                    score += 10 * level
                    kills += 1
                    snd.play('explode')
                    burst = [(255, 120, 60), (255, 200, 80), (255, 80, 100)]
                    for _ in range(18):
                        particles.append(Particle(e.rect.centerx, e.rect.centery, random.choice(burst)))
                    item = Item.maybe_spawn(e.rect.centerx, e.rect.centery)
                    if item:
                        item_group.add(item)

                # 레벨업
                if kills >= kills_to_next:
                    level         += 1
                    kills          = 0
                    kills_to_next += 5
                    snd.play('levelup')

                # 적이 바닥 통과 → 가장 가까운 플레이어 HP 감소
                for e in list(enemy_group):
                    if e.rect.top > HEIGHT:
                        e.kill()
                        idx = (
                            min(range(num_players),
                                key=lambda i: abs(players[i].rect.centerx - e.rect.centerx))
                            if num_players > 1 else 0
                        )
                        hps[idx] = max(0, hps[idx] - 10)
                        snd.play('hurt')
                        shake = 14

                # 아이템 ↔ 플레이어 충돌
                for item in list(item_group):
                    for i, p in enumerate(players):
                        if item.rect.colliderect(p.rect):
                            hp_delta = p.apply_item(item.kind)
                            hps[i]   = min(100, hps[i] + hp_delta)
                            snd.play('pickup')
                            item.kill()
                            break

                # 파티클
                for pt in particles:
                    pt.update()
                particles = [pt for pt in particles if not pt.dead]

                if all(h <= 0 for h in hps):
                    game_over = True

            # ── 렌더링 ──
            dx = random.randint(-4, 4) if shake > 0 else 0
            dy = random.randint(-4, 4) if shake > 0 else 0
            if shake > 0:
                shake -= 1

            game_surf = pygame.Surface((WIDTH, HEIGHT))
            game_surf.fill(BG_COLOR)
            for s in stars:
                s.draw(game_surf)

            enemy_group.draw(game_surf)
            item_group.draw(game_surf)
            for bg in bullet_groups:
                bg.draw(game_surf)
            for p in players:
                game_surf.blit(p.image, p.rect)
                p.draw_aim(game_surf)
            for pt in particles:
                pt.draw(game_surf)

            if num_players == 1:
                draw_hud_1p(game_surf, font, big_font, score, hps[0], level, players[0])
            else:
                draw_hud_2p(game_surf, font, big_font, score, hps[0], hps[1], level, players[0], players[1])

            # 웹캠 오버레이
            if hasattr(gesture, 'get_frame'):
                cam = gesture.get_frame()
                if cam is not None:
                    cw, ch = 160, 120
                    cam_surf = pygame.transform.scale(
                        pygame.surfarray.make_surface(cam.swapaxes(0, 1)),
                        (cw, ch),
                    )
                    ox, oy = WIDTH - cw - 8, HEIGHT - ch - 8
                    pygame.draw.rect(game_surf, (60, 130, 220), (ox - 2, oy - 2, cw + 4, ch + 4), 2)
                    game_surf.blit(cam_surf, (ox, oy))

            screen.blit(game_surf, (dx, dy))
            if game_over:
                draw_game_over(screen, title_font, font, score, level)

            pygame.display.flip()

    finally:
        gesture.release()


# ─── 진입점 ───────────────────────────────────────────────────────────────────

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('HandShot')
    clock  = pygame.time.Clock()

    font       = pygame.font.SysFont('Consolas', 22, bold=True)
    big_font   = pygame.font.SysFont('Consolas', 30, bold=True)
    title_font = pygame.font.SysFont('Consolas', 52, bold=True)
    fonts      = (font, big_font, title_font)

    snd   = SoundManager()
    stars = [Star() for _ in range(130)]

    while True:
        result = run_menu(screen, clock, stars, fonts)
        if result is None:
            break
        num_players, use_gesture = result

        outcome = run_game(screen, clock, num_players, use_gesture, snd, fonts)
        if outcome is None:
            break
        # 'menu' → 다시 메뉴로

    pygame.quit()


if __name__ == '__main__':
    main()

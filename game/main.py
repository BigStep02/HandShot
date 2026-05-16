import sys
import pygame

sys.path.insert(0, ".")
from gesture_mock import MockGestureProvider
# 실제 손 인식 사용 시 아래로 교체:
# from gesture_mediapipe import MediaPipeGestureProvider

from game.player import Player
from game.enemy import Enemy

# ── 설정 ──────────────────────────────────────────────
WIDTH, HEIGHT = 800, 600
FPS = 60
ENEMY_SPAWN_INTERVAL = 90  # 프레임 수

BG_COLOR = (15, 15, 30)
TEXT_COLOR = (255, 255, 255)
HP_COLOR = (80, 200, 80)
HP_BG_COLOR = (80, 40, 40)


def draw_hud(surface, font, score, hp, level):
    surface.blit(font.render(f"SCORE  {score}", True, TEXT_COLOR), (10, 10))
    surface.blit(font.render(f"LEVEL  {level}", True, TEXT_COLOR), (10, 36))

    bar_x, bar_y, bar_w, bar_h = WIDTH - 160, 10, 150, 18
    pygame.draw.rect(surface, HP_BG_COLOR, (bar_x, bar_y, bar_w, bar_h))
    pygame.draw.rect(surface, HP_COLOR, (bar_x, bar_y, int(bar_w * hp / 100), bar_h))
    surface.blit(font.render(f"HP {hp}", True, TEXT_COLOR), (bar_x, bar_y + 20))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("HandShot")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)

    gesture = MockGestureProvider()

    player = Player(WIDTH, HEIGHT)
    player_group = pygame.sprite.GroupSingle(player)
    bullet_group = pygame.sprite.Group()
    enemy_group = pygame.sprite.Group()

    score = 0
    hp = 100
    level = 1
    kills = 0
    kills_to_next = 10
    spawn_timer = 0

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # 제스처 갱신
        gesture.update()
        player.update(gesture.get_gesture(), bullet_group)
        bullet_group.update()
        enemy_group.update()

        # 적 스폰
        spawn_timer += 1
        if spawn_timer >= ENEMY_SPAWN_INTERVAL:
            spawn_timer = 0
            enemy_group.add(Enemy(WIDTH, level))

        # 총알 ↔ 적 충돌
        hits = pygame.sprite.groupcollide(enemy_group, bullet_group, True, True)
        for killed in hits:
            score += 10 * level
            kills += 1

        # 레벨업
        if kills >= kills_to_next:
            level += 1
            kills = 0
            kills_to_next += 5

        # 적이 화면 아래로 내려오면 HP 감소
        for enemy in list(enemy_group):
            if enemy.rect.top > HEIGHT:
                enemy.kill()
                hp -= 10

        if hp <= 0:
            running = False

        # 렌더링
        screen.fill(BG_COLOR)
        enemy_group.draw(screen)
        bullet_group.draw(screen)
        player_group.draw(screen)
        player.draw_aim(screen)
        draw_hud(screen, font, score, hp, level)
        pygame.display.flip()

    gesture.release()
    pygame.quit()

    print(f"Game Over — Score: {score}  Level: {level}")


if __name__ == "__main__":
    main()

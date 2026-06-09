import pygame
import sys
import math
from enum import Enum

# 초기화
pygame.init()

# 화면 설정
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Brick Breaker Game")

# 색상
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)

# 게임 상태
class GameState(Enum):
    PLAYING = 1
    GAME_OVER = 2
    LEVEL_COMPLETE = 3

# 패들 클래스
class Paddle:
    def __init__(self):
        self.width = 100
        self.height = 15
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 30
        self.speed = 6
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        
        # 화면 범위 제한
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.rect.x = self.x

    def draw(self, surface):
        pygame.draw.rect(surface, WHITE, self.rect)

# 공 클래스
class Ball:
    def __init__(self, level=1):
        self.radius = 8
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.speed_x = 5
        self.speed_y = -5
        self.level = level
        # 레벨에 따라 속도 증가 (1.1배씩)
        speed_multiplier = 1 + (level - 1) * 0.1
        self.speed_x *= speed_multiplier
        self.speed_y *= speed_multiplier
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius, 
                               self.radius * 2, self.radius * 2)

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.center = (self.x, self.y)

        # 좌우 벽에 튕김
        if self.x - self.radius <= 0 or self.x + self.radius >= SCREEN_WIDTH:
            self.speed_x = -self.speed_x
            self.x = max(self.radius, min(self.x, SCREEN_WIDTH - self.radius))

        # 위쪽 벽에 튕김
        if self.y - self.radius <= 0:
            self.speed_y = -self.speed_y
            self.y = self.radius

    def draw(self, surface):
        pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), self.radius)

    def is_out_of_bounds(self):
        # 공이 밑에 떨어졌는지 확인
        return self.y - self.radius > SCREEN_HEIGHT

# 벽돌 클래스
class Brick:
    def __init__(self, x, y, width=70, height=20):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = YELLOW
        self.active = True

    def draw(self, surface):
        if self.active:
            pygame.draw.rect(surface, self.color, self.rect)
            pygame.draw.rect(surface, WHITE, self.rect, 2)

# 레벨 생성 함수
def create_level(level):
    bricks = []
    rows = 4
    cols = 10
    brick_width = 70
    brick_height = 20
    start_x = 15
    start_y = 40

    colors = [RED, GREEN, BLUE, MAGENTA]
    
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * (brick_width + 5)
            y = start_y + row * (brick_height + 5)
            brick = Brick(x, y, brick_width, brick_height)
            brick.color = colors[row % len(colors)]
            bricks.append(brick)

    return bricks

# 충돌 감지
def check_collisions(ball, paddle, bricks):
    # 패들과 충돌
    if ball.rect.colliderect(paddle.rect):
        if ball.speed_y > 0:  # 공이 아래로 내려올 때만
            ball.speed_y = -ball.speed_y
            # 패들 위치에 따라 공의 x 속도 조정
            paddle_center = paddle.x + paddle.width // 2
            ball_center = ball.x
            diff = ball_center - paddle_center
            ball.speed_x = (diff / (paddle.width // 2)) * abs(ball.speed_y) * 2
            ball.y = paddle.rect.top - ball.radius

    # 벽돌과 충돌
    for brick in bricks:
        if brick.active and ball.rect.colliderect(brick.rect):
            brick.active = False
            
            # 충돌 방향 판단
            overlap_left = ball.rect.right - brick.rect.left
            overlap_right = brick.rect.right - ball.rect.left
            overlap_top = ball.rect.bottom - brick.rect.top
            overlap_bottom = brick.rect.bottom - ball.rect.top

            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

            if min_overlap == overlap_top or min_overlap == overlap_bottom:
                ball.speed_y = -ball.speed_y
            else:
                ball.speed_x = -ball.speed_x
            
            return True
    
    return False

# 게임 오버 화면
def show_game_over_screen(level):
    font_large = pygame.font.Font(None, 72)
    font_medium = pygame.font.Font(None, 36)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                elif event.key == pygame.K_q:
                    return False

        screen.fill(BLACK)
        
        text_game_over = font_large.render("GAME OVER", True, RED)
        text_level = font_medium.render(f"Level: {level}", True, WHITE)
        text_restart = font_medium.render("Press R to Restart or Q to Quit", True, YELLOW)
        
        screen.blit(text_game_over, (SCREEN_WIDTH // 2 - text_game_over.get_width() // 2, 150))
        screen.blit(text_level, (SCREEN_WIDTH // 2 - text_level.get_width() // 2, 250))
        screen.blit(text_restart, (SCREEN_WIDTH // 2 - text_restart.get_width() // 2, 350))
        
        pygame.display.flip()

# 레벨 완료 화면
def show_level_complete_screen(level):
    font_large = pygame.font.Font(None, 72)
    font_medium = pygame.font.Font(None, 36)
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True

        screen.fill(BLACK)
        
        text_complete = font_large.render("LEVEL COMPLETE!", True, GREEN)
        text_next = font_medium.render(f"Next Level: {level + 1}", True, WHITE)
        text_continue = font_medium.render("Press SPACE to Continue", True, YELLOW)
        
        screen.blit(text_complete, (SCREEN_WIDTH // 2 - text_complete.get_width() // 2, 150))
        screen.blit(text_next, (SCREEN_WIDTH // 2 - text_next.get_width() // 2, 250))
        screen.blit(text_continue, (SCREEN_WIDTH // 2 - text_continue.get_width() // 2, 350))
        
        pygame.display.flip()

# 메인 게임 루프
def main():
    clock = pygame.time.Clock()
    level = 1
    font = pygame.font.Font(None, 36)
    
    while True:
        paddle = Paddle()
        bricks = create_level(level)
        ball = Ball(level)
        
        game_state = GameState.PLAYING

        while game_state == GameState.PLAYING:
            clock.tick(60)  # 60 FPS

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return

            keys = pygame.key.get_pressed()
            paddle.move(keys)
            ball.update()
            check_collisions(ball, paddle, bricks)

            # 공이 밑에 떨어졌는지 확인
            if ball.is_out_of_bounds():
                game_state = GameState.GAME_OVER

            # 모든 벽돌이 깨졌는지 확인
            if all(not brick.active for brick in bricks):
                game_state = GameState.LEVEL_COMPLETE

            # 그리기
            screen.fill(BLACK)
            
            paddle.draw(screen)
            ball.draw(screen)
            for brick in bricks:
                brick.draw(screen)
            
            # 레벨 정보 표시
            level_text = font.render(f"Level: {level}", True, WHITE)
            screen.blit(level_text, (10, 10))
            
            pygame.display.flip()

        # 게임 오버 또는 레벨 완료 처리
        if game_state == GameState.GAME_OVER:
            if not show_game_over_screen(level):
                return
            level = 1  # 게임 오버하면 레벨 1로 초기화
        
        elif game_state == GameState.LEVEL_COMPLETE:
            if not show_level_complete_screen(level):
                return
            level += 1  # 다음 레벨로

if __name__ == "__main__":
    main()
    pygame.quit()
    sys.exit()

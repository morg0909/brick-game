import pygame
import sys
import random
import math
import os
pygame.init()
pygame.mixer.init()
BASE_W, BASE_H = 800, 600
WHITE = (255, 255, 255); BLACK = (0, 0, 0); RED = (255, 60, 60)
BLUE = (60, 120, 255); GREEN = (60, 255, 120); YELLOW = (255, 230, 0)
ORANGE = (255, 165, 0); PURPLE = (180, 60, 255); FIRE_COLOR = (255, 100, 0)
GRAY = (100, 100, 100); DARK_GRAY = (40, 40, 40)
COLORS = [RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE]
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("كسر المكعبات ULTIMATE")
clock = pygame.time.Clock(); FPS = 60
SCALE_X = WIDTH / BASE_W; SCALE_Y = HEIGHT / BASE_H; SCALE = min(SCALE_X, SCALE_Y)
font = pygame.font.Font(None, int(40 * SCALE)); font_big = pygame.font.Font(None, int(60 * SCALE))
HIGH_SCORE_FILE = "highscore.txt"; LEVELS_FILE = "levels.txt"
def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as f: return int(f.read())
    except: return 0
def save_high_score(score):
    with open(HIGH_SCORE_FILE, "w") as f: f.write(str(score))
def generate_levels():
    levels = []
    for lv in range(1, 51):
        rows = 4 + (lv // 5); cols = 8 + (lv % 4); pattern = []
        for i in range(rows):
            row = []
            for j in range(cols):
                if random.random() < 0.1 + lv*0.005: row.append(2)
                elif random.random() < 0.2: row.append(0)
                else: row.append(1)
            pattern.append(row)
        levels.append(pattern)
    return levels
def load_levels():
    if not os.path.exists(LEVELS_FILE):
        levels = generate_levels()
        with open(LEVELS_FILE, "w") as f:
            for lv in levels:
                for row in lv: f.write("".join(map(str, row)) + "\n")
                f.write("---\n")
        return levels
    levels = []; current = []
    with open(LEVELS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if line == "---":
                if current: levels.append(current); current = []
            else: current.append([int(c) for c in line])
    return levels
class Particle:
    def __init__(self, x, y, color):
        self.x = x; self.y = y; self.color = color
        self.vx = random.uniform(-5, 5) * SCALE_X; self.vy = random.uniform(-5, 5) * SCALE_Y; self.life = 30
    def update(self): self.x += self.vx; self.y += self.vy; self.life -= 1
    def draw(self):
        if self.life > 0:
            size = self.life / 10 * SCALE
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(size))
class Paddle:
    def __init__(self): self.reset()
    def reset(self):
        self.w = 150 * SCALE_X; self.h = 12 * SCALE_Y; self.x = WIDTH//2 - self.w//2
        self.y = HEIGHT - 35 * SCALE_Y; self.target_x = self.x; self.speed = 0
        self.max_speed = 18 * SCALE_X; self.dragging = False; self.skin = 0
    def move_to(self, mx):
        self.target_x = mx - self.w//2; self.target_x = max(0, min(self.target_x, WIDTH - self.w))
    def update(self):
        diff = self.target_x - self.x; self.speed = diff * 0.25
        self.speed = max(-self.max_speed, min(self.speed, self.max_speed)); self.x += self.speed
    def draw(self):
        if self.skin == 0: pygame.draw.rect(screen, BLUE, (self.x, self.y, self.w, self.h), border_radius=int(6*SCALE))
        elif self.skin == 1: pygame.draw.ellipse(screen, BLUE, (self.x, self.y, self.w, self.h))
        else:
            pygame.draw.rect(screen, BLUE, (self.x, self.y, self.w, self.h))
            pygame.draw.rect(screen, WHITE, (self.x + 5*SCALE_X, self.y, self.w - 10*SCALE_X, self.h), 2)
    @property
    def rect(self): return pygame.Rect(self.x, self.y, self.w, self.h)
class ControlKnob:
    def __init__(self, paddle):
        self.paddle = paddle; self.r = 12 * SCALE; self.y = paddle.y + paddle.h + 12 * SCALE_Y
    def update_pos(self):
        self.y = self.paddle.y + self.paddle.h + 12 * SCALE_Y; self.x = self.paddle.x + self.paddle.w//2
    def draw(self):
        pygame.draw.circle(screen, GRAY, (int(self.x), int(self.y)), int(self.r + 2*SCALE))
        pygame.draw.circle(screen, BLUE, (int(self.x), int(self.y)), int(self.r))
    def is_clicked(self, mx, my): return math.hypot(mx - self.x, my - self.y) < self.r + 10*SCALE
class Ball:
    def __init__(self, paddle):
        self.r = 12 * SCALE; self.fire = False; self.fire_timer = 0; self.skin = 0; self.reset(paddle)
    def reset(self, paddle):
        self.x = paddle.x + paddle.w//2; self.y = paddle.y - self.r
        self.speed_x = 6 * SCALE_X * random.choice([1, -1]); self.speed_y = -6 * SCALE_Y
        self.stuck = True; self.fire = False
    @property
    def rect(self): return pygame.Rect(self.x - self.r, self.y - self.r, self.r*2, self.r*2)
    def update(self, paddle, dt):
        if self.fire: self.fire_timer -= dt
        if self.fire_timer <= 0: self.fire = False
        if self.stuck: self.x = paddle.x + paddle.w//2; self.y = paddle.y - self.r; return True
        self.x += self.speed_x; self.y += self.speed_y
        if self.x <= self.r or self.x >= WIDTH - self.r: self.speed_x *= -1
        if self.y <= self.r: self.speed_y *= -1
        if self.y >= HEIGHT: return False
        return True
    def draw(self):
        color = FIRE_COLOR if self.fire else RED
        if self.skin == 0: pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.r))
        elif self.skin == 1: pygame.draw.ellipse(screen, color, (int(self.x-self.r), int(self.y-self.r), int(self.r*2), int(self.r*2)))
        else:
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.r))
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), int(self.r), 2)
    def activate_fire(self): self.fire = True; self.fire_timer = 5.0
class Brick:
    def __init__(self, x, y, w, h, color, strength=1):
        self.rect = pygame.Rect(x, y, w, h); self.color = color; self.strength = strength
        self.power = random.random() < 0.15
        self.multi_ball = random.random() < 0.1
    def draw(self):
        if self.strength == 2:
            pygame.draw.rect(screen, DARK_GRAY, self.rect, border_radius=int(5*SCALE))
            pygame.draw.rect(screen, GRAY, self.rect.inflate(-4*SCALE, -4*SCALE), 2)
        else: pygame.draw.rect(screen, self.color, self.rect, border_radius=int(5*SCALE))
class PowerUp:
    def __init__(self, x, y, type):
        self.x = x; self.y = y; self.size = 20 * SCALE; self.speed = 3 * SCALE_Y; self.type = type
    def update(self, dt): self.y += self.speed * dt * 60
    def draw(self):
        color = YELLOW if self.type == "fire" else PURPLE
        pygame.draw.rect(screen, color, (self.x, self.y, self.size, self.size))
def draw_lives(lives):
    for i in range(lives):
        x = WIDTH - 40*SCALE_X - i*30*SCALE_X; y = 15*SCALE_Y
        pygame.draw.polygon(screen, RED, [(x, y+10*SCALE_Y), (x+10*SCALE_X, y), (x+20*SCALE_X, y+10*SCALE_Y), (x+10*SCALE_X, y+20*SCALE_Y)])
def create_bricks_from_pattern(pattern):
    bricks = []; rows = len(pattern); cols = len(pattern[0])
    brick_w = (WIDTH - 20*SCALE_X) / cols - 5*SCALE_X; brick_h = 30 * SCALE_Y
    for i in range(rows):
        for j in range(cols):
            if pattern[i][j]!= 0:
                x = j * (brick_w + 5*SCALE_X) + 10*SCALE_X; y = i * (brick_h + 5*SCALE_Y) + 50*SCALE_Y
                strength = pattern[i][j]
                bricks.append(Brick(x, y, brick_w, brick_h, COLORS[i % len(COLORS)], strength))
    return bricks
def level_select_screen(levels, unlocked):
    selected = 0
    while True:
        screen.fill(BLACK)
        title = font_big.render("اختر المستوى", True, WHITE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 30*SCALE_Y))
        cols = 8
        for i in range(min(40, len(levels))):
            row = i // cols; col = i % cols; x = 50*SCALE_X + col * 90*SCALE_X; y = 120*SCALE_Y + row * 70*SCALE_Y
            color = BLUE if i <= unlocked else DARK_GRAY
            if i == selected: color = YELLOW
            pygame.draw.rect(screen, color, (x, y, 80*SCALE_X, 60*SCALE_Y), border_radius=10)
            txt = font.render(str(i+1), True, WHITE)
            screen.blit(txt, (x + 80*SCALE_X//2 - txt.get_width()//2, y + 60*SCALE_Y//2 - txt.get_height()//2))
        info = font.render("اسحب لاختيار + اضغط للبدء | ESC للخروج", True, GRAY)
        screen.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 50*SCALE_Y))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: return None
                if event.key == pygame.K_RETURN and selected <= unlocked: return selected
                if event.key == pygame.K_RIGHT: selected = min(selected + 1, len(levels)-1)
                if event.key == pygame.K_LEFT: selected = max(selected - 1, 0)
                if event.key == pygame.K_DOWN: selected = min(selected + cols, len(levels)-1)
                if event.key == pygame.K_UP: selected = max(selected - cols, 0)
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                for i in range(min(40, len(levels))):
                    row = i // cols; col = i % cols; x = 50*SCALE_X + col * 90*SCALE_X; y = 120*SCALE_Y + row * 70*SCALE_Y
                    if pygame.Rect(x, y, 80*SCALE_X, 60*SCALE_Y).collidepoint(mx, my) and i <= unlocked: return i
        clock.tick(FPS)
def spawn_second_ball(balls, paddle):
    if len(balls) >= 2: return
    new_b = Ball(paddle)
    new_b.x = balls[0].x; new_b.y = balls[0].y
    new_b.speed_x = -balls[0].speed_x * random.uniform(0.8, 1.2)
    new_b.speed_y = -abs(balls[0].speed_y)
    new_b.stuck = False
    balls.append(new_b)
def game_over_screen(score, high_score):
    screen.fill(BLACK)
    txt = font_big.render(f"خسرت! النقاط: {score}", True, WHITE)
    screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 50*SCALE_Y))
    txt2 = font.render(f"اعلى نقاط: {high_score}", True, YELLOW)
    screen.blit(txt2, (WIDTH//2 - txt2.get_width()//2, HEIGHT//2))
    pygame.display.flip(); pygame.time.wait(3000)
def main():
    levels_data = load_levels(); high_score = load_high_score(); unlocked_level = 0
    while True:
        level_idx = level_select_screen(levels_data, unlocked_level)
        if level_idx is None: break
        level = level_idx + 1; lives = 3
        paddle = Paddle(); paddle.skin = random.randint(0, 2)
        knob = ControlKnob(paddle)
        ball = Ball(paddle); ball.skin = random.randint(0, 2)
        balls = [ball]; bricks = create_bricks_from_pattern(levels_data[level_idx])
        powerups = []; particles = []; score = 0; running = True
        while running:
            dt = clock.tick(FPS) / 1000.0; screen.fill(BLACK)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    if knob.is_clicked(mx, my): paddle.dragging = True
                    elif not any(b.rect.collidepoint(mx, my) for b in balls):
                        for b in balls: b.stuck = False
                if event.type == pygame.MOUSEBUTTONUP: paddle.dragging = False
                if event.type == pygame.MOUSEMOTION and paddle.dragging: paddle.move_to(event.pos[0])
            paddle.update(); knob.update_pos(); paddle.draw(); knob.draw()
            balls_alive = []
            for ball in balls:
                if ball.update(paddle, dt):
                    balls_alive.append(ball)
                    ball.draw()
            if len(balls_alive) == 0:
                lives -= 1
                if lives <= 0:
                    if score > high_score: save_high_score(score); high_score = score
                    game_over_screen(score, high_score)
                    running = False
                else:
                    new_ball = Ball(paddle); new_ball.skin = balls[0].skin if balls else 0
                    balls = [new_ball]
                    pygame.time.wait(800)
                    continue
            else:
                balls = balls_alive
            if not running: continue
            for ball in balls:
                if ball.rect.colliderect(paddle.rect) and ball.speed_y > 0:
                    ball.speed_y *= -1
                    offset = (ball.x - paddle.x) / paddle.w
                    ball.speed_x = (offset - 0.5) * 12 * SCALE_X
            for brick in bricks[:]:
                for ball in balls:
                    if ball.rect.colliderect(brick.rect):
                        brick.strength -= 1
                        if brick.strength <= 0:
                            for _ in range(15): particles.append(Particle(brick.rect.centerx, brick.rect.centery, brick.color))
                            if brick.multi_ball: spawn_second_ball(balls, paddle)
                            if brick.power:
                                type = "fire" if random.random() < 0.5 else "multi"
                                powerups.append(PowerUp(brick.rect.centerx - 10*SCALE, brick.rect.centery, type))
                            bricks.remove(brick); score += 10 * brick.strength
                        ball.speed_y *= -1; break
            for brick in bricks: brick.draw()
            for p in powerups[:]:
                p.update(dt); p.draw()
                if pygame.Rect(p.x, p.y, p.size, p.size).colliderect(paddle.rect):
                    if p.type == "fire":
                        for b in balls: b.activate_fire()
                    else: spawn_second_ball(balls, paddle)
                    powerups.remove(p)
            for particle in particles[:]:
                particle.update(); particle.draw()
                if particle.life <= 0: particles.remove(particle)
            score_text = font.render(f"النقاط: {score}", True, WHITE); screen.blit(score_text, (20*SCALE_X, 10*SCALE_Y))
            high_text = font.render(f"الافضل: {high_score}", True, YELLOW); screen.blit(high_text, (20*SCALE_X, 50*SCALE_Y))
            level_text = font.render(f"المرحلة: {level}/50", True, WHITE); screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, 10*SCALE_Y))
            draw_lives(lives)
            if any(b.fire for b in balls): fire_text = font.render(f"نار", True, FIRE_COLOR); screen.blit(fire_text, (WIDTH - 120*SCALE_X, 10*SCALE_Y))
            if len(bricks) == 0:
                if level > unlocked_level: unlocked_level = level
                screen.fill(BLACK); txt = font_big.render(f"فزت! المرحلة {level}", True, GREEN)
                screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2)); pygame.display.flip(); pygame.time.wait(2000); break
            pygame.display.flip()
    pygame.quit(); sys.exit()
if __name__ == "__main__": main()

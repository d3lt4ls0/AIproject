"""
pong_ai.py
Simple Pong game with a lightweight AI opponent.
Player controls left paddle with W/S or Up/Down.
AI controls right paddle with configurable reaction and max speed.

Run: python pong_ai.py
"""

import pygame
import sys
import random

# ---------- CONFIG ----------
SCREEN_W, SCREEN_H = 900, 600
FPS = 60

PADDLE_W, PADDLE_H = 12, 100
BALL_SIZE = 14

PLAYER_SPEED = 6
AI_MAX_SPEED = 5           # max paddle speed for AI
AI_REACTION = 10           # frames of reaction delay (higher -> slower reaction)
AI_ERROR = 0.12            # how inaccurate AI is (0 exact, up to ~0.4)

SCORE_TO_WIN = 7
# ----------------------------

pygame.init()
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Pong — AI Demo")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
bigfont = pygame.font.SysFont(None, 64)

# Game objects
player_rect = pygame.Rect(40, (SCREEN_H - PADDLE_H) // 2, PADDLE_W, PADDLE_H)
ai_rect     = pygame.Rect(SCREEN_W - 40 - PADDLE_W, (SCREEN_H - PADDLE_H) // 2, PADDLE_W, PADDLE_H)
ball_rect   = pygame.Rect((SCREEN_W - BALL_SIZE)//2, (SCREEN_H - BALL_SIZE)//2, BALL_SIZE, BALL_SIZE)

ball_vel = [random.choice((-4,4)), random.choice((-3,3))]
player_score = 0
ai_score = 0

# For AI reaction simulation
ai_reaction_timer = 0
ai_target_y = ai_rect.centery

def reset_ball(serving_player=1):
    ball_rect.center = (SCREEN_W//2, SCREEN_H//2)
    # ensure ball starts generally towards the player who lost point
    dir_x = -4 if serving_player == -1 else 4
    ball_vel[0] = dir_x
    ball_vel[1] = random.choice((-3,-2,-1,1,2,3))

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

reset_ball()

def draw():
    screen.fill((20, 25, 30))
    # center line
    for y in range(0, SCREEN_H, 20):
        pygame.draw.rect(screen, (60, 60, 60), (SCREEN_W//2 - 2, y+10, 4, 10))
    # paddles and ball
    pygame.draw.rect(screen, (230,230,230), player_rect)
    pygame.draw.rect(screen, (230,230,230), ai_rect)
    pygame.draw.ellipse(screen, (240,160,60), ball_rect)
    # scores
    s1 = font.render(str(player_score), True, (220,220,220))
    s2 = font.render(str(ai_score), True, (220,220,220))
    screen.blit(s1, (SCREEN_W//2 - 80, 20))
    screen.blit(s2, (SCREEN_W//2 + 60, 20))

def ai_update():
    global ai_reaction_timer, ai_target_y
    # AI only updates its target every AI_REACTION frames to simulate delay
    if ai_reaction_timer <= 0:
        # Predict ball Y: very basic — assume constant velocity and reflect off walls once
        # This is cheap and gives semi-smart behavior without heavy computation
        bx, by = ball_rect.centerx, ball_rect.centery
        vx, vy = ball_vel
        predict_x = ai_rect.left - bx
        if vx == 0:
            time_to_reach = 9999
        else:
            time_to_reach = predict_x / vx
        if time_to_reach <= 0:
            # ball moving away or already past — default to center
            predicted_y = SCREEN_H/2
        else:
            predicted_y = by + vy * time_to_reach
            # simulate bouncing off top/bottom walls
            while predicted_y < 0 or predicted_y > SCREEN_H:
                if predicted_y < 0:
                    predicted_y = -predicted_y
                if predicted_y > SCREEN_H:
                    predicted_y = 2*SCREEN_H - predicted_y

        # add some inaccuracy/noise depending on AI_ERROR
        error = (random.random() - 0.5) * 2 * AI_ERROR * SCREEN_H
        predicted_y += error
        ai_target_y = clamp(predicted_y, PADDLE_H//2, SCREEN_H - PADDLE_H//2)
        ai_reaction_timer = AI_REACTION
    else:
        ai_reaction_timer -= 1

    # move AI paddle towards target with max speed limit
    if ai_rect.centery < ai_target_y - 4:
        ai_rect.centery += min(AI_MAX_SPEED, ai_target_y - ai_rect.centery)
    elif ai_rect.centery > ai_target_y + 4:
        ai_rect.centery -= min(AI_MAX_SPEED, ai_rect.centery - ai_target_y)

    # clamp paddle inside screen
    ai_rect.top = clamp(ai_rect.top, 0, SCREEN_H - PADDLE_H)

def handle_collisions():
    # top/bottom collisions for ball
    if ball_rect.top <= 0 or ball_rect.bottom >= SCREEN_H:
        ball_vel[1] *= -1

    # paddle collisions
    if ball_rect.colliderect(player_rect):
        ball_rect.left = player_rect.right
        ball_vel[0] *= -1.05  # slightly speed up after hit
        # add vertical push based on where it hits the paddle
        offset = (ball_rect.centery - player_rect.centery) / (PADDLE_H/2)
        ball_vel[1] += offset * 3

    if ball_rect.colliderect(ai_rect):
        ball_rect.right = ai_rect.left
        ball_vel[0] *= -1.05
        offset = (ball_rect.centery - ai_rect.centery) / (PADDLE_H/2)
        ball_vel[1] += offset * 3

def check_score():
    global player_score, ai_score
    if ball_rect.left <= 0:
        ai_score += 1
        reset_ball(serving_player=1)
    if ball_rect.right >= SCREEN_W:
        player_score += 1
        reset_ball(serving_player=-1)

def draw_center_message(text):
    surf = bigfont.render(text, True, (200,200,200))
    rect = surf.get_rect(center=(SCREEN_W//2, SCREEN_H//2 - 40))
    screen.blit(surf, rect)

# Main loop
paused = False
while True:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                paused = not paused
            if event.key == pygame.K_r:
                player_score = 0
                ai_score = 0
                reset_ball()

    keys = pygame.key.get_pressed()
    # Player control (W/S and Up/Down)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_rect.centery -= PLAYER_SPEED
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_rect.centery += PLAYER_SPEED
    player_rect.top = clamp(player_rect.top, 0, SCREEN_H - PADDLE_H)

    if not paused:
        # move ball
        ball_rect.x += int(ball_vel[0])
        ball_rect.y += int(ball_vel[1])

        ai_update()
        handle_collisions()
        check_score()

    # draw
    draw()

    # show paused or winner
    if paused:
        draw_center_message("PAUSED — Space to resume")
    if player_score >= SCORE_TO_WIN:
        draw_center_message("YOU WIN! (R to restart)")
        paused = True
    if ai_score >= SCORE_TO_WIN:
        draw_center_message("AI WINS! (R to restart)")
        paused = True

    pygame.display.flip()

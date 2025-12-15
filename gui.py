import pygame
import math
from constants import *

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect 4 - AI Remastered")

# --- Sound System ---
sounds = {}
def init_sound(name, file_path):
    try:
        sound = pygame.mixer.Sound(file_path)
        sound.set_volume(0.5)
        sounds[name] = sound
    except:
        sounds[name] = None

init_sound('drop', SOUND_DROP)
init_sound('win', SOUND_WIN)
init_sound('hover', SOUND_HOVER)

def play_sound(name):
    if sounds.get(name):
        try: sounds[name].play()
        except: pass

# --- Fonts ---
FONT_BIG = pygame.font.SysFont('segoeui', 70, bold=True)
FONT_MED = pygame.font.SysFont('segoeui', 35)
FONT_SMALL = pygame.font.SysFont('segoeui', 25)

def draw_text(text, font, color, x, y, shadow=True):
    if shadow:
        surf_sh = font.render(text, True, (0, 0, 0))
        rect_sh = surf_sh.get_rect(center=(x+2, y+2))
        screen.blit(surf_sh, rect_sh)
    
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(x, y))
    screen.blit(surf, rect)

def draw_button(text, rect, is_hovered):
    color = BUTTON_HOVER if is_hovered else BUTTON_COLOR
    shadow_rect = pygame.Rect(rect.x, rect.y+4, rect.width, rect.height)
    pygame.draw.rect(screen, (15, 23, 42), shadow_rect, border_radius=12)
    pygame.draw.rect(screen, color, rect, border_radius=12)
    pygame.draw.rect(screen, (94, 110, 133), rect, width=2, border_radius=12)
    draw_text(text, FONT_MED, WHITE, rect.centerx, rect.centery, shadow=False)

def draw_piece_glossy(surface, color, highlight_color, center, radius):
    """ رسم القطعة بشكل ناعم ونضيف بدون بقع سوداء """
    x, y = center
    
    # 1. جسم القطعة الأساسي
    pygame.draw.circle(surface, color, (x, y), radius)
    
    # 2. لمعة إضاءة خفيفة من تحت
    gfx_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    pygame.draw.arc(surface, (255, 255, 255, 50), gfx_rect, math.pi, 2*math.pi, 3)

    # 3. اللمعة القوية فوق (Gloss)
    highlight_surf = pygame.Surface((radius, radius//1.6), pygame.SRCALPHA)
    pygame.draw.ellipse(highlight_surf, (255, 255, 255, 100), highlight_surf.get_rect())
    highlight_surf = pygame.transform.rotate(highlight_surf, 45)
    surface.blit(highlight_surf, (x - radius//2 - 8, y - radius//2 - 8))

    # 4. حلقة داخلية خفيفة
    pygame.draw.circle(surface, (0, 0, 0, 20), (x, y), radius-8, width=2)
    
    # 5. إطار خارجي ناعم
    pygame.draw.circle(surface, (0, 0, 0, 30), (x, y), radius, width=1)

def draw_board(board):
    screen.fill(BG_COLOR)
    
    board_rect = pygame.Rect(0, SQUARESIZE, WIDTH, HEIGHT-SQUARESIZE)
    pygame.draw.rect(screen, BOARD_SHADOW, (0, SQUARESIZE+10, WIDTH, HEIGHT-SQUARESIZE), border_top_left_radius=20, border_top_right_radius=20)
    pygame.draw.rect(screen, BOARD_COLOR, board_rect, border_top_left_radius=20, border_top_right_radius=20)

    for c in range(COLUMNS):
        for r in range(ROWS):
            x = int(c * SQUARESIZE + SQUARESIZE / 2)
            # رسم الصفوف من فوق لتحت (0 فوق، 5 تحت)
            y = int((r + 1) * SQUARESIZE + SQUARESIZE / 2)
            
            # Holes
            pygame.draw.circle(screen, (20, 30, 50), (x, y), RADIUS)
            pygame.draw.circle(screen, (10, 15, 30), (x, y), RADIUS-4)

            # Pieces
            piece = board.board[r][c]
            if piece == PLAYER1:
                draw_piece_glossy(screen, RED_PIECE, RED_HIGHLIGHT, (x, y), RADIUS)
            elif piece == PLAYER2:
                draw_piece_glossy(screen, YELLOW_PIECE, YELLOW_HIGHLIGHT, (x, y), RADIUS)

def animate_drop_bounce(board, col, row, player):
    play_sound('drop')
    x_pos = int(col * SQUARESIZE + SQUARESIZE / 2)
    # حساب مكان الاستقرار النهائي الصحيح (تحت خالص)
    y_final = int((row + 1) * SQUARESIZE + SQUARESIZE / 2)
    
    y_pos = int(SQUARESIZE / 2) 
    velocity = 0
    gravity = 1.5
    bounce_factor = -0.4 
    
    color = RED_PIECE if player == PLAYER1 else YELLOW_PIECE
    highlight = RED_HIGHLIGHT if player == PLAYER1 else YELLOW_HIGHLIGHT

    bouncing = True
    while bouncing:
        pygame.event.pump()
        
        velocity += gravity
        y_pos += velocity
        
        if y_pos >= y_final:
            y_pos = y_final
            velocity *= bounce_factor 
            
            if abs(velocity) < 2:
                bouncing = False

        draw_board(board)
        draw_piece_glossy(screen, color, highlight, (x_pos, int(y_pos)), RADIUS)
        pygame.display.update()
        pygame.time.Clock().tick(60)

def draw_heatmap(scores):
    if not scores: return
    vals = [abs(v) for v in scores.values()]
    max_val = max(vals) if vals else 1
    if max_val == 0: max_val = 1
    
    s = pygame.Surface((SQUARESIZE, SQUARESIZE), pygame.SRCALPHA)
    
    for col, score in scores.items():
        intensity = min(180, int((abs(score) / max_val) * 180))
        
        if score > 0: 
            s.fill((34, 197, 94, intensity)) 
        elif score < 0: 
            s.fill((239, 68, 68, intensity))
        else:
            s.fill((148, 163, 184, 50))
            
        pygame.draw.rect(screen, s.get_at((0,0)), (col*SQUARESIZE + 5, 5, SQUARESIZE-10, SQUARESIZE-10), border_radius=15)
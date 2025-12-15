import pygame
import sys
import math
from constants import *
from board import Board
from ai import get_ai_move_with_scores
from gui import screen, draw_board, animate_drop_bounce, draw_text, draw_button, draw_heatmap, play_sound, draw_piece_glossy, FONT_BIG, FONT_MED, RADIUS

clock = pygame.time.Clock()

class Game:
    _instance = None 

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Game, cls).__new__(cls)
            cls._instance.initialized = False
        return cls._instance

    def __init__(self):
        if not self.initialized:
            self.reset_game()
            self.mode = None         
            self.difficulty = 'Medium'
            self.state = 'menu'      
            self.initialized = True

    def reset_game(self):
        self.board = Board()
        self.turn = PLAYER1
        self.winner = None
        self.ai_scores = {}
        if hasattr(self, 'state') and self.state != 'menu':
             self.state = 'playing'

    def switch_turn(self):
        self.turn = PLAYER2 if self.turn == PLAYER1 else PLAYER1

    def handle_move(self, col):
        if self.board.is_valid_move(col):
            row = self.board.drop_piece(col, self.turn)
            # فيزياء الارتداد الواقعية
            animate_drop_bounce(self.board, col, row, self.turn)
            
            if self.board.check_win(self.turn):
                self.winner = self.turn
                self.state = 'game_over'
                play_sound('win')
            elif not self.board.get_valid_moves():
                self.winner = 0
                self.state = 'game_over'
            else:
                self.switch_turn()
                return True 
        return False

# --- Main Execution ---
game = Game()

# UI Layouts
rect_pvp = pygame.Rect(WIDTH//4, 250, WIDTH//2, 70)
rect_ai = pygame.Rect(WIDTH//4, 350, WIDTH//2, 70)
rect_easy = pygame.Rect(50, 450, 180, 60)
rect_med = pygame.Rect(260, 450, 180, 60)
rect_hard = pygame.Rect(470, 450, 180, 60)
rect_restart = pygame.Rect(WIDTH//4, HEIGHT//2 + 50, WIDTH//2, 70)

ai_timer_start = 0

while True:
    mx, my = pygame.mouse.get_pos()
    current_game_state = Game().state 

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and current_game_state != 'ai_thinking':
            if game.state == 'menu':
                if rect_pvp.collidepoint(mx, my):
                    game.mode = 'pvp'
                    game.state = 'playing'
                    game.reset_game()
                elif rect_ai.collidepoint(mx, my):
                    game.mode = 'ai' 
                if game.mode == 'ai':
                    if rect_easy.collidepoint(mx, my):
                        game.difficulty = 'Easy'
                        game.state = 'playing'
                        game.reset_game()
                    elif rect_med.collidepoint(mx, my):
                        game.difficulty = 'Medium'
                        game.state = 'playing'
                        game.reset_game()
                    elif rect_hard.collidepoint(mx, my):
                        game.difficulty = 'Hard'
                        game.state = 'playing'
                        game.reset_game()

            elif game.state == 'playing':
                if game.mode == 'pvp' or (game.mode == 'ai' and game.turn == PLAYER1):
                    col = mx // SQUARESIZE
                    if 0 <= col < COLUMNS:
                        made_move = game.handle_move(col)
                        if made_move and game.mode == 'ai' and game.state != 'game_over':
                            game.state = 'ai_thinking'
                            ai_timer_start = pygame.time.get_ticks()

            elif game.state == 'game_over':
                if rect_restart.collidepoint(mx, my):
                    game.state = 'menu'
                    game.mode = None

    # --- Draw Loop ---
    screen.fill(BG_COLOR) 

    if game.state == 'menu':
        # Stylish Title
        draw_text("CONNECT 4", FONT_BIG, BOARD_COLOR, WIDTH//2 + 3, 103, shadow=False)
        draw_text("CONNECT 4", FONT_BIG, WHITE, WIDTH//2, 100, shadow=False)
        
        draw_button("2 Players", rect_pvp, rect_pvp.collidepoint(mx, my))
        draw_button("Vs AI", rect_ai, rect_ai.collidepoint(mx, my))
        if game.mode == 'ai':
            draw_text("Select Difficulty:", FONT_MED, (148, 163, 184), WIDTH//2, 430, shadow=False)
            draw_button("Easy", rect_easy, rect_easy.collidepoint(mx, my))
            draw_button("Medium", rect_med, rect_med.collidepoint(mx, my))
            draw_button("Hard", rect_hard, rect_hard.collidepoint(mx, my))

    elif game.state == 'playing' or game.state == 'ai_thinking':
        draw_board(game.board)
        draw_heatmap(game.ai_scores)

        # Draw Hover Piece (Clean Glossy)
        if game.state == 'playing' and (game.mode == 'pvp' or game.turn == PLAYER1):
            col = mx // SQUARESIZE
            if 0 <= col < COLUMNS:
                color = RED_PIECE if game.turn == PLAYER1 else YELLOW_PIECE
                highlight = RED_HIGHLIGHT if game.turn == PLAYER1 else YELLOW_HIGHLIGHT
                draw_piece_glossy(screen, color, highlight, (col*SQUARESIZE + SQUARESIZE//2, SQUARESIZE//2), RADIUS)

        if game.state == 'ai_thinking':
            # Pulse Animation
            alpha = (math.sin(pygame.time.get_ticks() * 0.005) + 1) * 127.5
            txt_surf = FONT_MED.render("AI is Thinking...", True, WHITE)
            txt_surf.set_alpha(int(alpha))
            screen.blit(txt_surf, txt_surf.get_rect(center=(WIDTH//2, SQUARESIZE//2)))
            
            pygame.display.update()
            
            if pygame.time.get_ticks() - ai_timer_start > 500:
                depth = DIFFICULTY_LEVELS[Game().difficulty]
                col, scores = get_ai_move_with_scores(Game().board, depth)
                game.ai_scores = scores
                if col is not None:
                    game.handle_move(col)
                pygame.event.clear()
                if game.state != 'game_over':
                    game.state = 'playing'

    elif game.state == 'game_over':
        draw_board(game.board)
        
        # Transparent Overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0,0))
        
        if game.winner == PLAYER1:
            msg = "RED WINS!"
            color = RED_PIECE
        elif game.winner == PLAYER2:
            msg = "YELLOW WINS!" if game.mode=='pvp' else "AI WINS!"
            color = YELLOW_PIECE
        else:
            msg = "DRAW!"
            color = WHITE
            
        draw_text(msg, FONT_BIG, color, WIDTH//2, HEIGHT//2 - 40)
        draw_button("Play Again", rect_restart, rect_restart.collidepoint(mx, my))

    pygame.display.update()
    clock.tick(60)
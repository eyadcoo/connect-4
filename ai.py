import math
import random
from constants import ROWS, COLUMNS, PLAYER1, PLAYER2, EMPTY
from board import Board

def evaluate_window(window, player):
    score = 0
    opp = PLAYER1 if player == PLAYER2 else PLAYER2
    
    if window.count(player) == 4:
        score += 100
    elif window.count(player) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(player) == 2 and window.count(EMPTY) == 2:
        score += 2
        
    if window.count(opp) == 3 and window.count(EMPTY) == 1:
        score -= 4 

    return score

def heuristic(board, player):
    score = 0
    center_array = [int(i) for i in list(board.board[:, COLUMNS // 2])]
    center_count = center_array.count(player)
    score += center_count * 3

    for r in range(ROWS):
        row_array = [int(i) for i in list(board.board[r, :])]
        for c in range(COLUMNS - 3):
            window = row_array[c:c+4]
            score += evaluate_window(window, player)

    for c in range(COLUMNS):
        col_array = [int(i) for i in list(board.board[:, c])]
        for r in range(ROWS - 3):
            window = col_array[r:r+4]
            score += evaluate_window(window, player)

    for r in range(ROWS - 3):
        for c in range(COLUMNS - 3):
            window = [board.board[r + i][c + i] for i in range(4)]
            score += evaluate_window(window, player)

    for r in range(ROWS - 3):
        for c in range(3, COLUMNS):
            window = [board.board[r + i][c - i] for i in range(4)]
            score += evaluate_window(window, player)

    return score

def minimax(board, depth, alpha, beta, maximizing):
    valid_moves = board.get_valid_moves()
    is_terminal = board.check_win(PLAYER1) or board.check_win(PLAYER2) or len(valid_moves) == 0
    
    if depth == 0 or is_terminal:
        if is_terminal:
            if board.check_win(PLAYER2): return None, 100000000000000
            elif board.check_win(PLAYER1): return None, -10000000000000
            else: return None, 0
        else:
            return None, heuristic(board, PLAYER2)

    if maximizing:
        value = -math.inf
        column = random.choice(valid_moves)
        for col in valid_moves:
            temp_board = board.copy()
            temp_board.drop_piece(col, PLAYER2)
            new_score = minimax(temp_board, depth - 1, alpha, beta, False)[1]
            if new_score > value:
                value = new_score
                column = col
            alpha = max(alpha, value)
            if alpha >= beta: break
        return column, value
    else:
        value = math.inf
        column = random.choice(valid_moves)
        for col in valid_moves:
            temp_board = board.copy()
            temp_board.drop_piece(col, PLAYER1)
            new_score = minimax(temp_board, depth - 1, alpha, beta, True)[1]
            if new_score < value:
                value = new_score
                column = col
            beta = min(beta, value)
            if alpha >= beta: break
        return column, value

def get_ai_move_with_scores(board, depth):
    valid_moves = board.get_valid_moves()
    scores = {}
    best_score = -math.inf
    best_col = random.choice(valid_moves) if valid_moves else None
    
    for col in valid_moves:
        temp_board = board.copy()
        temp_board.drop_piece(col, PLAYER2)
        score = minimax(temp_board, depth - 1, -math.inf, math.inf, False)[1]
        scores[col] = score
        if score > best_score:
            best_score = score
            best_col = col
    return best_col, scores
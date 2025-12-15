import numpy as np
from constants import ROWS, COLUMNS, EMPTY

class Board:
    def __init__(self):
        self.board = np.zeros((ROWS, COLUMNS), dtype=int)

    def drop_piece(self, col, player):
        for row in range(ROWS - 1, -1, -1):
            if self.board[row][col] == EMPTY:
                self.board[row][col] = player
                return row
        return None

    def is_valid_move(self, col):
        return 0 <= col < COLUMNS and self.board[0][col] == EMPTY

    def get_valid_moves(self):
        return [col for col in range(COLUMNS) if self.is_valid_move(col)]

    def check_win(self, player):
        # Horizontal
        for r in range(ROWS):
            for c in range(COLUMNS - 3):
                if all(self.board[r][c + i] == player for i in range(4)):
                    return True
        # Vertical
        for c in range(COLUMNS):
            for r in range(ROWS - 3):
                if all(self.board[r + i][c] == player for i in range(4)):
                    return True
        # Positively sloped diagonal
        for r in range(ROWS - 3):
            for c in range(COLUMNS - 3):
                if all(self.board[r + i][c + i] == player for i in range(4)):
                    return True
        # Negatively sloped diagonal
        for r in range(3, ROWS):
            for c in range(COLUMNS - 3):
                if all(self.board[r - i][c + i] == player for i in range(4)):
                    return True
        return False

    def copy(self):
        new_board = Board()
        new_board.board = self.board.copy()
        return new_board
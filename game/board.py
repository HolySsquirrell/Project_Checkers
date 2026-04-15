import pygame
RED = (200,0,0)
BLUE = (0,0,200)

class Square:
    def __init__(self, row, col, size):
        self.row = row
        self.col = col
        self.size = size

        self.x = col * size
        self.y = row * size

        self.piece = None  
    
    def draw(self, screen, color, x_offset=0, y_offset=0):
        pygame.draw.rect(
            screen,
            color,
            (
                x_offset,
                y_offset,
                self.size,
                self.size
            )
        )

class Board:
    def __init__(self, rows, cols, square_size):
        self.rows = rows
        self.cols = cols
        self.square_size = square_size
        
        self.squares = [ [Square(r, c, square_size) for c in range(cols)] for r in range(rows) ]

    def move_piece(self, piece, row, col, captured):
        self.squares[piece.row][piece.col].piece = None

        piece.row = row
        piece.col = col

        if piece.color == "RED" and row == self.rows - 1:
            piece.king = True
        if piece.color == "BLUE" and row == 0:
            piece.king = True

        self.squares[row][col].piece = piece

        for r,c in captured:
            self.squares[r][c].piece = None
    
    def count_pieces(self):
        red = 0
        blue = 0

        for row in self.squares:
            for square in row:
                if square.piece:
                    if square.piece.color == "RED":
                        red += 1
                    else:
                        blue += 1

        return red, blue

    def get_valid_moves(self, piece):
        moves = {}

        directions = []

        if piece.king:
            directions = [(1,1), (1,-1), (-1,1), (-1,-1)]
        else:
            d = piece.direction()
            directions = [(d,1), (d,-1)]

        for dr, dc in directions:

            r = piece.row + dr
            c = piece.col + dc
            captured = []

            while 0 <= r < self.rows and 0 <= c < self.cols:

                square = self.squares[r][c]

                if square.piece is None:
                    moves[(r,c)] = captured.copy()
                    
                    if not piece.king:
                        break

                else:
                    if square.piece.color == piece.color:
                        break

                    jump_r = r + dr
                    jump_c = c + dc

                    if 0 <= jump_r < self.rows and 0 <= jump_c < self.cols:
                        if self.squares[jump_r][jump_c].piece is None:
                            captured.append((r,c))
                            r = jump_r
                            c = jump_c
                            continue

                    break

                r += dr
                c += dc

        return moves
import pygame
import requests
from network.ws_client import WSClient
from board import Board
from piece import Piece

COLOR_MAP = {
    "RED": (200,0,0),
    "BLUE": (0,0,200)
}
WHITE = (255,255,255)
BLACK = (0,0,0)


class GameScreen:
    def __init__(self, rows, cols, square_size, width, game_id,color,top_ui=60, bottom_ui=60):
        self.rows = rows
        self.cols = cols
        self.square_size = square_size
        self.width = width
        self.game_id = game_id
        self.my_color = color
        self.turn = None
        self.opponent = None
        self.board = self.setup_board()
        self.top_ui = top_ui
        self.bottom_ui = bottom_ui
        self.force_game_over = False
        self.ws = WSClient(
            game_id=game_id,
            on_move_callback=self.receive_move,
            on_state_callback=self.receive_state,
            on_players_callback=self.receive_players,
            on_opponent_left_callback=self.opponent_left
        )
        self.ws.connect()

        self.selected_piece = None
        self.valid_moves = {}

    
    def receive_move(self, data):
        print("Received move:", data)

        from_row = data["from_row"]
        from_col = data["from_col"]
        to_row = data["to_row"]
        to_col = data["to_col"]

        piece = self.board.squares[from_row][from_col].piece
        if piece is None:
            return
        
        captured = data["captured"]
        self.board.move_piece(piece, to_row, to_col, captured)
        self.turn = data["next_turn"]

            
    def setup_board(self):
        board = Board(self.rows, self.cols, self.square_size)

        for r in range(3):
            for c in range(self.cols):
                if (r + c) % 2 == 1:
                    board.squares[r][c].piece = Piece(r, c, "RED")

        for r in range(5, 8):
            for c in range(self.cols):
                if (r + c) % 2 == 1:
                    board.squares[r][c].piece = Piece(r, c, "BLUE")

        return board

    def draw(self, screen):
        for r in range(self.rows):
            for c in range(self.cols):
                color = WHITE if (r+c)%2==0 else BLACK
                vr = self.view_row(r)
                vc = self.view_col(c)

                self.board.squares[r][c].draw(
                    screen,
                    color,
                    x_offset=vc * self.square_size,
                    y_offset=self.top_ui + vr * self.square_size
                )

                piece = self.board.squares[r][c].piece
                if piece:
                    pygame.draw.circle(
                        screen,
                        COLOR_MAP[piece.color],
                        (
                            self.view_col(c) * self.square_size + self.square_size // 2,
                            self.top_ui + self.view_row(r) * self.square_size + self.square_size // 2
                        ),
                        self.square_size // 3
                    )


        for (r, c) in self.valid_moves:
            vr = self.view_row(r)
            vc = self.view_col(c)

            pygame.draw.circle(
                screen,
                (0, 255, 0),
                (
                    vc * self.square_size + self.square_size // 2,
                    self.top_ui + vr * self.square_size + self.square_size // 2
                ),
                10
            )
        if not self.opponent:
            font = pygame.font.SysFont(None, 28)
            waiting = font.render("Waiting for opponent...", True, (120, 0, 0))
            screen.blit(waiting, (self.width // 2 - waiting.get_width() // 2, 15))
        font = pygame.font.SysFont(None, 28)

        pygame.draw.rect(screen, (230,230,230), (0,0,self.width,self.top_ui))
        pygame.draw.rect(
            screen,
            (230,230,230),
            (0,self.top_ui + self.rows*self.square_size,self.width,self.bottom_ui)
        )

        me = font.render(f"You ({self.my_color})", True, (0,0,0))
        screen.blit(me, (10,15))

        if self.opponent:
            opp = font.render(f"Opponent: {self.opponent}", True, (0,0,0))
            screen.blit(opp, (10, self.top_ui + self.rows*self.square_size + 15))

        pygame.display.update()

    def handle_event(self, event):
        if self.force_game_over:
            return "OPPONENT_LEFT"
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.ws.send_leave() 
                self.ws.close()
                return "LOBBY"
        if event.type == pygame.MOUSEBUTTONDOWN:
            print("CLICK | my:", self.my_color, "turn:", self.turn)
            x, y = pygame.mouse.get_pos()
            view_col = x // self.square_size
            view_row = (y - self.top_ui) // self.square_size

            row = view_row if self.my_color == "RED" else self.rows - 1 - view_row
            col = view_col if self.my_color == "RED" else self.cols - 1 - view_col
            if y < self.top_ui:
                return None
            if not self.opponent:
                return None
            if self.turn != self.my_color:
                return None

            if row >= self.rows or col >= self.cols:
                return None

            square = self.board.squares[row][col]

            if self.selected_piece:
                if (row, col) in self.valid_moves:
                    
                    from_row = self.selected_piece.row
                    from_col = self.selected_piece.col

                    captured = self.valid_moves[(row, col)]

                    self.ws.send_move({
                        "game_id": self.game_id,
                        "from_row": from_row,
                        "from_col": from_col,
                        "to_row": row,
                        "to_col": col,
                        "captured": captured,
                        "player": self.my_color
                    })
                    
                    requests.post(
                        "http://127.0.0.1:5000/moves",
                        json={
                            "game_id": self.game_id,
                            "from_row": from_row,
                            "from_col": from_col,
                            "to_row": row,
                            "to_col": col,
                            "player": self.my_color
                        }
                    )
                    
                    red, blue = self.board.count_pieces()
                    if red == 0:
                        return "BLUE_WIN"
                    if blue == 0:
                        return "RED_WIN"


                self.selected_piece = None
                self.valid_moves = {}

            else:
                if square.piece and square.piece.color == self.my_color:
                    self.selected_piece = square.piece
                    self.valid_moves = self.board.get_valid_moves(self.selected_piece)

        return None
    
    def opponent_left(self):
        self.force_game_over = True
    
    def receive_state(self, data):
        self.turn = data["turn"]
            
    def receive_players(self, data):
        if self.my_color == "RED":
            self.opponent = data["blue"]
        else:
            self.opponent = data["red"]

        print("Opponent joined:", self.opponent)
    
    def view_row(self, row):
        return row if self.my_color == "RED" else self.rows - 1 - row

    def view_col(self, col):
        return col if self.my_color == "RED" else self.cols - 1 - col



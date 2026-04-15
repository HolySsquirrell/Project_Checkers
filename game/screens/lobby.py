import pygame
import requests
from ui.button import Button

class LobbyScreen:
    def __init__(self, width, height, user_id):
        self.width = width
        self.height = height
        self.user_id = user_id

        self.games = []
        self.last_refresh = 0

        self.font_title = pygame.font.SysFont(None, 60)
        self.font = pygame.font.SysFont(None, 32)

        self.btn_create = Button(width//2 - 150, height - 120, 300, 60, "Create Game")
        self.btn_back = Button(20, 20, 120, 40, "Back")

        self.refresh_games()

    def refresh_games(self):
        try:
            res = requests.get("http://127.0.0.1:5000/games?status=waiting")
            self.games = res.json()
        except:
            self.games = []

    def update(self, dt):
        self.last_refresh += dt
        if self.last_refresh > 2000:
            self.refresh_games()
            self.last_refresh = 0

    def draw(self, screen):
        screen.fill((20, 20, 20))

        title = self.font_title.render("LOBBY", True, (255, 255, 255))
        screen.blit(title, (self.width//2 - title.get_width()//2, 80))

        y = 180
        for game in self.games:
            btn = Button(
                self.width//2 - 150,
                y,
                300,
                45,
                f"Join Game #{game['id']}"
            )
            btn.draw(screen)
            game["_btn"] = btn
            y += 60

        if not self.games:
            empty = self.font.render("No waiting games", True, (150,150,150))
            screen.blit(empty, (self.width//2 - empty.get_width()//2, 200))

        self.btn_create.draw(screen)
        self.btn_back.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            if self.btn_create.is_clicked(pos):
                return self.create_game()

            for game in self.games:
                if game.get("_btn") and game["_btn"].is_clicked(pos):
                    return self.join_game(game["id"])

        return None

    def create_game(self):
        res = requests.post(
            "http://127.0.0.1:5000/games",
            json={"player_id": self.user_id}
        )
        data = res.json()
        return ("GAME", data["id"], data["your_color"])

    def join_game(self, game_id):
        res = requests.post(
            f"http://127.0.0.1:5000/games/{game_id}/join",
            json={"player_id": self.user_id}
        )
        data = res.json()
        return ("GAME", data["id"], data["your_color"])

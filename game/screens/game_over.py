import pygame
from ui.button import Button


class GameOverScreen:
    def __init__(self, width):
        self.btn_restart = Button(width//2 - 150, 350, 300, 60, "Lobby")
        self.btn_menu = Button(width//2 - 150, 430, 300, 60, "Main Menu")

        self.winner = ""

    def set_winner(self, winner):
        self.winner = winner

    def draw(self, screen):
        screen.fill((0,0,0))

        font = pygame.font.SysFont(None, 80)
        text = font.render(f"{self.winner} win!", True, (255,255,255))
        screen.blit(
            text,
            (screen.get_width()//2 - text.get_width()//2, 200)
        )

        self.btn_restart.draw(screen)
        self.btn_menu.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_restart.is_clicked(pos):
                return "LOBBY"

            if self.btn_menu.is_clicked(pos):
                return "MENU"

        return None

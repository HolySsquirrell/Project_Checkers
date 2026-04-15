import pygame
from ui.button import Button

class MenuScreen:
    def __init__(self, width):
        self.btn_play_local = Button(width//2 - 150, 220, 300, 60, "Play Local")
        self.btn_login = Button(width//2 - 150, 300, 300, 60, "Login")
        self.btn_account = Button(width//2 - 150, 380, 300, 60, "My Account")
        self.btn_users = Button(width//2 - 150, 460, 300, 60, "Users")
        self.btn_quit = Button(width//2 - 150, 540, 300, 60, "Quit")

    def draw(self, screen):
        screen.fill((25,25,25))

        font = pygame.font.SysFont(None, 70)
        title = font.render("CHECKERS", True, (255,255,255))
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 100))

        self.btn_play_local.draw(screen)
        self.btn_login.draw(screen)
        self.btn_account.draw(screen)
        self.btn_users.draw(screen)
        self.btn_quit.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_play_local.is_clicked(pos):
                return "PLAY_LOCAL"

            if self.btn_login.is_clicked(pos):
                return "LOGIN"
            
            if self.btn_account.is_clicked(pos):
                return "ACCOUNT"
            
            if self.btn_users.is_clicked(pos):
                return "USERS"

            if self.btn_quit.is_clicked(pos):
                return "QUIT"

        return None

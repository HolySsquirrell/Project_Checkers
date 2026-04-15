import pygame
from ui.inputbox import InputBox
from ui.button import Button

class LoginScreen:
    def __init__(self, width):
        self.username = InputBox(width//2 - 150, 260, 300, 50)
        self.password = InputBox(width//2 - 150, 340, 300, 50)

        self.btn_login = Button(width//2 - 150, 420, 300, 60, "Login")
        self.btn_register = Button(width//2 - 150, 500, 300, 60, "Register")
        self.btn_back = Button(20, 20, 120, 40, "Back")

    def draw(self, screen):
        screen.fill((20,20,20))

        font = pygame.font.SysFont(None, 60)
        title = font.render("LOGIN", True, (255,255,255))
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 150))

        self.username.draw(screen)
        self.password.draw(screen, hide=True)

        self.btn_login.draw(screen)
        self.btn_register.draw(screen) 
        self.btn_back.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        self.username.handle_event(event)
        self.password.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            if self.btn_login.is_clicked(pos):
                return ("LOGIN_SUBMIT", self.username.text, self.password.text)
            
            if self.btn_register.is_clicked(pos):
                return "REGISTER"

        return None

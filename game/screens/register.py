import pygame
from ui.inputbox import InputBox
from ui.button import Button

class RegisterScreen:
    def __init__(self, width):
        self.username = InputBox(width//2 - 150, 260, 300, 50)
        self.password = InputBox(width//2 - 150, 340, 300, 50)
        self.email = InputBox(width//2 - 150, 420, 300, 60)
        self.btn_register = Button(width//2 - 150, 500, 300, 60, "Register")
        self.btn_back = Button(20, 20, 120, 40, "Back")

    def draw(self, screen):
        screen.fill((20,20,20))

        font = pygame.font.SysFont(None, 60)
        title = font.render("Register", True, (255,255,255))
        email = font.render("Email", True, (255,255,255))
        username = font.render("user", True, (255,255,255))
        password = font.render("pasw", True, (255,255,255))
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 150))
        screen.blit(email, (screen.get_width()//2 - 280, 425))
        screen.blit(username, (screen.get_width()//2 - 280, 260))
        screen.blit(password, (screen.get_width()//2 - 280, 340))
        self.username.draw(screen)
        self.password.draw(screen, hide=True)
        self.email.draw(screen)
        self.btn_register.draw(screen) 
        self.btn_back.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        self.username.handle_event(event)
        self.password.handle_event(event)
        self.email.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            if self.btn_register.is_clicked(pos):
                return ("REGISTER_SUBMIT", self.username.text,self.email.text ,self.password.text)
            

        return None

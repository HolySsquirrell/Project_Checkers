import pygame
from ui.button import Button

class UserProfileScreen:
    def __init__(self, width, user):
        self.user = user

        self.btn_message = Button(width//2 - 150, 420, 300, 60, "Message User")
        self.btn_back = Button(20, 20, 120, 40, "Back")

        self.font_title = pygame.font.SysFont(None, 60)
        self.font = pygame.font.SysFont(None, 32)

    def draw(self, screen):
        screen.fill((20, 20, 20))

        title = self.font_title.render("USER PROFILE", True, (255,255,255))
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 140))

        username = self.font.render(f"Username: {self.user['username']}", True, (220,220,220))
        email = self.font.render(f"Email: {self.user['email']}", True, (220,220,220))
        
        screen.blit(username, (screen.get_width()//2 - 200, 260))
        screen.blit(email, (screen.get_width()//2 - 200, 310))

        self.btn_message.draw(screen)
        self.btn_back.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            if self.btn_message.is_clicked(pos):
                return ("MESSAGE", self.user)

        return None

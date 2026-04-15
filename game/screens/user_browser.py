import pygame
import requests
from ui.inputbox import InputBox
from ui.button import Button

class UsersBrowserScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.search_box = InputBox(width//2 - 150, 220, 300, 50)
        self.btn_back = Button(20, 20, 120, 40, "Back")
        self.font = pygame.font.SysFont(None, 28)
        self.users = []
        self.user_items = []

    def fetch_users(self, pattern=""):
        try:
            res = requests.get(
                "http://127.0.0.1:5000/users",
                params={"search": pattern} if pattern else None
            )
            self.users = res.json()
        except:
            self.users = []

    def draw(self, screen):
        screen.fill((20,20,20))

        title_font = pygame.font.SysFont(None, 60)
        title = title_font.render("USERS", True, (255,255,255))
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 140))
        self.search_box.draw(screen)
        self.btn_back.draw(screen)

        self.user_items = []
        y = 360

        for user in self.users[:8]:
            text_surface = self.font.render(
                f"{user['username']}  |  {user['email']}",
                True,
                (200, 200, 200)
            )

            rect = text_surface.get_rect(topleft=(60, y))
            screen.blit(text_surface, rect)

            self.user_items.append((rect, user))
            y += 35

        pygame.display.update()

    def handle_event(self, event):
        self.search_box.handle_event(event)

        if event.type == pygame.KEYDOWN:
            self.fetch_users(self.search_box.text)

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            for rect, user in self.user_items:
                if rect.collidepoint(pos):
                    return ("OPEN_USER", user)

        return None

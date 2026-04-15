import pygame
import requests
from ui.button import Button
from ui.inputbox import InputBox

class AccountScreen:
    def __init__(self, width, user):
        self.width = width
        self.user = user
        self.username_box = InputBox(width//2 - 150, 260, 300, 50, text=user["username"])
        self.email_box = InputBox(width//2 - 150, 330, 300, 50, text=user["email"] or "")
        self.btn_save = Button(width//2 - 150, 400, 300, 60, "Save Changes")
        self.btn_logout = Button(width//2 - 150, 470, 300, 60, "Logout")
        self.btn_delete = Button(width//2 - 150, 540, 300, 60, "Delete Account")
        self.btn_back = Button(20, 20, 120, 40, "Back")

    def draw(self, screen):
        screen.fill((20,20,20))

        font_title = pygame.font.SysFont(None, 60)
        title = font_title.render("MY ACCOUNT", True, (255,255,255))
        screen.blit(title,(screen.get_width()//2 - title.get_width()//2, 150))
        self.username_box.draw(screen)
        self.email_box.draw(screen)
        self.btn_save.draw(screen)
        self.btn_logout.draw(screen)
        self.btn_delete.draw(screen)
        self.btn_back.draw(screen)

        pygame.display.update()

    def handle_event(self, event):
        self.username_box.handle_event(event)
        self.email_box.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if self.btn_back.is_clicked(pos):
                return "BACK"

            if self.btn_logout.is_clicked(pos):
                return "LOGOUT"

            if self.btn_delete.is_clicked(pos):
                return "DELETE"

            if self.btn_save.is_clicked(pos):
                return ("SAVE", self.username_box.text, self.email_box.text)

        return None

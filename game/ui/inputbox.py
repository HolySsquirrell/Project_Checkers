import pygame

class InputBox:
    def __init__(self, x, y, w, h, text=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = (150,150,150)
        self.color_active = (255,255,255)
        self.color = self.color_inactive
        self.text = text
        self.active = False
        self.font = pygame.font.SysFont(None, 36)
    
    def clear(self):
        self.text = ""
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            self.color = self.color_active if self.active else self.color_inactive

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                self.text += event.unicode

    def draw(self, screen, hide=False):
        display_text = "*" * len(self.text) if hide else self.text
        txt_surface = self.font.render(display_text, True, (255,255,255))
        screen.blit(txt_surface, (self.rect.x+10, self.rect.y+10))
        pygame.draw.rect(screen, self.color, self.rect, 2)
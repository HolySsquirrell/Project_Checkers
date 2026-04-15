import pygame
class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, screen):
        pygame.draw.rect(screen, (70,70,70), self.rect)
        pygame.draw.rect(screen, (200,200,200), self.rect, 2)

        font = pygame.font.SysFont(None, 40)
        txt = font.render(self.text, True, (255,255,255))
        screen.blit(
            txt,
            txt.get_rect(center=self.rect.center)
        )

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
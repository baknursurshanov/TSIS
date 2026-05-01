# ui.py
# кнопки и простые элементы интерфейса

import pygame


# цвета
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GRAY = (210, 210, 210)
BLUE = (90, 160, 255)


# класс кнопки
class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    # рисование кнопки
    def draw(self, screen, font, active=False):
        if active:
            color = BLUE
        else:
            color = GRAY

        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, BLACK, self.rect, 2, border_radius=8)

        label = font.render(self.text, True, BLACK)
        label_rect = label.get_rect(center=self.rect.center)
        screen.blit(label, label_rect)

    # проверка клика
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
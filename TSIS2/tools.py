# tools.py
# вспомогательные функции для paint.py

import pygame
import math
from collections import deque


# базовые цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


# создание прямоугольника по двум точкам
def make_rect(start, end):
    x1, y1 = start
    x2, y2 = end

    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    return pygame.Rect(left, top, width, height)


# создание квадрата по двум точкам
def make_square(start, end):
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1

    side = min(abs(dx), abs(dy))

    if side == 0:
        side = 1

    if dx < 0:
        x = x1 - side
    else:
        x = x1

    if dy < 0:
        y = y1 - side
    else:
        y = y1

    return pygame.Rect(x, y, side, side)


# точки прямоугольного треугольника
def right_triangle_points(start, end):
    x1, y1 = start
    x2, y2 = end

    return [
        (x1, y1),
        (x1, y2),
        (x2, y2)
    ]


# точки равностороннего треугольника
def equilateral_triangle_points(start, end):
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1

    middle_x = (x1 + x2) / 2
    middle_y = (y1 + y2) / 2

    height_x = -dy * math.sqrt(3) / 2
    height_y = dx * math.sqrt(3) / 2

    x3 = middle_x + height_x
    y3 = middle_y + height_y

    return [
        (x1, y1),
        (x2, y2),
        (int(x3), int(y3))
    ]


# точки ромба
def rhombus_points(start, end):
    rect = make_rect(start, end)

    return [
        (rect.centerx, rect.top),
        (rect.right, rect.centery),
        (rect.centerx, rect.bottom),
        (rect.left, rect.centery)
    ]


# рисование всех фигур
def draw_shape(surface, tool, start, end, color, brush_size):
    # линия
    if tool == "line":
        pygame.draw.line(surface, color, start, end, brush_size)

    # прямоугольник
    elif tool == "rect":
        rect = make_rect(start, end)
        pygame.draw.rect(surface, color, rect, brush_size)

    # круг или овал
    elif tool == "circle":
        rect = make_rect(start, end)
        pygame.draw.ellipse(surface, color, rect, brush_size)

    # квадрат
    elif tool == "square":
        rect = make_square(start, end)
        pygame.draw.rect(surface, color, rect, brush_size)

    # прямоугольный треугольник
    elif tool == "right_triangle":
        points = right_triangle_points(start, end)
        pygame.draw.polygon(surface, color, points, brush_size)

    # равносторонний треугольник
    elif tool == "equilateral_triangle":
        points = equilateral_triangle_points(start, end)
        pygame.draw.polygon(surface, color, points, brush_size)

    # ромб
    elif tool == "rhombus":
        points = rhombus_points(start, end)
        pygame.draw.polygon(surface, color, points, brush_size)


# заливка области
def flood_fill(surface, position, fill_color):
    width, height = surface.get_size()
    x, y = position

    # проверка выхода за canvas
    if x < 0 or x >= width or y < 0 or y >= height:
        return

    # цвет пикселя при клике
    target_color = surface.get_at((x, y))[:3]

    # цвет заливки
    fill_color = fill_color[:3]

    # проверка одинакового цвета
    if target_color == fill_color:
        return

    # очередь пикселей
    queue = deque()
    queue.append((x, y))

    while queue:
        cx, cy = queue.popleft()

        # проверка границ
        if cx < 0 or cx >= width or cy < 0 or cy >= height:
            continue

        # цвет текущего пикселя
        current_color = surface.get_at((cx, cy))[:3]

        # проверка границы заливки
        if current_color != target_color:
            continue

        # покраска пикселя
        surface.set_at((cx, cy), fill_color)

        # добавление соседних пикселей
        queue.append((cx + 1, cy))
        queue.append((cx - 1, cy))
        queue.append((cx, cy + 1))
        queue.append((cx, cy - 1))
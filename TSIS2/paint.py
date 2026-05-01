# paint.py
# главный файл paint приложения

import pygame
import sys
from datetime import datetime
from tools import draw_shape, flood_fill


# запуск pygame
pygame.init()


# размер окна
WIDTH = 1100
HEIGHT = 720


# высота панели сверху
TOOLBAR_HEIGHT = 120


# создание окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 2 Paint")


# создание canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill((255, 255, 255))


# шрифты
font = pygame.font.SysFont("arial", 18)
small_font = pygame.font.SysFont("arial", 15)


# fps
clock = pygame.time.Clock()


# цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (210, 210, 210)
DARK_GRAY = (120, 120, 120)

BLUE = (90, 160, 255)
RED = (240, 80, 80)
GREEN = (80, 200, 120)
YELLOW = (255, 220, 80)
PURPLE = (160, 90, 220)
PINK = (255, 105, 180)
ORANGE = (255, 150, 70)


# текущий инструмент
current_tool = "pencil"


# текущий цвет
current_color = BLACK


# текущий размер кисти
brush_size = 2


# состояние рисования
drawing = False
start_pos = None
last_pos = None


# состояние текста
text_active = False
text_pos = None
text_value = ""


# сообщение сохранения
message = ""
message_time = 0


# кнопки инструментов
tool_buttons = [
    ("pencil", "pencil"),
    ("line", "line"),
    ("rect", "rect"),
    ("circle", "circle"),
    ("square", "square"),
    ("right_triangle", "right tri"),
    ("equilateral_triangle", "eq tri"),
    ("rhombus", "rhombus"),
    ("fill", "fill"),
    ("text", "text"),
    ("eraser", "eraser"),
    ("picker", "picker")
]


# кнопки цветов
color_buttons = [
    (BLACK, "black"),
    (RED, "red"),
    (GREEN, "green"),
    (BLUE, "blue"),
    (YELLOW, "yellow"),
    (PURPLE, "purple"),
    (PINK, "pink"),
    (ORANGE, "orange"),
    (WHITE, "white")
]


# кнопки размера кисти
size_buttons = [
    (2, "small"),
    (5, "medium"),
    (10, "large")
]


# проверка позиции на canvas
def is_on_canvas(pos):
    x, y = pos
    return y >= TOOLBAR_HEIGHT


# перевод координат в canvas
def to_canvas_pos(pos):
    x, y = pos
    return x, y - TOOLBAR_HEIGHT


# сохранение canvas в png
def save_canvas():
    global message, message_time

    # имя файла с датой и временем
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"paint_save_{timestamp}.png"

    # сохранение картинки
    pygame.image.save(canvas, filename)

    # текст сообщения
    message = f"saved: {filename}"
    message_time = pygame.time.get_ticks()


# рисование кнопки
def draw_button(rect, text, active=False):
    if active:
        color = BLUE
    else:
        color = GRAY

    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, DARK_GRAY, rect, 2)

    label = small_font.render(text, True, BLACK)
    label_rect = label.get_rect(center=rect.center)

    screen.blit(label, label_rect)


# рисование панели сверху
def draw_toolbar():
    # фон панели
    screen.fill((235, 235, 235), (0, 0, WIDTH, TOOLBAR_HEIGHT))

    # инструменты
    x = 10
    y = 10

    for tool_name, label in tool_buttons:
        rect = pygame.Rect(x, y, 82, 28)

        if current_tool == tool_name:
            active = True
        else:
            active = False

        draw_button(rect, label, active)
        x += 88

    # размеры кисти
    x = 10
    y = 48

    for size, label in size_buttons:
        rect = pygame.Rect(x, y, 82, 26)

        if brush_size == size:
            active = True
        else:
            active = False

        draw_button(rect, label, active)
        x += 88

    # цвета
    x = 10
    y = 83

    for color, label in color_buttons:
        rect = pygame.Rect(x, y, 32, 28)

        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, DARK_GRAY, rect, 2)

        # рамка выбранного цвета
        if current_color == color:
            pygame.draw.rect(screen, BLACK, rect, 4)

        x += 40

    # информация о текущем инструменте
    info = font.render(f"tool: {current_tool} | size: {brush_size}px", True, BLACK)
    screen.blit(info, (430, 84))

    # подсказки по клавишам
    help_text = small_font.render("1/2/3 = size | ctrl+s = save | enter = text ok | esc = cancel", True, BLACK)
    screen.blit(help_text, (690, 84))

    # сообщение после сохранения
    if message and pygame.time.get_ticks() - message_time < 3000:
        saved_text = small_font.render(message, True, BLACK)
        screen.blit(saved_text, (690, 55))


# обработка клика по панели
def handle_toolbar_click(pos):
    global current_tool, current_color, brush_size
    global text_active, text_value

    # проверка кнопок инструментов
    x = 10
    y = 10

    for tool_name, label in tool_buttons:
        rect = pygame.Rect(x, y, 82, 28)

        if rect.collidepoint(pos):
            current_tool = tool_name

            # отмена активного текста
            text_active = False
            text_value = ""

            return True

        x += 88

    # проверка кнопок размера кисти
    x = 10
    y = 48

    for size, label in size_buttons:
        rect = pygame.Rect(x, y, 82, 26)

        if rect.collidepoint(pos):
            brush_size = size
            return True

        x += 88

    # проверка кнопок цветов
    x = 10
    y = 83

    for color, label in color_buttons:
        rect = pygame.Rect(x, y, 32, 28)

        if rect.collidepoint(pos):
            current_color = color
            return True

        x += 40

    return False


# главный цикл
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():

        # закрытие окна
        if event.type == pygame.QUIT:
            running = False

        # обработка клавиатуры
        elif event.type == pygame.KEYDOWN:
            keys = pygame.key.get_pressed()

            ctrl_pressed = keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]

            # сохранение через ctrl+s
            if ctrl_pressed and event.key == pygame.K_s:
                save_canvas()

            # ввод текста
            elif text_active:

                # подтверждение текста
                if event.key == pygame.K_RETURN:
                    if text_value.strip() != "":
                        text_surface = font.render(text_value, True, current_color)
                        canvas.blit(text_surface, text_pos)

                    text_active = False
                    text_value = ""

                # отмена текста
                elif event.key == pygame.K_ESCAPE:
                    text_active = False
                    text_value = ""

                # удаление последней буквы
                elif event.key == pygame.K_BACKSPACE:
                    text_value = text_value[:-1]

                # добавление символа
                else:
                    text_value += event.unicode

            # изменение размера кисти
            else:
                if event.key == pygame.K_1:
                    brush_size = 2

                elif event.key == pygame.K_2:
                    brush_size = 5

                elif event.key == pygame.K_3:
                    brush_size = 10

        # нажатие мышки
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:

                # клик по панели
                if event.pos[1] < TOOLBAR_HEIGHT:
                    handle_toolbar_click(event.pos)

                # клик по canvas
                elif is_on_canvas(event.pos):
                    canvas_pos = to_canvas_pos(event.pos)

                    # выбор цвета с canvas
                    if current_tool == "picker":
                        current_color = canvas.get_at(canvas_pos)[:3]

                    # заливка области
                    elif current_tool == "fill":
                        flood_fill(canvas, canvas_pos, current_color)

                    # начало ввода текста
                    elif current_tool == "text":
                        text_active = True
                        text_pos = canvas_pos
                        text_value = ""

                    # начало рисования карандашом или ластиком
                    elif current_tool == "pencil" or current_tool == "eraser":
                        drawing = True
                        last_pos = canvas_pos

                    # начало рисования фигуры
                    else:
                        drawing = True
                        start_pos = canvas_pos

        # движение мышки
        elif event.type == pygame.MOUSEMOTION:

            # рисование при движении мышки
            if drawing and is_on_canvas(event.pos):
                canvas_pos = to_canvas_pos(event.pos)

                # карандаш
                if current_tool == "pencil":
                    pygame.draw.line(canvas, current_color, last_pos, canvas_pos, brush_size)
                    last_pos = canvas_pos

                # ластик
                elif current_tool == "eraser":
                    pygame.draw.line(canvas, WHITE, last_pos, canvas_pos, brush_size)
                    last_pos = canvas_pos

        # отпускание мышки
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:

                # окончательное рисование фигуры
                if is_on_canvas(event.pos):
                    end_pos = to_canvas_pos(event.pos)

                    if current_tool != "pencil" and current_tool != "eraser":
                        draw_shape(canvas, current_tool, start_pos, end_pos, current_color, brush_size)

                drawing = False
                start_pos = None
                last_pos = None

    # панель сверху
    draw_toolbar()

    # копия canvas для preview
    preview_canvas = canvas.copy()

    # live preview фигуры
    if drawing and start_pos is not None:
        if current_tool != "pencil" and current_tool != "eraser":
            if is_on_canvas(mouse_pos):
                end_pos = to_canvas_pos(mouse_pos)
                draw_shape(preview_canvas, current_tool, start_pos, end_pos, current_color, brush_size)

    # вывод canvas на экран
    screen.blit(preview_canvas, (0, TOOLBAR_HEIGHT))

    # preview текста
    if text_active and text_pos is not None:
        preview_text = text_value + "|"
        text_surface = font.render(preview_text, True, current_color)

        screen.blit(
            text_surface,
            (text_pos[0], text_pos[1] + TOOLBAR_HEIGHT)
        )

    # рамка canvas
    pygame.draw.rect(
        screen,
        BLACK,
        (0, TOOLBAR_HEIGHT, WIDTH, HEIGHT - TOOLBAR_HEIGHT),
        2
    )

    # обновление экрана
    pygame.display.flip()

    # ограничение fps
    clock.tick(60)


# выход из pygame
pygame.quit()
sys.exit()
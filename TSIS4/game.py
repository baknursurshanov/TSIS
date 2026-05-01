# game.py
# основная логика игры snake

import pygame
import random
import json
import os
from db import init_db, save_game_session, get_top_scores, get_personal_best


# запуск pygame
pygame.init()


# размеры окна
WIDTH = 800
HEIGHT = 600


# размер клетки
CELL_SIZE = 20


# верхняя панель
TOP_PANEL = 60


# размеры поля
COLS = WIDTH // CELL_SIZE
ROWS = (HEIGHT - TOP_PANEL) // CELL_SIZE


# fps
FPS = 60


# базовая скорость
BASE_SPEED = 8


# цвета
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (210, 210, 210)
DARK_GRAY = (90, 90, 90)
GREEN = (80, 200, 120)
BLUE = (90, 160, 255)
RED = (230, 70, 70)
DARK_RED = (120, 0, 0)
YELLOW = (255, 220, 80)
PURPLE = (160, 90, 220)
PINK = (255, 105, 180)
ORANGE = (255, 150, 70)
CYAN = (80, 220, 220)


# типы еды
FOOD_TYPES = [
    {"weight": 1, "color": GREEN},
    {"weight": 2, "color": YELLOW},
    {"weight": 3, "color": ORANGE}
]


# типы power-up
POWERUP_TYPES = [
    "speed",
    "slow",
    "shield"
]


# варианты цвета змейки
SNAKE_COLORS = [
    [255, 105, 180],
    [80, 200, 120],
    [90, 160, 255],
    [255, 220, 80],
    [255, 150, 70],
    [160, 90, 220]
]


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

        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)

        label = font.render(self.text, True, BLACK)
        label_rect = label.get_rect(center=self.rect.center)
        screen.blit(label, label_rect)

    # проверка клика
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


# главный класс игры
class SnakeGame:
    def __init__(self):
        # окно
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("TSIS 4 Snake Game")

        # время
        self.clock = pygame.time.Clock()

        # шрифты
        self.font = pygame.font.SysFont("arial", 26)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.big_font = pygame.font.SysFont("arial", 42)

        # база данных
        init_db()

        # настройки
        self.settings = self.load_settings()

        # текущий экран
        self.screen_name = "menu"

        # имя игрока
        self.username = ""

        # личный рекорд
        self.personal_best = 0

        # результат сохранен
        self.result_saved = False

        # кнопки меню
        self.play_button = Button(310, 230, 180, 45, "Play")
        self.leaderboard_button = Button(310, 290, 180, 45, "Leaderboard")
        self.settings_button = Button(310, 350, 180, 45, "Settings")
        self.quit_button = Button(310, 410, 180, 45, "Quit")

        # кнопки game over
        self.retry_button = Button(280, 350, 240, 45, "Retry")
        self.menu_button = Button(280, 410, 240, 45, "Main Menu")

        # кнопки назад
        self.back_button = Button(300, 520, 200, 45, "Back")
        self.save_back_button = Button(280, 500, 240, 45, "Save & Back")

        # кнопки настроек
        self.grid_button = Button(280, 210, 240, 45, "Grid")
        self.sound_button = Button(280, 270, 240, 45, "Sound")
        self.color_button = Button(280, 330, 240, 45, "Snake Color")

        # стартовые данные игры
        self.reset_game()

    # загрузка настроек
    def load_settings(self):
        default_settings = {
            "snake_color": [255, 105, 180],
            "grid": True,
            "sound": True
        }

        if not os.path.exists("settings.json"):
            with open("settings.json", "w") as file:
                json.dump(default_settings, file, indent=4)

            return default_settings

        try:
            with open("settings.json", "r") as file:
                settings = json.load(file)

            if "snake_color" not in settings:
                settings["snake_color"] = default_settings["snake_color"]

            if "grid" not in settings:
                settings["grid"] = default_settings["grid"]

            if "sound" not in settings:
                settings["sound"] = default_settings["sound"]

            return settings

        except Exception:
            return default_settings

    # сохранение настроек
    def save_settings(self):
        with open("settings.json", "w") as file:
            json.dump(self.settings, file, indent=4)

    # сброс игры
    def reset_game(self):
        start_x = COLS // 2
        start_y = ROWS // 2

        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y)
        ]

        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.score = 0
        self.level = 1
        self.food_eaten = 0

        self.game_over = False
        self.result_saved = False

        self.last_move_time = pygame.time.get_ticks()

        self.food = None
        self.poison = None
        self.powerup = None

        self.powerup_spawn_time = 0
        self.last_powerup_time = pygame.time.get_ticks()

        self.speed_boost_until = 0
        self.slow_motion_until = 0
        self.shield = False

        self.obstacles = []

        self.spawn_food()
        self.spawn_poison()

    # позиция на экране
    def cell_to_screen(self, cell):
        x, y = cell
        return x * CELL_SIZE, y * CELL_SIZE + TOP_PANEL

    # случайная свободная клетка
    def random_free_cell(self):
        blocked = set(self.snake)
        blocked.update(self.obstacles)

        if self.food is not None:
            blocked.add(self.food["pos"])

        if self.poison is not None:
            blocked.add(self.poison)

        if self.powerup is not None:
            blocked.add(self.powerup["pos"])

        free_cells = []

        for y in range(ROWS):
            for x in range(COLS):
                cell = (x, y)

                if cell not in blocked:
                    free_cells.append(cell)

        if not free_cells:
            return None

        return random.choice(free_cells)

    # обычная еда
    def spawn_food(self):
        pos = self.random_free_cell()

        if pos is None:
            return

        food_type = random.choice(FOOD_TYPES)

        self.food = {
            "pos": pos,
            "weight": food_type["weight"],
            "color": food_type["color"],
            "spawn_time": pygame.time.get_ticks(),
            "life_time": 7000
        }

    # poison food
    def spawn_poison(self):
        pos = self.random_free_cell()

        if pos is None:
            return

        self.poison = pos

    # power-up
    def spawn_powerup(self):
        pos = self.random_free_cell()

        if pos is None:
            return

        power_type = random.choice(POWERUP_TYPES)

        self.powerup = {
            "pos": pos,
            "type": power_type,
            "spawn_time": pygame.time.get_ticks()
        }

        self.powerup_spawn_time = pygame.time.get_ticks()

    # препятствия
    def generate_obstacles(self):
        self.obstacles = []

        if self.level < 3:
            return

        head = self.snake[0]

        safe_cells = {
            head,
            (head[0] + 1, head[1]),
            (head[0] - 1, head[1]),
            (head[0], head[1] + 1),
            (head[0], head[1] - 1)
        }

        count = 6 + (self.level - 3) * 2

        if count > 24:
            count = 24

        attempts = 0

        while len(self.obstacles) < count and attempts < 500:
            attempts += 1

            x = random.randint(1, COLS - 2)
            y = random.randint(1, ROWS - 2)
            cell = (x, y)

            if cell in self.snake:
                continue

            if cell in safe_cells:
                continue

            if cell in self.obstacles:
                continue

            self.obstacles.append(cell)

    # проверка свободного выхода
    def has_free_neighbor(self, cell):
        x, y = cell

        neighbors = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)
        ]

        for nx, ny in neighbors:
            if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS:
                continue

            if (nx, ny) in self.obstacles:
                continue

            if (nx, ny) in self.snake:
                continue

            return True

        return False

    # текущая скорость
    def get_current_speed(self):
        speed = BASE_SPEED + self.level

        now = pygame.time.get_ticks()

        if now < self.speed_boost_until:
            speed += 5

        if now < self.slow_motion_until:
            speed -= 4

        if speed < 4:
            speed = 4

        return speed

    # окончание игры
    def finish_game(self):
        self.game_over = True
        self.screen_name = "game_over"

        if not self.result_saved:
            save_game_session(self.username, self.score, self.level)
            self.result_saved = True
            self.personal_best = get_personal_best(self.username)

    # использование shield
    def use_shield(self):
        if self.shield:
            self.shield = False
            return True

        return False

    # обновление еды
    def update_food_timer(self):
        now = pygame.time.get_ticks()

        if self.food is not None:
            if now - self.food["spawn_time"] > self.food["life_time"]:
                self.spawn_food()

    # обновление power-up
    def update_powerup_timer(self):
        now = pygame.time.get_ticks()

        if self.powerup is None:
            if now - self.last_powerup_time > 6000:
                self.spawn_powerup()
                self.last_powerup_time = now

        else:
            if now - self.powerup["spawn_time"] > 8000:
                self.powerup = None
                self.last_powerup_time = now

    # движение змейки
    def move_snake(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()
        speed = self.get_current_speed()
        delay = 1000 // speed

        if now - self.last_move_time < delay:
            return

        self.last_move_time = now
        self.direction = self.next_direction

        head_x, head_y = self.snake[0]
        dx, dy = self.direction

        new_head = (head_x + dx, head_y + dy)

        hit_wall = (
            new_head[0] < 0 or
            new_head[0] >= COLS or
            new_head[1] < 0 or
            new_head[1] >= ROWS
        )

        hit_self = new_head in self.snake[:-1]
        hit_obstacle = new_head in self.obstacles

        if hit_wall or hit_self or hit_obstacle:
            if self.use_shield():
                return

            self.finish_game()
            return

        self.snake.insert(0, new_head)

        ate_food = self.food is not None and new_head == self.food["pos"]
        ate_poison = self.poison is not None and new_head == self.poison
        ate_powerup = self.powerup is not None and new_head == self.powerup["pos"]

        if ate_food:
            self.score += self.food["weight"]
            self.food_eaten += 1
            self.spawn_food()

            if self.food_eaten % 4 == 0:
                self.level += 1
                self.generate_obstacles()
                self.spawn_food()
                self.spawn_poison()

        else:
            self.snake.pop()

        if ate_poison:
            if len(self.snake) > 0:
                self.snake.pop()

            if len(self.snake) > 0:
                self.snake.pop()

            self.spawn_poison()

            if len(self.snake) <= 1:
                self.finish_game()
                return

        if ate_powerup:
            self.apply_powerup(self.powerup["type"])
            self.powerup = None
            self.last_powerup_time = pygame.time.get_ticks()

    # эффект power-up
    def apply_powerup(self, power_type):
        now = pygame.time.get_ticks()

        if power_type == "speed":
            self.speed_boost_until = now + 5000
            self.slow_motion_until = 0

        elif power_type == "slow":
            self.slow_motion_until = now + 5000
            self.speed_boost_until = 0

        elif power_type == "shield":
            self.shield = True

    # обработка клавиатуры в игре
    def handle_game_key(self, key):
        dx, dy = self.direction

        if key == pygame.K_UP and dy != 1:
            self.next_direction = (0, -1)

        elif key == pygame.K_DOWN and dy != -1:
            self.next_direction = (0, 1)

        elif key == pygame.K_LEFT and dx != 1:
            self.next_direction = (-1, 0)

        elif key == pygame.K_RIGHT and dx != -1:
            self.next_direction = (1, 0)

    # сетка
    def draw_grid(self):
        if not self.settings["grid"]:
            return

        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(
                self.screen,
                (230, 230, 230),
                (x, TOP_PANEL),
                (x, HEIGHT)
            )

        for y in range(TOP_PANEL, HEIGHT, CELL_SIZE):
            pygame.draw.line(
                self.screen,
                (230, 230, 230),
                (0, y),
                (WIDTH, y)
            )

    # верхняя панель игры
    def draw_top_panel(self):
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, WIDTH, TOP_PANEL))

        info = f"User: {self.username}   Score: {self.score}   Level: {self.level}   Best: {self.personal_best}"

        text = self.small_font.render(info, True, WHITE)
        self.screen.blit(text, (20, 18))

        effects = []

        now = pygame.time.get_ticks()

        if now < self.speed_boost_until:
            effects.append("Speed")

        if now < self.slow_motion_until:
            effects.append("Slow")

        if self.shield:
            effects.append("Shield")

        if effects:
            effect_text = self.small_font.render("Power: " + ", ".join(effects), True, YELLOW)
            self.screen.blit(effect_text, (560, 18))

    # рисование игры
    def draw_game(self):
        self.screen.fill(WHITE)

        self.draw_top_panel()
        self.draw_grid()

        for obstacle in self.obstacles:
            x, y = self.cell_to_screen(obstacle)
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, BLACK, rect)

        if self.food is not None:
            x, y = self.cell_to_screen(self.food["pos"])
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, self.food["color"], rect)

            weight_text = self.small_font.render(str(self.food["weight"]), True, BLACK)
            self.screen.blit(weight_text, (x + 5, y + 1))

        if self.poison is not None:
            x, y = self.cell_to_screen(self.poison)
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, DARK_RED, rect)

        if self.powerup is not None:
            x, y = self.cell_to_screen(self.powerup["pos"])
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

            if self.powerup["type"] == "speed":
                color = BLUE
                label = "S"

            elif self.powerup["type"] == "slow":
                color = PURPLE
                label = "L"

            else:
                color = CYAN
                label = "H"

            pygame.draw.rect(self.screen, color, rect)

            power_text = self.small_font.render(label, True, BLACK)
            self.screen.blit(power_text, (x + 5, y + 1))

        snake_color = tuple(self.settings["snake_color"])

        for i, part in enumerate(self.snake):
            x, y = self.cell_to_screen(part)
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

            if i == 0:
                pygame.draw.rect(self.screen, BLACK, rect)

            else:
                pygame.draw.rect(self.screen, snake_color, rect)

        pygame.draw.rect(self.screen, BLACK, (0, TOP_PANEL, WIDTH, HEIGHT - TOP_PANEL), 2)

    # экран меню
    def draw_menu(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("TSIS 4 Snake Game", True, BLACK)
        self.screen.blit(title, (220, 80))

        username_label = self.small_font.render("Username:", True, BLACK)
        self.screen.blit(username_label, (250, 165))

        input_rect = pygame.Rect(350, 155, 200, 35)
        pygame.draw.rect(self.screen, WHITE, input_rect)
        pygame.draw.rect(self.screen, BLACK, input_rect, 2)

        username_text = self.small_font.render(self.username + "|", True, BLACK)
        self.screen.blit(username_text, (360, 163))

        self.play_button.draw(self.screen, self.small_font)
        self.leaderboard_button.draw(self.screen, self.small_font)
        self.settings_button.draw(self.screen, self.small_font)
        self.quit_button.draw(self.screen, self.small_font)

        hint = self.small_font.render("Type username first", True, DARK_GRAY)
        self.screen.blit(hint, (320, 470))

    # экран game over
    def draw_game_over(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("Game Over", True, RED)
        self.screen.blit(title, (300, 120))

        score_text = self.font.render(f"Score: {self.score}", True, BLACK)
        level_text = self.font.render(f"Level: {self.level}", True, BLACK)
        best_text = self.font.render(f"Personal Best: {self.personal_best}", True, BLACK)

        self.screen.blit(score_text, (310, 210))
        self.screen.blit(level_text, (310, 250))
        self.screen.blit(best_text, (310, 290))

        self.retry_button.draw(self.screen, self.small_font)
        self.menu_button.draw(self.screen, self.small_font)

    # экран leaderboard
    def draw_leaderboard(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("Leaderboard", True, BLACK)
        self.screen.blit(title, (270, 50))

        rows = get_top_scores()

        header = self.small_font.render("Rank   Username          Score     Level     Date", True, BLACK)
        self.screen.blit(header, (130, 130))

        y = 170

        if not rows:
            empty_text = self.small_font.render("No results yet or database connection error", True, DARK_GRAY)
            self.screen.blit(empty_text, (220, 230))

        for index, row in enumerate(rows):
            username, score, level, played_at = row

            line = f"{index + 1:<6} {username:<16} {score:<9} {level:<8} {played_at}"
            text = self.small_font.render(line, True, BLACK)

            self.screen.blit(text, (130, y))
            y += 30

        self.back_button.draw(self.screen, self.small_font)

    # экран настроек
    def draw_settings(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("Settings", True, BLACK)
        self.screen.blit(title, (310, 80))

        grid_text = "Grid: ON" if self.settings["grid"] else "Grid: OFF"
        sound_text = "Sound: ON" if self.settings["sound"] else "Sound: OFF"
        color_text = "Snake Color"

        self.grid_button.text = grid_text
        self.sound_button.text = sound_text
        self.color_button.text = color_text

        self.grid_button.draw(self.screen, self.small_font)
        self.sound_button.draw(self.screen, self.small_font)
        self.color_button.draw(self.screen, self.small_font)
        self.save_back_button.draw(self.screen, self.small_font)

        color_rect = pygame.Rect(540, 337, 35, 30)
        pygame.draw.rect(self.screen, tuple(self.settings["snake_color"]), color_rect)
        pygame.draw.rect(self.screen, BLACK, color_rect, 2)

    # смена цвета змейки
    def change_snake_color(self):
        current = self.settings["snake_color"]

        if current in SNAKE_COLORS:
            index = SNAKE_COLORS.index(current)
            next_index = (index + 1) % len(SNAKE_COLORS)
            self.settings["snake_color"] = SNAKE_COLORS[next_index]

        else:
            self.settings["snake_color"] = SNAKE_COLORS[0]

    # обработка кликов меню
    def handle_menu_click(self, pos):
        if self.play_button.is_clicked(pos):
            if self.username.strip() != "":
                self.personal_best = get_personal_best(self.username)
                self.reset_game()
                self.screen_name = "game"

        elif self.leaderboard_button.is_clicked(pos):
            self.screen_name = "leaderboard"

        elif self.settings_button.is_clicked(pos):
            self.screen_name = "settings"

        elif self.quit_button.is_clicked(pos):
            pygame.quit()
            raise SystemExit

    # обработка кликов game over
    def handle_game_over_click(self, pos):
        if self.retry_button.is_clicked(pos):
            self.personal_best = get_personal_best(self.username)
            self.reset_game()
            self.screen_name = "game"

        elif self.menu_button.is_clicked(pos):
            self.screen_name = "menu"

    # обработка кликов leaderboard
    def handle_leaderboard_click(self, pos):
        if self.back_button.is_clicked(pos):
            self.screen_name = "menu"

    # обработка кликов settings
    def handle_settings_click(self, pos):
        if self.grid_button.is_clicked(pos):
            self.settings["grid"] = not self.settings["grid"]

        elif self.sound_button.is_clicked(pos):
            self.settings["sound"] = not self.settings["sound"]

        elif self.color_button.is_clicked(pos):
            self.change_snake_color()

        elif self.save_back_button.is_clicked(pos):
            self.save_settings()
            self.screen_name = "menu"

    # ввод имени
    def handle_username_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.username = self.username[:-1]

        elif event.key == pygame.K_RETURN:
            if self.username.strip() != "":
                self.personal_best = get_personal_best(self.username)
                self.reset_game()
                self.screen_name = "game"

        else:
            if len(self.username) < 14:
                if event.unicode.isalnum() or event.unicode == "_":
                    self.username += event.unicode

    # события
    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                if self.screen_name == "menu":
                    self.handle_username_input(event)

                elif self.screen_name == "game":
                    self.handle_game_key(event.key)

                elif event.key == pygame.K_ESCAPE:
                    self.screen_name = "menu"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = event.pos

                    if self.screen_name == "menu":
                        self.handle_menu_click(pos)

                    elif self.screen_name == "game_over":
                        self.handle_game_over_click(pos)

                    elif self.screen_name == "leaderboard":
                        self.handle_leaderboard_click(pos)

                    elif self.screen_name == "settings":
                        self.handle_settings_click(pos)

    # обновление игры
    def update(self):
        if self.screen_name == "game":
            self.update_food_timer()
            self.update_powerup_timer()
            self.move_snake()

    # рисование экрана
    def draw(self):
        if self.screen_name == "menu":
            self.draw_menu()

        elif self.screen_name == "game":
            self.draw_game()

        elif self.screen_name == "game_over":
            self.draw_game_over()

        elif self.screen_name == "leaderboard":
            self.draw_leaderboard()

        elif self.screen_name == "settings":
            self.draw_settings()

        pygame.display.flip()

    # главный цикл
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
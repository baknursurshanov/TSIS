# racer.py
# основная логика TSIS3 Racer Game

import pygame
import random
import os
from ui import Button
from persistence import load_settings, save_settings, load_leaderboard, add_score


# запуск pygame
pygame.init()


# размеры окна
WIDTH = 800
HEIGHT = 600


# дорога
ROAD_X = 160
ROAD_WIDTH = 480
LANES = 4
LANE_WIDTH = ROAD_WIDTH // LANES


# размеры объектов
PLAYER_SIZE = (55, 90)
ENEMY_SIZE = (55, 90)
COIN_SIZE = (32, 32)


# дистанция гонки
FINISH_DISTANCE = 3000


# fps
FPS = 60


# путь к папке проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# пути к картинкам и звукам
IMAGE_DIR = os.path.join(BASE_DIR, "assets", "images")
SOUND_DIR = os.path.join(BASE_DIR, "assets", "sounds")


# цвета
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GRAY = (190, 190, 190)
DARK_GRAY = (70, 70, 70)
ROAD_GRAY = (55, 55, 55)
YELLOW = (255, 220, 80)
BLUE = (80, 170, 255)
GREEN = (80, 200, 120)
RED = (230, 70, 70)
PURPLE = (160, 90, 220)
ORANGE = (255, 150, 70)
CYAN = (80, 220, 220)


# уровни сложности
DIFFICULTY_DATA = {
    "Easy": {
        "base_speed": 5,
        "traffic_delay": 1500,
        "hazard_delay": 2200
    },
    "Normal": {
        "base_speed": 7,
        "traffic_delay": 1150,
        "hazard_delay": 1700
    },
    "Hard": {
        "base_speed": 9,
        "traffic_delay": 850,
        "hazard_delay": 1300
    }
}


# цвета машины в settings
CAR_COLORS = [
    [255, 105, 180],
    [80, 200, 120],
    [90, 160, 255],
    [255, 220, 80],
    [255, 150, 70],
    [160, 90, 220]
]


# загрузка картинки
def load_image(path, size, fallback_color):
    try:
        image = pygame.image.load(path).convert_alpha()
        image = pygame.transform.scale(image, size)
        print("loaded image:", path)
        return image

    except Exception as error:
        print("image error:", path, error)

        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surface, fallback_color, surface.get_rect(), border_radius=8)
        pygame.draw.rect(surface, BLACK, surface.get_rect(), 2, border_radius=8)

        return surface


# главный класс игры
class RacerGame:
    def __init__(self):
        # окно
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("TSIS3 Racer Game")

        # время
        self.clock = pygame.time.Clock()

        # шрифты
        self.font = pygame.font.SysFont("arial", 25)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.big_font = pygame.font.SysFont("arial", 42)

        # настройки
        self.settings = load_settings()

        # загрузка assets
        self.load_assets()
        self.load_sounds()

        # экран
        self.screen_name = "menu"

        # имя игрока
        self.username = ""

        # сохранение результата
        self.result_saved = False

        # кнопки меню
        self.play_button = Button(310, 230, 180, 45, "Play")
        self.leaderboard_button = Button(310, 290, 180, 45, "Leaderboard")
        self.settings_button = Button(310, 350, 180, 45, "Settings")
        self.quit_button = Button(310, 410, 180, 45, "Quit")

        # кнопки game over
        self.retry_button = Button(280, 390, 240, 45, "Retry")
        self.menu_button = Button(280, 450, 240, 45, "Main Menu")

        # кнопки других экранов
        self.back_button = Button(300, 520, 200, 45, "Back")
        self.save_back_button = Button(280, 500, 240, 45, "Save & Back")

        # кнопки настроек
        self.sound_button = Button(280, 210, 240, 45, "Sound")
        self.color_button = Button(280, 270, 240, 45, "Car Color")
        self.difficulty_button = Button(280, 330, 240, 45, "Difficulty")

        # начальное состояние игры
        self.reset_game()

        # музыка
        self.start_music()

    # загрузка assets
    def load_assets(self):
        self.player_image = load_image(
            os.path.join(IMAGE_DIR, "player_car.png"),
            PLAYER_SIZE,
            BLUE
        )

        self.enemy_image = load_image(
            os.path.join(IMAGE_DIR, "enemy_car.png"),
            ENEMY_SIZE,
            RED
        )

        self.coin_image = load_image(
            os.path.join(IMAGE_DIR, "coin.png"),
            COIN_SIZE,
            YELLOW
        )

        self.road_image = load_image(
            os.path.join(IMAGE_DIR, "road.png"),
            (ROAD_WIDTH, HEIGHT),
            ROAD_GRAY
        )

    # загрузка звуков
    def load_sounds(self):
        self.crash_sound = None

        try:
            self.crash_sound = pygame.mixer.Sound(
                os.path.join(SOUND_DIR, "crash.wav")
            )
            print("loaded sound: crash.wav")

        except Exception as error:
            print("sound error:", error)

    # фоновая музыка
    def start_music(self):
        try:
            pygame.mixer.music.load(
                os.path.join(SOUND_DIR, "background.wav")
            )

            if self.settings["sound"]:
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)

        except Exception as error:
            print("music error:", error)

    # обновление музыки
    def update_music(self):
        if self.settings["sound"]:
            if not pygame.mixer.music.get_busy():
                self.start_music()
        else:
            pygame.mixer.music.stop()

    # звук аварии
    def play_crash_sound(self):
        if not self.settings["sound"]:
            return

        if self.crash_sound is not None:
            self.crash_sound.play()

    # сброс игры
    def reset_game(self):
        self.road_scroll = 0

        self.player_x = WIDTH // 2 - PLAYER_SIZE[0] // 2
        self.player_y = HEIGHT - PLAYER_SIZE[1] - 25
        self.player_speed = 7

        self.score = 0
        self.coins = 0
        self.distance = 0
        self.bonus_score = 0
        self.lives = 1

        self.finished = False
        self.result_saved = False

        self.objects = []
        self.powerup = None

        self.nitro_until = 0
        self.slow_until = 0
        self.shield = False

        self.last_traffic_spawn = 0
        self.last_hazard_spawn = 0
        self.last_coin_spawn = 0
        self.last_powerup_spawn = 0
        self.last_event_spawn = 0

    # прямоугольник игрока
    def player_rect(self):
        return pygame.Rect(
            self.player_x,
            self.player_y,
            PLAYER_SIZE[0],
            PLAYER_SIZE[1]
        )

    # центр полосы
    def lane_center(self, lane):
        return ROAD_X + lane * LANE_WIDTH + LANE_WIDTH // 2

    # позиция полосы
    def lane_x(self, lane, width):
        return self.lane_center(lane) - width // 2

    # безопасный spawn
    def can_spawn(self, lane, y, height):
        x = self.lane_x(lane, 70)
        new_rect = pygame.Rect(x, y, 70, height)

        if new_rect.colliderect(self.player_rect()):
            return False

        for obj in self.objects:
            if new_rect.colliderect(obj["rect"].inflate(10, 90)):
                return False

        if self.powerup is not None:
            if new_rect.colliderect(self.powerup["rect"].inflate(10, 90)):
                return False

        return True

    # скорость дороги
    def road_speed(self):
        data = DIFFICULTY_DATA[self.settings["difficulty"]]

        speed = data["base_speed"] + int(self.distance // 600)

        now = pygame.time.get_ticks()

        if now < self.nitro_until:
            speed += 5

        if now < self.slow_until:
            speed -= 3

        if speed < 3:
            speed = 3

        return speed

    # spawn traffic
    def spawn_traffic(self):
        lane = random.randrange(LANES)
        y = -ENEMY_SIZE[1]

        if not self.can_spawn(lane, y, ENEMY_SIZE[1]):
            return

        rect = pygame.Rect(
            self.lane_x(lane, ENEMY_SIZE[0]),
            y,
            ENEMY_SIZE[0],
            ENEMY_SIZE[1]
        )

        self.objects.append({
            "type": "traffic",
            "rect": rect,
            "speed": self.road_speed() + random.randint(1, 3)
        })

    # spawn hazard
    def spawn_hazard(self):
        lane = random.randrange(LANES)
        hazard_type = random.choice(["barrier", "oil", "pothole"])
        y = -50

        if not self.can_spawn(lane, y, 50):
            return

        if hazard_type == "barrier":
            rect = pygame.Rect(self.lane_x(lane, 78), y, 78, 35)

        elif hazard_type == "oil":
            rect = pygame.Rect(self.lane_x(lane, 70), y, 70, 35)

        else:
            rect = pygame.Rect(self.lane_x(lane, 60), y, 60, 35)

        self.objects.append({
            "type": hazard_type,
            "rect": rect,
            "speed": self.road_speed()
        })

    # spawn coin
    def spawn_coin(self):
        lane = random.randrange(LANES)
        y = -COIN_SIZE[1]

        if not self.can_spawn(lane, y, COIN_SIZE[1]):
            return

        value = random.choice([1, 1, 2, 3])

        rect = pygame.Rect(
            self.lane_x(lane, COIN_SIZE[0]),
            y,
            COIN_SIZE[0],
            COIN_SIZE[1]
        )

        self.objects.append({
            "type": "coin",
            "rect": rect,
            "speed": self.road_speed(),
            "value": value
        })

    # активный power-up
    def active_powerup_name(self):
        now = pygame.time.get_ticks()

        if now < self.nitro_until:
            return "Nitro"

        if self.shield:
            return "Shield"

        return None

    # время power-up
    def active_powerup_time(self):
        now = pygame.time.get_ticks()

        if now < self.nitro_until:
            return max(0, (self.nitro_until - now) // 1000 + 1)

        return None

    # spawn power-up
    def spawn_powerup(self):
        if self.powerup is not None:
            return

        if self.active_powerup_name() is not None:
            return

        lane = random.randrange(LANES)
        y = -40

        if not self.can_spawn(lane, y, 40):
            return

        power_type = random.choice(["nitro", "shield", "repair"])

        rect = pygame.Rect(
            self.lane_x(lane, 38),
            y,
            38,
            38
        )

        self.powerup = {
            "type": power_type,
            "rect": rect,
            "spawn_time": pygame.time.get_ticks(),
            "speed": self.road_speed()
        }

    # spawn road event
    def spawn_road_event(self):
        event_type = random.choice(["moving_barrier", "speed_bump", "nitro_strip"])
        lane = random.randrange(LANES)
        y = -45

        if not self.can_spawn(lane, y, 45):
            return

        if event_type == "moving_barrier":
            rect = pygame.Rect(self.lane_x(lane, 85), y, 85, 35)
            move_dir = random.choice([-1, 1])

        elif event_type == "speed_bump":
            rect = pygame.Rect(self.lane_x(lane, 90), y, 90, 25)
            move_dir = 0

        else:
            rect = pygame.Rect(self.lane_x(lane, 90), y, 90, 30)
            move_dir = 0

        self.objects.append({
            "type": event_type,
            "rect": rect,
            "speed": self.road_speed(),
            "move_dir": move_dir
        })

    # spawn объектов
    def spawn_objects(self):
        now = pygame.time.get_ticks()
        data = DIFFICULTY_DATA[self.settings["difficulty"]]

        level_bonus = int(self.distance // 700)

        traffic_delay = max(450, data["traffic_delay"] - level_bonus * 80)
        hazard_delay = max(600, data["hazard_delay"] - level_bonus * 70)
        coin_delay = 900
        powerup_delay = 7000
        event_delay = 5500

        if now - self.last_traffic_spawn > traffic_delay:
            self.spawn_traffic()
            self.last_traffic_spawn = now

        if now - self.last_hazard_spawn > hazard_delay:
            self.spawn_hazard()
            self.last_hazard_spawn = now

        if now - self.last_coin_spawn > coin_delay:
            self.spawn_coin()
            self.last_coin_spawn = now

        if now - self.last_powerup_spawn > powerup_delay:
            self.spawn_powerup()
            self.last_powerup_spawn = now

        if now - self.last_event_spawn > event_delay:
            self.spawn_road_event()
            self.last_event_spawn = now

    # применение power-up
    def apply_powerup(self, power_type):
        now = pygame.time.get_ticks()

        if power_type == "nitro":
            self.nitro_until = now + 5000
            self.slow_until = 0
            self.bonus_score += 100

        elif power_type == "shield":
            self.shield = True
            self.bonus_score += 75

        elif power_type == "repair":
            self.lives = min(2, self.lives + 1)
            self.clear_near_obstacle()
            self.bonus_score += 50

    # очистка препятствия
    def clear_near_obstacle(self):
        if not self.objects:
            return

        player_center = self.player_rect().center
        dangerous = []

        for obj in self.objects:
            if obj["type"] in ["traffic", "barrier", "pothole", "moving_barrier"]:
                distance = (
                    abs(obj["rect"].centerx - player_center[0]) +
                    abs(obj["rect"].centery - player_center[1])
                )

                dangerous.append((distance, obj))

        if dangerous:
            dangerous.sort(key=lambda item: item[0])
            self.objects.remove(dangerous[0][1])

    # авария
    def crash(self, obj=None):
        if self.shield:
            self.shield = False

            if obj in self.objects:
                self.objects.remove(obj)

            return

        if self.lives > 1:
            self.lives -= 1

            if obj in self.objects:
                self.objects.remove(obj)

            return

        self.finish_game()

    # окончание игры
    def finish_game(self):
        if self.screen_name == "game_over":
            return

        self.play_crash_sound()

        self.screen_name = "game_over"

        if not self.result_saved:
            final_score = self.final_score()
            add_score(self.username, final_score, self.distance, self.coins)
            self.result_saved = True

    # итоговый счет
    def final_score(self):
        distance_score = int(self.distance // 5)
        coin_score = self.coins * 50

        return distance_score + coin_score + self.bonus_score

    # движение игрока
    def move_player(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= self.player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += self.player_speed

        left_border = ROAD_X + 8
        right_border = ROAD_X + ROAD_WIDTH - PLAYER_SIZE[0] - 8

        if self.player_x < left_border:
            self.player_x = left_border

        if self.player_x > right_border:
            self.player_x = right_border

    # обновление объектов
    def update_objects(self):
        player = self.player_rect()

        for obj in self.objects[:]:
            obj["rect"].y += obj["speed"]

            if obj["type"] == "moving_barrier":
                obj["rect"].x += obj["move_dir"] * 3

                if obj["rect"].left < ROAD_X + 5:
                    obj["rect"].left = ROAD_X + 5
                    obj["move_dir"] *= -1

                if obj["rect"].right > ROAD_X + ROAD_WIDTH - 5:
                    obj["rect"].right = ROAD_X + ROAD_WIDTH - 5
                    obj["move_dir"] *= -1

            if obj["rect"].top > HEIGHT + 80:
                self.objects.remove(obj)
                continue

            if player.colliderect(obj["rect"]):
                obj_type = obj["type"]

                if obj_type == "coin":
                    self.coins += obj["value"]
                    self.bonus_score += obj["value"] * 20
                    self.objects.remove(obj)

                elif obj_type == "oil":
                    self.slow_until = pygame.time.get_ticks() + 2200
                    self.bonus_score -= 20
                    self.objects.remove(obj)

                elif obj_type == "speed_bump":
                    self.slow_until = pygame.time.get_ticks() + 1800
                    self.objects.remove(obj)

                elif obj_type == "nitro_strip":
                    self.nitro_until = pygame.time.get_ticks() + 3500
                    self.bonus_score += 40
                    self.objects.remove(obj)

                else:
                    self.crash(obj)

        if self.powerup is not None:
            self.powerup["rect"].y += self.powerup["speed"]

            if pygame.time.get_ticks() - self.powerup["spawn_time"] > 8000:
                self.powerup = None

            elif self.powerup["rect"].top > HEIGHT + 80:
                self.powerup = None

            elif player.colliderect(self.powerup["rect"]):
                self.apply_powerup(self.powerup["type"])
                self.powerup = None

    # обновление игры
    def update_game(self):
        if self.screen_name != "game":
            return

        self.move_player()

        speed = self.road_speed()

        self.road_scroll += speed

        if self.road_scroll >= HEIGHT:
            self.road_scroll = 0

        self.distance += speed * 0.08

        if self.distance >= FINISH_DISTANCE:
            self.distance = FINISH_DISTANCE
            self.finished = True
            self.finish_game()
            return

        self.spawn_objects()
        self.update_objects()

    # рисование дороги
    def draw_road(self):
        y1 = int(self.road_scroll)
        y2 = y1 - HEIGHT

        self.screen.blit(self.road_image, (ROAD_X, y1))
        self.screen.blit(self.road_image, (ROAD_X, y2))

        pygame.draw.rect(self.screen, WHITE, (ROAD_X - 6, 0, 6, HEIGHT))
        pygame.draw.rect(self.screen, WHITE, (ROAD_X + ROAD_WIDTH, 0, 6, HEIGHT))

        for i in range(1, LANES):
            x = ROAD_X + i * LANE_WIDTH
            pygame.draw.line(self.screen, YELLOW, (x, 0), (x, HEIGHT), 2)

    # hud
    def draw_hud(self):
        pygame.draw.rect(self.screen, BLACK, (0, 0, WIDTH, 55))

        remaining = FINISH_DISTANCE - int(self.distance)

        text = (
            f"User: {self.username}   "
            f"Score: {self.final_score()}   "
            f"Coins: {self.coins}   "
            f"Distance: {int(self.distance)}m   "
            f"Left: {remaining}m   "
            f"Lives: {self.lives}"
        )

        label = self.small_font.render(text, True, WHITE)
        self.screen.blit(label, (15, 10))

        active = self.active_powerup_name()

        if active is not None:
            time_left = self.active_powerup_time()

            if time_left is None:
                power_text = f"Power-up: {active}"
            else:
                power_text = f"Power-up: {active} {time_left}s"

            label = self.small_font.render(power_text, True, YELLOW)
            self.screen.blit(label, (560, 32))

    # объекты дороги
    def draw_objects(self):
        for obj in self.objects:
            rect = obj["rect"]
            obj_type = obj["type"]

            if obj_type == "traffic":
                self.screen.blit(self.enemy_image, rect)

            elif obj_type == "coin":
                self.screen.blit(self.coin_image, rect)

                value_text = self.small_font.render(str(obj["value"]), True, BLACK)
                self.screen.blit(value_text, (rect.x + 10, rect.y + 5))

            elif obj_type == "barrier":
                pygame.draw.rect(self.screen, ORANGE, rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=5)
                pygame.draw.line(self.screen, BLACK, rect.topleft, rect.bottomright, 3)
                pygame.draw.line(self.screen, BLACK, rect.topright, rect.bottomleft, 3)

            elif obj_type == "oil":
                pygame.draw.ellipse(self.screen, BLACK, rect)
                pygame.draw.ellipse(self.screen, DARK_GRAY, rect.inflate(-12, -10))

            elif obj_type == "pothole":
                pygame.draw.ellipse(self.screen, DARK_GRAY, rect)
                pygame.draw.ellipse(self.screen, BLACK, rect.inflate(-8, -8))

            elif obj_type == "moving_barrier":
                pygame.draw.rect(self.screen, RED, rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=5)

            elif obj_type == "speed_bump":
                pygame.draw.rect(self.screen, YELLOW, rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=5)

            elif obj_type == "nitro_strip":
                pygame.draw.rect(self.screen, CYAN, rect, border_radius=5)
                pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=5)

                text = self.small_font.render("N", True, BLACK)
                self.screen.blit(text, (rect.x + 38, rect.y + 4))

        if self.powerup is not None:
            rect = self.powerup["rect"]
            power_type = self.powerup["type"]

            if power_type == "nitro":
                color = BLUE
                text = "N"

            elif power_type == "shield":
                color = PURPLE
                text = "S"

            else:
                color = GREEN
                text = "R"

            pygame.draw.rect(self.screen, color, rect, border_radius=6)
            pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=6)

            label = self.small_font.render(text, True, BLACK)
            self.screen.blit(label, (rect.x + 13, rect.y + 8))

    # игрок
    def draw_player(self):
        self.screen.blit(self.player_image, (self.player_x, self.player_y))

    # экран игры
    def draw_game(self):
        self.screen.fill((40, 120, 55))

        self.draw_road()
        self.draw_objects()
        self.draw_player()
        self.draw_hud()

    # экран меню
    def draw_menu(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("TSIS3 Racer Game", True, BLACK)
        self.screen.blit(title, (230, 70))

        label = self.small_font.render("Username:", True, BLACK)
        self.screen.blit(label, (250, 160))

        input_rect = pygame.Rect(350, 150, 210, 38)

        pygame.draw.rect(self.screen, WHITE, input_rect)
        pygame.draw.rect(self.screen, BLACK, input_rect, 2)

        name_text = self.small_font.render(self.username + "|", True, BLACK)
        self.screen.blit(name_text, (360, 160))

        self.play_button.draw(self.screen, self.small_font)
        self.leaderboard_button.draw(self.screen, self.small_font)
        self.settings_button.draw(self.screen, self.small_font)
        self.quit_button.draw(self.screen, self.small_font)

        hint = self.small_font.render("Use A/D or arrow keys to move", True, DARK_GRAY)
        self.screen.blit(hint, (290, 480))

    # экран game over
    def draw_game_over(self):
        self.screen.fill(WHITE)

        if self.finished:
            title = self.big_font.render("Finish!", True, GREEN)
        else:
            title = self.big_font.render("Game Over", True, RED)

        self.screen.blit(title, (300, 90))

        lines = [
            f"Score: {self.final_score()}",
            f"Distance: {int(self.distance)}m / {FINISH_DISTANCE}m",
            f"Coins: {self.coins}",
            f"Bonus: {self.bonus_score}"
        ]

        y = 180

        for line in lines:
            text = self.font.render(line, True, BLACK)
            self.screen.blit(text, (285, y))
            y += 42

        self.retry_button.draw(self.screen, self.small_font)
        self.menu_button.draw(self.screen, self.small_font)

    # экран leaderboard
    def draw_leaderboard(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("Leaderboard", True, BLACK)
        self.screen.blit(title, (270, 50))

        data = load_leaderboard()

        header = self.small_font.render("Rank   Name              Score      Distance", True, BLACK)
        self.screen.blit(header, (150, 130))

        y = 170

        if not data:
            empty = self.small_font.render("No scores yet", True, DARK_GRAY)
            self.screen.blit(empty, (330, 230))

        for index, row in enumerate(data):
            line = f"{index + 1:<6} {row['username']:<16} {row['score']:<10} {row['distance']}m"

            text = self.small_font.render(line, True, BLACK)
            self.screen.blit(text, (150, y))

            y += 30

        self.back_button.draw(self.screen, self.small_font)

    # экран настроек
    def draw_settings(self):
        self.screen.fill(WHITE)

        title = self.big_font.render("Settings", True, BLACK)
        self.screen.blit(title, (310, 80))

        if self.settings["sound"]:
            self.sound_button.text = "Sound: ON"
        else:
            self.sound_button.text = "Sound: OFF"

        self.color_button.text = "Car Color"
        self.difficulty_button.text = f"Difficulty: {self.settings['difficulty']}"

        self.sound_button.draw(self.screen, self.small_font)
        self.color_button.draw(self.screen, self.small_font)
        self.difficulty_button.draw(self.screen, self.small_font)
        self.save_back_button.draw(self.screen, self.small_font)

        color_rect = pygame.Rect(540, 277, 35, 30)

        pygame.draw.rect(self.screen, self.settings["car_color"], color_rect)
        pygame.draw.rect(self.screen, BLACK, color_rect, 2)

    # смена цвета
    def change_color(self):
        current = self.settings["car_color"]

        if current in CAR_COLORS:
            index = CAR_COLORS.index(current)
            self.settings["car_color"] = CAR_COLORS[(index + 1) % len(CAR_COLORS)]

        else:
            self.settings["car_color"] = CAR_COLORS[0]

    # смена сложности
    def change_difficulty(self):
        levels = ["Easy", "Normal", "Hard"]
        current = self.settings["difficulty"]

        if current in levels:
            index = levels.index(current)
            self.settings["difficulty"] = levels[(index + 1) % len(levels)]

        else:
            self.settings["difficulty"] = "Normal"

    # ввод имени
    def handle_username_input(self, event):
        if event.key == pygame.K_BACKSPACE:
            self.username = self.username[:-1]

        elif event.key == pygame.K_RETURN:
            if self.username.strip() != "":
                self.reset_game()
                self.screen_name = "game"

        else:
            if len(self.username) < 14:
                if event.unicode.isalnum() or event.unicode == "_":
                    self.username += event.unicode

    # клики меню
    def handle_menu_click(self, pos):
        if self.play_button.is_clicked(pos):
            if self.username.strip() != "":
                self.reset_game()
                self.screen_name = "game"

        elif self.leaderboard_button.is_clicked(pos):
            self.screen_name = "leaderboard"

        elif self.settings_button.is_clicked(pos):
            self.screen_name = "settings"

        elif self.quit_button.is_clicked(pos):
            pygame.quit()
            raise SystemExit

    # клики game over
    def handle_game_over_click(self, pos):
        if self.retry_button.is_clicked(pos):
            self.reset_game()
            self.screen_name = "game"

        elif self.menu_button.is_clicked(pos):
            self.screen_name = "menu"

    # клики настроек
    def handle_settings_click(self, pos):
        if self.sound_button.is_clicked(pos):
            self.settings["sound"] = not self.settings["sound"]
            self.update_music()

        elif self.color_button.is_clicked(pos):
            self.change_color()

        elif self.difficulty_button.is_clicked(pos):
            self.change_difficulty()

        elif self.save_back_button.is_clicked(pos):
            save_settings(self.settings)
            self.screen_name = "menu"

    # события
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                if self.screen_name == "menu":
                    self.handle_username_input(event)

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
                        if self.back_button.is_clicked(pos):
                            self.screen_name = "menu"

                    elif self.screen_name == "settings":
                        self.handle_settings_click(pos)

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
            self.update_game()
            self.draw()
            self.clock.tick(FPS)
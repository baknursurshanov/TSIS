# persistence.py
# сохранение настроек и таблицы рекордов

import json
import os


# пути к json файлам
SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"


# настройки по умолчанию
DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": [255, 105, 180],
    "difficulty": "Normal"
}


# создание файла настроек
def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)

        for key, value in DEFAULT_SETTINGS.items():
            if key not in settings:
                settings[key] = value

        return settings

    except Exception:
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()


# сохранение настроек
def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


# загрузка leaderboard
def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        save_leaderboard([])
        return []

    try:
        with open(LEADERBOARD_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except Exception:
        save_leaderboard([])
        return []


# сохранение leaderboard
def save_leaderboard(data):
    with open(LEADERBOARD_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# добавление результата
def add_score(username, score, distance, coins):
    data = load_leaderboard()

    data.append({
        "username": username,
        "score": score,
        "distance": int(distance),
        "coins": coins
    })

    data.sort(key=lambda item: item["score"], reverse=True)
    data = data[:10]

    save_leaderboard(data)
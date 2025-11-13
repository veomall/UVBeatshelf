"""
Конфигурация приложения BeatShelf
"""
import os
from pathlib import Path

# Базовые пути
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
TRACKS_DIR = DATA_DIR / 'tracks'
DB_PATH = DATA_DIR / 'beatshelf.db'

# Создание необходимых директорий
DATA_DIR.mkdir(exist_ok=True)
TRACKS_DIR.mkdir(exist_ok=True)

# Стили
STYLES_PATH = BASE_DIR / 'resources' / 'styles' / 'main.qss'

# Поддерживаемые форматы
SUPPORTED_AUDIO_FORMATS = ['.mp3', '.flac', '.wav', '.m4a', '.ogg', '.wma']

# Настройки плеера
DEFAULT_VOLUME = 70


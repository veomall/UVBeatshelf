"""
Управление файлами треков
"""
import shutil
from pathlib import Path
from typing import Optional
import uuid
import config


class FileManager:
    """Класс для управления файлами треков"""
    
    @staticmethod
    def copy_track_file(source_path: str) -> Optional[str]:
        """
        Копирует аудио файл в директорию проекта
        
        Args:
            source_path: Исходный путь к файлу
            
        Returns:
            Относительный путь к скопированному файлу или None при ошибке
        """
        try:
            source = Path(source_path)
            if not source.exists():
                print(f"Файл не найден: {source_path}")
                return None
            
            # Проверка формата
            if source.suffix.lower() not in config.SUPPORTED_AUDIO_FORMATS:
                print(f"Неподдерживаемый формат: {source.suffix}")
                return None
            
            # Генерация уникального имени файла
            unique_name = f"{uuid.uuid4()}{source.suffix}"
            destination = config.TRACKS_DIR / unique_name
            
            # Копирование файла
            shutil.copy2(source, destination)
            
            # Возврат относительного пути
            relative_path = str(destination.relative_to(config.BASE_DIR))
            return relative_path
            
        except Exception as e:
            print(f"Ошибка копирования файла {source_path}: {e}")
            return None
    
    @staticmethod
    def delete_track_file(file_path: str) -> bool:
        """
        Удаляет файл трека
        
        Args:
            file_path: Путь к файлу (относительный или абсолютный)
            
        Returns:
            True если файл успешно удален, False иначе
        """
        try:
            path = Path(file_path)
            if not path.is_absolute():
                path = config.BASE_DIR / file_path
            
            if path.exists():
                path.unlink()
                return True
            return False
            
        except Exception as e:
            print(f"Ошибка удаления файла {file_path}: {e}")
            return False
    
    @staticmethod
    def get_absolute_path(file_path: str) -> Path:
        """
        Преобразует относительный путь в абсолютный
        
        Args:
            file_path: Путь к файлу
            
        Returns:
            Абсолютный путь
        """
        path = Path(file_path)
        if not path.is_absolute():
            path = config.BASE_DIR / file_path
        return path


"""
Управление обложками альбомов
"""
from pathlib import Path
from typing import Optional
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import QByteArray, QBuffer, QIODevice
from mutagen import File
import config


class CoverManager:
    """Класс для работы с обложками альбомов"""
    
    @staticmethod
    def extract_cover_from_file(file_path: str) -> Optional[QPixmap]:
        """
        Извлекает обложку из аудио файла
        
        Args:
            file_path: Путь к аудио файлу
            
        Returns:
            QPixmap с обложкой или None
        """
        try:
            audio = File(file_path)
            if audio is None:
                return None
            
            # Разные форматы хранят обложки по-разному
            cover_data = None
            
            # MP3 (ID3)
            if hasattr(audio, 'tags') and audio.tags:
                # APIC для MP3
                for key in audio.tags.keys():
                    if key.startswith('APIC'):
                        cover_data = audio.tags[key].data
                        break
                
                # Для MP4/M4A
                if cover_data is None and 'covr' in audio.tags:
                    cover_data = bytes(audio.tags['covr'][0])
            
            # FLAC
            if cover_data is None and hasattr(audio, 'pictures') and audio.pictures:
                cover_data = audio.pictures[0].data
            
            if cover_data:
                # Преобразуем байты в QPixmap
                qimage = QImage()
                qimage.loadFromData(cover_data)
                if not qimage.isNull():
                    return QPixmap.fromImage(qimage)
            
        except Exception as e:
            print(f"Ошибка извлечения обложки из {file_path}: {e}")
        
        return None
    
    @staticmethod
    def get_default_cover() -> QPixmap:
        """
        Возвращает обложку по умолчанию
        
        Returns:
            QPixmap с дефолтной обложкой
        """
        # Создаем простую обложку по умолчанию
        pixmap = QPixmap(300, 300)
        pixmap.fill('#282828')  # Темно-серый фон
        return pixmap
    
    @staticmethod
    def save_cover_data(cover_data: bytes, album_id: int) -> Optional[str]:
        """
        Сохраняет данные обложки в файл
        
        Args:
            cover_data: Байты изображения
            album_id: ID альбома
            
        Returns:
            Путь к сохраненному файлу или None
        """
        try:
            covers_dir = config.DATA_DIR / 'covers'
            covers_dir.mkdir(exist_ok=True)
            
            cover_path = covers_dir / f'album_{album_id}.jpg'
            
            with open(cover_path, 'wb') as f:
                f.write(cover_data)
            
            return str(cover_path.relative_to(config.BASE_DIR))
            
        except Exception as e:
            print(f"Ошибка сохранения обложки: {e}")
            return None
    
    @staticmethod
    def load_cover_from_path(cover_path: str) -> Optional[QPixmap]:
        """
        Загружает обложку из файла
        
        Args:
            cover_path: Путь к файлу обложки
            
        Returns:
            QPixmap или None
        """
        try:
            path = Path(cover_path)
            if not path.is_absolute():
                path = config.BASE_DIR / cover_path
            
            if path.exists():
                return QPixmap(str(path))
        except Exception as e:
            print(f"Ошибка загрузки обложки: {e}")
        
        return None


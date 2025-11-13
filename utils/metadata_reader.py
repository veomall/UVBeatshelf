"""
Чтение метаданных из аудио файлов
"""
from mutagen import File
from mutagen.mp3 import MP3
from mutagen.flac import FLAC
from mutagen.mp4 import MP4
from pathlib import Path
from typing import Dict, Optional


class MetadataReader:
    """Класс для извлечения метаданных из аудио файлов"""
    
    @staticmethod
    def read_metadata(file_path: str) -> Dict[str, any]:
        """
        Извлекает метаданные из аудио файла
        
        Args:
            file_path: Путь к аудио файлу
            
        Returns:
            Словарь с метаданными
        """
        try:
            audio = File(file_path)
            if audio is None:
                return MetadataReader._get_empty_metadata()
            
            metadata = {
                'title': '',
                'artist': '',
                'album': '',
                'year': None,
                'genre': '',
                'track_number': None,
                'duration': 0
            }
            
            # Получение длительности
            if hasattr(audio.info, 'length'):
                metadata['duration'] = int(audio.info.length)
            
            # Извлечение тегов
            if audio.tags:
                # Title
                metadata['title'] = MetadataReader._get_tag(
                    audio.tags, ['TIT2', 'title', '\xa9nam', 'TITLE']
                )
                
                # Artist
                metadata['artist'] = MetadataReader._get_tag(
                    audio.tags, ['TPE1', 'artist', '\xa9ART', 'ARTIST']
                )
                
                # Album
                metadata['album'] = MetadataReader._get_tag(
                    audio.tags, ['TALB', 'album', '\xa9alb', 'ALBUM']
                )
                
                # Year
                year_str = MetadataReader._get_tag(
                    audio.tags, ['TDRC', 'date', '\xa9day', 'DATE']
                )
                if year_str:
                    try:
                        metadata['year'] = int(str(year_str)[:4])
                    except (ValueError, TypeError):
                        pass
                
                # Genre
                metadata['genre'] = MetadataReader._get_tag(
                    audio.tags, ['TCON', 'genre', '\xa9gen', 'GENRE']
                )
                
                # Track number
                track_str = MetadataReader._get_tag(
                    audio.tags, ['TRCK', 'tracknumber', 'trkn', 'TRACKNUMBER']
                )
                if track_str:
                    try:
                        # Формат может быть "1/10" или просто "1"
                        track_num = str(track_str).split('/')[0]
                        metadata['track_number'] = int(track_num)
                    except (ValueError, TypeError):
                        pass
                
                # Lyrics (текст песни)
                lyrics = MetadataReader._get_tag(
                    audio.tags, ['USLT', 'lyrics', 'LYRICS', 'Lyrics', '©lyr', 'USLT::eng', 'USLT::XXX']
                )
                metadata['lyrics'] = str(lyrics) if lyrics else ''
            
            # Если название не найдено, использовать имя файла
            if not metadata['title']:
                metadata['title'] = Path(file_path).stem
            
            return metadata
            
        except Exception as e:
            print(f"Ошибка чтения метаданных из {file_path}: {e}")
            return MetadataReader._get_empty_metadata()
    
    @staticmethod
    def _get_tag(tags, keys: list) -> str:
        """Получение значения тега по списку возможных ключей"""
        for key in keys:
            if key in tags:
                value = tags[key]
                if isinstance(value, list) and len(value) > 0:
                    return str(value[0])
                return str(value)
        return ''
    
    @staticmethod
    def _get_empty_metadata() -> Dict[str, any]:
        """Возвращает пустую структуру метаданных"""
        return {
            'title': '',
            'artist': '',
            'album': '',
            'year': None,
            'genre': '',
            'track_number': None,
            'duration': 0,
            'lyrics': ''
        }


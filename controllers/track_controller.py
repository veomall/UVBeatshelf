"""
Контроллер для управления треками
"""
from typing import List, Optional
from models import Track
from database import DatabaseManager
from utils import MetadataReader, FileManager


class TrackController:
    """Контроллер для работы с треками"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.metadata_reader = MetadataReader()
        self.file_manager = FileManager()
    
    def add_track_from_file(self, file_path: str, track_data: dict) -> Optional[int]:
        """
        Добавляет трек из файла
        
        Args:
            file_path: Путь к исходному файлу
            track_data: Словарь с данными трека (может переопределять метаданные)
            
        Returns:
            ID добавленного трека или None при ошибке
        """
        # Копируем файл в проект
        copied_path = self.file_manager.copy_track_file(file_path)
        if not copied_path:
            return None
        
        # Создаем объект трека
        track = Track(
            title=track_data.get('title', ''),
            artist_id=track_data.get('artist_id'),
            album_id=track_data.get('album_id'),
            duration=track_data.get('duration', 0),
            file_path=copied_path,
            year=track_data.get('year'),
            genre=track_data.get('genre', ''),
            track_number=track_data.get('track_number'),
            lyrics=track_data.get('lyrics', '')  # Добавляем lyrics
        )
        
        # Сохраняем в базу данных
        track_id = self.db.add_track(track)
        return track_id
    
    def read_metadata(self, file_path: str) -> dict:
        """Читает метаданные из файла"""
        return self.metadata_reader.read_metadata(file_path)
    
    def get_all_tracks(self) -> List[Track]:
        """Получает все треки"""
        return self.db.get_all_tracks()
    
    def search_tracks(self, query: str) -> List[Track]:
        """Ищет треки по запросу"""
        if not query:
            return self.get_all_tracks()
        return self.db.search_tracks(query)
    
    def delete_track(self, track: Track) -> bool:
        """
        Удаляет трек
        
        Args:
            track: Объект трека для удаления
            
        Returns:
            True если трек успешно удален
        """
        # Удаляем из базы данных
        if self.db.delete_track(track.id):
            # Удаляем файл
            self.file_manager.delete_track_file(track.file_path)
            return True
        return False
    
    def get_track_file_path(self, track: Track) -> str:
        """Получает абсолютный путь к файлу трека"""
        return str(self.file_manager.get_absolute_path(track.file_path))
    
    def get_track_by_id(self, track_id: int) -> Optional[Track]:
        """Получает трек по ID"""
        return self.db.get_track_by_id(track_id)


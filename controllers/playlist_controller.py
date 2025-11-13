"""
Контроллер для управления плейлистами
"""
from typing import List
from models import Playlist
from database import DatabaseManager


class PlaylistController:
    """Контроллер для работы с плейлистами"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_playlist(self, name: str, description: str = "") -> int:
        """
        Создает новый плейлист
        
        Args:
            name: Название плейлиста
            description: Описание
            
        Returns:
            ID созданного плейлиста
        """
        playlist = Playlist(name=name, description=description)
        return self.db.add_playlist(playlist)
    
    def get_all_playlists(self) -> List[Playlist]:
        """Получает все плейлисты"""
        return self.db.get_all_playlists()
    
    def add_track_to_playlist(self, playlist_id: int, track_id: int):
        """Добавляет трек в плейлист"""
        self.db.add_track_to_playlist(playlist_id, track_id)
    
    def get_playlist_tracks(self, playlist_id: int):
        """Получает треки плейлиста"""
        track_ids = self.db.get_playlist_track_ids(playlist_id)
        # Можно расширить для получения полных объектов Track
        return track_ids
    
    def update_playlist_tracks(self, playlist_id: int, track_ids: List[int]):
        """Обновляет порядок треков в плейлисте"""
        self.db.update_playlist_tracks(playlist_id, track_ids)


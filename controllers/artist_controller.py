"""
Контроллер для управления исполнителями
"""
from typing import List, Optional
from models import Artist, Album, Track
from database import DatabaseManager


class ArtistController:
    """Контроллер для работы с исполнителями"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def add_artist(self, name: str, bio: str = "", country: str = "") -> int:
        """
        Добавляет нового исполнителя
        
        Args:
            name: Имя исполнителя
            bio: Биография
            country: Страна
            
        Returns:
            ID добавленного исполнителя
        """
        artist = Artist(name=name, bio=bio, country=country)
        return self.db.add_artist(artist)
    
    def get_or_create_artist(self, name: str) -> int:
        """
        Получает ID исполнителя или создает нового
        
        Args:
            name: Имя исполнителя
            
        Returns:
            ID исполнителя
        """
        artist = self.db.get_artist_by_name(name)
        if artist:
            return artist.id
        return self.add_artist(name)
    
    def get_all_artists(self) -> List[Artist]:
        """Получает всех исполнителей"""
        return self.db.get_all_artists()
    
    def search_artists(self, query: str) -> List[Artist]:
        """Ищет исполнителей по запросу"""
        if not query:
            return self.get_all_artists()
        return self.db.search_artists(query)
    
    def get_artist_albums(self, artist_id: int) -> List[Album]:
        """Получает все альбомы исполнителя"""
        return self.db.get_albums_by_artist(artist_id)
    
    def get_artist_tracks(self, artist_id: int) -> List[Track]:
        """Получает все треки исполнителя"""
        return self.db.get_tracks_by_artist(artist_id)
    
    def get_tracks_by_album(self, album_id: int) -> List[Track]:
        """Получает все треки альбома"""
        return self.db.get_tracks_by_album(album_id)
    
    def get_or_create_album(self, title: str, artist_id: int, year: int = None, genre: str = "") -> int:
        """
        Получает ID альбома или создает новый
        
        Args:
            title: Название альбома
            artist_id: ID исполнителя
            year: Год выпуска
            genre: Жанр
            
        Returns:
            ID альбома
        """
        album = self.db.get_album_by_title_and_artist(title, artist_id)
        if album:
            return album.id
        
        from models import Album
        new_album = Album(title=title, artist_id=artist_id, year=year, genre=genre)
        return self.db.add_album(new_album)


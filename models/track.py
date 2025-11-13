"""
Модель трека
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Track:
    """Класс для представления музыкального трека"""
    id: Optional[int] = None
    title: str = ""
    artist_id: Optional[int] = None
    artist_name: str = ""
    album_id: Optional[int] = None
    album_name: str = ""
    duration: int = 0  # в секундах
    file_path: str = ""
    year: Optional[int] = None
    genre: str = ""
    track_number: Optional[int] = None
    lyrics: str = ""  # Текст песни
    cover_path: Optional[str] = None  # Путь к обложке
    
    def format_duration(self) -> str:
        """Форматирование длительности в MM:SS"""
        minutes = self.duration // 60
        seconds = self.duration % 60
        return f"{minutes}:{seconds:02d}"
    
    def __str__(self):
        return f"{self.artist_name} - {self.title}"


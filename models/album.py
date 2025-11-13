"""
Модель альбома
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Album:
    """Класс для представления альбома"""
    id: Optional[int] = None
    title: str = ""
    artist_id: Optional[int] = None
    year: Optional[int] = None
    genre: str = ""
    
    def __str__(self):
        return self.title


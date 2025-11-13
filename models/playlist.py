"""
Модель плейлиста
"""
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Playlist:
    """Класс для представления плейлиста"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    track_ids: List[int] = None
    
    def __post_init__(self):
        if self.track_ids is None:
            self.track_ids = []
    
    def __str__(self):
        return self.name


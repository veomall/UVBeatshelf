"""
Модель исполнителя
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Artist:
    """Класс для представления исполнителя"""
    id: Optional[int] = None
    name: str = ""
    bio: str = ""
    country: str = ""
    
    def __str__(self):
        return self.name


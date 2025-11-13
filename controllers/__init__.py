"""
Контроллеры для BeatShelf
"""
from .track_controller import TrackController
from .artist_controller import ArtistController
from .playlist_controller import PlaylistController
from .player_controller import PlayerController

__all__ = ['TrackController', 'ArtistController', 'PlaylistController', 'PlayerController']


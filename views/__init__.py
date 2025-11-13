"""
Представления (Views) для BeatShelf
"""
from .player_bar import PlayerBar
from .add_track_dialog import AddTrackDialog
from .add_artist_dialog import AddArtistDialog
from .search_view import SearchView
from .tracks_view import TracksView
from .playlists_view import PlaylistsView
from .artist_view import ArtistView
from .artists_list_view import ArtistsListView
from .track_info_panel import TrackInfoPanel
from .track_item_widget import TrackItemWidget
from .album_card import AlbumCard
from .custom_title_bar import CustomTitleBar
from .main_window import MainWindow

__all__ = [
    'MainWindow',
    'PlayerBar',
    'AddTrackDialog',
    'AddArtistDialog',
    'SearchView',
    'TracksView',
    'PlaylistsView',
    'ArtistView',
    'ArtistsListView',
    'TrackInfoPanel',
    'TrackItemWidget',
    'AlbumCard',
    'CustomTitleBar'
]


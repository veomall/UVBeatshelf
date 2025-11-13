"""
Вкладка поиска
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, 
                             QLabel, QScrollArea, QPushButton, QTabWidget, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from controllers import TrackController, ArtistController
from models import Track, Artist
from .track_item_widget import TrackItemWidget
from resources.icons_helper import IconHelper
from utils import CoverManager


class SearchView(QWidget):
    """Вкладка поиска треков и исполнителей"""
    
    track_selected = pyqtSignal(Track, list)  # Трек и список всех треков
    track_clicked = pyqtSignal(Track)  # Для открытия боковой панели
    artist_selected = pyqtSignal(Artist)
    add_to_playlist_requested = pyqtSignal(Track)
    
    def __init__(self, track_controller: TrackController, artist_controller: ArtistController):
        super().__init__()
        self.track_controller = track_controller
        self.artist_controller = artist_controller
        self.cover_manager = CoverManager()
        self.current_tracks = []
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 16, 24, 4)
        layout.setSpacing(8)
        
        # Заголовок
        title = QLabel("Поиск")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        
        # Поле поиска
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Что хотите послушать?")
        self.search_input.textChanged.connect(self.perform_search)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: #242424;
                border: none;
                border-radius: 24px;
                padding: 14px 24px;
                color: #ffffff;
                font-size: 15px;
            }
            QLineEdit:focus {
                background-color: #2a2a2a;
                border: 2px solid #ffffff;
            }
        """)
        layout.addWidget(self.search_input)
        
        # Вкладки результатов
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: transparent;
            }
            QTabBar::tab {
                background-color: transparent;
                color: #b3b3b3;
                padding: 12px 24px;
                border: none;
                font-size: 14px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                color: #ffffff;
                border-bottom: 2px solid #1db954;
            }
            QTabBar::tab:hover {
                color: #ffffff;
            }
        """)
        
        # Вкладка треков
        tracks_tab = QWidget()
        tracks_layout = QVBoxLayout()
        tracks_layout.setContentsMargins(0, 16, 0, 0)
        
        self.tracks_scroll = QScrollArea()
        self.tracks_scroll.setWidgetResizable(True)
        self.tracks_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tracks_scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.tracks_widget = QWidget()
        self.tracks_layout = QVBoxLayout()
        self.tracks_layout.setContentsMargins(0, 0, 0, 0)
        self.tracks_layout.setSpacing(4)
        self.tracks_widget.setLayout(self.tracks_layout)
        self.tracks_scroll.setWidget(self.tracks_widget)
        
        tracks_layout.addWidget(self.tracks_scroll)
        tracks_tab.setLayout(tracks_layout)
        
        # Вкладка исполнителей
        artists_tab = QWidget()
        artists_layout = QVBoxLayout()
        artists_layout.setContentsMargins(0, 16, 0, 0)
        
        self.artists_scroll = QScrollArea()
        self.artists_scroll.setWidgetResizable(True)
        self.artists_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.artists_scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.artists_widget = QWidget()
        self.artists_layout = QVBoxLayout()
        self.artists_layout.setContentsMargins(0, 0, 0, 0)
        self.artists_layout.setSpacing(8)
        self.artists_widget.setLayout(self.artists_layout)
        self.artists_scroll.setWidget(self.artists_widget)
        
        artists_layout.addWidget(self.artists_scroll)
        artists_tab.setLayout(artists_layout)
        
        self.tabs.addTab(tracks_tab, "Треки")
        self.tabs.addTab(artists_tab, "Исполнители")
        
        layout.addWidget(self.tabs)
        
        self.setLayout(layout)
        
        # Инициализация - показываем все треки и исполнителей
        self.perform_search("")
    
    def perform_search(self, query: str):
        """Выполняет поиск по запросу"""
        # Поиск треков
        tracks = self.track_controller.search_tracks(query)
        self.update_tracks_list(tracks)
        
        # Поиск исполнителей
        artists = self.artist_controller.search_artists(query)
        self.update_artists_list(artists)
    
    def update_tracks_list(self, tracks: list):
        """Обновляет список треков"""
        # Очищаем предыдущие треки
        while self.tracks_layout.count() > 0:
            item = self.tracks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.current_tracks = tracks
        
        # Добавляем новые треки
        for track in tracks:
            # Загружаем обложку
            file_path = self.track_controller.get_track_file_path(track)
            cover = self.cover_manager.extract_cover_from_file(file_path)
            
            track_widget = TrackItemWidget(track, cover=cover, show_album=True, show_cover=True)
            track_widget.play_clicked.connect(lambda t: self.track_selected.emit(t, self.current_tracks))
            track_widget.track_clicked.connect(self.track_clicked.emit)
            track_widget.add_to_playlist_requested.connect(self.add_to_playlist_requested.emit)
            self.tracks_layout.addWidget(track_widget)
        
        self.tracks_layout.addStretch()
        
        if not tracks:
            no_results = QLabel("Ничего не найдено")
            no_results.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_results.setStyleSheet("color: #b3b3b3; padding: 40px; font-size: 16px;")
            self.tracks_layout.addWidget(no_results)
    
    def update_artists_list(self, artists: list):
        """Обновляет список исполнителей"""
        # Очищаем предыдущих исполнителей
        while self.artists_layout.count() > 0:
            item = self.artists_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Добавляем новых исполнителей
        for artist in artists:
            artist_widget = self.create_artist_widget(artist)
            self.artists_layout.addWidget(artist_widget)
        
        self.artists_layout.addStretch()
        
        if not artists:
            no_results = QLabel("Ничего не найдено")
            no_results.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_results.setStyleSheet("color: #b3b3b3; padding: 40px; font-size: 16px;")
            self.artists_layout.addWidget(no_results)
    
    def create_artist_widget(self, artist: Artist) -> QWidget:
        """Создает виджет исполнителя"""
        widget = QFrame()
        widget.setObjectName("artistItem")
        widget.setCursor(Qt.CursorShape.PointingHandCursor)
        widget.setStyleSheet("""
            QFrame#artistItem {
                background-color: transparent;
                border-radius: 4px;
                padding: 12px;
            }
            QFrame#artistItem:hover {
                background-color: #282828;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        
        # Иконка исполнителя
        icon_label = QLabel()
        icon_label.setPixmap(IconHelper.get_pixmap("artist", "#b3b3b3", 32))
        icon_label.setStyleSheet("background-color: #282828; padding: 12px; border-radius: 28px;")
        icon_label.setFixedSize(56, 56)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # Информация
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        name_label = QLabel(artist.name)
        name_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #ffffff; background-color: transparent;")
        info_layout.addWidget(name_label)
        
        country_label = QLabel(artist.country if artist.country else "Исполнитель")
        country_label.setStyleSheet("font-size: 12px; color: #b3b3b3; background-color: transparent;")
        info_layout.addWidget(country_label)
        
        layout.addLayout(info_layout, 1)
        
        widget.setLayout(layout)
        
        # Обработчик клика
        widget.mousePressEvent = lambda event: self.artist_selected.emit(artist) if event.button() == Qt.MouseButton.LeftButton else None
        
        return widget

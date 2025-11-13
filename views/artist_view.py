"""
Представление для отображения информации об исполнителе
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QScrollArea, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from controllers import ArtistController, TrackController
from models import Artist, Track
from views.album_card import AlbumCard
from views.track_item_widget import TrackItemWidget
from utils import CoverManager
from resources.icons_helper import IconHelper


class ArtistView(QWidget):
    """Представление страницы исполнителя"""
    
    # Сигналы
    track_selected = pyqtSignal(Track, list)
    back_clicked = pyqtSignal()
    track_clicked = pyqtSignal(Track)
    add_to_playlist_requested = pyqtSignal(Track)
    
    def __init__(self, artist_controller: ArtistController, track_controller: TrackController):
        super().__init__()
        self.artist_controller = artist_controller
        self.track_controller = track_controller
        self.cover_manager = CoverManager()
        self.current_artist = None
        self.current_tracks = []
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        # Главный layout для всей страницы
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Создаем прокручиваемую область для всего содержимого
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        # Контейнер для всего содержимого
        content_widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(8)
        
        # Кнопка назад
        back_button = QPushButton("← Назад")
        back_button.clicked.connect(self.back_clicked.emit)
        back_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #ffffff;
                border: none;
                font-size: 14px;
                padding: 8px 16px;
                text-align: left;
            }
            QPushButton:hover {
                color: #1db954;
            }
        """)
        layout.addWidget(back_button)
        
        # Информация об исполнителе
        self.artist_name_label = QLabel()
        self.artist_name_label.setObjectName("pageTitle")
        layout.addWidget(self.artist_name_label)
        
        self.artist_country_label = QLabel()
        self.artist_country_label.setStyleSheet("color: #b3b3b3; background-color: transparent; font-size: 14px;")
        layout.addWidget(self.artist_country_label)
        
        self.artist_bio_label = QLabel()
        self.artist_bio_label.setWordWrap(True)
        self.artist_bio_label.setStyleSheet("background-color: transparent; padding: 10px 0; color: #e0e0e0;")
        layout.addWidget(self.artist_bio_label)
        
        # Раздел альбомов
        albums_title = QLabel("Альбомы")
        albums_title.setObjectName("sectionTitle")
        layout.addWidget(albums_title)
        
        # Горизонтальная прокрутка для альбомов
        albums_scroll = QScrollArea()
        albums_scroll.setWidgetResizable(True)
        albums_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        albums_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        albums_scroll.setFixedHeight(260)
        albums_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        albums_widget = QWidget()
        self.albums_layout = QHBoxLayout()
        self.albums_layout.setSpacing(16)
        self.albums_layout.setContentsMargins(0, 0, 0, 0)
        self.albums_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        albums_widget.setLayout(self.albums_layout)
        
        albums_scroll.setWidget(albums_widget)
        layout.addWidget(albums_scroll)
        
        # Раздел треков
        tracks_title = QLabel("Все треки")
        tracks_title.setObjectName("sectionTitle")
        layout.addWidget(tracks_title)
        
        # Layout для треков (БЕЗ отдельной прокрутки)
        self.tracks_layout = QVBoxLayout()
        self.tracks_layout.setSpacing(4)
        self.tracks_layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(self.tracks_layout)
        
        content_widget.setLayout(layout)
        scroll_area.setWidget(content_widget)
        
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)
    
    def load_artist(self, artist: Artist):
        """Загружает информацию об исполнителе"""
        self.current_artist = artist
        
        # Отображаем информацию
        self.artist_name_label.setText(artist.name)
        self.artist_country_label.setText(artist.country if artist.country else "")
        self.artist_bio_label.setText(artist.bio if artist.bio else "")
        
        # Загружаем альбомы
        self.load_albums()
        
        # Загружаем треки
        self.load_tracks()
    
    def load_albums(self):
        """Загружает альбомы исполнителя"""
        # Очищаем предыдущие альбомы
        while self.albums_layout.count() > 0:
            item = self.albums_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        albums = self.artist_controller.get_artist_albums(self.current_artist.id)
        
        for album in albums:
            # Получаем обложку из первого трека альбома
            album_tracks = self.artist_controller.get_tracks_by_album(album.id)
            cover = None
            if album_tracks:
                first_track = album_tracks[0]
                file_path = self.track_controller.get_track_file_path(first_track)
                cover = self.cover_manager.extract_cover_from_file(file_path)
            
            album_card = AlbumCard(album, cover)
            album_card.clicked.connect(lambda a=album: self.on_album_clicked(a))
            self.albums_layout.addWidget(album_card)
        
        self.albums_layout.addStretch()
    
    def load_tracks(self):
        """Загружает все треки исполнителя"""
        # Очищаем предыдущие треки
        while self.tracks_layout.count() > 0:
            item = self.tracks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.current_tracks = self.artist_controller.get_artist_tracks(self.current_artist.id)
        
        for track in self.current_tracks:
            # Загружаем обложку из файла трека
            file_path = self.track_controller.get_track_file_path(track)
            cover = self.cover_manager.extract_cover_from_file(file_path)
            
            track_widget = TrackItemWidget(track, show_album=True, cover=cover, show_cover=True)
            track_widget.play_clicked.connect(lambda t: self.track_selected.emit(t, self.current_tracks))
            track_widget.track_clicked.connect(self.track_clicked.emit)
            track_widget.add_to_playlist_requested.connect(self.add_to_playlist_requested.emit)
            self.tracks_layout.addWidget(track_widget)
    
    def on_album_clicked(self, album):
        """Обработчик клика по альбому"""
        # Получаем треки альбома
        album_tracks = self.artist_controller.get_tracks_by_album(album.id)
        if album_tracks:
            self.track_selected.emit(album_tracks[0], album_tracks)

"""
Вкладка со списком всех исполнителей
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QScrollArea, 
                             QFrame, QHBoxLayout, QPushButton, QGridLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from controllers import ArtistController
from models import Artist
from resources.icons_helper import IconHelper


class ArtistsListView(QWidget):
    """Вкладка со всеми исполнителями"""
    
    artist_selected = pyqtSignal(Artist)
    
    def __init__(self, artist_controller: ArtistController):
        super().__init__()
        self.artist_controller = artist_controller
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 8)
        layout.setSpacing(12)
        
        # Заголовок
        title = QLabel("Исполнители")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        
        # Прокручиваемая область
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_widget = QWidget()
        self.artists_layout = QGridLayout()
        self.artists_layout.setSpacing(16)
        self.artists_layout.setContentsMargins(0, 0, 0, 0)
        scroll_widget.setLayout(self.artists_layout)
        
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        self.setLayout(layout)
        
        # Загружаем исполнителей
        self.load_artists()
    
    def load_artists(self):
        """Загружает всех исполнителей"""
        # Очищаем предыдущих
        while self.artists_layout.count() > 0:
            item = self.artists_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        artists = self.artist_controller.get_all_artists()
        
        # Добавляем карточки исполнителей в сетку (3 колонки)
        row = 0
        col = 0
        for artist in artists:
            artist_card = self.create_artist_card(artist)
            self.artists_layout.addWidget(artist_card, row, col)
            
            col += 1
            if col >= 3:
                col = 0
                row += 1
        
        # Если нет исполнителей
        if not artists:
            no_artists = QLabel("Нет исполнителей.\nДобавьте через кнопку '+ Добавить исполнителя'")
            no_artists.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_artists.setStyleSheet("color: #b3b3b3; font-size: 16px; padding: 40px;")
            self.artists_layout.addWidget(no_artists, 0, 0, 1, 3)
    
    def create_artist_card(self, artist: Artist) -> QWidget:
        """Создает карточку исполнителя"""
        card = QFrame()
        card.setObjectName("artistCard")
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setFixedSize(200, 240)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)
        
        # Иконка исполнителя
        icon_label = QLabel()
        icon_label.setFixedSize(160, 160)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Используем иконку артиста
        pixmap = IconHelper.get_pixmap("artist", "#b3b3b3", 80)
        icon_label.setPixmap(pixmap)
        icon_label.setStyleSheet("""
            background-color: #282828;
            border-radius: 80px;
            padding: 40px;
        """)
        layout.addWidget(icon_label)
        
        # Имя исполнителя
        name_label = QLabel(artist.name)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #ffffff;
            background-color: transparent;
        """)
        name_label.setMaximumHeight(40)
        layout.addWidget(name_label)
        
        layout.addStretch()
        card.setLayout(layout)
        
        # Стили карточки
        card.setStyleSheet("""
            QFrame#artistCard {
                background-color: #181818;
                border-radius: 8px;
            }
            QFrame#artistCard:hover {
                background-color: #282828;
            }
        """)
        
        # Клик по карточке
        card.mousePressEvent = lambda event: self.artist_selected.emit(artist) if event.button() == Qt.MouseButton.LeftButton else None
        
        return card
    
    def refresh(self):
        """Обновляет список исполнителей"""
        self.load_artists()


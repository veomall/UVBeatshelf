"""
Виджет для отображения трека в списке
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QMenu
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from models import Track
from resources.icons_helper import IconHelper


class TrackItemWidget(QWidget):
    """Красивый виджет для отображения трека в списке"""
    
    play_clicked = pyqtSignal(Track)
    track_clicked = pyqtSignal(Track)
    delete_requested = pyqtSignal(Track)
    add_to_playlist_requested = pyqtSignal(Track)
    
    def __init__(self, track: Track, cover: QPixmap = None, show_album: bool = True, show_cover: bool = True):
        super().__init__()
        self.track = track
        self.show_cover = show_cover
        self.init_ui(cover, show_album)
    
    def init_ui(self, cover: QPixmap, show_album: bool):
        """Инициализация интерфейса"""
        self.setObjectName("trackItem")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(16)
        
        # Кнопка воспроизведения
        self.play_button = QPushButton()
        self.play_button.setObjectName("playTrackButton")
        self.play_button.setFixedSize(40, 40)
        self.play_button.setIcon(IconHelper.get_icon("play", "#000000", 20))
        self.play_button.clicked.connect(lambda: self.play_clicked.emit(self.track))
        layout.addWidget(self.play_button)
        
        # Обложка
        if self.show_cover:
            cover_label = QLabel()
            cover_label.setFixedSize(48, 48)
            if cover and not cover.isNull():
                cover_label.setPixmap(cover.scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio, 
                                                  Qt.TransformationMode.SmoothTransformation))
            else:
                cover_label.setText("♪")
                cover_label.setStyleSheet("""
                    background-color: #282828;
                    border-radius: 4px;
                    color: #b3b3b3;
                    font-size: 20px;
                """)
                cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(cover_label)
        
        # Информация о треке
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        # Название трека
        title_label = QLabel(self.track.title)
        title_label.setObjectName("trackTitle")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #ffffff;")
        info_layout.addWidget(title_label)
        
        # Исполнитель и альбом
        artist_text = self.track.artist_name if self.track.artist_name else "Неизвестный исполнитель"
        if show_album and self.track.album_name:
            artist_text += f" • {self.track.album_name}"
        
        artist_label = QLabel(artist_text)
        artist_label.setObjectName("trackArtist")
        artist_label.setStyleSheet("font-size: 12px; color: #b3b3b3;")
        info_layout.addWidget(artist_label)
        
        layout.addLayout(info_layout, 1)
        
        # Длительность
        duration_label = QLabel(self.track.format_duration())
        duration_label.setStyleSheet("color: #b3b3b3; font-size: 12px;")
        layout.addWidget(duration_label)
        
        self.setLayout(layout)
    
    def mousePressEvent(self, event):
        """Обработка клика по треку"""
        if event.button() == Qt.MouseButton.LeftButton:
            # Проверяем, не кликнули ли по кнопке воспроизведения
            if not self.play_button.geometry().contains(event.pos()):
                self.track_clicked.emit(self.track)
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """При наведении мыши"""
        self.setStyleSheet("QWidget#trackItem { background-color: #282828; }")
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """При уходе мыши"""
        self.setStyleSheet("QWidget#trackItem { background-color: transparent; }")
        super().leaveEvent(event)
    
    def contextMenuEvent(self, event):
        """Обработка контекстного меню (правый клик)"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #282828;
                border: 1px solid #404040;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                padding: 8px 24px;
                color: #ffffff;
                border-radius: 2px;
            }
            QMenu::item:selected {
                background-color: #1db954;
            }
        """)
        
        # Добавить в плейлист
        add_to_playlist_action = menu.addAction("Добавить в плейлист")
        add_to_playlist_action.setIcon(IconHelper.get_icon("playlist", "#ffffff", 16))
        
        menu.addSeparator()
        
        # Удалить
        delete_action = menu.addAction("Удалить трек")
        delete_action.setIcon(IconHelper.get_icon("delete", "#ff4444", 16))
        
        action = menu.exec(event.globalPos())
        
        if action == add_to_playlist_action:
            self.add_to_playlist_requested.emit(self.track)
        elif action == delete_action:
            self.delete_requested.emit(self.track)


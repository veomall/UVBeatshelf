"""
Боковая панель с информацией о треке
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QScrollArea, 
                             QTextEdit, QPushButton, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from models import Track
from resources.icons_helper import IconHelper


class TrackInfoPanel(QWidget):
    """Панель с информацией о треке (обложка, текст песни)"""
    
    closed = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.current_track = None
        self.setObjectName("trackInfoPanel")
        self.init_ui()
        self.hide()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Кнопка закрытия
        close_button = QPushButton()
        close_button.setIcon(IconHelper.get_icon("back", "#b3b3b3", 16))
        close_button.setObjectName("closeButton")
        close_button.setFixedSize(32, 32)
        close_button.clicked.connect(self.close_panel)
        layout.addWidget(close_button, 0, Qt.AlignmentFlag.AlignRight)
        
        # Обложка
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(250, 250)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setStyleSheet("border-radius: 8px;")
        layout.addWidget(self.cover_label, 0, Qt.AlignmentFlag.AlignCenter)
        
        # Название трека
        self.title_label = QLabel()
        self.title_label.setObjectName("trackInfoTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff;")
        layout.addWidget(self.title_label)
        
        # Исполнитель
        self.artist_label = QLabel()
        self.artist_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.artist_label.setStyleSheet("font-size: 14px; color: #b3b3b3;")
        layout.addWidget(self.artist_label)
        
        # Альбом
        self.album_label = QLabel()
        self.album_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.album_label.setStyleSheet("font-size: 12px; color: #b3b3b3;")
        layout.addWidget(self.album_label)
        
        # Разделитель
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #282828;")
        layout.addWidget(separator)
        
        # Заголовок "Текст песни"
        lyrics_title = QLabel("Текст песни")
        lyrics_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        layout.addWidget(lyrics_title)
        
        # Текст песни
        self.lyrics_text = QTextEdit()
        self.lyrics_text.setObjectName("lyricsText")
        self.lyrics_text.setPlaceholderText("Текст песни не найден.\nВы можете добавить его здесь...")
        self.lyrics_text.setStyleSheet("""
            QTextEdit#lyricsText {
                background-color: #181818;
                border: 1px solid #282828;
                border-radius: 4px;
                padding: 12px;
                color: #ffffff;
                font-size: 13px;
                line-height: 1.6;
            }
        """)
        layout.addWidget(self.lyrics_text, 1)
        
        # Кнопка сохранения текста
        save_button = QPushButton("Сохранить текст")
        save_button.setObjectName("saveButton")
        save_button.clicked.connect(self.save_lyrics)
        layout.addWidget(save_button)
        
        self.setLayout(layout)
        self.setMinimumWidth(350)
        self.setMaximumWidth(400)
    
    def show_track(self, track: Track, cover: QPixmap = None):
        """
        Показывает информацию о треке
        
        Args:
            track: Трек для отображения
            cover: Обложка альбома
        """
        self.current_track = track
        
        # Обложка
        if cover and not cover.isNull():
            scaled_cover = cover.scaled(250, 250, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
            self.cover_label.setPixmap(scaled_cover)
        else:
            self.cover_label.setText("Нет обложки")
            self.cover_label.setStyleSheet(
                "background-color: #282828; border-radius: 8px; color: #b3b3b3;"
            )
        
        # Информация о треке
        self.title_label.setText(track.title)
        self.artist_label.setText(track.artist_name)
        
        album_text = track.album_name if track.album_name else "Неизвестный альбом"
        if track.year:
            album_text += f" • {track.year}"
        self.album_label.setText(album_text)
        
        # Текст песни
        self.lyrics_text.setText(track.lyrics if track.lyrics else "")
        
        self.show()
    
    def close_panel(self):
        """Закрывает панель"""
        self.hide()
        self.closed.emit()
    
    def save_lyrics(self):
        """Сохраняет текст песни"""
        if self.current_track:
            from database import DatabaseManager
            lyrics = self.lyrics_text.toPlainText()
            
            db = DatabaseManager()
            if db.update_track_lyrics(self.current_track.id, lyrics):
                self.current_track.lyrics = lyrics
                # Текст сохранен успешно
            else:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.warning(self, "Ошибка", "Не удалось сохранить текст")


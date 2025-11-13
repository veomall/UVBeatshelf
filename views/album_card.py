"""
Карточка альбома
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from models import Album


class AlbumCard(QWidget):
    """Карточка альбома для горизонтальной прокрутки"""
    
    clicked = pyqtSignal(Album)
    
    def __init__(self, album: Album, cover: QPixmap = None):
        super().__init__()
        self.album = album
        self.init_ui(cover)
    
    def init_ui(self, cover: QPixmap):
        """Инициализация интерфейса"""
        self.setObjectName("albumCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(160, 220)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # Обложка альбома
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(144, 144)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if cover and not cover.isNull():
            scaled_cover = cover.scaled(144, 144, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
            self.cover_label.setPixmap(scaled_cover)
        else:
            self.cover_label.setText("♪")
            self.cover_label.setStyleSheet("""
                background-color: #282828;
                border-radius: 8px;
                color: #b3b3b3;
                font-size: 48px;
            """)
        
        layout.addWidget(self.cover_label)
        
        # Название альбома
        title_label = QLabel(self.album.title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setWordWrap(True)
        title_label.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #ffffff;
            background-color: transparent;
        """)
        title_label.setMaximumHeight(40)
        layout.addWidget(title_label)
        
        # Год
        if self.album.year:
            year_label = QLabel(str(self.album.year))
            year_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            year_label.setStyleSheet("""
                font-size: 11px;
                color: #b3b3b3;
                background-color: transparent;
            """)
            layout.addWidget(year_label)
        
        layout.addStretch()
        self.setLayout(layout)
        
        # Стили
        self.setStyleSheet("""
            QWidget#albumCard {
                background-color: #181818;
                border-radius: 8px;
            }
            QWidget#albumCard:hover {
                background-color: #282828;
            }
        """)
    
    def mousePressEvent(self, event):
        """Обработка клика"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.album)
        super().mousePressEvent(event)


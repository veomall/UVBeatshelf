"""
Вкладка треков
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton,
                             QHBoxLayout, QMessageBox, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal, QUrl
from PyQt6.QtGui import QPixmap, QDragEnterEvent, QDropEvent
from controllers import TrackController
from models import Track
from views.track_item_widget import TrackItemWidget
from utils import CoverManager
from pathlib import Path
import config


class TracksView(QWidget):
    """Вкладка со всеми треками"""
    
    track_selected = pyqtSignal(Track, list)  # Трек и список всех треков
    track_clicked = pyqtSignal(Track)  # Для открытия боковой панели
    add_to_playlist_requested = pyqtSignal(Track)
    
    def __init__(self, track_controller: TrackController):
        super().__init__()
        self.track_controller = track_controller
        self.cover_manager = CoverManager()
        self.current_tracks = []
        self.init_ui()
        
        # Включаем drag & drop для добавления файлов
        self.setAcceptDrops(True)
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 16, 24, 4)
        layout.setSpacing(8)
        
        # Заголовок
        title = QLabel("Треки")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        
        # Прокручиваемая область для треков
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        scroll_widget = QWidget()
        self.tracks_layout = QVBoxLayout()
        self.tracks_layout.setSpacing(4)
        self.tracks_layout.setContentsMargins(0, 0, 0, 0)
        self.tracks_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_widget.setLayout(self.tracks_layout)
        
        self.scroll_area.setWidget(scroll_widget)
        layout.addWidget(self.scroll_area)
        
        self.setLayout(layout)
        
        # Загружаем треки
        self.load_tracks()
    
    def load_tracks(self):
        """Загружает список треков"""
        # Очищаем предыдущие треки
        while self.tracks_layout.count() > 0:
            item = self.tracks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.current_tracks = self.track_controller.get_all_tracks()
        
        # Добавляем треки
        for track in self.current_tracks:
            # Загружаем обложку из файла трека
            file_path = self.track_controller.get_track_file_path(track)
            cover = self.cover_manager.extract_cover_from_file(file_path)
            
            track_widget = TrackItemWidget(track, cover=cover, show_album=True, show_cover=True)
            track_widget.play_clicked.connect(lambda t: self.play_track(t))
            track_widget.track_clicked.connect(self.track_clicked.emit)
            track_widget.delete_requested.connect(self.delete_track)
            track_widget.add_to_playlist_requested.connect(self.add_to_playlist_requested.emit)
            self.tracks_layout.addWidget(track_widget)
        
        self.tracks_layout.addStretch()
        
        # Если нет треков
        if not self.current_tracks:
            no_tracks_label = QLabel("Нет треков.\nДобавьте треки через кнопку '+ Добавить трек'\nили перетащите аудио файлы сюда")
            no_tracks_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_tracks_label.setStyleSheet("color: #b3b3b3; font-size: 16px; padding: 40px;")
            self.tracks_layout.addWidget(no_tracks_label)
    
    def play_track(self, track: Track):
        """Воспроизводит трек"""
        self.track_selected.emit(track, self.current_tracks)
    
    def delete_track(self, track: Track):
        """Удаляет трек"""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы уверены, что хотите удалить трек '{track.title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.track_controller.delete_track(track):
                self.load_tracks()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось удалить трек")
    
    def refresh(self):
        """Обновляет список треков"""
        self.load_tracks()
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Обработчик входа drag объекта"""
        if event.mimeData().hasUrls():
            # Проверяем что это аудио файлы
            urls = event.mimeData().urls()
            for url in urls:
                file_path = url.toLocalFile()
                if file_path:
                    ext = Path(file_path).suffix.lower()
                    if ext in config.SUPPORTED_AUDIO_FORMATS:
                        event.acceptProposedAction()
                        return
    
    def dropEvent(self, event: QDropEvent):
        """Обработчик drop файлов"""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            for url in urls:
                file_path = url.toLocalFile()
                if file_path:
                    ext = Path(file_path).suffix.lower()
                    if ext in config.SUPPORTED_AUDIO_FORMATS:
                        self.add_track_from_file(file_path)
            event.acceptProposedAction()
    
    def add_track_from_file(self, file_path: str):
        """Добавляет трек из файла"""
        from views.add_track_dialog import AddTrackDialog
        from controllers import ArtistController
        from database import DatabaseManager
        
        # Создаем диалог добавления трека
        db = DatabaseManager()
        artist_controller = ArtistController(db)
        
        dialog = AddTrackDialog(self.track_controller, artist_controller, self)
        
        # Автоматически загружаем файл
        dialog.selected_file_path = file_path
        dialog.file_label.setText(Path(file_path).name)
        dialog.load_metadata(file_path)
        dialog.add_button.setEnabled(True)
        
        if dialog.exec():
            self.load_tracks()

"""
Вкладка плейлистов
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QListWidget, QListWidgetItem, QPushButton, QInputDialog,
                             QMessageBox, QScrollArea, QFrame, QDialog, QDialogButtonBox,
                             QLineEdit)
from PyQt6.QtCore import Qt, pyqtSignal
from controllers import PlaylistController, TrackController
from models import Playlist, Track
from views.track_item_widget import TrackItemWidget
from resources.icons_helper import IconHelper
from utils import CoverManager
import random


class PlaylistsView(QWidget):
    """Представление для управления плейлистами"""
    
    # Сигналы
    track_selected = pyqtSignal(Track, list)  # Трек и плейлист
    track_clicked = pyqtSignal(Track)  # Клик по треку для отображения информации
    add_to_playlist_requested = pyqtSignal(Track)
    
    def __init__(self, playlist_controller: PlaylistController, track_controller: TrackController):
        super().__init__()
        self.playlist_controller = playlist_controller
        self.track_controller = track_controller
        self.cover_manager = CoverManager()
        self.current_playlist = None
        self.current_tracks = []
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Левая панель - список плейлистов
        left_panel = QWidget()
        left_panel.setObjectName("playlistSidebar")
        left_panel.setMaximumWidth(300)
        left_panel.setStyleSheet("""
            QWidget#playlistSidebar {
                background-color: #181818;
                border-right: 1px solid #282828;
            }
        """)
        
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(12)
        
        # Заголовок и кнопка создания
        header_layout = QHBoxLayout()
        
        playlists_label = QLabel("Плейлисты")
        playlists_label.setObjectName("sectionTitle")
        header_layout.addWidget(playlists_label)
        
        header_layout.addStretch()
        
        create_button = QPushButton()
        create_button.setIcon(IconHelper.get_icon("add", "#ffffff", 18))
        create_button.setObjectName("iconButton")
        create_button.setToolTip("Создать плейлист")
        create_button.setFixedSize(36, 36)
        create_button.clicked.connect(self.create_playlist)
        header_layout.addWidget(create_button)
        
        left_layout.addLayout(header_layout)
        
        # Список плейлистов
        self.playlists_list = QListWidget()
        self.playlists_list.setObjectName("playlistsList")
        self.playlists_list.itemClicked.connect(self.on_playlist_clicked)
        left_layout.addWidget(self.playlists_list)
        
        left_panel.setLayout(left_layout)
        main_layout.addWidget(left_panel)
        
        # Правая панель - содержимое плейлиста
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(24, 16, 24, 4)
        right_layout.setSpacing(8)
        
        # Заголовок плейлиста и кнопки управления
        header_layout = QHBoxLayout()
        
        self.playlist_title = QLabel("Выберите плейлист")
        self.playlist_title.setObjectName("pageTitle")
        header_layout.addWidget(self.playlist_title)
        
        header_layout.addStretch()
        
        # Кнопки управления плейлистом
        self.edit_button = QPushButton()
        self.edit_button.setIcon(IconHelper.get_icon("more", "#ffffff", 20))
        self.edit_button.setObjectName("iconButton")
        self.edit_button.setToolTip("Редактировать плейлист")
        self.edit_button.setFixedSize(40, 40)
        self.edit_button.clicked.connect(self.edit_playlist)
        self.edit_button.hide()
        header_layout.addWidget(self.edit_button)
        
        self.add_tracks_button = QPushButton()
        self.add_tracks_button.setIcon(IconHelper.get_icon("add", "#ffffff", 20))
        self.add_tracks_button.setObjectName("iconButton")
        self.add_tracks_button.setToolTip("Добавить треки")
        self.add_tracks_button.setFixedSize(40, 40)
        self.add_tracks_button.clicked.connect(self.show_add_tracks_dialog)
        self.add_tracks_button.hide()
        header_layout.addWidget(self.add_tracks_button)
        
        self.shuffle_button = QPushButton()
        self.shuffle_button.setIcon(IconHelper.get_icon("shuffle", "#ffffff", 20))
        self.shuffle_button.setObjectName("iconButton")
        self.shuffle_button.setToolTip("Перемешать")
        self.shuffle_button.setFixedSize(40, 40)
        self.shuffle_button.clicked.connect(self.shuffle_playlist)
        self.shuffle_button.hide()
        header_layout.addWidget(self.shuffle_button)
        
        self.play_all_button = QPushButton()
        self.play_all_button.setIcon(IconHelper.get_icon("play", "#ffffff", 20))
        self.play_all_button.setObjectName("iconButton")
        self.play_all_button.setToolTip("Воспроизвести все")
        self.play_all_button.setFixedSize(40, 40)
        self.play_all_button.clicked.connect(self.play_all)
        self.play_all_button.hide()
        header_layout.addWidget(self.play_all_button)
        
        right_layout.addLayout(header_layout)
        
        # Описание плейлиста
        self.playlist_description = QLabel("")
        self.playlist_description.setStyleSheet("color: #b3b3b3; font-size: 13px; background-color: transparent;")
        self.playlist_description.setWordWrap(True)
        right_layout.addWidget(self.playlist_description)
        
        # Прокручиваемая область для треков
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
        
        right_layout.addWidget(self.tracks_scroll)
        
        right_panel.setLayout(right_layout)
        main_layout.addWidget(right_panel, 1)
        
        self.setLayout(main_layout)
        
        # Загрузка плейлистов
        self.load_playlists()
    
    def load_playlists(self):
        """Загружает список плейлистов"""
        self.playlists_list.clear()
        playlists = self.playlist_controller.get_all_playlists()
        
        for playlist in playlists:
            item = QListWidgetItem(f"🎵 {playlist.name}")
            item.setData(Qt.ItemDataRole.UserRole, playlist)
            self.playlists_list.addItem(item)
    
    def create_playlist(self):
        """Создает новый плейлист"""
        name, ok = QInputDialog.getText(
            self,
            "Новый плейлист",
            "Название плейлиста:"
        )
        
        if ok and name:
            playlist_id = self.playlist_controller.create_playlist(name)
            self.load_playlists()
    
    def on_playlist_clicked(self, item: QListWidgetItem):
        """Обработчик клика по плейлисту"""
        playlist = item.data(Qt.ItemDataRole.UserRole)
        if playlist:
            self.load_playlist(playlist)
    
    def load_playlist(self, playlist: Playlist):
        """Загружает содержимое плейлиста"""
        self.current_playlist = playlist
        self.playlist_title.setText(playlist.name)
        self.playlist_description.setText(playlist.description if playlist.description else f"{len(playlist.track_ids)} треков")
        
        # Показываем кнопки управления
        self.edit_button.show()
        self.add_tracks_button.show()
        self.shuffle_button.show()
        self.play_all_button.show()
        
        # Загружаем треки плейлиста
        self.current_tracks = []
        all_tracks = self.track_controller.get_all_tracks()
        
        for track_id in playlist.track_ids:
            track = next((t for t in all_tracks if t.id == track_id), None)
            if track:
                self.current_tracks.append(track)
        
        self.update_tracks_list()
    
    def update_tracks_list(self):
        """Обновляет список треков"""
        # Очищаем предыдущие треки
        while self.tracks_layout.count() > 0:
            item = self.tracks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Добавляем новые треки (без drag&drop)
        for track in self.current_tracks:
            # Загружаем обложку
            file_path = self.track_controller.get_track_file_path(track)
            cover = self.cover_manager.extract_cover_from_file(file_path)
            
            track_widget = TrackItemWidget(track, cover=cover, show_album=True, show_cover=True)
            track_widget.play_clicked.connect(lambda t: self.track_selected.emit(t, self.current_tracks))
            track_widget.track_clicked.connect(self.track_clicked.emit)
            track_widget.add_to_playlist_requested.connect(self.add_to_playlist_requested.emit)
            track_widget.delete_requested.connect(lambda t: self.remove_track_from_playlist(t))
            self.tracks_layout.addWidget(track_widget)
        
        self.tracks_layout.addStretch()
        
        if not self.current_tracks:
            no_tracks = QLabel("Плейлист пуст\nДобавьте треки через контекстное меню трека")
            no_tracks.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_tracks.setStyleSheet("color: #b3b3b3; padding: 40px; font-size: 16px;")
            self.tracks_layout.addWidget(no_tracks)
    
    def shuffle_playlist(self):
        """Перемешивает треки в плейлисте"""
        if self.current_tracks:
            shuffled = self.current_tracks.copy()
            random.shuffle(shuffled)
            # Воспроизводим перемешанный плейлист
            self.track_selected.emit(shuffled[0], shuffled)
    
    def play_all(self):
        """Воспроизводит все треки плейлиста"""
        if self.current_tracks:
            self.track_selected.emit(self.current_tracks[0], self.current_tracks)
    
    def remove_track_from_playlist(self, track: Track):
        """Удаляет трек из плейлиста"""
        if not self.current_playlist:
            return
        
        reply = QMessageBox.question(
            self,
            "Удалить трек",
            f"Удалить '{track.title}' из плейлиста '{self.current_playlist.name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Удаляем трек из списка
            new_track_ids = [t.id for t in self.current_tracks if t.id != track.id]
            self.playlist_controller.update_playlist_tracks(self.current_playlist.id, new_track_ids)
            
            # Перезагружаем плейлист
            self.current_playlist.track_ids = new_track_ids
            self.load_playlist(self.current_playlist)
    
    def edit_playlist(self):
        """Редактирует плейлист (название, удаление)"""
        if not self.current_playlist:
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Редактировать плейлист")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Название
        name_label = QLabel("Название:")
        name_label.setStyleSheet("color: #ffffff;")
        layout.addWidget(name_label)
        
        name_edit = QLineEdit(self.current_playlist.name)
        layout.addWidget(name_edit)
        
        layout.addSpacing(20)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        delete_button = QPushButton("Удалить плейлист")
        delete_button.setObjectName("deleteButton")
        delete_button.clicked.connect(lambda: self.delete_playlist(dialog))
        buttons_layout.addWidget(delete_button)
        
        cancel_button = QPushButton("Отмена")
        cancel_button.clicked.connect(dialog.reject)
        buttons_layout.addWidget(cancel_button)
        
        save_button = QPushButton("Сохранить")
        save_button.setObjectName("saveButton")
        save_button.clicked.connect(lambda: self.save_playlist_name(dialog, name_edit.text()))
        buttons_layout.addWidget(save_button)
        
        layout.addLayout(buttons_layout)
        
        dialog.setLayout(layout)
        dialog.setStyleSheet("QDialog { background-color: #282828; }")
        
        dialog.exec()
    
    def save_playlist_name(self, dialog, new_name: str):
        """Сохраняет новое название плейлиста"""
        if not new_name.strip():
            QMessageBox.warning(self, "Ошибка", "Название не может быть пустым")
            return
        
        # Обновляем название в базе
        from database import DatabaseManager
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE playlists SET name = ? WHERE id = ?', 
                      (new_name, self.current_playlist.id))
        conn.commit()
        conn.close()
        
        # Обновляем локально
        self.current_playlist.name = new_name
        self.playlist_title.setText(new_name)
        
        # Обновляем список плейлистов
        self.load_playlists()
        
        dialog.accept()
    
    def delete_playlist(self, dialog):
        """Удаляет плейлист"""
        reply = QMessageBox.question(
            self,
            "Удалить плейлист",
            f"Вы уверены, что хотите удалить плейлист '{self.current_playlist.name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            from database import DatabaseManager
            db = DatabaseManager()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Удаляем плейлист и его треки
            cursor.execute('DELETE FROM playlist_tracks WHERE playlist_id = ?', 
                          (self.current_playlist.id,))
            cursor.execute('DELETE FROM playlists WHERE id = ?', 
                          (self.current_playlist.id,))
            conn.commit()
            conn.close()
            
            # Сбрасываем текущий плейлист
            self.current_playlist = None
            self.current_tracks = []
            self.playlist_title.setText("Выберите плейлист")
            
            # Скрываем кнопки
            self.edit_button.hide()
            self.add_tracks_button.hide()
            self.shuffle_button.hide()
            self.play_all_button.hide()
            
            # Очищаем список треков
            self.update_tracks_list()
            
            # Обновляем список плейлистов
            self.load_playlists()
            
            dialog.accept()
    
    def show_add_tracks_dialog(self):
        """Показывает диалог добавления треков в плейлист"""
        if not self.current_playlist:
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Добавить треки в плейлист")
        dialog.setMinimumWidth(500)
        dialog.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        
        label = QLabel(f"Выберите треки для добавления в '{self.current_playlist.name}'")
        label.setStyleSheet("color: #ffffff; padding: 10px;")
        layout.addWidget(label)
        
        # Список всех треков
        tracks_list = QListWidget()
        tracks_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        tracks_list.setStyleSheet("""
            QListWidget {
                background-color: #181818;
                border: 1px solid #282828;
                border-radius: 4px;
                color: #ffffff;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 2px;
            }
            QListWidget::item:selected {
                background-color: #1db954;
            }
            QListWidget::item:hover {
                background-color: #282828;
            }
        """)
        
        # Загружаем все треки
        all_tracks = self.track_controller.get_all_tracks()
        playlist_track_ids = set(self.current_playlist.track_ids)
        
        for track in all_tracks:
            if track.id not in playlist_track_ids:
                item_text = f"{track.title} - {track.artist_name}"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, track.id)
                tracks_list.addItem(item)
        
        layout.addWidget(tracks_list)
        
        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        dialog.setStyleSheet("QDialog { background-color: #282828; }")
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected_items = tracks_list.selectedItems()
            for item in selected_items:
                track_id = item.data(Qt.ItemDataRole.UserRole)
                self.playlist_controller.add_track_to_playlist(self.current_playlist.id, track_id)
            
            # Перезагружаем плейлист
            self.load_playlist(self.current_playlist)
    
    def refresh(self):
        """Обновляет список плейлистов"""
        self.load_playlists()

"""
Диалог добавления трека
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFileDialog, QSpinBox,
                             QFormLayout, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from controllers import TrackController, ArtistController
from views.custom_title_bar import CustomTitleBar
import config


class AddTrackDialog(QDialog):
    """Диалог для добавления нового трека"""
    
    def __init__(self, track_controller: TrackController, artist_controller: ArtistController, parent=None):
        super().__init__(parent)
        
        # Убираем стандартный title bar
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        
        self.track_controller = track_controller
        self.artist_controller = artist_controller
        self.selected_file_path = None
        self.metadata = {}
        
        self.setWindowTitle("Добавить трек")
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Кастомный title bar
        title_bar = CustomTitleBar("Добавить трек")
        title_bar.minimize_clicked.connect(self.showMinimized)
        title_bar.close_clicked.connect(self.reject)
        main_layout.addWidget(title_bar)
        
        # Основной контент
        content_frame = QFrame()
        content_frame.setObjectName("dialogContent")
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 16, 24, 24)
        layout.setSpacing(16)
        
        # Заголовок
        title = QLabel("Добавление трека")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        
        # Кнопка выбора файла
        file_button = QPushButton("Выбрать аудио файл...")
        file_button.setObjectName("saveButton")
        file_button.clicked.connect(self.select_file)
        layout.addWidget(file_button)
        
        self.file_label = QLabel("Файл не выбран")
        self.file_label.setStyleSheet("color: #b3b3b3; background-color: transparent;")
        layout.addWidget(self.file_label)
        
        # Форма с метаданными
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Название трека")
        form_layout.addRow("Название:", self.title_edit)
        
        self.artist_edit = QLineEdit()
        self.artist_edit.setPlaceholderText("Исполнитель")
        form_layout.addRow("Исполнитель:", self.artist_edit)
        
        self.album_edit = QLineEdit()
        self.album_edit.setPlaceholderText("Альбом")
        form_layout.addRow("Альбом:", self.album_edit)
        
        self.year_spin = QSpinBox()
        self.year_spin.setRange(1900, 2100)
        self.year_spin.setValue(2024)
        self.year_spin.setSpecialValueText("Не указан")
        form_layout.addRow("Год:", self.year_spin)
        
        self.genre_edit = QLineEdit()
        self.genre_edit.setPlaceholderText("Жанр")
        form_layout.addRow("Жанр:", self.genre_edit)
        
        self.track_number_spin = QSpinBox()
        self.track_number_spin.setRange(0, 999)
        self.track_number_spin.setValue(0)
        self.track_number_spin.setSpecialValueText("Не указан")
        form_layout.addRow("Номер трека:", self.track_number_spin)
        
        self.duration_label = QLabel("0:00")
        self.duration_label.setStyleSheet("background-color: transparent;")
        form_layout.addRow("Длительность:", self.duration_label)
        
        layout.addLayout(form_layout)
        
        # Кнопки действий
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_button = QPushButton("Отмена")
        cancel_button.clicked.connect(self.reject)
        
        self.add_button = QPushButton("Добавить")
        self.add_button.setObjectName("saveButton")
        self.add_button.setEnabled(False)
        self.add_button.clicked.connect(self.add_track)
        
        buttons_layout.addWidget(cancel_button)
        buttons_layout.addWidget(self.add_button)
        
        layout.addLayout(buttons_layout)
        
        content_frame.setLayout(layout)
        main_layout.addWidget(content_frame)
        
        self.setLayout(main_layout)
        
        # Стили
        self.setStyleSheet("""
            QDialog {
                background-color: #121212;
            }
            QFrame#dialogContent {
                background-color: #282828;
                border-radius: 0px;
            }
        """)
    
    def select_file(self):
        """Открывает диалог выбора файла"""
        file_filter = "Audio Files ("
        file_filter += " ".join([f"*{ext}" for ext in config.SUPPORTED_AUDIO_FORMATS])
        file_filter += ")"
        
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выбрать аудио файл",
            "",
            file_filter
        )
        
        if file_path:
            self.selected_file_path = file_path
            import os
            self.file_label.setText(os.path.basename(file_path))
            self.load_metadata(file_path)
            self.add_button.setEnabled(True)
    
    def load_metadata(self, file_path: str):
        """Загружает метаданные из файла"""
        self.metadata = self.track_controller.read_metadata(file_path)
        
        # Заполняем поля из метаданных
        if self.metadata.get('title'):
            self.title_edit.setText(self.metadata['title'])
        
        if self.metadata.get('artist'):
            self.artist_edit.setText(self.metadata['artist'])
        
        if self.metadata.get('album'):
            self.album_edit.setText(self.metadata['album'])
        
        if self.metadata.get('year'):
            self.year_spin.setValue(self.metadata['year'])
        
        if self.metadata.get('genre'):
            self.genre_edit.setText(self.metadata['genre'])
        
        if self.metadata.get('track_number'):
            self.track_number_spin.setValue(self.metadata['track_number'])
        
        if self.metadata.get('duration'):
            minutes = self.metadata['duration'] // 60
            seconds = self.metadata['duration'] % 60
            self.duration_label.setText(f"{minutes}:{seconds:02d}")
        
        # Автоматически загружаем текст песни (lyrics) без отображения
        # Текст сохраняется в self.metadata['lyrics'] и будет записан в базу
    
    def add_track(self):
        """Добавляет трек в библиотеку"""
        if not self.selected_file_path:
            QMessageBox.warning(self, "Ошибка", "Выберите аудио файл")
            return
        
        if not self.title_edit.text():
            QMessageBox.warning(self, "Ошибка", "Укажите название трека")
            return
        
        # Получаем или создаем исполнителя
        artist_id = None
        artist_name = self.artist_edit.text().strip()
        if artist_name:
            artist_id = self.artist_controller.get_or_create_artist(artist_name)
        
        # Получаем или создаем альбом
        album_id = None
        album_name = self.album_edit.text().strip()
        if album_name and artist_id:
            year = self.year_spin.value() if self.year_spin.value() > 1900 else None
            album_id = self.artist_controller.get_or_create_album(
                album_name, artist_id, year, self.genre_edit.text()
            )
        
        # Подготавливаем данные трека (включая lyrics из метаданных)
        track_data = {
            'title': self.title_edit.text(),
            'artist_id': artist_id,
            'album_id': album_id,
            'duration': self.metadata.get('duration', 0),
            'year': self.year_spin.value() if self.year_spin.value() > 1900 else None,
            'genre': self.genre_edit.text(),
            'track_number': self.track_number_spin.value() if self.track_number_spin.value() > 0 else None,
            'lyrics': self.metadata.get('lyrics', '')  # Автоматически загруженный текст
        }
        
        # Добавляем трек
        track_id = self.track_controller.add_track_from_file(
            self.selected_file_path,
            track_data
        )
        
        if track_id:
            self.accept()
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось добавить трек")

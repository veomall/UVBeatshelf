"""
Панель плеера внизу экрана
"""
from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, 
                             QPushButton, QSlider, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtMultimedia import QMediaPlayer
from resources.icons_helper import IconHelper


class PlayerBar(QWidget):
    """Панель плеера в нижней части окна"""
    
    # Сигналы
    play_pause_clicked = pyqtSignal()
    next_clicked = pyqtSignal()
    previous_clicked = pyqtSignal()
    position_changed = pyqtSignal(int)
    volume_changed = pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("playerBar")
        self.is_seeking = False
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        layout = QHBoxLayout()
        layout.setContentsMargins(16, 8, 16, 8)
        
        # Левая часть - обложка и информация о треке
        left_layout = QHBoxLayout()
        left_layout.setSpacing(12)
        
        # Обложка
        self.cover_label = QLabel()
        self.cover_label.setObjectName("coverLabel")
        self.cover_label.setMinimumSize(60, 60)
        self.cover_label.setMaximumSize(80, 80)
        self.cover_label.setScaledContents(False)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setText("♪")
        self.cover_label.setStyleSheet("background-color: #282828; font-size: 24px; color: #b3b3b3; border-radius: 4px;")
        left_layout.addWidget(self.cover_label)
        
        # Информация о треке
        track_info_layout = QVBoxLayout()
        track_info_layout.setSpacing(2)
        self.track_title = QLabel("Не выбран трек")
        self.track_title.setObjectName("trackTitle")
        self.track_title.setMaximumWidth(200)
        self.track_title.setWordWrap(True)
        self.track_artist = QLabel("")
        self.track_artist.setObjectName("trackArtist")
        self.track_artist.setMaximumWidth(200)
        self.track_artist.setWordWrap(True)
        
        track_info_layout.addWidget(self.track_title)
        track_info_layout.addWidget(self.track_artist)
        track_info_layout.addStretch()
        
        left_layout.addLayout(track_info_layout)
        left_layout.addStretch()
        
        # Центральная часть - управление воспроизведением
        controls_layout = QVBoxLayout()
        
        # Кнопки управления
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        
        self.previous_button = QPushButton()
        self.previous_button.setObjectName("previousButton")
        self.previous_button.setIcon(IconHelper.get_icon("previous", "#b3b3b3", 24))
        self.previous_button.clicked.connect(self.previous_clicked.emit)
        
        self.play_button = QPushButton()
        self.play_button.setObjectName("playButton")
        self.play_button.setIcon(IconHelper.get_icon("play", "#000000", 24))
        self.play_button.clicked.connect(self.play_pause_clicked.emit)
        
        self.next_button = QPushButton()
        self.next_button.setObjectName("nextButton")
        self.next_button.setIcon(IconHelper.get_icon("next", "#b3b3b3", 24))
        self.next_button.clicked.connect(self.next_clicked.emit)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.previous_button)
        buttons_layout.addWidget(self.play_button)
        buttons_layout.addWidget(self.next_button)
        buttons_layout.addStretch()
        
        # Прогресс-бар
        progress_layout = QHBoxLayout()
        self.current_time_label = QLabel("0:00")
        self.current_time_label.setStyleSheet("background-color: transparent; color: #b3b3b3;")
        
        self.progress_slider = QSlider(Qt.Orientation.Horizontal)
        self.progress_slider.setMinimum(0)
        self.progress_slider.setMaximum(100)
        self.progress_slider.sliderPressed.connect(self.on_slider_pressed)
        self.progress_slider.sliderReleased.connect(self.on_slider_released)
        self.progress_slider.sliderMoved.connect(self.on_slider_moved)
        self.progress_slider.mousePressEvent = self.progress_slider_clicked
        
        self.total_time_label = QLabel("0:00")
        self.total_time_label.setStyleSheet("background-color: transparent; color: #b3b3b3;")
        
        progress_layout.addWidget(self.current_time_label)
        progress_layout.addWidget(self.progress_slider)
        progress_layout.addWidget(self.total_time_label)
        
        controls_layout.addLayout(buttons_layout)
        controls_layout.addLayout(progress_layout)
        
        # Правая часть - только кнопка громкости
        volume_layout = QHBoxLayout()
        volume_layout.setSpacing(8)
        
        self.volume_button = QPushButton()
        self.volume_button.setIcon(IconHelper.get_icon("volume", "#b3b3b3", 20))
        self.volume_button.setFixedSize(40, 40)
        self.volume_button.setObjectName("playerButton")
        self.volume_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.volume_button.clicked.connect(self.toggle_volume_slider)
        volume_layout.addWidget(self.volume_button)
        
        # Вертикальный слайдер громкости будет создан позже через set_parent_window
        self.volume_slider = None
        
        # Сборка основного layout
        layout.addLayout(left_layout, 3)      # Больше места для названия трека
        layout.addLayout(controls_layout, 6)  # Плеер
        layout.addLayout(volume_layout, 1)    # Только кнопка громкости
        
        self.setLayout(layout)
    
    def set_parent_window(self, parent_window):
        """Устанавливает родительское окно и создает слайдер громкости поверх него"""
        # Вертикальный слайдер громкости (всплывающий поверх интерфейса)
        self.volume_slider = QSlider(Qt.Orientation.Vertical, parent_window)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.setValue(70)
        self.volume_slider.setFixedSize(30, 120)
        self.volume_slider.setObjectName("volumeSlider")
        self.volume_slider.hide()  # Скрываем по умолчанию
        self.volume_slider.valueChanged.connect(
            lambda v: self.volume_changed.emit(v / 100.0)
        )
        
        # Переопределяем обработчик клика для вертикального слайдера
        def volume_mouse_press_vertical(event):
            if event.button() == Qt.MouseButton.LeftButton:
                from PyQt6.QtWidgets import QStyle
                # Инвертируем позицию - верх = 100, низ = 0
                value = QStyle.sliderValueFromPosition(
                    self.volume_slider.minimum(),
                    self.volume_slider.maximum(),
                    self.volume_slider.height() - event.pos().y(),
                    self.volume_slider.height()
                )
                self.volume_slider.setValue(value)
        
        self.volume_slider.mousePressEvent = volume_mouse_press_vertical
        
        # Обработчик для скрытия слайдера при уходе мыши
        self.volume_slider.leaveEvent = lambda e: self.volume_slider.hide()
    
    def update_track_info(self, title: str, artist: str, cover=None):
        """Обновляет информацию о текущем треке"""
        self.track_title.setText(title)
        self.track_artist.setText(artist)
        
        # Обновляем обложку
        if cover and not cover.isNull():
            from PyQt6.QtCore import Qt
            scaled_cover = cover.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                       Qt.TransformationMode.SmoothTransformation)
            self.cover_label.setPixmap(scaled_cover)
            self.cover_label.setText("")
        else:
            self.cover_label.clear()
            self.cover_label.setText("♪")
            self.cover_label.setStyleSheet("background-color: #282828; font-size: 32px; color: #b3b3b3;")
    
    def update_play_button(self, is_playing: bool):
        """Обновляет иконку кнопки воспроизведения"""
        if is_playing:
            self.play_button.setIcon(IconHelper.get_icon("pause", "#000000", 24))
        else:
            self.play_button.setIcon(IconHelper.get_icon("play", "#000000", 24))
    
    def update_position(self, position: int, duration: int):
        """
        Обновляет позицию воспроизведения
        
        Args:
            position: Текущая позиция в миллисекундах
            duration: Общая длительность в миллисекундах
        """
        if not self.is_seeking:
            if duration > 0:
                self.progress_slider.setValue(int((position / duration) * 100))
            self.current_time_label.setText(self.format_time(position))
    
    def update_duration(self, duration: int):
        """
        Обновляет общую длительность
        
        Args:
            duration: Длительность в миллисекундах
        """
        self.total_time_label.setText(self.format_time(duration))
        self.progress_slider.setMaximum(100)
    
    def on_slider_pressed(self):
        """Обработчик нажатия на слайдер"""
        self.is_seeking = True
    
    def on_slider_released(self):
        """Обработчик отпускания слайдера"""
        self.is_seeking = False
        self.position_changed.emit(self.progress_slider.value())
    
    def on_slider_moved(self, value):
        """Обработчик перемещения слайдера"""
        # Обновляем метку времени во время перетаскивания
        if self.is_seeking:
            # Нужно получить длительность для расчета времени
            pass
    
    def progress_slider_clicked(self, event):
        """Обработчик клика по progress slider для перемотки"""
        from PyQt6.QtCore import QEvent
        if event.button() == Qt.MouseButton.LeftButton:
            # Вычисляем позицию клика
            value = (event.pos().x() / self.progress_slider.width()) * 100
            self.progress_slider.setValue(int(value))
            self.position_changed.emit(int(value))
    
    def volume_slider_clicked(self, event):
        """Обработчик клика по volume slider для регулировки громкости"""
        from PyQt6.QtCore import QEvent
        if event.button() == Qt.MouseButton.LeftButton:
            # Вычисляем позицию клика
            value = int((event.pos().x() / self.volume_slider.width()) * 100)
            self.volume_slider.setValue(value)
    
    def toggle_volume_slider(self):
        """Показывает/скрывает слайдер громкости"""
        if not self.volume_slider:
            return
            
        if self.volume_slider.isVisible():
            self.volume_slider.hide()
        else:
            # Позиционируем слайдер над кнопкой в глобальных координатах
            button_global_pos = self.volume_button.mapToGlobal(self.volume_button.rect().topLeft())
            parent_window = self.volume_slider.parent()
            local_pos = parent_window.mapFromGlobal(button_global_pos)
            
            slider_x = local_pos.x() + (self.volume_button.width() - self.volume_slider.width()) // 2
            slider_y = local_pos.y() - self.volume_slider.height() - 10
            
            self.volume_slider.move(slider_x, slider_y)
            self.volume_slider.show()
            self.volume_slider.raise_()
    
    @staticmethod
    def format_time(milliseconds: int) -> str:
        """
        Форматирует время из миллисекунд в MM:SS
        
        Args:
            milliseconds: Время в миллисекундах
            
        Returns:
            Строка в формате MM:SS
        """
        seconds = milliseconds // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}:{seconds:02d}"


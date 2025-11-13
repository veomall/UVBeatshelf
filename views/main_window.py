"""
Главное окно приложения
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QStackedWidget, QFrame, QLabel, QDialog, QListWidget,
                             QDialogButtonBox, QVBoxLayout as QVBox, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from resources.icons_helper import IconHelper
from database import DatabaseManager
from controllers import (TrackController, ArtistController, 
                        PlaylistController, PlayerController)
from views import (PlayerBar, AddTrackDialog, AddArtistDialog,
                  SearchView, TracksView, PlaylistsView, ArtistView, ArtistsListView, TrackInfoPanel, CustomTitleBar)
from views.resize_handler import ResizeHandler
from models import Track
from utils import CoverManager
import config


class MainWindow(QMainWindow):
    """Главное окно приложения BeatShelf"""
    
    def __init__(self):
        super().__init__()
        
        # Убираем стандартный title bar
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        
        # Инициализация контроллеров
        self.db = DatabaseManager()
        self.track_controller = TrackController(self.db)
        self.artist_controller = ArtistController(self.db)
        self.playlist_controller = PlaylistController(self.db)
        self.player_controller = PlayerController()
        self.cover_manager = CoverManager()
        
        # Текущая обложка для плеера
        self.current_cover = None
        
        # Настройка окна
        self.setWindowTitle("BeatShelf - Музыкальный плеер")
        self.setMinimumSize(1000, 600)
        self.resize(1200, 800)
        
        # Обработчик изменения размера
        self.resize_handler = ResizeHandler(self)
        
        # Включаем отслеживание мыши для изменения курсора
        self.setMouseTracking(True)
        
        self.init_ui()
        self.load_styles()
        self.setup_player_connections()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Кастомный title bar
        self.title_bar = CustomTitleBar("BeatShelf")
        self.title_bar.minimize_clicked.connect(self.showMinimized)
        self.title_bar.maximize_clicked.connect(self.toggle_maximize)
        self.title_bar.close_clicked.connect(self.close)
        main_layout.addWidget(self.title_bar)
        
        # Основная область (боковая панель + контент)
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Боковая панель навигации
        sidebar = self.create_sidebar()
        content_layout.addWidget(sidebar)
        
        # Область контента с боковой панелью
        content_with_panel = QHBoxLayout()
        content_with_panel.setContentsMargins(0, 0, 0, 0)
        content_with_panel.setSpacing(0)
        
        # Основная область контента
        self.content_area = QStackedWidget()
        self.content_area.setObjectName("contentArea")
        
        # Создание вкладок
        self.search_view = SearchView(self.track_controller, self.artist_controller)
        self.tracks_view = TracksView(self.track_controller)
        self.playlists_view = PlaylistsView(self.playlist_controller, self.track_controller)
        self.artists_list_view = ArtistsListView(self.artist_controller)
        self.artist_view = ArtistView(self.artist_controller, self.track_controller)
        
        # Подключение сигналов воспроизведения
        self.search_view.track_selected.connect(self.play_track)
        self.search_view.artist_selected.connect(self.show_artist)
        self.tracks_view.track_selected.connect(self.play_track)
        self.playlists_view.track_selected.connect(self.play_track)
        self.artists_list_view.artist_selected.connect(self.show_artist)
        self.artist_view.track_selected.connect(self.play_track)
        self.artist_view.back_clicked.connect(self.show_artists_list)
        
        # Подключение сигналов для открытия боковой панели
        self.search_view.track_clicked.connect(self.show_track_info)
        self.tracks_view.track_clicked.connect(self.show_track_info)
        self.playlists_view.track_clicked.connect(self.show_track_info)
        self.artist_view.track_clicked.connect(self.show_track_info)
        
        # Подключение сигналов добавления в плейлист
        self.search_view.add_to_playlist_requested.connect(self.show_add_to_playlist_dialog)
        self.tracks_view.add_to_playlist_requested.connect(self.show_add_to_playlist_dialog)
        self.playlists_view.add_to_playlist_requested.connect(self.show_add_to_playlist_dialog)
        self.artist_view.add_to_playlist_requested.connect(self.show_add_to_playlist_dialog)
        
        # Добавление вкладок
        self.content_area.addWidget(self.search_view)
        self.content_area.addWidget(self.tracks_view)
        self.content_area.addWidget(self.playlists_view)
        self.content_area.addWidget(self.artists_list_view)
        self.content_area.addWidget(self.artist_view)
        
        content_with_panel.addWidget(self.content_area, 1)
        
        # Боковая панель с информацией о треке
        self.track_info_panel = TrackInfoPanel()
        self.track_info_panel.closed.connect(self.hide_track_info)
        content_with_panel.addWidget(self.track_info_panel)
        
        content_layout.addLayout(content_with_panel)
        
        main_layout.addLayout(content_layout, 1)
        
        # Плеер внизу
        self.player_bar = PlayerBar()
        self.player_bar.set_parent_window(self)  # Устанавливаем родительское окно для слайдера
        main_layout.addWidget(self.player_bar)
    
    def create_sidebar(self) -> QWidget:
        """Создает боковую панель навигации"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(4)
        
        # Логотип/название
        logo_label = QLabel("BeatShelf")
        logo_label.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 10px 20px;
            background-color: transparent;
            color: #1db954;
        """)
        layout.addWidget(logo_label)
        
        # Кнопки навигации
        self.search_button = QPushButton("  Поиск")
        self.search_button.setIcon(IconHelper.get_icon("search", "#b3b3b3", 18))
        self.search_button.setCheckable(True)
        self.search_button.setChecked(True)
        self.search_button.clicked.connect(self.show_search)
        
        self.tracks_button = QPushButton("  Треки")
        self.tracks_button.setIcon(IconHelper.get_icon("music", "#b3b3b3", 18))
        self.tracks_button.setCheckable(True)
        self.tracks_button.clicked.connect(self.show_tracks)
        
        self.playlists_button = QPushButton("  Плейлисты")
        self.playlists_button.setIcon(IconHelper.get_icon("playlist", "#b3b3b3", 18))
        self.playlists_button.setCheckable(True)
        self.playlists_button.clicked.connect(self.show_playlists)
        
        self.artists_button = QPushButton("  Исполнители")
        self.artists_button.setIcon(IconHelper.get_icon("artist", "#b3b3b3", 18))
        self.artists_button.setCheckable(True)
        self.artists_button.clicked.connect(self.show_artists_list)
        
        # Группа кнопок для эксклюзивного выбора
        self.nav_buttons = [
            self.search_button,
            self.tracks_button,
            self.playlists_button,
            self.artists_button
        ]
        
        layout.addWidget(self.search_button)
        layout.addWidget(self.tracks_button)
        layout.addWidget(self.playlists_button)
        layout.addWidget(self.artists_button)
        
        layout.addStretch()
        
        # Кнопки действий
        add_track_button = QPushButton("  Добавить трек")
        add_track_button.setIcon(IconHelper.get_icon("add", "#ffffff", 18))
        add_track_button.setObjectName("addTrackButton")
        add_track_button.clicked.connect(self.show_add_track_dialog)
        layout.addWidget(add_track_button)
        
        add_artist_button = QPushButton("  Добавить исполнителя")
        add_artist_button.setIcon(IconHelper.get_icon("artist", "#ffffff", 18))
        add_artist_button.setObjectName("addTrackButton")
        add_artist_button.clicked.connect(self.show_add_artist_dialog)
        layout.addWidget(add_artist_button)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def load_styles(self):
        """Загружает QSS стили"""
        try:
            with open(config.STYLES_PATH, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
            
            # Подключаем адаптивные стили
            try:
                with open('resources/styles/responsive.qss', 'r', encoding='utf-8') as f:
                    responsive_styles = f.read()
                    current_styles = self.styleSheet()
                    self.setStyleSheet(current_styles + responsive_styles)
            except FileNotFoundError:
                pass  # Адаптивные стили не критичны
            
            # Устанавливаем начальный размер как атрибут для CSS
            self.update_responsive_styles()
        except Exception as e:
            print(f"Ошибка загрузки стилей: {e}")
    
    def setup_player_connections(self):
        """Настраивает подключения плеера"""
        # Сигналы от плеер-бара
        self.player_bar.play_pause_clicked.connect(self.toggle_play_pause)
        self.player_bar.next_clicked.connect(self.play_next)
        self.player_bar.previous_clicked.connect(self.play_previous)
        self.player_bar.position_changed.connect(self.seek_position)
        self.player_bar.volume_changed.connect(self.player_controller.set_volume)
        
        # Сигналы от контроллера плеера
        self.player_controller.position_changed.connect(self.on_position_changed)
        self.player_controller.duration_changed.connect(self.player_bar.update_duration)
        self.player_controller.state_changed.connect(self.on_state_changed)
        self.player_controller.track_changed.connect(self.on_track_changed)
        
        # Подключаем автопереключение треков
        self.player_controller.player.mediaStatusChanged.connect(self.on_media_status_changed)
    
    # === Навигация ===
    
    def uncheck_all_nav_buttons(self):
        """Снимает выделение со всех кнопок навигации"""
        for button in self.nav_buttons:
            button.setChecked(False)
    
    def show_search(self):
        """Показывает вкладку поиска"""
        self.uncheck_all_nav_buttons()
        self.search_button.setChecked(True)
        self.content_area.setCurrentWidget(self.search_view)
    
    def show_tracks(self):
        """Показывает вкладку треков"""
        self.uncheck_all_nav_buttons()
        self.tracks_button.setChecked(True)
        self.tracks_view.refresh()
        self.content_area.setCurrentWidget(self.tracks_view)
    
    def show_playlists(self):
        """Показывает вкладку плейлистов"""
        self.uncheck_all_nav_buttons()
        self.playlists_button.setChecked(True)
        self.playlists_view.refresh()
        self.content_area.setCurrentWidget(self.playlists_view)
    
    def show_artists_list(self):
        """Показывает вкладку исполнителей"""
        self.uncheck_all_nav_buttons()
        self.artists_button.setChecked(True)
        self.artists_list_view.refresh()
        self.content_area.setCurrentWidget(self.artists_list_view)
    
    def show_artist(self, artist):
        """Показывает страницу исполнителя"""
        self.artist_view.load_artist(artist)
        self.content_area.setCurrentWidget(self.artist_view)
    
    # === Диалоги ===
    
    def show_add_track_dialog(self):
        """Показывает диалог добавления трека"""
        dialog = AddTrackDialog(self.track_controller, self.artist_controller, self)
        if dialog.exec():
            # Обновляем список треков
            self.tracks_view.refresh()
            self.search_view.perform_search("")
    
    def show_add_artist_dialog(self):
        """Показывает диалог добавления исполнителя"""
        dialog = AddArtistDialog(self.artist_controller, self)
        if dialog.exec():
            # Обновляем список исполнителей
            self.search_view.perform_search("")
    
    # === Плеер ===
    
    def play_track(self, track: Track, playlist: list):
        """
        Воспроизводит трек
        
        Args:
            track: Трек для воспроизведения
            playlist: Список треков (плейлист)
        """
        # Устанавливаем плейлист
        self.player_controller.set_playlist(playlist)
        
        # Находим индекс трека в плейлисте
        try:
            index = playlist.index(track)
        except ValueError:
            index = 0
        
        # Получаем путь к файлу
        file_path = self.track_controller.get_track_file_path(track)
        
        # Воспроизводим
        self.player_controller.play_track_from_playlist(index, file_path)
    
    def toggle_play_pause(self):
        """Переключает воспроизведение/паузу"""
        self.player_controller.toggle_play_pause()
    
    def play_next(self):
        """Воспроизводит следующий трек"""
        next_track = self.player_controller.next_track()
        if next_track:
            file_path = self.track_controller.get_track_file_path(next_track)
            self.player_controller.load_track(next_track, file_path)
            self.player_controller.play()
    
    def play_previous(self):
        """Воспроизводит предыдущий трек"""
        prev_track = self.player_controller.previous_track()
        if prev_track:
            file_path = self.track_controller.get_track_file_path(prev_track)
            self.player_controller.load_track(prev_track, file_path)
            self.player_controller.play()
    
    def seek_position(self, slider_value: int):
        """Перематывает трек"""
        duration = self.player_controller.player.duration()
        if duration > 0:
            position = int((slider_value / 100) * duration)
            self.player_controller.set_position(position)
    
    def on_position_changed(self, position: int):
        """Обработчик изменения позиции"""
        duration = self.player_controller.player.duration()
        self.player_bar.update_position(position, duration)
    
    def on_state_changed(self, state):
        """Обработчик изменения состояния плеера"""
        from PyQt6.QtMultimedia import QMediaPlayer
        is_playing = state == QMediaPlayer.PlaybackState.PlayingState
        self.player_bar.update_play_button(is_playing)
    
    def on_media_status_changed(self, status):
        """Обработчик изменения статуса медиа для автопереключения"""
        from PyQt6.QtMultimedia import QMediaPlayer
        
        # Когда трек закончился, переключаемся на следующий
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.play_next()
    
    def on_track_changed(self, track: Track):
        """Обработчик изменения трека"""
        # Получаем полную информацию о треке из базы данных
        full_track = self.track_controller.get_track_by_id(track.id) if track.id else track
        
        # Получаем обложку для трека
        file_path = self.track_controller.get_track_file_path(full_track)
        cover = self.cover_manager.extract_cover_from_file(file_path)
        
        if not cover:
            cover = self.cover_manager.get_default_cover()
        
        self.current_cover = cover
        self.player_bar.update_track_info(full_track.title, full_track.artist_name, cover)
    
    def show_track_info(self, track: Track):
        """Показывает информацию о треке в боковой панели"""
        # Получаем обложку
        file_path = self.track_controller.get_track_file_path(track)
        cover = self.cover_manager.extract_cover_from_file(file_path)
        
        if not cover:
            cover = self.cover_manager.get_default_cover()
        
        self.track_info_panel.show_track(track, cover)
    
    def hide_track_info(self):
        """Скрывает боковую панель с информацией о треке"""
        # Панель скрывается сама, просто обработчик
        pass
    
    def toggle_maximize(self):
        """Переключение между нормальным и максимизированным режимом"""
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    def update_responsive_styles(self):
        """Обновляет адаптивные стили в зависимости от размера окна"""
        width = self.width()
        
        # Устанавливаем атрибут для CSS селекторов
        if width < 1000:
            self.setProperty("responsive", "compact")
        elif width < 1200:
            self.setProperty("responsive", "small")
        else:
            self.setProperty("responsive", "normal")
        
        # Принудительно обновляем стили
        self.setStyleSheet(self.styleSheet())
    
    def mousePressEvent(self, event):
        """Обработчик нажатия мыши для начала resize"""
        if event.button() == Qt.MouseButton.LeftButton:
            # Проверяем что клик не по дочерним виджетам
            widget = self.childAt(event.pos())
            if widget is None or widget == self.centralWidget():
                if self.resize_handler.start_resize(event):
                    event.accept()
                    return
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Обработчик движения мыши для resize и обновления курсора"""
        if self.resize_handler.is_resizing:
            self.resize_handler.do_resize(event)
            event.accept()
        else:
            # Обновляем курсор в зависимости от позиции
            edge = self.resize_handler.get_resize_edge(event.pos())
            self.resize_handler.update_cursor(edge)
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Обработчик отпускания мыши для завершения resize"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.resize_handler.end_resize()
        super().mouseReleaseEvent(event)
        self.update_responsive_styles()
    
    def show_add_to_playlist_dialog(self, track: Track):
        """Показывает диалог выбора плейлиста"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Добавить в плейлист")
        dialog.setMinimumWidth(400)
        
        layout = QVBox()
        
        label = QLabel(f"Выберите плейлист для добавления трека:\n{track.title}")
        label.setStyleSheet("color: #ffffff; background-color: transparent; padding: 10px;")
        layout.addWidget(label)
        
        # Список плейлистов
        playlist_list = QListWidget()
        playlist_list.setStyleSheet("""
            QListWidget {
                background-color: #181818;
                border: 1px solid #282828;
                border-radius: 4px;
                color: #ffffff;
                padding: 8px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background-color: #1db954;
            }
            QListWidget::item:hover {
                background-color: #282828;
            }
        """)
        
        playlists = self.playlist_controller.get_all_playlists()
        for playlist in playlists:
            playlist_list.addItem(f"{playlist.name} ({len(playlist.track_ids)} треков)")
            playlist_list.item(playlist_list.count() - 1).setData(Qt.ItemDataRole.UserRole, playlist.id)
        
        layout.addWidget(playlist_list)
        
        # Кнопки
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        dialog.setStyleSheet("QDialog { background-color: #282828; }")
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            current_item = playlist_list.currentItem()
            if current_item:
                playlist_id = current_item.data(Qt.ItemDataRole.UserRole)
                self.playlist_controller.add_track_to_playlist(playlist_id, track.id)
                # Трек добавлен в плейлист
            else:
                QMessageBox.warning(self, "Предупреждение", "Выберите плейлист")


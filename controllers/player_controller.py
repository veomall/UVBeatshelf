"""
Контроллер для управления плеером
"""
from typing import List, Optional
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtCore import QUrl, pyqtSignal, QObject
from models import Track


class PlayerController(QObject):
    """Контроллер для управления воспроизведением музыки"""
    
    # Сигналы
    position_changed = pyqtSignal(int)  # Позиция в миллисекундах
    duration_changed = pyqtSignal(int)  # Длительность в миллисекундах
    state_changed = pyqtSignal(QMediaPlayer.PlaybackState)
    track_changed = pyqtSignal(Track)
    
    def __init__(self):
        super().__init__()
        
        # Инициализация медиаплеера
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        
        # Подключение сигналов
        self.player.positionChanged.connect(self.position_changed.emit)
        self.player.durationChanged.connect(self.duration_changed.emit)
        self.player.playbackStateChanged.connect(self.state_changed.emit)
        
        # Состояние
        self.current_track: Optional[Track] = None
        self.playlist: List[Track] = []
        self.current_index: int = -1
        
        # Настройки
        self.audio_output.setVolume(0.7)  # 70% громкости
    
    def load_track(self, track: Track, file_path: str):
        """
        Загружает трек для воспроизведения
        
        Args:
            track: Объект трека
            file_path: Абсолютный путь к файлу
        """
        self.current_track = track
        self.player.setSource(QUrl.fromLocalFile(file_path))
        self.track_changed.emit(track)
    
    def play(self):
        """Начинает воспроизведение"""
        self.player.play()
    
    def pause(self):
        """Ставит на паузу"""
        self.player.pause()
    
    def stop(self):
        """Останавливает воспроизведение"""
        self.player.stop()
    
    def toggle_play_pause(self):
        """Переключает воспроизведение/паузу"""
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.pause()
        else:
            self.play()
    
    def set_position(self, position: int):
        """
        Устанавливает позицию воспроизведения
        
        Args:
            position: Позиция в миллисекундах
        """
        self.player.setPosition(position)
    
    def set_volume(self, volume: float):
        """
        Устанавливает громкость
        
        Args:
            volume: Громкость от 0.0 до 1.0
        """
        self.audio_output.setVolume(volume)
    
    def get_volume(self) -> float:
        """Получает текущую громкость"""
        return self.audio_output.volume()
    
    def set_playlist(self, tracks: List[Track]):
        """
        Устанавливает плейлист
        
        Args:
            tracks: Список треков
        """
        self.playlist = tracks
        self.current_index = -1
    
    def play_track_from_playlist(self, index: int, file_path: str):
        """
        Воспроизводит трек из плейлиста
        
        Args:
            index: Индекс трека в плейлисте
            file_path: Путь к файлу трека
        """
        if 0 <= index < len(self.playlist):
            self.current_index = index
            self.load_track(self.playlist[index], file_path)
            self.play()
    
    def next_track(self) -> Optional[Track]:
        """
        Переключает на следующий трек
        
        Returns:
            Следующий трек или None
        """
        if not self.playlist:
            return None
        
        next_index = (self.current_index + 1) % len(self.playlist)
        self.current_index = next_index
        return self.playlist[next_index]
    
    def previous_track(self) -> Optional[Track]:
        """
        Переключает на предыдущий трек
        
        Returns:
            Предыдущий трек или None
        """
        if not self.playlist:
            return None
        
        prev_index = (self.current_index - 1) % len(self.playlist)
        self.current_index = prev_index
        return self.playlist[prev_index]
    
    def is_playing(self) -> bool:
        """Проверяет, идет ли воспроизведение"""
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState


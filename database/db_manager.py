"""
Менеджер базы данных SQLite
"""
import sqlite3
from typing import List, Optional
from pathlib import Path
import config
from models import Track, Artist, Album, Playlist


class DatabaseManager:
    """Класс для управления базой данных SQLite"""
    
    def __init__(self):
        self.db_path = config.DB_PATH
        self.init_database()
    
    def get_connection(self):
        """Создает соединение с базой данных"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица исполнителей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS artists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                bio TEXT,
                country TEXT
            )
        ''')
        
        # Таблица альбомов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS albums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist_id INTEGER,
                year INTEGER,
                genre TEXT,
                FOREIGN KEY (artist_id) REFERENCES artists (id) ON DELETE CASCADE
            )
        ''')
        
        # Таблица треков
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                artist_id INTEGER,
                album_id INTEGER,
                duration INTEGER,
                file_path TEXT NOT NULL,
                year INTEGER,
                genre TEXT,
                track_number INTEGER,
                lyrics TEXT,
                cover_path TEXT,
                FOREIGN KEY (artist_id) REFERENCES artists (id) ON DELETE SET NULL,
                FOREIGN KEY (album_id) REFERENCES albums (id) ON DELETE SET NULL
            )
        ''')
        
        # Таблица плейлистов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS playlists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT
            )
        ''')
        
        # Таблица связи плейлистов и треков
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS playlist_tracks (
                playlist_id INTEGER,
                track_id INTEGER,
                position INTEGER,
                PRIMARY KEY (playlist_id, track_id),
                FOREIGN KEY (playlist_id) REFERENCES playlists (id) ON DELETE CASCADE,
                FOREIGN KEY (track_id) REFERENCES tracks (id) ON DELETE CASCADE
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ===== ARTISTS =====
    
    def add_artist(self, artist: Artist) -> int:
        """Добавляет исполнителя в базу данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO artists (name, bio, country)
                VALUES (?, ?, ?)
            ''', (artist.name, artist.bio, artist.country))
            
            artist_id = cursor.lastrowid
            conn.commit()
            return artist_id
        except sqlite3.IntegrityError:
            # Исполнитель уже существует
            cursor.execute('SELECT id FROM artists WHERE name = ?', (artist.name,))
            result = cursor.fetchone()
            return result[0] if result else None
        finally:
            conn.close()
    
    def get_artist_by_name(self, name: str) -> Optional[Artist]:
        """Получает исполнителя по имени"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM artists WHERE name = ?', (name,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Artist(id=row[0], name=row[1], bio=row[2], country=row[3])
        return None
    
    def get_all_artists(self) -> List[Artist]:
        """Получает всех исполнителей"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM artists ORDER BY name')
        rows = cursor.fetchall()
        conn.close()
        
        return [Artist(id=row[0], name=row[1], bio=row[2], country=row[3]) for row in rows]
    
    def search_artists(self, query: str) -> List[Artist]:
        """Поиск исполнителей по имени (регистронезависимый)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Мягкий поиск с игнорированием регистра
        search_pattern = f'%{query.lower()}%'
        cursor.execute(
            'SELECT * FROM artists WHERE LOWER(name) LIKE ? ORDER BY name',
            (search_pattern,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        return [Artist(id=row[0], name=row[1], bio=row[2], country=row[3]) for row in rows]
    
    # ===== ALBUMS =====
    
    def add_album(self, album: Album) -> int:
        """Добавляет альбом в базу данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO albums (title, artist_id, year, genre)
            VALUES (?, ?, ?, ?)
        ''', (album.title, album.artist_id, album.year, album.genre))
        
        album_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return album_id
    
    def get_album_by_title_and_artist(self, title: str, artist_id: int) -> Optional[Album]:
        """Получает альбом по названию и исполнителю"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM albums WHERE title = ? AND artist_id = ?',
            (title, artist_id)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Album(id=row[0], title=row[1], artist_id=row[2], year=row[3], genre=row[4])
        return None
    
    def get_albums_by_artist(self, artist_id: int) -> List[Album]:
        """Получает все альбомы исполнителя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT * FROM albums WHERE artist_id = ? ORDER BY year DESC, title',
            (artist_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        
        return [Album(id=row[0], title=row[1], artist_id=row[2], year=row[3], genre=row[4]) 
                for row in rows]
    
    # ===== TRACKS =====
    
    def add_track(self, track: Track) -> int:
        """Добавляет трек в базу данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tracks (title, artist_id, album_id, duration, file_path, year, genre, track_number, lyrics, cover_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (track.title, track.artist_id, track.album_id, track.duration, 
              track.file_path, track.year, track.genre, track.track_number, track.lyrics, track.cover_path))
        
        track_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return track_id
    
    def update_track_lyrics(self, track_id: int, lyrics: str) -> bool:
        """Обновляет текст песни"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE tracks SET lyrics = ? WHERE id = ?', (lyrics, track_id))
        updated = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return updated
    
    def get_track_by_id(self, track_id: int) -> Optional[Track]:
        """Получает трек по ID с информацией об исполнителе и альбоме"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.title, t.artist_id, t.album_id, t.duration, t.file_path, 
                   t.year, t.genre, t.track_number, t.lyrics, t.cover_path,
                   a.name as artist_name, al.title as album_name
            FROM tracks t
            LEFT JOIN artists a ON t.artist_id = a.id
            LEFT JOIN albums al ON t.album_id = al.id
            WHERE t.id = ?
        ''', (track_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Track(
                id=row[0], title=row[1], artist_id=row[2], album_id=row[3],
                duration=row[4], file_path=row[5], year=row[6], genre=row[7],
                track_number=row[8], lyrics=row[9] or '', cover_path=row[10],
                artist_name=row[11] or '', album_name=row[12] or ''
            )
        return None
    
    def get_all_tracks(self) -> List[Track]:
        """Получает все треки с информацией об исполнителях и альбомах"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.title, t.artist_id, t.album_id, t.duration, t.file_path, 
                   t.year, t.genre, t.track_number, t.lyrics, t.cover_path,
                   a.name as artist_name, al.title as album_name
            FROM tracks t
            LEFT JOIN artists a ON t.artist_id = a.id
            LEFT JOIN albums al ON t.album_id = al.id
            ORDER BY t.title
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        return [Track(
            id=row[0], title=row[1], artist_id=row[2], album_id=row[3],
            duration=row[4], file_path=row[5], year=row[6], genre=row[7],
            track_number=row[8], lyrics=row[9] or '', cover_path=row[10],
            artist_name=row[11] or '', album_name=row[12] or ''
        ) for row in rows]
    
    def get_tracks_by_artist(self, artist_id: int) -> List[Track]:
        """Получает все треки исполнителя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.title, t.artist_id, t.album_id, t.duration, t.file_path, 
                   t.year, t.genre, t.track_number, t.lyrics, t.cover_path,
                   a.name as artist_name, al.title as album_name
            FROM tracks t
            LEFT JOIN artists a ON t.artist_id = a.id
            LEFT JOIN albums al ON t.album_id = al.id
            WHERE t.artist_id = ?
            ORDER BY al.year DESC, al.title, t.track_number
        ''', (artist_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [Track(
            id=row[0], title=row[1], artist_id=row[2], album_id=row[3],
            duration=row[4], file_path=row[5], year=row[6], genre=row[7],
            track_number=row[8], lyrics=row[9] or '', cover_path=row[10],
            artist_name=row[11] or '', album_name=row[12] or ''
        ) for row in rows]
    
    def get_tracks_by_album(self, album_id: int) -> List[Track]:
        """Получает все треки альбома"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id, t.title, t.artist_id, t.album_id, t.duration, t.file_path, 
                   t.year, t.genre, t.track_number, t.lyrics, t.cover_path,
                   a.name as artist_name, al.title as album_name
            FROM tracks t
            LEFT JOIN artists a ON t.artist_id = a.id
            LEFT JOIN albums al ON t.album_id = al.id
            WHERE t.album_id = ?
            ORDER BY t.track_number
        ''', (album_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [Track(
            id=row[0], title=row[1], artist_id=row[2], album_id=row[3],
            duration=row[4], file_path=row[5], year=row[6], genre=row[7],
            track_number=row[8], lyrics=row[9] or '', cover_path=row[10],
            artist_name=row[11] or '', album_name=row[12] or ''
        ) for row in rows]
    
    def search_tracks(self, query: str) -> List[Track]:
        """Поиск треков по названию, исполнителю или альбому (регистронезависимый)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Более мягкий поиск: LOWER() для игнорирования регистра
        search_pattern = f'%{query.lower()}%'
        
        cursor.execute('''
            SELECT t.id, t.title, t.artist_id, t.album_id, t.duration, t.file_path, 
                   t.year, t.genre, t.track_number, t.lyrics, t.cover_path,
                   a.name as artist_name, al.title as album_name
            FROM tracks t
            LEFT JOIN artists a ON t.artist_id = a.id
            LEFT JOIN albums al ON t.album_id = al.id
            WHERE LOWER(t.title) LIKE ? OR LOWER(a.name) LIKE ? OR LOWER(al.title) LIKE ?
            ORDER BY t.title
        ''', (search_pattern, search_pattern, search_pattern))
        rows = cursor.fetchall()
        conn.close()
        
        return [Track(
            id=row[0], title=row[1], artist_id=row[2], album_id=row[3],
            duration=row[4], file_path=row[5], year=row[6], genre=row[7],
            track_number=row[8], lyrics=row[9] or '', cover_path=row[10],
            artist_name=row[11] or '', album_name=row[12] or ''
        ) for row in rows]
    
    def delete_track(self, track_id: int) -> bool:
        """Удаляет трек из базы данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM tracks WHERE id = ?', (track_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    # ===== PLAYLISTS =====
    
    def add_playlist(self, playlist: Playlist) -> int:
        """Добавляет плейлист в базу данных"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO playlists (name, description)
            VALUES (?, ?)
        ''', (playlist.name, playlist.description))
        
        playlist_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return playlist_id
    
    def get_all_playlists(self) -> List[Playlist]:
        """Получает все плейлисты"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM playlists ORDER BY name')
        rows = cursor.fetchall()
        conn.close()
        
        playlists = []
        for row in rows:
            playlist = Playlist(id=row[0], name=row[1], description=row[2])
            playlist.track_ids = self.get_playlist_track_ids(playlist.id)
            playlists.append(playlist)
        
        return playlists
    
    def get_playlist_track_ids(self, playlist_id: int) -> List[int]:
        """Получает ID треков в плейлисте"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT track_id FROM playlist_tracks
            WHERE playlist_id = ?
            ORDER BY position
        ''', (playlist_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [row[0] for row in rows]
    
    def update_playlist_tracks(self, playlist_id: int, track_ids: List[int]):
        """Обновляет порядок треков в плейлисте"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Удаляем все треки из плейлиста
        cursor.execute('DELETE FROM playlist_tracks WHERE playlist_id = ?', (playlist_id,))
        
        # Добавляем треки в новом порядке
        for position, track_id in enumerate(track_ids):
            cursor.execute('''
                INSERT INTO playlist_tracks (playlist_id, track_id, position)
                VALUES (?, ?, ?)
            ''', (playlist_id, track_id, position))
        
        conn.commit()
        conn.close()
    
    def add_track_to_playlist(self, playlist_id: int, track_id: int):
        """Добавляет трек в плейлист"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Получаем максимальную позицию
        cursor.execute('''
            SELECT MAX(position) FROM playlist_tracks WHERE playlist_id = ?
        ''', (playlist_id,))
        result = cursor.fetchone()
        max_position = result[0] if result[0] is not None else -1
        
        try:
            cursor.execute('''
                INSERT INTO playlist_tracks (playlist_id, track_id, position)
                VALUES (?, ?, ?)
            ''', (playlist_id, track_id, max_position + 1))
            conn.commit()
        except sqlite3.IntegrityError:
            pass  # Трек уже в плейлисте
        finally:
            conn.close()


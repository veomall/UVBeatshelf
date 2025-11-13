"""
Диалог добавления исполнителя
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTextEdit, QMessageBox,
                             QFormLayout, QFrame)
from PyQt6.QtCore import Qt
from controllers import ArtistController
from views.custom_title_bar import CustomTitleBar


class AddArtistDialog(QDialog):
    """Диалог для добавления нового исполнителя"""
    
    def __init__(self, artist_controller: ArtistController, parent=None):
        super().__init__(parent)
        
        # Убираем стандартный title bar
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        
        self.artist_controller = artist_controller
        
        self.setWindowTitle("Добавить исполнителя")
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Кастомный title bar
        title_bar = CustomTitleBar("Добавить исполнителя")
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
        title = QLabel("Добавление исполнителя")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        
        # Форма
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Имя исполнителя")
        form_layout.addRow("Имя:", self.name_edit)
        
        self.country_edit = QLineEdit()
        self.country_edit.setPlaceholderText("Страна")
        form_layout.addRow("Страна:", self.country_edit)
        
        self.bio_edit = QTextEdit()
        self.bio_edit.setPlaceholderText("Биография исполнителя...")
        self.bio_edit.setMaximumHeight(150)
        form_layout.addRow("Биография:", self.bio_edit)
        
        layout.addLayout(form_layout)
        
        # Кнопки действий
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_button = QPushButton("Отмена")
        cancel_button.clicked.connect(self.reject)
        
        add_button = QPushButton("Добавить")
        add_button.setObjectName("saveButton")
        add_button.clicked.connect(self.add_artist)
        
        buttons_layout.addWidget(cancel_button)
        buttons_layout.addWidget(add_button)
        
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
    
    def add_artist(self):
        """Добавляет исполнителя"""
        name = self.name_edit.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Ошибка", "Укажите имя исполнителя")
            return
        
        artist_id = self.artist_controller.add_artist(
            name=name,
            bio=self.bio_edit.toPlainText(),
            country=self.country_edit.text()
        )
        
        if artist_id:
            self.accept()
        else:
            QMessageBox.warning(self, "Внимание", "Исполнитель с таким именем уже существует")

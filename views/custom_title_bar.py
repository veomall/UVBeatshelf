"""
Кастомный title bar для приложения
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal, QPoint
from PyQt6.QtGui import QMouseEvent
from resources.icons_helper import IconHelper


class CustomTitleBar(QWidget):
    """Кастомный title bar с кнопками управления окном"""
    
    minimize_clicked = pyqtSignal()
    maximize_clicked = pyqtSignal()
    close_clicked = pyqtSignal()
    
    def __init__(self, title: str = "BeatShelf"):
        super().__init__()
        self.title = title
        self.start_pos = None
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        self.setObjectName("customTitleBar")
        self.setFixedHeight(40)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(16, 0, 8, 0)
        layout.setSpacing(8)
        
        # Иконка и название приложения
        icon_label = QLabel("🎵")
        icon_label.setStyleSheet("""
            font-size: 20px;
            background-color: transparent;
            color: #1db954;
        """)
        layout.addWidget(icon_label)
        
        title_label = QLabel(self.title)
        title_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #ffffff;
            background-color: transparent;
        """)
        layout.addWidget(title_label)
        
        layout.addStretch()
        
        # Кнопки управления окном
        self.minimize_btn = QPushButton()
        self.minimize_btn.setObjectName("titleBarButton")
        self.minimize_btn.setFixedSize(40, 40)
        self.minimize_btn.setText("—")
        self.minimize_btn.setStyleSheet("""
            QPushButton#titleBarButton {
                background-color: transparent;
                border: none;
                color: #b3b3b3;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton#titleBarButton:hover {
                background-color: #282828;
                border-radius: 4px;
            }
        """)
        self.minimize_btn.clicked.connect(self.minimize_clicked.emit)
        layout.addWidget(self.minimize_btn)
        
        self.maximize_btn = QPushButton()
        self.maximize_btn.setObjectName("titleBarButton")
        self.maximize_btn.setFixedSize(40, 40)
        self.maximize_btn.setText("□")
        self.maximize_btn.setStyleSheet("""
            QPushButton#titleBarButton {
                background-color: transparent;
                border: none;
                color: #b3b3b3;
                font-size: 16px;
            }
            QPushButton#titleBarButton:hover {
                background-color: #282828;
                border-radius: 4px;
            }
        """)
        self.maximize_btn.clicked.connect(self.maximize_clicked.emit)
        layout.addWidget(self.maximize_btn)
        
        self.close_btn = QPushButton()
        self.close_btn.setObjectName("closeTitleBarButton")
        self.close_btn.setFixedSize(40, 40)
        self.close_btn.setText("✕")
        self.close_btn.setStyleSheet("""
            QPushButton#closeTitleBarButton {
                background-color: transparent;
                border: none;
                color: #b3b3b3;
                font-size: 16px;
            }
            QPushButton#closeTitleBarButton:hover {
                background-color: #e81123;
                color: #ffffff;
                border-radius: 4px;
            }
        """)
        self.close_btn.clicked.connect(self.close_clicked.emit)
        layout.addWidget(self.close_btn)
        
        self.setLayout(layout)
        
        # Стили
        self.setStyleSheet("""
            QWidget#customTitleBar {
                background-color: #000000;
                border-bottom: 1px solid #282828;
            }
        """)
    
    def mousePressEvent(self, event: QMouseEvent):
        """Начало перетаскивания окна"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.globalPosition().toPoint()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event: QMouseEvent):
        """Перетаскивание окна"""
        if self.start_pos is not None and event.buttons() == Qt.MouseButton.LeftButton:
            # Получаем родительское окно
            window = self.window()
            if window:
                # Вычисляем новую позицию
                delta = event.globalPosition().toPoint() - self.start_pos
                new_pos = window.pos() + delta
                window.move(new_pos)
                self.start_pos = event.globalPosition().toPoint()
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event: QMouseEvent):
        """Завершение перетаскивания"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = None
        super().mouseReleaseEvent(event)
    
    def mouseDoubleClickEvent(self, event: QMouseEvent):
        """Двойной клик - максимизация/восстановление"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.maximize_clicked.emit()
        super().mouseDoubleClickEvent(event)


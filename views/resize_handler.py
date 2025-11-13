"""
Обработчик изменения размера окна для frameless window
"""
from PyQt6.QtCore import Qt, QPoint, QRect
from PyQt6.QtGui import QMouseEvent, QCursor


class ResizeHandler:
    """Класс для обработки изменения размера frameless окна"""
    
    RESIZE_MARGIN = 5  # Область для захвата края окна
    
    def __init__(self, window):
        self.window = window
        self.resize_edge = None
        self.resize_start_pos = None
        self.resize_start_geometry = None
        self.is_resizing = False
    
    def get_resize_edge(self, pos: QPoint) -> str:
        """Определяет какой край окна находится под курсором"""
        rect = self.window.rect()
        margin = self.RESIZE_MARGIN
        
        left = pos.x() < margin
        right = pos.x() > rect.width() - margin
        top = pos.y() < margin
        bottom = pos.y() > rect.height() - margin
        
        if top and left:
            return "top_left"
        elif top and right:
            return "top_right"
        elif bottom and left:
            return "bottom_left"
        elif bottom and right:
            return "bottom_right"
        elif top:
            return "top"
        elif bottom:
            return "bottom"
        elif left:
            return "left"
        elif right:
            return "right"
        
        return None
    
    def update_cursor(self, edge: str):
        """Обновляет курсор в зависимости от края"""
        if edge in ["top", "bottom"]:
            self.window.setCursor(Qt.CursorShape.SizeVerCursor)
        elif edge in ["left", "right"]:
            self.window.setCursor(Qt.CursorShape.SizeHorCursor)
        elif edge in ["top_left", "bottom_right"]:
            self.window.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif edge in ["top_right", "bottom_left"]:
            self.window.setCursor(Qt.CursorShape.SizeBDiagCursor)
        else:
            self.window.setCursor(Qt.CursorShape.ArrowCursor)
    
    def start_resize(self, event: QMouseEvent):
        """Начинает изменение размера"""
        edge = self.get_resize_edge(event.pos())
        if edge:
            self.is_resizing = True
            self.resize_edge = edge
            self.resize_start_pos = event.globalPosition().toPoint()
            self.resize_start_geometry = self.window.geometry()
            return True
        return False
    
    def do_resize(self, event: QMouseEvent):
        """Выполняет изменение размера"""
        if not self.is_resizing or not self.resize_edge:
            return
        
        current_pos = event.globalPosition().toPoint()
        delta = current_pos - self.resize_start_pos
        
        new_geometry = QRect(self.resize_start_geometry)
        min_width = self.window.minimumWidth()
        min_height = self.window.minimumHeight()
        
        # Изменение по вертикали
        if "top" in self.resize_edge:
            new_top = new_geometry.top() + delta.y()
            new_height = new_geometry.height() - delta.y()
            if new_height >= min_height:
                new_geometry.setTop(new_top)
        elif "bottom" in self.resize_edge:
            new_height = new_geometry.height() + delta.y()
            if new_height >= min_height:
                new_geometry.setHeight(new_height)
        
        # Изменение по горизонтали
        if "left" in self.resize_edge:
            new_left = new_geometry.left() + delta.x()
            new_width = new_geometry.width() - delta.x()
            if new_width >= min_width:
                new_geometry.setLeft(new_left)
        elif "right" in self.resize_edge:
            new_width = new_geometry.width() + delta.x()
            if new_width >= min_width:
                new_geometry.setWidth(new_width)
        
        self.window.setGeometry(new_geometry)
    
    def end_resize(self):
        """Завершает изменение размера"""
        self.is_resizing = False
        self.resize_edge = None
        self.resize_start_pos = None
        self.resize_start_geometry = None


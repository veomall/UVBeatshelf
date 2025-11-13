"""
Помощник для создания QIcon из SVG
"""
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtCore import QByteArray, QSize, Qt
from resources.icons import get_icon_svg

try:
    from PyQt6.QtSvg import QSvgRenderer
    HAS_SVG = True
except ImportError:
    HAS_SVG = False


class IconHelper:
    """Класс для создания иконок из SVG"""
    
    _cache = {}
    
    @staticmethod
    def get_icon(name: str, color: str = "#ffffff", size: int = 24) -> QIcon:
        """
        Создает QIcon из SVG
        
        Args:
            name: Имя иконки из icons.py
            color: Цвет иконки
            size: Размер иконки
            
        Returns:
            QIcon
        """
        cache_key = f"{name}_{color}_{size}"
        
        if cache_key in IconHelper._cache:
            return IconHelper._cache[cache_key]
        
        if HAS_SVG:
            svg_data = get_icon_svg(name, color)
            svg_bytes = QByteArray(svg_data.encode('utf-8'))
            
            renderer = QSvgRenderer(svg_bytes)
            
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.GlobalColor.transparent)
            
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            
            icon = QIcon(pixmap)
        else:
            # Fallback: создаем простую иконку с текстом
            pixmap = IconHelper._create_text_icon(name, color, size)
            icon = QIcon(pixmap)
        
        IconHelper._cache[cache_key] = icon
        return icon
    
    @staticmethod
    def get_pixmap(name: str, color: str = "#ffffff", size: int = 24) -> QPixmap:
        """
        Создает QPixmap из SVG
        
        Args:
            name: Имя иконки
            color: Цвет
            size: Размер
            
        Returns:
            QPixmap
        """
        if HAS_SVG:
            svg_data = get_icon_svg(name, color)
            svg_bytes = QByteArray(svg_data.encode('utf-8'))
            
            renderer = QSvgRenderer(svg_bytes)
            
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.GlobalColor.transparent)
            
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            
            return pixmap
        else:
            return IconHelper._create_text_icon(name, color, size)
    
    @staticmethod
    def _create_text_icon(name: str, color: str, size: int) -> QPixmap:
        """Создает геометрическую иконку если SVG не поддерживается"""
        from PyQt6.QtGui import QPen, QBrush, QPolygon, QFont
        from PyQt6.QtCore import QPoint, QRect
        
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        pen = QPen(QColor(color))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(color)))
        
        margin = size // 6
        
        if name == 'play':
            # Треугольник play
            points = QPolygon([
                QPoint(margin, margin),
                QPoint(size - margin, size // 2),
                QPoint(margin, size - margin)
            ])
            painter.drawPolygon(points)
        elif name == 'pause':
            # Две вертикальные полоски
            w = (size - margin * 3) // 2
            painter.drawRect(margin, margin, w, size - margin * 2)
            painter.drawRect(margin * 2 + w, margin, w, size - margin * 2)
        elif name == 'next' or name == 'previous':
            # Треугольник + линия
            if name == 'next':
                points = QPolygon([
                    QPoint(margin, margin),
                    QPoint(size - margin * 2, size // 2),
                    QPoint(margin, size - margin)
                ])
                painter.drawPolygon(points)
                painter.drawRect(size - margin, margin, 2, size - margin * 2)
            else:
                painter.drawRect(margin, margin, 2, size - margin * 2)
                points = QPolygon([
                    QPoint(size - margin, margin),
                    QPoint(margin * 2, size // 2),
                    QPoint(size - margin, size - margin)
                ])
                painter.drawPolygon(points)
        elif name == 'volume':
            # Динамик
            painter.drawRect(margin, size // 3, size // 4, size // 3)
            points = QPolygon([
                QPoint(margin + size // 4, size // 3),
                QPoint(size // 2, margin),
                QPoint(size // 2, size - margin),
                QPoint(margin + size // 4, size * 2 // 3)
            ])
            painter.drawPolygon(points)
        else:
            # Для остальных - простой текст
            symbols = {
                'search': '🔍',
                'music': '♪',
                'playlist': '≡',
                'artist': '👤',
                'add': '+',
                'delete': '✕',
                'shuffle': '⤨',
                'back': '←',
            }
            
            symbol = symbols.get(name, '?')
            font = QFont()
            font.setPixelSize(size - 4)
            painter.setFont(font)
            painter.drawText(0, 0, size, size, Qt.AlignmentFlag.AlignCenter, symbol)
        
        painter.end()
        
        return pixmap


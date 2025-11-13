"""
Точка входа в приложение BeatShelf
"""
import sys
from PyQt6.QtWidgets import QApplication
from views import MainWindow


def main():
    """Главная функция приложения"""
    app = QApplication(sys.argv)
    
    # Настройка приложения
    app.setApplicationName("BeatShelf")
    app.setOrganizationName("BeatShelf")
    
    # Создание и показ главного окна
    window = MainWindow()
    window.show()
    
    # Запуск цикла событий
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


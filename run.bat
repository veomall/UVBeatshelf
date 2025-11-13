@echo off
echo ========================================
echo BeatShelf - Music Player
echo ========================================
echo.

REM Проверяем наличие виртуального окружения
if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run install.bat first to set up the project.
    echo.
    pause
    exit /b 1
)

echo Starting BeatShelf...
echo.

REM Активируем виртуальное окружение и запускаем приложение
call .venv\Scripts\activate.bat
python main.py

REM Если программа закрылась с ошибкой, показываем сообщение
if errorlevel 1 (
    echo.
    echo [ERROR] Application crashed or closed with an error.
    echo Check the error messages above.
    echo.
    pause
)


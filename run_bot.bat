@echo off
REM Bot Discord - Skrypt uruchamiający
REM Ten skrypt automatycznie uruchamia bota

echo ================================
echo Discord Bot - Uruchamianie
echo ================================
echo.

REM Sprawdzenie czy Python jest zainstalowany
python --version >nul 2>&1
if errorlevel 1 (
    echo BLAD: Python nie jest zainstalowany lub nie jest w PATH
    echo Pobierz Python z: https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python znaleziony

REM Sprawdzenie czy venv istnieje
if not exist "venv" (
    echo [INFO] Tworzenie wirtualnego srodowiska...
    python -m venv venv
    if errorlevel 1 (
        echo BLAD: Nie mozna utworzyc wirtualnego srodowiska
        pause
        exit /b 1
    )
    echo [OK] Wirtualne srodowisko utworzone
)

REM Aktywacja venv
echo [INFO] Aktywowanie wirtualnego srodowiska...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo BLAD: Nie mozna aktywowac wirtualnego srodowiska
    pause
    exit /b 1
)

REM Instalacja zaleznoci
echo [INFO] Instalowanie zaleznosci...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo BLAD: Nie mozna zainstalowac zaleznosci
    pause
    exit /b 1
)
echo [OK] Zaleznosci zainstalowane

REM Sprawdzenie czy .env istnieje
if not exist ".env" (
    echo.
    echo UWAGA: Plik .env nie znaleziony!
    echo.
    echo Musisz utworzyc plik .env z tokenem Discord:
    echo.
    echo 1. Otwórz plik .env.example
    echo 2. Skopiuj zawartość do nowego pliku .env
    echo 3. Uzupełnij DISCORD_TOKEN swoim tokenem
    echo.
    echo Jak zdobyć token:
    echo https://discord.com/developers/applications
    echo.
    pause
    exit /b 1
)

echo [OK] Plik .env znaleziony

REM Uruchomienie bota
echo.
echo ================================
echo Uruchamianie bota...
echo ================================
echo.

python bot.py

REM Jeśli bot się zamknie, czekamy zanim zamkniemy okno
if errorlevel 1 (
    echo.
    echo BLAD: Bot zakonczyl sie z bledem
    pause
)

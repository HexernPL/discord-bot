#!/bin/bash

# Bot Discord - Skrypt uruchamiający
# Ten skrypt automatycznie uruchamia bota

echo "================================"
echo "Discord Bot - Uruchamianie"
echo "================================"
echo ""

# Sprawdzenie czy Python jest zainstalowany
if ! command -v python3 &> /dev/null; then
    echo "BŁĄD: Python 3 nie jest zainstalowany"
    echo "Zainstaluj Python z: https://www.python.org/"
    exit 1
fi

echo "[OK] Python znaleziony"

# Sprawdzenie czy venv istnieje
if [ ! -d "venv" ]; then
    echo "[INFO] Tworzenie wirtualnego środowiska..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "BŁĄD: Nie można utworzyć wirtualnego środowiska"
        exit 1
    fi
    echo "[OK] Wirtualne środowisko utworzone"
fi

# Aktywacja venv
echo "[INFO] Aktywowanie wirtualnego środowiska..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "BŁĄD: Nie można aktywować wirtualnego środowiska"
    exit 1
fi

# Instalacja zależności
echo "[INFO] Instalowanie zależności..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "BŁĄD: Nie można zainstalować zależności"
    exit 1
fi
echo "[OK] Zależności zainstalowane"

# Sprawdzenie czy .env istnieje
if [ ! -f ".env" ]; then
    echo ""
    echo "UWAGA: Plik .env nie znaleziony!"
    echo ""
    echo "Musisz utworzyć plik .env z tokenem Discord:"
    echo ""
    echo "1. Otwórz plik .env.example"
    echo "2. Skopiuj zawartość do nowego pliku .env"
    echo "3. Uzupełnij DISCORD_TOKEN swoim tokenem"
    echo ""
    echo "Jak zdobyć token:"
    echo "https://discord.com/developers/applications"
    echo ""
    exit 1
fi

echo "[OK] Plik .env znaleziony"

# Uruchomienie bota
echo ""
echo "================================"
echo "Uruchamianie bota..."
echo "================================"
echo ""

python bot.py

# Jeśli bot się zamknie z błędem
if [ $? -ne 0 ]; then
    echo ""
    echo "BŁĄD: Bot zakończył się z błędem"
    exit 1
fi

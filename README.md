# Discord Bot - Kompleksowy Bot Moderacyjny

Zaawansowany bot Discord z funkcjami moderacji, logowania, weryfikacji, giveaway, ticketów i systemu donatorów.

## 📋 Funkcje

### Moderacja
- **`/ban`** - Banuje użytkownika z serwera
- **`/kick`** - Wyrzuca użytkownika z serwera
- **`/warn`** - Ostrzega użytkownika
- **`/mute`** - Wycisza użytkownika na określony czas
- **`/unmute`** - Odcisza użytkownika

### Komunikacja i Logi
- **`/bot`** - Wysyła wiadomość w ładnym embedzie na kanał
- **`/logs`** - Wyświetla logi serwera
- **`/setup_logs`** - Konfiguruje kanały do logów

### Weryfikacja
- **`/setup_verification`** - Konfiguruje system weryfikacji
- **`/verify`** - Weryfikuje użytkownika i przyznaje rolę

### Tickety
- **`/setup_tickets`** - Konfiguruje system ticketów
- **`/close_ticket`** - Zamyka ticket

### Giveaway
- **`/giveaway`** - Tworzy nowy giveaway

### Donatorzy
- **`/setup_donators`** - Konfiguruje system donatorów
- **`/add_donator`** - Dodaje donatora
- **`/donator_info`** - Wyświetla informacje o donatorze

### Automatyczne Funkcje
- **Przyloty/Odloty** - Wysyła embed gdy użytkownik dołączy/opuści serwer
- **Logi Boostów** - Wysyła embed gdy ktoś boosnął serwer
- **Licznik Osób** - Aktualizuje nazwę kanału z liczbą osób na serwerze

## 🚀 Instalacja

### Wymagania
- Python 3.8+
- pip (Python Package Manager)

### Kroki Instalacji

1. **Klonuj repozytorium lub pobierz pliki**

2. **Przejdź do folderu projektu**
```bash
cd discord_bot_project
```

3. **Utwórz wirtualne środowisko** (opcjonalne, ale zalecane)
```bash
python -m venv venv
```

4. **Aktywuj wirtualne środowisko**

Na Windows:
```bash
venv\Scripts\activate
```

Na macOS/Linux:
```bash
source venv/bin/activate
```

5. **Zainstaluj zależności**
```bash
pip install -r requirements.txt
```

## 🔑 Konfiguracja

### 1. Utwórz Aplikację Discord

1. Przejdź na https://discord.com/developers/applications
2. Kliknij "New Application" i nadaj nazwę
3. Przejdź do zakładki "Bot" i kliknij "Add Bot"
4. Skopiuj token bota

### 2. Ustawienia Uprawnień

1. W sekcji "OAuth2" → "URL Generator"
2. Wybierz scope: `bot`
3. Wybierz uprawnienia:
   - Manage Channels
   - Manage Roles
   - Ban Members
   - Kick Members
   - Moderate Members
   - Send Messages
   - Embed Links
   - Manage Messages
   - Read Message History
   - Add Reactions

4. Skopiuj wygenerowany URL i otwórz go w przeglądarce, aby dodać bota na serwer

### 3. Konfiguracja Zmiennych Środowiskowych

1. Utwórz plik `.env` w głównym folderze projektu
2. Dodaj następujące zmienne:

```
DISCORD_TOKEN=YOUR_TOKEN_HERE
```

Zastąp `YOUR_TOKEN_HERE` tokenem bota z kroku 1.

## ▶️ Uruchomienie Bota

```bash
python bot.py
```

Jeśli bot się uruchomił pomyślnie, powinieneś zobaczyć:
```
✓ Bot zalogowany jako [Bot Name]#0000
✓ Bot jest gotów!
✓ Liczba serwerów: X
✓ Baza danych zainicjalizowana pomyślnie
✓ Slash commands zsynchronizowane
```

## ⚙️ Konfiguracja na Serwerze

### 1. Konfiguracja Logów

```
/setup_logs log_channel:#logi ban_log_channel:#bany boost_log_channel:#boosty join_leave_log_channel:#przyloty-odloty
```

### 2. Konfiguracja Weryfikacji

```
/setup_verification role:@Obywatel channel:#weryfikacja
```

Po wykonaniu tej komendy, na kanale weryfikacji pojawi się wiadomość z przyciskiem do weryfikacji.

### 3. Konfiguracja Ticketów

```
/setup_tickets category:Tickety support_role:@Support
```

### 4. Konfiguracja Donatorów

```
/setup_donators donator_role:@Donator donator_plus_role:@Donator+ donator_channel:#donatorzy
```

## 📊 Baza Danych

Bot automatycznie tworzy bazę danych SQLite (`bot_data.db`) zawierającą:

- **server_config** - Konfiguracja serwerów
- **server_logs** - Logi akcji na serwerze
- **tickets** - Tickety
- **giveaways** - Giveaway
- **giveaway_participants** - Uczestnicy giveaway
- **verified_users** - Zweryfikowani użytkownicy
- **donators** - Donatorzy
- **bot_messages** - Wiadomości wysłane przez bota

## 📁 Struktura Projektu

```
discord_bot_project/
├── bot.py                 # Główny plik bota
├── bot_database.py        # Funkcje bazy danych
├── requirements.txt       # Zależności Python
├── .env.example          # Przykład zmiennych środowiskowych
├── .env                  # Zmienne środowiskowe (nie commituj!)
├── bot_data.db           # Baza danych SQLite
└── cogs/                 # Moduły bota
    ├── moderation.py     # Komendy moderacji
    ├── verification.py   # System weryfikacji
    ├── communication.py  # Komunikacja i logi
    ├── tickets.py        # System ticketów
    ├── giveaway.py       # System giveaway
    └── donators.py       # System donatorów
```

## 🛠️ Rozwiązywanie Problemów

### Bot się nie uruchamia

1. Sprawdź czy masz Python 3.8+
2. Sprawdź czy zainstalowałeś wszystkie zależności: `pip install -r requirements.txt`
3. Sprawdź czy token w `.env` jest prawidłowy
4. Sprawdź czy bot ma uprawnienia na serwerze

### Bot nie odpowiada na komendy

1. Sprawdź czy bot ma uprawnienia do wysyłania wiadomości
2. Sprawdź czy slash commands zostały zsynchronizowane (powinno być w logach)
3. Spróbuj restartować bota

### Błędy uprawnień

1. Sprawdź czy rola bota jest wyżej niż rola użytkownika
2. Sprawdź czy bot ma odpowiednie uprawnienia na serwerze
3. Upewnij się że kanały mają prawidłowe uprawnienia

## 📝 Notatki

- Bot przechowuje wszystkie dane w lokalnej bazie SQLite
- Wszystkie logi są przechowywane w bazie danych
- Bot automatycznie synchronizuje slash commands przy starcie
- Giveaway są automatycznie kończone po upływie czasu

## 🔒 Bezpieczeństwo

- **Nigdy nie commituj pliku `.env`** z tokenem
- Dodaj `.env` do `.gitignore`
- Używaj silnych haseł dla bazy danych
- Regularnie sprawdzaj logi dla podejrzanych aktywności

## 📞 Wsparcie

Jeśli masz problemy:

1. Sprawdź logi bota
2. Upewnij się że wszystkie zależności są zainstalowane
3. Spróbuj restartować bota
4. Sprawdź dokumentację Discord.py: https://discordpy.readthedocs.io/

## 📄 Licencja

Projekt jest dostępny do użytku osobistego i komercyjnego.

---

**Powodzenia z botem! 🤖**

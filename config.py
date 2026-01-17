"""
Network Monitor Configuration
Konfigurációs beállítások
"""

# Flask beállítások
SECRET_KEY = 'network_monitor_secret_key_change_in_production'
DEBUG = False

# Szerver beállítások
HOST = '0.0.0.0'  # Minden interfészen elérhető (módosítsd 'localhost'-ra ha csak helyben akarod)
PORT = 5000

# Monitoring beállítások
UPDATE_INTERVAL = 1  # másodperc - adatfrissítési gyakoriság
HISTORY_LENGTH = 60  # másodperc - ennyi ideig tároljuk a történeti adatokat

# Kapcsolatok
MAX_CONNECTIONS_DISPLAY = 50  # Maximum ennyi aktív kapcsolat megjelenítése

# Külső API
EXTERNAL_IP_API = 'https://api.ipify.org'  # Külső IP cím lekérdezése
EXTERNAL_IP_TIMEOUT = 2  # másodperc - timeout

# Socket.IO beállítások
SOCKETIO_ASYNC_MODE = 'threading'
SOCKETIO_CORS_ALLOWED_ORIGINS = '*'

# UI beállítások
APP_TITLE = 'Network Monitor'
APP_SUBTITLE = 'Részletes hálózati monitoring valós időben'

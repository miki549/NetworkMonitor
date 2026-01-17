# 🌐 Network Monitor - Hálózati Minőség Figyelő

Valós idejű hálózati minőség és internet sebesség monitoring alkalmazás modern webes felülettel. Python Flask és Socket.IO használatával.

![Network Monitor](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Főbb funkciók

### 🚀 Internet Sebesség Mérés
- **Speedtest integráció**: Valódi le/feltöltési sebesség mérés
- **Automatikus tesztek**: 5 percenként automatikus speedtest
- **Manuális futtatás**: Gombnyomásra azonnali mérés
- **Mbps pontosság**: Precíz sebességmérés

### 🏓 Ping & Latency Monitoring
- **Több szerver**: Google (8.8.8.8) és Cloudflare (1.1.1.1) DNS
- **Valós idejű mérés**: 2 másodpercenként frissítés
- **Átlag számítás**: Automatikus átlag ping érték
- **Minőség indikátor**: Kiváló/Jó/Közepes/Gyenge jelzés
- **DNS query time**: DNS válaszidő mérés

### 📶 WiFi Jelerősség (Windows)
- **Jel százalék**: WiFi jelerősség 0-100%
- **SSID**: Hálózat neve
- **Link sebesség**: Kapcsolat sebessége
- **Csatorna**: WiFi csatorna száma

### 📊 Hálózati Minőség
- **Packet loss**: Csomagvesztés detektálás
- **Kapcsolat stabilitás**: Folyamatos monitoring
- **Történeti grafikonok**: 60 másodperces ping történet

### 💻 Rendszer Információk
- **IP címek**: Helyi és külső IP cím
- **Hostname**: Számítógép neve
- **CPU/Memória**: Rendszer terhelés

## 🚀 Telepítés és indítás

### Előkövetelmények
- Python 3.8 vagy újabb
- Windows (WiFi jelerősség méréshez)
- Internetkapcsolat

### 1. Függőségek telepítése

```bash
pip install -r requirements.txt
```

### 2. Alkalmazás indítása

**Windows (egyszerű):**
Dupla klikk a `start.bat` fájlra

**Vagy manuálisan:**
```bash
python app.py
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

### 3. Böngésző

Az alkalmazás automatikusan megnyitja a böngészőt:
```
http://localhost:5000
```

## 📁 Projekt struktúra

```
NetworkMonitor/
│
├── app.py                  # Flask backend (hálózati monitoring)
├── config.py              # Konfiguráció
├── requirements.txt       # Python függőségek
├── README.md             # Dokumentáció
├── start.bat             # Windows indító
├── start.sh              # Linux/Mac indító
├── .gitignore            # Git ignore
│
└── templates/
    └── index.html        # Modern webes frontend
```

## 🔧 Technológiák

### Backend
- **Flask**: Webalkalmazás keretrendszer
- **Flask-SocketIO**: Valós idejű kommunikáció
- **speedtest-cli**: Internet sebesség mérés
- **ping3**: ICMP ping mérések
- **psutil**: Rendszer információk
- **subprocess**: WiFi adatok (netsh wlan)

### Frontend
- **Socket.IO Client**: WebSocket kommunikáció
- **Chart.js**: Ping történet grafikonok
- **Font Awesome**: Ikonok
- **Modern CSS**: Dark theme, gradient dizájn

## 📊 Mért metrikák

### Internet Sebesség
- ⬇️ **Letöltés**: Mbps-ben (automatikus/manuális)
- ⬆️ **Feltöltés**: Mbps-ben (automatikus/manuális)
- 🏓 **Ping**: Speedtest szerver ping

### Latency (2 mp-enként)
- 🔵 **Google DNS**: 8.8.8.8 ping ms-ben
- 🟣 **Cloudflare DNS**: 1.1.1.1 ping ms-ben
- 📊 **Átlag ping**: Két szerver átlaga
- ⏱️ **DNS query**: google.com feloldási idő

### WiFi (Windows)
- 📶 **Jelerősség**: 0-100% (netsh wlan)
- 📡 **SSID**: Hálózat neve
- ⚡ **Link sebesség**: Mbps
- 📻 **Csatorna**: WiFi channel

### Hálózati Minőség
- 📦 **Packet loss**: % (ping timeout alapján)
- 🌐 **Külső IP**: Publikus IP cím
- 🏠 **Helyi IP**: LAN IP cím

## 🎨 Felhasználói felület

### Kártya komponensek
1. **Internet Sebesség kártya**
   - Le/feltöltési sebesség Mbps-ben
   - Speedtest gomb
   - Utolsó frissítés időpontja

2. **Ping/Latency kártya**
   - Google és Cloudflare ping
   - Átlag ping
   - DNS query time
   - Minőség indikátor (színkódolt)

3. **WiFi Jelerősség kártya**
   - Jel százalék
   - SSID és csatorna
   - Link sebesség

4. **Hálózati Info kártya**
   - IP címek
   - Hostname
   - Packet loss

### Valós idejű grafikon
- **Ping történet**: 60 másodperc
- **Két görbe**: Google és Cloudflare
- **Auto-refresh**: Folyamatos frissítés

### Minőség indikátorok
- 🟢 **Kiváló**: < 30 ms
- 🟢 **Jó**: 30-60 ms
- 🟡 **Közepes**: 60-100 ms
- 🔴 **Gyenge**: > 100 ms

## ⚙️ Konfigurálható beállítások

### Frissítési gyakoriság (app.py)
```python
socketio.sleep(2)  # Ping mérés 2 másodpercenként
```

### Speedtest gyakoriság (app.py)
```python
socketio.sleep(300)  # Speedtest 5 percenként
```

### Történeti adatok (app.py)
```python
'timestamps': deque(maxlen=60)  # 60 másodperc történet
```

## 🔒 Biztonság & Engedélyek

- **Olvasás csak**: Nem módosít rendszer beállításokat
- **WiFi info**: Windows `netsh wlan` parancs (nincs admin jog kell)
- **ICMP ping**: Alap user jogosultságok
- **Speedtest**: Külső Speedtest.net szerverek

## 📝 API Endpointok

### REST API
- `GET /` - Főoldal (HTML)
- `GET /api/quality` - Aktuális hálózati minőség (JSON)
- `GET /api/speedtest` - Speedtest futtatása (háttérben)

### WebSocket események
- `connect` - Kliens csatlakozás
- `disconnect` - Kliens lecsatlakozás
- `network_update` - Automatikus adatfrissítés (2 mp-enként)
- `request_speedtest` - Speedtest futtatása kérésre
- `speed_test_started` - Speedtest indítva
- `speed_test_complete` - Speedtest eredmény

## ⚠️ Ismert korlátozások

- **WiFi jelerősség**: Csak Windows támogatott (netsh wlan)
- **Speedtest**: Időigényes (~20-30 másodperc)
- **ICMP Ping**: Tűzfalak blokkolhatják
- **Külső IP**: Internetkapcsolat szükséges

## 🐛 Hibaelhárítás

### Speedtest nem működik
```bash
# Tesztelés terminálból:
speedtest-cli
```

### WiFi info nem jelenik meg
- Csak Windows-on működik
- Ellenőrizd, hogy WiFi-n vagy (nem Ethernet)
- Próbáld admin jogosultsággal futtatni

### Ping timeout
- Ellenőrizd a tűzfal beállításokat
- Próbálj más DNS szervert pingelnistruct 

### Port már használatban
```bash
# Windows
netstat -ano | findstr :5000
taskkill /F /PID [PID_SZÁM]

# Linux/Mac
lsof -ti:5000 | xargs kill
```

## 📈 Mérési pontosság

### Speedtest
- ✅ **Pontos**: Hivatalos Speedtest.net API
- ⏱️ **Időigényes**: 20-30 másodperc
- 🔄 **Automatikus**: 5 percenként

### Ping
- ✅ **Gyors**: 1 másodperc alatt
- 🎯 **Pontos**: ICMP protokoll
- 🔄 **Gyakori**: 2 másodpercenként

### WiFi jelerősség
- ✅ **Valós idejű**: netsh wlan parancs
- 📊 **Pontos**: Windows API adatok
- 🔄 **Folyamatos**: Minden frissítésnél

## 🚀 Továbbfejlesztési ötletek

- [ ] Többplatformos WiFi jelerősség (Linux/Mac)
- [ ] Több speedtest szerver választás
- [ ] Értesítések (email/SMS) hálózati problémánál
- [ ] Történeti adatok mentése adatbázisba
- [ ] Export funkció (CSV/JSON)
- [ ] Összehasonlítás multiple location-nel
- [ ] Mobile app (React Native)
- [ ] Alert rendszer custom threshold-okkal

## 💡 Használati tippek

1. **Folyamatos monitoring**: Hagyd futni 24/7-ben
2. **Speedtest gomb**: Ne kattints túl gyakran (lassú)
3. **Grafikon**: Figyeld a ping ingadozásokat
4. **WiFi jel**: 70% alatt gyenge a jel
5. **Packet loss**: > 0% esetén hálózati probléma

## 📄 Licenc

Ez a projekt MIT licenc alatt áll. Szabadon használható, módosítható és terjeszthető.

## 👨‍💻 Készítette

Network Monitor v2.0 - Hálózati Minőség Figyelő - 2026

## 🙏 Köszönetnyilvánítás

- [Flask](https://flask.palletsprojects.com/)
- [Socket.IO](https://socket.io/)
- [Speedtest CLI](https://github.com/sivel/speedtest-cli)
- [Chart.js](https://www.chartjs.org/)
- [psutil](https://github.com/giampaolo/psutil)

---

**Jó monitorozást! 🚀📡**

*A hálózatod minősége a kezedben!*

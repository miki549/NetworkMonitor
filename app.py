"""
Network Monitor Application
Hálózati minőség és internet sebesség monitoring
"""

from flask import Flask, render_template, jsonify, make_response
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import psutil
import time
import threading
from datetime import datetime
from collections import deque
import socket
import requests
import webbrowser
import sys
import io
import subprocess
import re
import speedtest
import platform

app = Flask(__name__)
app.config['SECRET_KEY'] = 'network_monitor_secret_key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', logger=False, engineio_logger=False)

# Történeti adatok tárolása (csak ping)
network_history = {
    'timestamps': deque(maxlen=60),
    'ping_google': deque(maxlen=60),
    'ping_cloudflare': deque(maxlen=60),
    'packet_loss': deque(maxlen=60)
}

# Sebesség teszt eredmények
speed_test_results = {
    'download': 0,
    'upload': 0,
    'ping': 0,
    'last_update': None
}

# WiFi információ
wifi_info = {
    'signal_strength': 0,
    'ssid': 'Nincs WiFi',
    'link_speed': 0,
    'channel': 'N/A',
    'available': False
}

# Speedtest állapot
speedtest_running = False


def get_size(bytes_value):
    """Bytes konvertálása human-readable formátumba"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} PB"


def ping_host(host, count=1):
    """Ping egy szervert és visszaadja az átlagos válaszidőt ms-ban"""
    try:
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, str(count), host]
        
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5,
            text=True
        )
        
        if result.returncode == 0:
            if platform.system().lower() == 'windows':
                match = re.search(r'Average = (\d+)ms', result.stdout)
                if match:
                    return int(match.group(1))
                times = re.findall(r'time[=<](\d+)ms', result.stdout)
                if times:
                    return sum(int(t) for t in times) / len(times)
            else:
                match = re.search(r'avg = ([\d.]+)', result.stdout)
                if match:
                    return float(match.group(1))
        
        return None
    except Exception as e:
        return None


def get_wifi_info_windows():
    """WiFi információk lekérése Windows-on"""
    try:
        result = subprocess.run(
            ['netsh', 'wlan', 'show', 'interfaces'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3,
            encoding='cp1252'
        )
        
        if result.returncode == 0 and result.stdout.strip():
            output = result.stdout
            
            state_match = re.search(r'State\s*:\s*(\w+)', output, re.IGNORECASE)
            if state_match and 'connected' in state_match.group(1).lower():
                wifi_info['available'] = True
                
                ssid_match = re.search(r'SSID\s*:\s*(.+?)(?:\r?\n|$)', output, re.IGNORECASE)
                if ssid_match:
                    ssid = ssid_match.group(1).strip()
                    if ssid:
                        wifi_info['ssid'] = ssid
                
                signal_match = re.search(r'(?:Signal|Jel)\s*:\s*(\d+)%', output, re.IGNORECASE)
                if signal_match:
                    wifi_info['signal_strength'] = int(signal_match.group(1))
                
                rate_match = re.search(r'(?:Receive rate|Fogadási sebesség)\s*[:\(]\s*([\d.]+)', output, re.IGNORECASE)
                if rate_match:
                    wifi_info['link_speed'] = float(rate_match.group(1))
                
                channel_match = re.search(r'(?:Channel|Csatorna)\s*:\s*(\d+)', output, re.IGNORECASE)
                if channel_match:
                    wifi_info['channel'] = channel_match.group(1)
            else:
                wifi_info['available'] = False
                wifi_info['ssid'] = 'Nincs kapcsolat'
        else:
            wifi_info['available'] = False
            wifi_info['ssid'] = 'Nincs WiFi adapter'
        
        return wifi_info
    except:
        wifi_info['available'] = False
        wifi_info['ssid'] = 'Nincs WiFi'
        return wifi_info


def run_speed_test_streaming():
    """
    Valódi speedtest a speedtest-cli könyvtárral.
    Real-time frissítés psutil hálózati forgalom figyeléssel.
    """
    global speed_test_results, speedtest_running
    
    if speedtest_running:
        return
    
    speedtest_running = True
    
    try:
        print("🚀 Speedtest indítása...", flush=True)
        socketio.emit('speed_test_progress', {
            'status': 'started',
            'message': 'Internet kapcsolat ellenőrzése...',
            'download': 0,
            'upload': 0
        }, namespace='/')
        
        # Először ellenőrizzük van-e internet
        try:
            import urllib.request
            urllib.request.urlopen('http://www.google.com', timeout=5)
        except Exception as e:
            print(f"❌ Nincs internet kapcsolat: {e}")
            socketio.emit('speed_test_error', {
                'message': 'Nincs internet kapcsolat!'
            }, namespace='/')
            return
        
        socketio.emit('speed_test_progress', {
            'status': 'started',
            'message': 'Szerver keresése...',
            'download': 0,
            'upload': 0
        }, namespace='/')
        
        # Speedtest inicializálás
        try:
            st = speedtest.Speedtest()
            st.get_best_server()
            server = st.best
            print(f"✅ Szerver: {server['host']} ({server['country']})", flush=True)
        except Exception as e:
            print(f"❌ Speedtest szerver hiba: {e}")
            socketio.emit('speed_test_error', {
                'message': 'Nem sikerült csatlakozni a speedtest szerverhez. Próbáld újra!'
            }, namespace='/')
            return
        
        # === DOWNLOAD TESZT ===
        socketio.emit('speed_test_progress', {
            'status': 'testing_download',
            'message': 'Letöltési sebesség mérése...',
            'download': 0,
            'upload': 0,
            'progress': 'download'
        }, namespace='/')
        
        # Kezdeti hálózati statisztika
        net_before = psutil.net_io_counters()
        start_time = time.time()
        
        # Download teszt háttérszálban
        download_result = [None]
        download_done = threading.Event()
        download_samples = []  # Real-time minták gyűjtése az átlaghoz
        
        def do_download():
            download_result[0] = st.download()
            download_done.set()
        
        download_thread = threading.Thread(target=do_download)
        download_thread.start()
        
        # Real-time forgalom figyelés míg a download fut
        last_bytes = net_before.bytes_recv
        while not download_done.is_set():
            socketio.sleep(0.2)  # 0.2 másodpercenként frissítés
            
            net_now = psutil.net_io_counters()
            current_time = time.time()
            elapsed = current_time - start_time
            
            # Pillanatnyi sebesség számítás (bytes/sec -> Mbps)
            bytes_diff = net_now.bytes_recv - last_bytes
            instant_speed = (bytes_diff * 8) / (0.2 * 1_000_000)  # Mbps
            
            # Mintavételezés az átlaghoz (csak pozitív értékeket)
            if instant_speed > 0:
                download_samples.append(instant_speed)
            
            # Átlagos sebesség
            total_bytes = net_now.bytes_recv - net_before.bytes_recv
            avg_speed = (total_bytes * 8) / (elapsed * 1_000_000) if elapsed > 0 else 0
            
            last_bytes = net_now.bytes_recv
            
            socketio.emit('speed_test_progress', {
                'status': 'testing_download',
                'message': f'Letöltés mérése... ({elapsed:.0f}s)',
                'download': round(avg_speed, 2),
                'upload': 0,
                'progress': 'download'
            }, namespace='/')
        
        download_thread.join()
        download_speed = download_result[0] / 1_000_000  # bits -> Mbps
        speed_test_results['download'] = round(download_speed, 2)
        print(f"✅ Download: {download_speed:.2f} Mbps", flush=True)
        
        socketio.emit('speed_test_progress', {
            'status': 'download_complete',
            'message': f'Letöltés: {speed_test_results["download"]} Mbps - Feltöltés mérése...',
            'download': speed_test_results['download'],
            'upload': 0
        }, namespace='/')
        
        socketio.sleep(1)
        
        # === UPLOAD TESZT ===
        socketio.emit('speed_test_progress', {
            'status': 'testing_upload',
            'message': 'Feltöltési sebesség mérése...',
            'download': speed_test_results['download'],
            'upload': 0,
            'progress': 'upload'
        }, namespace='/')
        
        # Kezdeti statisztika upload-hoz
        net_before = psutil.net_io_counters()
        start_time = time.time()
        
        # Upload teszt háttérszálban
        upload_result = [None]
        upload_done = threading.Event()
        upload_samples = []  # Real-time minták gyűjtése az átlaghoz
        
        def do_upload():
            upload_result[0] = st.upload()
            upload_done.set()
        
        upload_thread = threading.Thread(target=do_upload)
        upload_thread.start()
        
        # Real-time forgalom figyelés míg az upload fut
        last_bytes = net_before.bytes_sent
        while not upload_done.is_set():
            socketio.sleep(0.2)  # 0.2 másodpercenként frissítés
            
            net_now = psutil.net_io_counters()
            current_time = time.time()
            elapsed = current_time - start_time
            
            # Pillanatnyi upload sebesség
            bytes_diff = net_now.bytes_sent - last_bytes
            instant_speed = (bytes_diff * 8) / (0.2 * 1_000_000)
            
            # Mintavételezés az átlaghoz (csak pozitív értékeket)
            if instant_speed > 0:
                upload_samples.append(instant_speed)
            
            # Átlagos sebesség
            total_bytes = net_now.bytes_sent - net_before.bytes_sent
            avg_speed = (total_bytes * 8) / (elapsed * 1_000_000) if elapsed > 0 else 0
            
            last_bytes = net_now.bytes_sent
            
            socketio.emit('speed_test_progress', {
                'status': 'testing_upload',
                'message': f'Feltöltés mérése... ({elapsed:.0f}s)',
                'download': speed_test_results['download'],
                'upload': round(avg_speed, 2),
                'progress': 'upload'
            }, namespace='/')
        
        upload_thread.join()
        upload_speed = upload_result[0] / 1_000_000  # bits -> Mbps
        speed_test_results['upload'] = round(upload_speed, 2)
        print(f"✅ Upload: {upload_speed:.2f} Mbps", flush=True)
        
        # Ping
        speed_test_results['ping'] = round(st.results.ping, 2)
        speed_test_results['last_update'] = datetime.now().strftime('%H:%M:%S')
        
        # Átlagos sebesség kiszámítása a real-time mintákból
        avg_download_realtime = round(sum(download_samples) / len(download_samples), 2) if download_samples else speed_test_results['download']
        avg_upload_realtime = round(sum(upload_samples) / len(upload_samples), 2) if upload_samples else speed_test_results['upload']
        
        speed_test_results['avg_download'] = avg_download_realtime
        speed_test_results['avg_upload'] = avg_upload_realtime
        
        print(f"✅ Speedtest kész: Download {speed_test_results['download']} Mbps (átlag: {avg_download_realtime}), Upload {speed_test_results['upload']} Mbps (átlag: {avg_upload_realtime}), Ping {speed_test_results['ping']} ms")
        
        # Végső eredmény küldése
        socketio.emit('speed_test_complete', speed_test_results, namespace='/')
        
    except Exception as e:
        print(f"❌ Speedtest hiba: {e}")
        import traceback
        traceback.print_exc()
        socketio.emit('speed_test_error', {
            'message': f'Hiba: {str(e)}'
        }, namespace='/')
    finally:
        speedtest_running = False


def get_network_quality():
    """Hálózati minőség mérése (ping, WiFi, stb.)"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    # Ping mérések
    ping_google = ping_host('8.8.8.8', 1)
    ping_cloudflare = ping_host('1.1.1.1', 1)
    
    # WiFi info (Windows)
    if platform.system().lower() == 'windows':
        get_wifi_info_windows()
    
    # Történeti adatok
    network_history['timestamps'].append(timestamp)
    network_history['ping_google'].append(ping_google if ping_google else 0)
    network_history['ping_cloudflare'].append(ping_cloudflare if ping_cloudflare else 0)
    
    # Packet loss
    packet_loss = 0
    if ping_google is None:
        packet_loss += 50
    if ping_cloudflare is None:
        packet_loss += 50
    network_history['packet_loss'].append(packet_loss)
    
    # DNS query idő
    dns_time = None
    try:
        start = time.time()
        socket.gethostbyname('google.com')
        dns_time = round((time.time() - start) * 1000, 2)
    except:
        dns_time = None
    
    # IP címek
    try:
        external_ip = requests.get('https://api.ipify.org', timeout=2).text
    except:
        external_ip = "N/A"
    
    hostname = socket.gethostname()
    
    # Helyi IP - a tényleges internet kapcsolathoz használt IP cím
    try:
        # Kapcsolódunk egy külső címhez, így a rendszer a megfelelő interfészt választja
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except:
        # Fallback: hagyományos módszer
        try:
            local_ip = socket.gethostbyname(hostname)
        except:
            local_ip = "N/A"
    
    # CPU és memória
    cpu_percent = psutil.cpu_percent(interval=0.1)
    memory = psutil.virtual_memory()
    
    quality_data = {
        'timestamp': timestamp,
        'ping': {
            'google': ping_google,
            'cloudflare': ping_cloudflare,
            'average': round((ping_google + ping_cloudflare) / 2, 2) if ping_google and ping_cloudflare else None
        },
        'dns_query_time': dns_time,
        'packet_loss': packet_loss,
        'wifi': {
            'ssid': wifi_info['ssid'],
            'signal_strength': wifi_info['signal_strength'],
            'link_speed': wifi_info['link_speed'],
            'channel': wifi_info['channel']
        },
        'speed_test': speed_test_results,
        'network': {
            'hostname': hostname,
            'local_ip': local_ip,
            'external_ip': external_ip
        },
        'system': {
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent
        },
        'history': {
            'timestamps': list(network_history['timestamps']),
            'ping_google': list(network_history['ping_google']),
            'ping_cloudflare': list(network_history['ping_cloudflare']),
            'packet_loss': list(network_history['packet_loss'])
        }
    }
    
    return quality_data


def background_monitoring():
    """Háttérben futó monitoring szál"""
    print("📡 Hálózati monitoring indult...")
    
    with app.app_context():
        while True:
            try:
                quality_data = get_network_quality()
                socketio.emit('network_update', quality_data, namespace='/')
                socketio.sleep(2)
            except Exception as e:
                print(f"❌ Monitoring hiba: {e}")
                socketio.sleep(2)


@app.route('/')
def index():
    """Főoldal"""
    response = make_response(render_template('index.html'))
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/api/quality')
def api_quality():
    """Hálózati minőség API endpoint"""
    quality_data = get_network_quality()
    return jsonify(quality_data)


@app.route('/api/speedtest')
def api_speedtest():
    """Speedtest futtatása kérésre"""
    socketio.start_background_task(run_speed_test_streaming)
    return jsonify({'status': 'started', 'message': 'Speedtest elindítva...'})


@socketio.on('connect')
def handle_connect():
    """Kliens csatlakozás"""
    print('✅ Kliens csatlakozott', flush=True)
    quality_data = get_network_quality()
    emit('network_update', quality_data)


@socketio.on('disconnect')
def handle_disconnect():
    """Kliens lecsatlakozás"""
    print('❌ Kliens lecsatlakozott')


@socketio.on('request_speedtest')
def handle_speedtest(data=None):
    """Speedtest futtatása kliens kérésére"""
    print("📨 Speedtest kérés érkezett", flush=True)
    emit('speed_test_started', {'message': 'Speedtest elindítva...'})
    socketio.start_background_task(run_speed_test_streaming)


def open_browser():
    """Böngésző megnyitása késleltetéssel"""
    time.sleep(1.5)
    webbrowser.open('http://localhost:5000')


if __name__ == '__main__':
    # UTF-8 encoding beállítása Windows konzolhoz + azonnali flush
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', line_buffering=True)
    
    print("=" * 60)
    print("🌐 Network Monitor - Hálózati Minőség Figyelő")
    print("=" * 60)
    print("📡 Indítás: http://localhost:5000")
    print("⚡ Hálózati minőség monitoring aktív")
    print("🌍 Böngésző automatikusan megnyílik...")
    print("=" * 60)
    
    # Böngésző megnyitása
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Háttér monitoring
    socketio.start_background_task(background_monitoring)
    
    # Flask alkalmazás indítása
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)

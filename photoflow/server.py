import json
import os
import re
import hmac
import shutil
import logging
import math
import time
from threading import Thread, Event, Lock
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote, urlencode
from urllib.request import urlopen, Request

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
LOG = logging.getLogger('photoflow')
INGRESS_PROXY = '172.30.32.2'

OPTIONS = Path(os.environ.get('PHOTOFLOW_OPTIONS', '/data/options.json'))
opts = json.loads(OPTIONS.read_text(encoding='utf-8'))
ROOT = Path(opts['photo_dir']).resolve()
MEDIA = Path(os.environ.get('PHOTOFLOW_MEDIA', '/media')).resolve()
if ROOT == MEDIA or not ROOT.is_relative_to(MEDIA):
    raise SystemExit('photo_dir must be a subdirectory of /media')
KEY = opts['access_key']
if not re.fullmatch(r'[A-Za-z0-9_-]{16,128}', KEY):
    raise SystemExit('access_key must contain 16 to 128 characters: A-Z a-z 0-9 _ -')
TYPES = {'.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png', '.webp':'image/webp', '.avif':'image/avif'}
PAGE = Path(__file__).with_name('index.html').read_bytes()
PUBLIC = {k:int(opts[k]) for k in ('display_seconds','fade_seconds','refresh_seconds')}
PUBLIC.update({k: opts.get(k, True) is True for k in ('crop_to_fill', 'enable_zoom', 'enable_tilt', 'show_date_time')})
PUBLIC.update({k: max(0, min(100, int(opts.get(k, default)))) for k, default in (
    ('zoom_percent', 12), ('pan_horizontal_percent', 10), ('pan_vertical_percent', 10)
)})


# Keep the original medium size for existing configurations and weather-only mode.
DATE_TIME_SIZE = opts.get('date_time_size', 'medium')
if DATE_TIME_SIZE not in ('small', 'medium', 'big') or not PUBLIC['show_date_time']:
    DATE_TIME_SIZE = 'medium'
PUBLIC['date_time_size'] = DATE_TIME_SIZE

# Position applies to the whole visible overlay, including weather-only mode.
DATE_TIME_POSITION = opts.get('date_time_position', 'bottom_left')
PUBLIC['date_time_position'] = (DATE_TIME_POSITION if DATE_TIME_POSITION in
    ('top_left', 'top_right', 'bottom_left', 'bottom_right', 'center') else 'bottom_left')

# Preserve 24-hour display when upgrading older configurations.
TIME_FORMAT = opts.get('time_format', '24h')
PUBLIC['time_format'] = '12h' if TIME_FORMAT == '12h' else '24h'

# Weather is opt-in. No external requests (including geocoding) are made
# when disabled; all clients share one in-memory cache.
SHOW_WEATHER = opts.get('show_weather', False) is True
WEATHER_SOURCE = opts.get('weather_source', 'open_meteo')
if WEATHER_SOURCE not in ('open_meteo', 'local_http'):
    WEATHER_SOURCE = 'open_meteo'
WEATHER_ENABLED = SHOW_WEATHER and WEATHER_SOURCE == 'open_meteo'
LOCAL_ENABLED = SHOW_WEATHER and WEATHER_SOURCE == 'local_http'
LOCAL_SHOW_CONDITIONS = opts.get('local_show_conditions', False) is True
LOCAL_HTTP_LOGGING = opts.get('local_http_logging', False) is True
LOCAL_KEY = str(opts.get('local_temperature_key', ''))
if LOCAL_ENABLED and (not re.fullmatch(r'[A-Za-z0-9_-]{16,128}', LOCAL_KEY) or hmac.compare_digest(LOCAL_KEY, KEY)):
    raise SystemExit('local_temperature_key must be a separate random key with 16 to 128 letters, digits, hyphens or underscores')
LOCAL_EXPIRY = max(1, min(1440, int(opts.get('local_expiry_minutes', 15)))) * 60
LOCAL_CONDITIONS = frozenset(('clear-night', 'cloudy', 'exceptional', 'fog', 'hail', 'lightning',
    'lightning-rainy', 'partlycloudy', 'pouring', 'rainy', 'snowy', 'snowy-rainy', 'sunny',
    'windy', 'windy-variant'))
local_lock = Lock()
local_temperature = None
local_condition = None
WEATHER_INTERVAL = max(15, min(180, int(opts.get('weather_refresh_minutes', 30)))) * 60
WEATHER_CITY = str(opts.get('weather_city', '')).strip()
WEATHER_COUNTRY = str(opts.get('weather_country', '')).strip().upper()
WEATHER_UNIT = opts.get('weather_unit', 'celsius')
if WEATHER_UNIT not in ('celsius', 'fahrenheit'):
    WEATHER_UNIT = 'celsius'
LANGUAGE = opts.get('language', 'fr')
if LANGUAGE not in ('fr', 'en'):
    LANGUAGE = 'fr'
PUBLIC.update(show_weather=SHOW_WEATHER, weather_source=WEATHER_SOURCE,
              local_show_conditions=LOCAL_SHOW_CONDITIONS, language=LANGUAGE,
              weather_show_location=opts.get('weather_show_location', False) is True,
              weather_show_description=opts.get('weather_show_description', False) is True)
weather_cache = None
weather_updated = 0.0

# Compare successful scans across all clients, without adding any NAS scans.
REFRESH_LOGGING = opts.get('refresh_logging', 'changes_only')
if REFRESH_LOGGING not in ('disabled', 'changes_only', 'always'):
    REFRESH_LOGGING = 'changes_only'
photo_scan_lock = Lock()
last_photo_paths = None


def fetch_json(endpoint, params):
    if not WEATHER_ENABLED:
        raise RuntimeError('Weather is disabled')
    request = Request(endpoint + '?' + urlencode(params), headers={'User-Agent': 'PhotoFlow/1.3.6', 'Accept': 'application/json'})
    with urlopen(request, timeout=10) as response:
        raw = response.read(262145)
    if len(raw) > 262144:
        raise ValueError('Weather response too large')
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('error'):
        raise ValueError('Invalid weather response')
    return data


def resolve_weather_location():
    data = fetch_json('https://geocoding-api.open-meteo.com/v1/search', {
        'name': WEATHER_CITY, 'countryCode': WEATHER_COUNTRY,
        'count': 10, 'language': LANGUAGE, 'format': 'json'})
    results = [r for r in data.get('results', []) if r.get('country_code', '').upper() == WEATHER_COUNTRY]
    if not results:
        raise ValueError('No matching location in selected country')
    # Prefer an exact name or postal code; otherwise use the provider's first match.
    term = WEATHER_CITY.split(',', 1)[0].strip().casefold()
    result = next((r for r in results if r.get('name', '').casefold() == term or term in r.get('postcodes', [])), results[0])
    lat, lon = float(result['latitude']), float(result['longitude'])
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError('Invalid coordinates')
    label = ', '.join(dict.fromkeys(str(result[k]) for k in ('name', 'admin1', 'country_code') if result.get(k)))
    LOG.info('Weather location resolved: %s (%.4f, %.4f)', label, lat, lon)
    return lat, lon, label


def refresh_weather(location):
    global weather_cache, weather_updated
    lat, lon, label = location
    data = fetch_json('https://api.open-meteo.com/v1/forecast', {
        'latitude': lat, 'longitude': lon,
        'current': 'temperature_2m,weather_code,is_day',
        'temperature_unit': WEATHER_UNIT, 'timezone': 'auto', 'forecast_days': 1})
    current = data['current']
    temperature = float(current['temperature_2m'])
    if not math.isfinite(temperature):
        raise ValueError('Invalid temperature')
    code = int(current['weather_code'])
    is_day = int(current['is_day'])
    if is_day not in (0, 1):
        raise ValueError('Invalid day/night value')
    weather_cache = {'temperature': temperature, 'code': code, 'is_day': bool(is_day),
                     'unit': '°F' if WEATHER_UNIT == 'fahrenheit' else '°C', 'location': label}
    weather_updated = time.monotonic()
    LOG.info('Weather updated successfully')


def weather_worker(stop):
    if not WEATHER_ENABLED:
        return
    if len(WEATHER_CITY) < 2 or not re.fullmatch(r'[A-Z]{2}', WEATHER_COUNTRY):
        LOG.warning('Weather requires a city or postal code and a two-letter country code')
        return
    location = None
    while not stop.is_set():
        try:
            if location is None:
                location = resolve_weather_location()
            if stop.is_set():
                return
            refresh_weather(location)
        except Exception as err:
            LOG.warning('Weather update failed (%s): %s', type(err).__name__, err)
        stop.wait(WEATHER_INTERVAL)


def update_local(payload):
    """Validate the entire message before updating either independent cache."""
    global local_temperature, local_condition
    if not isinstance(payload, dict) or not payload.keys() <= {'temperature', 'unit', 'condition', 'is_day'}:
        raise ValueError('Invalid payload fields')
    if not ('temperature' in payload or 'condition' in payload):
        raise ValueError('No reading')
    if ('unit' in payload and 'temperature' not in payload) or ('is_day' in payload and 'condition' not in payload):
        raise ValueError('Missing reading for metadata')
    temperature = condition = None
    if 'temperature' in payload and payload['temperature'] is not None:
        value = payload['temperature']
        unit = payload.get('unit', '°C')
        if isinstance(value, bool) or not isinstance(value, (int, float, str)) or not isinstance(unit, str):
            raise ValueError('Invalid temperature')
        temperature = float(value)
        if not math.isfinite(temperature) or unit not in ('°C', '°F', 'C', 'F', 'celsius', 'fahrenheit'):
            raise ValueError('Invalid temperature or unit')
        received_temperature = temperature
        received_unit = unit
        if unit in ('°F', 'F', 'fahrenheit'):
            temperature = (temperature - 32) * 5 / 9
        if not -100 <= temperature <= 100:
            raise ValueError('Temperature out of range')
        if WEATHER_UNIT == 'fahrenheit':
            temperature = temperature * 9 / 5 + 32
        temperature = round(temperature, 1)
        if temperature == 0:
            temperature = 0.0
    if 'condition' in payload:
        value = payload['condition']
        day = payload.get('is_day')
        if day is not None and not isinstance(day, bool):
            raise ValueError('Invalid is_day')
        if value is not None:
            if not isinstance(value, str) or value not in LOCAL_CONDITIONS:
                raise ValueError('Invalid weather condition')
            # Explicit HA sunny and clear-night take precedence over the optional sun sensor.
            if value == 'sunny':
                day = True
            elif value == 'clear-night':
                day = False
            condition = {'condition': value, 'is_day': day if day is not None else True}
    with local_lock:
        now = time.monotonic()
        if 'temperature' in payload:
            local_temperature = None if temperature is None else (temperature, now)
        if 'condition' in payload and LOCAL_SHOW_CONDITIONS:
            local_condition = None if condition is None else (condition, now)
        if LOCAL_HTTP_LOGGING:
            if 'temperature' in payload:
                if temperature is None:
                    LOG.info('Local HTTP temperature received: null (cleared)')
                else:
                    LOG.info('Local HTTP temperature received: %s %s (display: %.1f %s)',
                             received_temperature, received_unit, temperature,
                             '°F' if WEATHER_UNIT == 'fahrenheit' else '°C')
            if 'condition' in payload:
                suffix = '' if LOCAL_SHOW_CONDITIONS else ' (ignored: local conditions disabled)'
                if condition is None:
                    LOG.info('Local HTTP weather received: null%s', ' (cleared)' if LOCAL_SHOW_CONDITIONS else suffix)
                else:
                    LOG.info('Local HTTP weather received: %s (is_day=%s; display: %s)%s',
                             condition['condition'], str(payload.get('is_day')).lower(),
                             'day' if condition['is_day'] else 'night', suffix)


def expire_local_locked(now):
    # Called only while holding local_lock, so each expired reading is logged once.
    global local_temperature, local_condition
    if local_temperature is not None and now - local_temperature[1] >= LOCAL_EXPIRY:
        local_temperature = None
        LOG.warning('Local temperature data expired')
    if local_condition is not None and now - local_condition[1] >= LOCAL_EXPIRY:
        local_condition = None
        LOG.warning('Local weather data expired')


def local_expiry_worker(stop):
    while not stop.wait(5):
        with local_lock:
            expire_local_locked(time.monotonic())


def public_weather():
    if LOCAL_ENABLED:
        with local_lock:
            now = time.monotonic()
            expire_local_locked(now)
            temp = local_temperature
            cond = local_condition
        result = {'temperature': None, 'unit': '°F' if WEATHER_UNIT == 'fahrenheit' else '°C'}
        if temp is not None and now - temp[1] < LOCAL_EXPIRY:
            result['temperature'] = temp[0]
        if LOCAL_SHOW_CONDITIONS and cond is not None and now - cond[1] < LOCAL_EXPIRY:
            result.update(cond[0])
        return result if result['temperature'] is not None or 'condition' in result else None
    # Hide stale readings after two refresh intervals, keeping the slideshow independent.
    if not WEATHER_ENABLED or weather_cache is None or time.monotonic() - weather_updated > 2 * WEATHER_INTERVAL:
        return None
    return weather_cache


def list_photos():
    if not ROOT.is_dir():
        raise OSError('Photo directory is not accessible: ' + str(ROOT))
    photos = []
    def fail(err): raise err
    for folder, dirs, names in os.walk(ROOT, followlinks=False, onerror=fail):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d.lower() not in ('@eadir', 'upload', 'thumbnails', '$recycle.bin')]
        for name in names:
            if name.startswith('.') or Path(name).suffix.lower() not in TYPES:
                continue
            path = Path(folder, name)
            if not path.is_symlink():
                photos.append(path.relative_to(ROOT).as_posix())
    return sorted(photos)


def refresh_photos(*, startup=False):
    """List photos and record changes since the last successful scan."""
    global last_photo_paths
    # Serialize scans so simultaneous clients cannot compare stale snapshots.
    with photo_scan_lock:
        photos = list_photos()
        current = set(photos)
        previous = last_photo_paths
        if not startup and REFRESH_LOGGING != 'disabled':
            if previous is None:
                # No successful startup scan: do not report all files as new.
                if REFRESH_LOGGING == 'always':
                    LOG.info('Photo library refreshed: %d photos available (initial scan).', len(current))
            else:
                added = len(current - previous)
                removed = len(previous - current)
                if REFRESH_LOGGING == 'always' or added or removed:
                    changes = []
                    if added:
                        changes.append(f'+{added} added')
                    if removed:
                        changes.append(f'-{removed} removed')
                    LOG.info('Photo library refreshed: %d photos available (%s).',
                             len(current), ', '.join(changes) or 'no changes')
        # A failed scan raises above and never replaces the last good snapshot.
        last_photo_paths = current
        return photos


class Handler(BaseHTTPRequestHandler):
    ingress_mode = False
    def log_message(self, fmt, *args):
        pass  # Do not log photo filenames or access keys.
    def send_content_headers(self, status, content_type, size, cache='no-store'):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(size))
        self.send_header('Cache-Control', cache)
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        ancestors = "'self'" if self.ingress_mode else "'none'"
        self.send_header('Content-Security-Policy', f"default-src 'self'; img-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors {ancestors}; base-uri 'none'")
        self.end_headers()
    def data(self, status, content_type, data):
        self.send_content_headers(status, content_type, len(data))
        self.wfile.write(data)
    def error(self, code, message):
        self.data(code, 'text/plain; charset=utf-8', message.encode('utf-8'))
    def do_POST(self):
        try:
            self.receive_local()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass

    def receive_local(self):
        # Only the direct HTTP listener accepts writes. No access to HA or photos.
        if self.ingress_mode or urlsplit(self.path).path != '/api/temperature':
            self.error(404, 'Page not found')
            return
        if not LOCAL_ENABLED:
            LOG.warning('Local HTTP reception disabled (HTTP 404)')
            self.error(404, 'Page not found')
            return
        authorization = self.headers.get_all('Authorization', [])
        if len(authorization) != 1 or not hmac.compare_digest(authorization[0].encode(), ('Bearer ' + LOCAL_KEY).encode()):
            LOG.warning('Local HTTP authentication failed (HTTP 401)')
            self.error(401, 'Unauthorized')
            return
        if self.headers.get_content_type() != 'application/json':
            LOG.warning('Local HTTP invalid content type (HTTP 415)')
            self.error(415, 'Expected application/json')
            return
        try:
            if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) != 1:
                raise ValueError('Invalid framing')
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 1024:
                LOG.warning('Local HTTP invalid body size (HTTP 413)')
                self.error(413, 'Invalid body size')
                return
            self.connection.settimeout(5)
            raw = self.rfile.read(size)
            if len(raw) != size:
                raise ValueError('Incomplete body')
            update_local(json.loads(raw))
        except (ValueError, TypeError, OverflowError, TimeoutError, OSError, RecursionError):
            LOG.warning('Invalid local weather payload (HTTP 400)')
            self.error(400, 'Invalid local weather payload')
            return
        self.data(200, 'application/json; charset=utf-8', b'{"ok":true}')

    def do_GET(self):
        try:
            self.serve()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except OSError as err:
            LOG.error('Unable to read photo storage: %s', err.strerror or type(err).__name__)
            self.error(503, 'Photo storage unavailable')
    def serve(self):
        path = urlsplit(self.path).path
        if self.ingress_mode:
            # Trust the actual TCP peer only, never client-supplied proxy headers.
            if self.client_address[0] != INGRESS_PROXY:
                self.error(403, 'Forbidden')
                return
            tail = path.lstrip('/')
        else:
            parts = path.split('/', 2)
            if len(parts) < 2 or not hmac.compare_digest(parts[1].encode(), KEY.encode()):
                self.error(404, 'Page not found')
                return
            if len(parts) == 2:
                self.send_response(302)
                self.send_header('Location', '/' + KEY + '/')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            tail = parts[2]
        if tail == '':
            self.data(200, 'text/html; charset=utf-8', PAGE)
        elif tail == 'api/photos':
            data = json.dumps({'photos':refresh_photos(), **PUBLIC}, ensure_ascii=False).encode('utf-8')
            self.data(200, 'application/json; charset=utf-8', data)
        elif tail == 'api/weather':
            data = json.dumps({'weather': public_weather()}, ensure_ascii=False).encode('utf-8')
            self.data(200, 'application/json; charset=utf-8', data)
        elif tail.startswith('photo/'):
            name = unquote(tail[6:])
            if '\x00' in name:
                self.error(404, 'Photo not found'); return
            candidate = (ROOT / name).resolve()
            kind = TYPES.get(candidate.suffix.lower())
            if not candidate.is_relative_to(ROOT) or not kind or not candidate.is_file():
                self.error(404, 'Photo not found'); return
            with candidate.open('rb') as f:
                self.send_content_headers(200, kind, os.fstat(f.fileno()).st_size, 'private, max-age=300')
                shutil.copyfileobj(f, self.wfile, length=65536)
        else:
            self.error(404, 'Page not found')

class IngressHandler(Handler):
    ingress_mode = True


def main():
    port = int(os.environ.get('PHOTOFLOW_PORT', '8098'))
    ingress_port = 8099
    LOG.info('Starting PhotoFlow')
    LOG.info('Photo directory: %s', ROOT)
    try:
        LOG.info('%d photos available', len(refresh_photos(startup=True)))
    except OSError as err:
        LOG.warning('Check your network storage or photo directory: %s', err)
    with ThreadingHTTPServer(('0.0.0.0', port), Handler) as direct, \
         ThreadingHTTPServer(('0.0.0.0', ingress_port), IngressHandler) as ingress:
        LOG.info('Direct HTTP slideshow listening on port %d (access key required)', port)
        LOG.info('Home Assistant Ingress listening on internal port %d', ingress_port)
        LOG.info('PhotoFlow is ready. Open Web UI in Home Assistant to start the slideshow.')
        worker = Thread(target=ingress.serve_forever, daemon=True)
        worker.start()
        weather_stop = Event()
        weather_thread = None
        if WEATHER_ENABLED:
            LOG.info('Weather enabled (Open-Meteo, refresh every %d minutes)', WEATHER_INTERVAL // 60)
            weather_thread = Thread(target=weather_worker, args=(weather_stop,), daemon=True)
            weather_thread.start()
        elif LOCAL_ENABLED:
            LOG.info('Local HTTP temperature enabled (conditions: %s, reception logging: %s); no external weather or location requests', LOCAL_SHOW_CONDITIONS, LOCAL_HTTP_LOGGING)
            weather_thread = Thread(target=local_expiry_worker, args=(weather_stop,), daemon=True)
            weather_thread.start()
        else:
            LOG.info('Weather disabled: no external weather or location requests')
        try:
            direct.serve_forever()
        finally:
            weather_stop.set()
            if LOCAL_ENABLED and weather_thread is not None:
                weather_thread.join()
            ingress.shutdown()
            worker.join()


if __name__ == '__main__':
    main()

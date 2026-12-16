# PhotoFlow

[![Version](https://img.shields.io/badge/version-1.3.7-blue)](photoflow/CHANGELOG.md) [![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[![Add to Home Assistant](https://img.shields.io/badge/Add_to_Home_Assistant-03A9F4?style=for-the-badge&logo=homeassistant&logoColor=white)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjibus68650%2Fha-photoflow)

**A lightweight photo slideshow and screensaver for Home Assistant, inspired by Google TV Ambient Mode.**

[🇫🇷 Documentation française](README.fr.md)

PhotoFlow turns a tablet, computer or compatible browser into a digital photo frame. Browse your own photos from local media or a NAS, with smooth motion, an optional clock and date, and optional local weather. Use it as a standalone slideshow or as the native web screensaver in Fully Kiosk Browser. No subscription or cloud photo account is required.

## PhotoFlow preview

![Two portrait photos side by side with the clock, date and weather](docs/images/paired-portraits.webp)

Photos on Pexels · [Church in Ouro Preto](https://www.pexels.com/fr-fr/photo/eglise-coloniale-dans-le-paysage-brumeux-d-ouro-preto-41049099/) · [Street portrait in Sa Đéc](https://www.pexels.com/fr-fr/photo/portrait-de-rue-nocturne-a-sa-dec-vietnam-40063777/)

![Full-screen photo with the clock and weather](docs/images/autumn-park.webp)

Photo on Pexels · [Autumn walk in the park](https://www.pexels.com/fr-fr/photo/couple-se-promenant-main-dans-la-main-dans-un-parc-d-automne-41040646/)

## About this project

I created PhotoFlow with the help of ChatGPT. I do not provide debugging support for this software.

## Features

- Random playback without repeating successfully displayed photos within a cycle.
- Landscape photos displayed individually; portrait photos paired side by side (a remaining unpaired portrait is displayed alone).
- Optional edge-to-edge cropping without stretching; smooth crossfades.
- Random zoom-in/zoom-out and horizontal/vertical pan effects (Ken Burns style), individually configurable.
- Optional date and clock (12-hour or 24-hour format); three overlay sizes; French or English display language.
- Optional Open-Meteo weather, with day/night icons, temperature, location and condition text.
- Automatic photo discovery, including supported subfolders, with no fixed photo count limit.
- Local and NAS media support, read-only original files.
- Open Web UI in Home Assistant via Ingress and direct key-protected URL for Fully Kiosk.
- No database, thumbnail generation, server-side image conversion or Android file synchronization.

## Tested environment

The project user reported successful operation of the local slideshow on a **Samsung Galaxy Tab A9 running Android with Fully Kiosk Browser**. The Home Assistant installation also detected 378 photos from network storage. The subsequent 1.3.0 weather feature and repository installation have not been independently validated on every supported device. No measured CPU/RAM benchmark is claimed.

## How it works

```mermaid
flowchart LR
    subgraph HA["Home Assistant"]
        MEDIA["Media storage<br/>local folder or NAS mount"]
        AUTO["Optional HA automations"]
        INGRESS["Ingress proxy"]
    end
    APP["PhotoFlow server<br/>read-only photo access"]
    BROWSER["Browser / Fully Kiosk"]
    OWM["Open-Meteo<br/>geocoding + forecast"]
    MEDIA -->|"read original photos"| APP
    BROWSER -->|"GET direct URL<br/>port 8098 + slideshow key"| APP
    BROWSER -->|"GET via authenticated Ingress"| INGRESS
    INGRESS -->|"internal port 8099"| APP
    APP -->|"photo list, images and display data"| BROWSER
    AUTO -.->|"optional POST /api/temperature<br/>port 8098 + separate Bearer key"| APP
    APP <-->|"only when Open-Meteo is selected"| OWM
```

Home Assistant mounts the media directory read-only inside PhotoFlow. The server lists and serves original files; the browser handles slideshow playback, orientation detection, portrait pairing, cropping, animation, fades and clock rendering. The interface is available through authenticated Ingress (internal port 8099) or directly on port 8098 with the slideshow key. The browser handles random playback, orientation detection, portrait pairing, cropping, zoom, pan, fades and clock rendering. This avoids image processing on the server; network traffic and browser memory still depend on the original image sizes.

## Requirements

Home Assistant OS with Supervisor and support for apps (formerly add-ons), on `aarch64` or `amd64`; a photo subfolder under `/media`; and a modern browser. Fully Kiosk Browser is optional; its web screensaver requires Fully PLUS. Internet is not required for normal slideshow playback after installation, unless optional weather is enabled.

## Installation

### From this GitHub repository

1. In Home Assistant, open **Settings → Apps → App store → ⋮ → Repositories** (older versions may say Add-ons).
2. Copy the URL of this GitHub repository from your browser and add it to the store.
3. Refresh the store, select **PhotoFlow**, and install it. The container is built locally from the included Dockerfile; initial build requires internet access to obtain the base image.
4. Configure the photo directory and access key, save, then start the app. Keep protection mode enabled.
5. Click **Open Web UI** to see the slideshow via authenticated Home Assistant Ingress.

PhotoFlow is a Home Assistant app, not a HACS integration.

### Local installation (alternative)

Download or clone this repository. Copy only the `photoflow` folder into the Home Assistant Samba share `local_apps` (formerly `addons`). Refresh the app store using **Check for updates**; install PhotoFlow from Local apps.

### Prepare local or NAS photos

For local photos, create a subdirectory under `/media`, for example `/media/DIAPORAMA`.

For NAS photos, open **Settings → System → Storage → Add network storage**. Select **Media** as usage and configure the SMB/CIFS or NFS share with your own connection details. A storage named `DIAPORAMA` becomes `/media/DIAPORAMA`; append the subfolder path if your photos are deeper in the share. Verify the photos in Home Assistant's media browser. PhotoFlow does not mount SMB itself.

### Configure the access key

Choose your own random key with 16–128 characters using letters, numbers, hyphens or underscores. The default is intentionally blank; the app will not start until a valid key is provided, including when you only intend to use Ingress. Do not reuse the example value below. Save the settings and restart PhotoFlow; the logs show the detected photo count.

## Configuration

| Option | Default | Description |
|---|---:|---|
| `photo_dir` | `/media/DIAPORAMA` | Photo folder. Must be a subdirectory of `/media`. |
| `access_key` | empty | Required at startup: 16–128 characters using letters, digits, `_` or `-`. Protects direct slideshow URLs. |
| `language` | `fr` | Interface language for date, weather descriptions and status messages: `fr` or `en`. |
| `display_seconds` | `15` | Time per slide, 5–300 seconds. |
| `fade_seconds` | `2` | Crossfade duration, 0–5 seconds; runtime value is capped at half the slide duration. |
| `refresh_seconds` | `300` | Photo-library rescan interval, 30–3600 seconds. |
| `crop_to_fill` | `true` | Fill the photo area by cropping, without stretching. |
| `enable_zoom` | `true` | Enable random progressive zoom-in/zoom-out motion. |
| `zoom_percent` | `12` | Zoom amplitude, 0–100%. Zero disables zoom. |
| `enable_tilt` | `true` | Enable horizontal and vertical pan (the legacy option name does not mean rotation). |
| `pan_horizontal_percent` | `10` | Total horizontal travel as a percentage of the photo area's width, 0–100%. |
| `pan_vertical_percent` | `10` | Total vertical travel as a percentage of the photo area's height, 0–100%. |
| `show_date_time` | `true` | Show or hide the date and clock. Weather display is independent of this option. |
| `time_format` | `24h` | `12h` or `24h`; uses the browser device's local time zone. |
| `date_time_size` | `medium` | `small` (75%), `medium` (100%) or `big` (140%). Weather-only mode stays at medium. |
| `date_time_position` | `bottom_left` | `top_left`, `top_right`, `bottom_left`, `bottom_right` or `center`. |
| `show_weather` | `false` | Enable the selected weather source. When false, no weather receiver or external weather requests are active. |
| `weather_source` | `open_meteo` | `open_meteo` or `local_http`; selects where PhotoFlow gets weather readings. |
| `weather_unit` | `celsius` | Display unit: `celsius` or `fahrenheit`. Local HTTP temperatures are converted to this unit. |
| `weather_show_description` | `false` | Show the textual weather condition when available. |
| `weather_city` | empty | Open-Meteo only: city or postal code used for geocoding. |
| `weather_country` | empty | Open-Meteo only: two-letter country code such as `FR`, `DE` or `US`. |
| `weather_refresh_minutes` | `30` | Open-Meteo only: shared server refresh/cache interval, 15–180 minutes. |
| `weather_show_location` | `false` | Open-Meteo only: show the resolved location label. |
| `local_temperature_key` | empty | Local HTTP only: separate random key, 16–128 letters, digits, `_` or `-`; must differ from `access_key`. |
| `local_expiry_minutes` | `15` | Local HTTP only: expiry time for each received reading, 1–1440 minutes. Temperature and condition timestamps expire independently. |
| `local_show_conditions` | `false` | Local HTTP only: accept and display Home Assistant weather conditions as well as temperature. |
| `refresh_logging` | `changes_only` | Photo scan logging: `disabled`, `changes_only` or `always`. |
| `local_http_logging` | `false` | Local HTTP only: log validated received values. Authentication errors and expiry warnings are logged regardless. |

### Full YAML example

Replace the directory and access key before starting the app. The example key is a placeholder, not a secret.

```yaml
photo_dir: /media/DIAPORAMA
access_key: REPLACE_WITH_YOUR_RANDOM_KEY
language: fr
display_seconds: 15
fade_seconds: 2
refresh_seconds: 300
crop_to_fill: true
enable_zoom: true
zoom_percent: 12
enable_tilt: true
pan_horizontal_percent: 10
pan_vertical_percent: 10
show_date_time: true
time_format: "24h"
date_time_size: medium
date_time_position: bottom_left
show_weather: false
weather_source: open_meteo
weather_unit: celsius
weather_show_description: false
weather_city: ""
weather_country: ""
weather_refresh_minutes: 30
weather_show_location: false
local_temperature_key: ""
local_expiry_minutes: 15
local_show_conditions: false
refresh_logging: changes_only
local_http_logging: false
```

With `crop_to_fill: true`, cropping fills the screen without stretching; parts of the original photo may be outside the visible area. Pan uses extra scaling equal to the selected travel distance to avoid empty edges in fill mode. Each portrait can receive its own animation. Zero amplitude disables the corresponding motion. Without fill mode, motion may still crop an image and margins may remain. Browser reduced-motion preferences are respected.

Save configuration changes, restart the app and reload the slideshow to apply them immediately.

## Optional weather (Open-Meteo)

Weather is disabled by default. **When `show_weather: false`, no external weather requests, geocoding requests or weather worker are started.** No weather icon is downloaded from an external service. Enabling weather is independent of `show_date_time`; either, both or neither can be displayed. If neither is shown, the dark overlay is removed. The `date_time_size` option remains visible in the standard configuration form but has no effect when `show_date_time` is false. Weather alone keeps its original medium size; the weather attribution remains readable at its original size in all modes.

Example for Paris, France:

```yaml
show_weather: true
weather_city: Paris
weather_country: FR
weather_unit: celsius
weather_refresh_minutes: 30
weather_show_location: true
weather_show_description: false
language: fr
```

When enabled, PhotoFlow resolves the chosen city or postal code and two-letter country code using the Open-Meteo geocoding service and obtains current weather from its forecast API. Check the resolved location in the English logs; use a postal code if the place name is ambiguous. The server caches data for all clients; at 30 minutes it normally makes 48 weather requests per day plus initial geocoding and possible retries. It does not send photos or the access key to Open-Meteo. The selected location is transmitted when weather is enabled. If internet is lost, the slideshow continues; stale weather is hidden after two refresh intervals.

[Open-Meteo](https://open-meteo.com/) provides weather data under CC BY 4.0, with locally mapped icons and rounded temperature; location data comes from [GeoNames](https://www.geonames.org/). Attribution appears in the weather overlay. The free API is for non-commercial use subject to its [terms and limits](https://open-meteo.com/en/terms); no API key is required for this use.

### Local HTTP (Home Assistant)

Select `weather_source: local_http` and keep `show_weather: true`. This mode makes no direct Open-Meteo or geocoding requests. Example settings:

```yaml
show_weather: true
weather_source: local_http
weather_unit: celsius
local_temperature_key: REPLACE_WITH_A_SEPARATE_RANDOM_KEY
local_expiry_minutes: 15
local_show_conditions: true
local_http_logging: true
```

`local_temperature_key` must be a random 16–128 character key, different from `access_key`. The receiver is available only on the direct HTTP listener at port 8098, at `POST /api/temperature`; it is never available through Ingress. Send `Content-Type: application/json` and `Authorization: Bearer YOUR_LOCAL_KEY`. Example bodies: `{"temperature":4.2,"unit":"°C"}` and `{"condition":"rainy","is_day":false}`. Both readings can be sent together; temperature and conditions expire independently. An omitted field is unchanged; explicit `null` clears that field. Accepted conditions are `clear-night`, `cloudy`, `exceptional`, `fog`, `hail`, `lightning`, `lightning-rainy`, `partlycloudy`, `pouring`, `rainy`, `snowy`, `snowy-rainy`, `sunny`, `windy` and `windy-variant`. HTTP is unencrypted: use only on a trusted LAN and never expose the port to the internet. See the [Home Assistant examples](examples/README.md).

## Fully Kiosk Browser setup

First test the direct URL in a normal browser:

```text
http://HOME_ASSISTANT_IP:8098/YOUR_ACCESS_KEY/
```

Replace the host and key with your values (and the port if you changed the host mapping). The trailing slash is recommended. In Fully Kiosk, open **Settings → Screensaver (PLUS)**:

| Setting | Example |
|---|---|
| Screensaver Timer | 300 seconds |
| Screensaver Playlist | Direct URL above |
| Fade In/Out Duration | 1000 ms |
| Use Another App | Off |
| Use Android Screen Saver | Off |

Remove old playlist entries. Verify that tapping the screen returns to Home Assistant. For Browser Mod notifications, stop the Fully screensaver before opening the popup; PhotoFlow does not control Fully or Browser Mod itself. Use the existing Fully Kiosk integration/automation if needed.

## Home Assistant Web UI and security

**Open Web UI** uses authenticated Home Assistant Ingress (internal port 8099, not exposed to the host), with an optional admin-only sidebar panel. Direct slideshow URLs on port 8098 require `access_key`; the local weather POST endpoint uses the separate `local_temperature_key` in a Bearer header. It is not HTTPS: use it only on a trusted local network. Never forward port 8098 to the internet, share the URL publicly or commit actual credentials. Media is mounted read-only and the app does not edit or delete photos. If direct access is not needed, the host port can be left unpublished in the app network settings, where supported.

## Supported formats and limitations

JPEG/JPG, PNG, WebP and AVIF (depending on browser decoding support). HEIC/HEIF and video are not supported. Hidden folders and `upload`, `thumbnails`, `@eaDir`, `$RECYCLE.BIN` are excluded from recursive scans. New photos join the current cycle at the next refresh. There is no imposed photo limit, but available storage, network speed and browser resources constrain practical performance. Logs are in English.

## Upgrading from a local installation

Back up the current app configuration and key. If installing from GitHub after using a local app, Supervisor treats the repository app as a separate installation. Stop the local app and disable its auto-start before starting the repository copy; both use port 8098. Copy the existing settings into the new installation. With the same host port and key, the Fully URL stays the same. Remove the old app only after checking the new one. The same procedure applies to migrating from Diaporama NAS (1.1.x).

## Troubleshooting

| Problem | Check |
|---|---|
| App fails to start | Check that `access_key` is valid and the photo path is a subdirectory of `/media`. Read the logs. |
| No photos | Check NAS mount, media browser and supported file extensions. |
| Direct URL fails | Check host IP, port mapping, key and that another app is not using 8098. |
| Open-Meteo weather missing | Check `show_weather`, `weather_source`, city/postal code, country, internet and location resolution in logs. |
| Local HTTP weather missing | Check `weather_source`, `local_temperature_key`, Bearer prefix, port 8098 and the Home Assistant automation trace. |
| Images are slow | Original file size, NAS connection and tablet resources may be limiting factors. |
| Old settings remain | Save, restart PhotoFlow and reload the page. |

## License and credits

PhotoFlow is distributed under the [MIT license](LICENSE). Weather and location data have their own licensing and usage terms as described above. PhotoFlow is an independent community project, not affiliated with Google, Samsung, Fully Kiosk or Home Assistant. Google TV Ambient Mode is a design inspiration only.

See the [changelog](photoflow/CHANGELOG.md) for version history. For issues, use the repository's Issues tab and include the version, architecture and relevant logs, with all keys and personal information removed.

## New in 1.3.7

Eight numbered configuration categories, five overlay positions, photo refresh logging and optional local HTTP temperature and weather conditions. See the [local HTTP setup and generic Home Assistant YAML examples](examples/README.md) and [full documentation](photoflow/DOCS.md). Local HTTP mode requires no Home Assistant API token and makes no direct external weather requests.

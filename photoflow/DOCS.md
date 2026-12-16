# PhotoFlow — Documentation

[English](#english) · [Français](#français)

## English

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
| Weather missing | Enable weather, provide city/postal code and country, check internet and location resolution in logs. |
| Images are slow | Original file size, NAS connection and tablet resources may be limiting factors. |
| Old settings remain | Save, restart PhotoFlow and reload the page. |


---

## Français

## Prérequis

Home Assistant OS avec Supervisor et prise en charge des applications (anciens modules complémentaires), architecture `aarch64` ou `amd64`, dossier de photos sous `/media` et navigateur moderne. Fully Kiosk Browser est facultatif ; son économiseur Web nécessite Fully PLUS. Après l’installation, Internet n’est pas nécessaire au diaporama normal, sauf si la météo facultative est activée.

## Installation

### Depuis ce dépôt GitHub

1. Dans Home Assistant, ouvrir **Paramètres → Applications → Boutique → ⋮ → Dépôts** (anciennement Modules complémentaires selon la version).
2. Copier l’adresse de ce dépôt GitHub depuis le navigateur et l’ajouter à la boutique.
3. Actualiser la boutique, sélectionner **PhotoFlow**, puis installer. L’image du conteneur est construite localement à partir du Dockerfile fourni ; la première construction nécessite Internet pour récupérer l’image de base.
4. Configurer le dossier photo et la clé d’accès, enregistrer puis démarrer l’application. Laisser le mode protection activé.
5. Cliquer sur **Ouvrir l’interface utilisateur Web** pour afficher le diaporama via Ingress et l’authentification Home Assistant.

PhotoFlow est une application Home Assistant et non une intégration HACS.

### Installation locale (alternative)

Télécharger ou cloner ce dépôt. Copier uniquement le dossier `photoflow` dans le partage Samba `local_apps` de Home Assistant (anciennement `addons`). Actualiser la boutique avec **Rechercher les mises à jour**, puis installer PhotoFlow dans Applications locales.

### Préparer les photos locales ou sur NAS

Pour des photos locales, créer un sous-dossier de `/media`, par exemple `/media/DIAPORAMA`.

Pour un NAS, ouvrir **Paramètres → Système → Stockage → Ajouter un stockage réseau**. Choisir l’utilisation **Média**, puis configurer le partage SMB/CIFS ou NFS avec vos propres informations de connexion. Un stockage nommé `DIAPORAMA` devient accessible sous `/media/DIAPORAMA` ; compléter le chemin si les photos se trouvent dans un sous-dossier. Vérifier les photos dans le navigateur de médias. PhotoFlow ne réalise pas lui-même le montage SMB.

### Configurer la clé d’accès

Choisir une clé aléatoire personnelle de 16 à 128 caractères composée de lettres, chiffres, tirets ou underscores. La valeur par défaut est volontairement vide : l’application ne démarre pas sans clé valide, même pour un usage Ingress uniquement. Ne pas réutiliser la valeur d’exemple. Enregistrer et redémarrer PhotoFlow ; les journaux indiquent le nombre de photos détectées.

## Configuration

| Paramètre | Défaut | Description |
|---|---:|---|
| `photo_dir` | `/media/DIAPORAMA` | Dossier photo. Doit être un sous-dossier de `/media`. |
| `access_key` | vide | Obligatoire au démarrage : 16 à 128 caractères parmi lettres, chiffres, `_` et `-`. Protège les URL directes du diaporama. |
| `language` | `fr` | Langue de l’interface, de la date, des descriptions météo et des messages : `fr` ou `en`. |
| `display_seconds` | `15` | Durée d’affichage par photo, de 5 à 300 secondes. |
| `fade_seconds` | `2` | Durée du fondu, de 0 à 5 secondes ; la valeur utilisée est limitée à la moitié de la durée d’affichage. |
| `refresh_seconds` | `300` | Intervalle de nouvelle analyse du dossier photo, de 30 à 3600 secondes. |
| `crop_to_fill` | `true` | Remplir la zone photo par recadrage, sans étirer l’image. |
| `enable_zoom` | `true` | Activer les zooms progressifs avant/arrière aléatoires. |
| `zoom_percent` | `12` | Amplitude du zoom, de 0 à 100 %. Zéro désactive le zoom. |
| `enable_tilt` | `true` | Activer les déplacements panoramiques horizontaux et verticaux (le nom historique ne signifie pas une rotation). |
| `pan_horizontal_percent` | `10` | Déplacement horizontal total en pourcentage de la largeur de la zone photo, de 0 à 100 %. |
| `pan_vertical_percent` | `10` | Déplacement vertical total en pourcentage de la hauteur de la zone photo, de 0 à 100 %. |
| `show_date_time` | `true` | Afficher ou masquer la date et l’horloge. La météo est indépendante de cette option. |
| `time_format` | `24h` | `12h` ou `24h` ; utilise le fuseau horaire local de l’appareil affichant le navigateur. |
| `date_time_size` | `medium` | `small` (75 %), `medium` (100 %) ou `big` (140 %). La météo seule reste en taille medium. |
| `date_time_position` | `bottom_left` | `top_left`, `top_right`, `bottom_left`, `bottom_right` ou `center`. |
| `show_weather` | `false` | Activer la source météo sélectionnée. À false, aucun récepteur météo ni aucune requête météo externe n’est actif. |
| `weather_source` | `open_meteo` | `open_meteo` ou `local_http` ; définit la provenance des relevés météo. |
| `weather_unit` | `celsius` | Unité d’affichage : `celsius` ou `fahrenheit`. Les températures HTTP locales sont converties dans cette unité. |
| `weather_show_description` | `false` | Afficher le texte décrivant les conditions météo lorsqu’il est disponible. |
| `weather_city` | vide | Open-Meteo uniquement : ville ou code postal utilisé pour le géocodage. |
| `weather_country` | vide | Open-Meteo uniquement : code pays à deux lettres, par exemple `FR`, `DE` ou `US`. |
| `weather_refresh_minutes` | `30` | Open-Meteo uniquement : intervalle partagé d’actualisation/cache, de 15 à 180 minutes. |
| `weather_show_location` | `false` | Open-Meteo uniquement : afficher le nom du lieu résolu. |
| `local_temperature_key` | vide | HTTP local uniquement : clé aléatoire distincte, de 16 à 128 lettres, chiffres, `_` ou `-` ; différente de `access_key`. |
| `local_expiry_minutes` | `15` | HTTP local uniquement : durée avant expiration de chaque relevé, de 1 à 1440 minutes. Température et conditions expirent indépendamment. |
| `local_show_conditions` | `false` | HTTP local uniquement : accepter et afficher les conditions météo Home Assistant en plus de la température. |
| `refresh_logging` | `changes_only` | Journal des analyses photo : `disabled`, `changes_only` ou `always`. |
| `local_http_logging` | `false` | HTTP local uniquement : journaliser les valeurs reçues et validées. Les erreurs d’authentification et avertissements d’expiration sont toujours journalisés. |

### Exemple YAML complet

Remplacer le chemin et la clé d’accès avant le démarrage. La clé ci-dessous est un simple exemple à remplacer.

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

Avec `crop_to_fill: true`, le recadrage remplit l’écran sans déformer la photo ; une partie de l’original peut être hors du cadre. Pendant les déplacements, un agrandissement compensatoire correspondant à la distance choisie évite les bordures vides en mode recadré. Chaque portrait peut recevoir sa propre animation. Une amplitude nulle désactive le mouvement correspondant. Sans recadrage, les animations peuvent néanmoins recadrer les photos et des marges restent possibles. La préférence de réduction des mouvements du navigateur est respectée.

Enregistrer les modifications, redémarrer l’application et recharger le diaporama pour les appliquer immédiatement.

## Météo facultative (Open-Meteo)

La météo est désactivée par défaut. **Lorsque `show_weather: false`, aucune requête météo ou de géocodage externe n’est effectuée et aucun processus d’actualisation météo n’est lancé.** Aucune icône météo n’est téléchargée depuis un service externe. La météo est indépendante de `show_date_time` : afficher l’une, les deux ou aucune. Si les deux sont désactivées, le dégradé sombre disparaît. Le réglage `date_time_size` reste visible dans le formulaire standard de configuration, mais est ignoré lorsque `show_date_time` est désactivé. La météo seule garde sa taille medium ; la mention de la source météo conserve sa taille d’origine dans tous les modes.

Exemple pour Paris, France :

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

Lorsqu’elle est activée, PhotoFlow utilise le service de géocodage Open-Meteo pour trouver la ville ou le code postal et le code pays à deux lettres, puis récupère les conditions actuelles. Vérifier le lieu trouvé dans les journaux en anglais ; privilégier un code postal en cas d’homonymie. Le serveur conserve un cache partagé entre les écrans. À 30 minutes, il effectue normalement 48 requêtes météo par jour, auxquelles s’ajoutent le géocodage initial et d’éventuelles nouvelles tentatives. Aucune photo ni clé d’accès n’est envoyée à Open-Meteo ; le lieu choisi est transmis lorsque la météo est activée. En cas de coupure Internet, le diaporama continue et les données météo trop anciennes sont masquées après deux intervalles.

Données météo : [Open-Meteo](https://open-meteo.com/) sous CC BY 4.0, avec icônes adaptées localement et température arrondie ; données géographiques : [GeoNames](https://www.geonames.org/). L’attribution apparaît dans l’affichage météo. L’API gratuite est réservée à l’usage non commercial, selon ses [conditions et quotas](https://open-meteo.com/en/terms) ; aucune clé API n’est nécessaire pour cet usage.

## Configuration de Fully Kiosk Browser

Tester d’abord l’adresse directe dans un navigateur :

```text
http://IP_HOME_ASSISTANT:8098/VOTRE_CLE_ACCES/
```

Remplacer l’adresse et la clé par vos valeurs (ainsi que le port si son mappage a été modifié). Le slash final est recommandé. Dans Fully Kiosk, ouvrir **Settings → Screensaver (PLUS)** :

| Paramètre | Exemple |
|---|---|
| Screensaver Timer | 300 secondes |
| Screensaver Playlist | URL directe ci-dessus |
| Fade In/Out Duration | 1000 ms |
| Use Another App | Désactivé |
| Use Android Screen Saver | Désactivé |

Supprimer les anciennes entrées de la playlist. Vérifier le retour à Home Assistant au toucher de l’écran. Pour les notifications Browser Mod, arrêter l’économiseur Fully avant d’afficher le popup ; PhotoFlow ne pilote pas lui-même Fully ni Browser Mod. Utiliser l’intégration Fully Kiosk et les automatisations existantes si nécessaire.

## Interface Web Home Assistant et sécurité

Le bouton **Ouvrir l’interface utilisateur Web** utilise Ingress et l’authentification Home Assistant (port interne 8099 non publié sur l’hôte), avec un panneau latéral facultatif réservé aux administrateurs. Les URL directes du diaporama sur 8098 exigent `access_key` ; le point d’accès POST de la météo locale utilise `local_temperature_key` dans un en-tête Bearer distinct. Cet accès HTTP n’est pas chiffré : le réserver à un réseau local de confiance. Ne jamais exposer le port 8098 sur Internet, publier l’URL ou enregistrer de véritables identifiants dans Git. Le stockage média est monté en lecture seule ; PhotoFlow ne modifie ni ne supprime les photos. Si l’accès direct est inutile, le port hôte peut rester non publié dans les paramètres réseau de l’application lorsque cette possibilité existe.

## Formats et limites

JPEG/JPG, PNG, WebP et AVIF (selon les possibilités de décodage du navigateur). HEIC/HEIF et vidéos non pris en charge. Les dossiers cachés ainsi que `upload`, `thumbnails`, `@eaDir`, `$RECYCLE.BIN` sont exclus du parcours récursif. Les nouvelles photos rejoignent le cycle en cours après actualisation. Aucune limite du nombre de photos n’est imposée, mais la taille des fichiers, le réseau et les ressources du navigateur influencent les performances. Les journaux sont en anglais.

## Migration depuis une installation locale

Sauvegarder la configuration et la clé actuelles. Lors de l’installation depuis GitHub après une installation locale, Supervisor considère l’application du dépôt comme une installation distincte. Arrêter la version locale et désactiver son démarrage automatique avant de lancer celle du dépôt : les deux utilisent le port 8098. Reporter les réglages existants. Avec le même port hôte et la même clé, l’URL Fully ne change pas. Supprimer l’ancienne application seulement après validation de la nouvelle. La même méthode s’applique à la migration depuis Diaporama NAS (1.1.x).

## Dépannage

| Problème | Vérification |
|---|---|
| L’application ne démarre pas | Vérifier la clé d’accès et le chemin sous `/media`, consulter les journaux. |
| Aucune photo | Vérifier le montage NAS, le navigateur de médias et les extensions compatibles. |
| URL directe inaccessible | Vérifier l’IP, le port, la clé et qu’aucune autre application n’utilise 8098. |
| Météo absente | Activer la météo, renseigner ville/code postal et pays, vérifier Internet et le lieu trouvé dans les journaux. |
| Photos lentes | Taille des originaux, réseau NAS et ressources de la tablette. |
| Anciens réglages toujours visibles | Enregistrer, redémarrer PhotoFlow et recharger la page. |



## PhotoFlow 1.3.7 — Local HTTP and configuration / HTTP local et configuration

The native configuration form uses eight numbered categories: General, Slideshow, Motion, Date and time, Weather – general, Open-Meteo, Local HTTP, Logs. Existing option keys and values are unchanged. Category prefixes are labels, not collapsible panels. `weather_source` selects either Open-Meteo or the local HTTP receiver; all local HTTP options are inactive unless `show_weather: true` and `weather_source: local_http`.

Le formulaire natif regroupe les paramètres en huit catégories numérotées. Les clés et les valeurs existantes sont conservées. Les catégories ne sont pas des panneaux repliables. `weather_source` sélectionne Open-Meteo ou le récepteur HTTP local ; les options HTTP locales ne sont actives que si `show_weather: true` et `weather_source: local_http`.

| Option | Default | Description / Description |
|---|---|---|
| `refresh_logging` | `changes_only` | `disabled`, `changes_only`, `always`: photo refresh summaries / Résumés des actualisations. |
| `date_time_position` | `bottom_left` | `top_left`, `top_right`, `bottom_left`, `bottom_right`, `center`. |
| `weather_source` | `open_meteo` | Select `local_http` for readings pushed by HA / Sélectionner `local_http` pour les données envoyées par HA. |
| `local_temperature_key` | empty | Separate random 16–128 character key / Clé aléatoire distincte de 16 à 128 caractères. |
| `local_expiry_minutes` | 15 | Independent expiration, 1–1440 minutes / Expiration indépendante. |
| `local_show_conditions` | false | Optional HA weather condition / Conditions météo HA facultatives. |
| `local_http_logging` | false | Log validated HTTP receptions / Journaliser les réceptions HTTP validées. |

### Local HTTP setup / Configuration HTTP locale

```yaml
show_weather: true
weather_source: local_http
local_temperature_key: REPLACE_WITH_A_SEPARATE_RANDOM_KEY
local_expiry_minutes: 15
local_show_conditions: true
local_http_logging: true
weather_show_description: false
```

See the generic YAML examples and bilingual instructions in the repository's `examples/` folder. Enable Home Assistant packages if needed, replace `sensor.example_temperature` and `weather.example` with your own entities and merge the two example secrets into your existing secrets.yaml. Save, validate HA configuration, restart HA and PhotoFlow, then reload the slideshow.

Consulter les exemples YAML génériques et la procédure bilingue dans le dossier `examples/` du dépôt. Activer les packages Home Assistant si nécessaire, remplacer les deux entités génériques et fusionner les secrets d’exemple dans secrets.yaml. Vérifier la configuration, redémarrer HA et PhotoFlow puis recharger le diaporama.

POST `/api/temperature` on the direct listener at port 8098 (not through Ingress) with `Authorization: Bearer <local_temperature_key>` and `Content-Type: application/json`. The receive key must be 16–128 letters, digits, hyphens or underscores and must differ from `access_key`. Example bodies: `{"temperature":4.2,"unit":"°C"}` and `{"condition":"rainy","is_day":false}`. Accepted conditions are `clear-night`, `cloudy`, `exceptional`, `fog`, `hail`, `lightning`, `lightning-rainy`, `partlycloudy`, `pouring`, `rainy`, `snowy`, `snowy-rainy`, `sunny`, `windy` and `windy-variant`. Temperature and weather conditions expire independently. Missing fields are unchanged; null clears the corresponding field. The weather entity never replaces measured temperature. Local mode has no direct Open-Meteo requests or attribution. The receive key is not a HA or slideshow credential. HTTP is unencrypted: use only on a trusted LAN; never expose the port to the internet.

La température et les conditions expirent séparément. Un champ omis reste inchangé, null efface la valeur correspondante. La température mesurée n’est jamais remplacée par celle de l’entité météo. Aucune requête Open-Meteo directe ni attribution Open-Meteo en mode local. HTTP non chiffré : réseau local de confiance uniquement.

For diagnostics, enable `local_http_logging`, restart PhotoFlow and run the automations manually. Validated values are logged, never keys or raw payloads. Errors and expirations are always logged. HTTP 401 means incorrect authorization; 400 invalid payload; 404 disabled receiver or incorrect URL.

Pour le diagnostic, activer `local_http_logging`, redémarrer PhotoFlow et exécuter manuellement les automatisations. Les valeurs validées sont journalisées, jamais les clés ni les corps bruts. Les erreurs et expirations sont toujours journalisées.


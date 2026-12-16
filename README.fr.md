# PhotoFlow

[![Version](https://img.shields.io/badge/version-1.3.7-blue)](photoflow/CHANGELOG.md) [![Licence](https://img.shields.io/badge/licence-MIT-green)](LICENSE)

[![Ajouter PhotoFlow à Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjibus68650%2Fha-photoflow)

**Diaporama photo et économiseur d’écran léger pour Home Assistant, inspiré du mode ambiant de Google TV.**

[🇬🇧 English documentation](README.md)

PhotoFlow transforme une tablette, un ordinateur ou un navigateur compatible en cadre photo numérique. Il affiche vos photos locales ou celles d’un NAS, avec des animations fluides, une horloge et une date facultatives ainsi que la météo en option. Utilisable comme diaporama autonome ou comme économiseur Web natif de Fully Kiosk Browser, sans abonnement ni compte photo cloud.

## Aperçu de PhotoFlow

![Deux photos verticales côte à côte, avec l’heure, la date et la météo](docs/images/paired-portraits.webp)

Photos sur Pexels · [Église à Ouro Preto](https://www.pexels.com/fr-fr/photo/eglise-coloniale-dans-le-paysage-brumeux-d-ouro-preto-41049099/) · [Portrait de rue à Sa Đéc](https://www.pexels.com/fr-fr/photo/portrait-de-rue-nocturne-a-sa-dec-vietnam-40063777/)

![Photo en plein écran avec l’horloge et la météo](docs/images/autumn-park.webp)

Photo sur Pexels · [Promenade dans un parc en automne](https://www.pexels.com/fr-fr/photo/couple-se-promenant-main-dans-la-main-dans-un-parc-d-automne-41040646/)

## À propos du projet

J’ai créé PhotoFlow avec l’aide de ChatGPT. Je n’assure pas le débogage du logiciel.

## Fonctionnalités

- Défilement aléatoire, sans répétition des photos affichées avec succès avant la fin d’un cycle.
- Photos paysage affichées seules ; portraits par deux côte à côte (le dernier portrait non apparié apparaît seul).
- Recadrage plein écran facultatif, sans déformation ; transitions en fondu.
- Zoom avant/arrière et déplacements panoramiques horizontaux/verticaux aléatoires (effet Ken Burns), configurables séparément.
- Heure au format 12 h ou 24 h et date facultatives, trois tailles d’affichage, langue française ou anglaise.
- Météo Open-Meteo facultative, icônes jour/nuit, température, lieu et description.
- Détection automatique des nouvelles photos et des sous-dossiers compatibles, sans limite de nombre de photos imposée.
- Stockage local ou NAS ; originaux en lecture seule.
- Bouton « Ouvrir l’interface utilisateur Web » via Ingress et URL directe protégée par clé pour Fully Kiosk.
- Aucune base de données, génération de miniatures, conversion côté serveur ou synchronisation de fichiers Android.

## Environnement de test

Le bon fonctionnement du diaporama local a été rapporté par l’utilisateur du projet sur une **Samsung Galaxy Tab A9 sous Android avec Fully Kiosk Browser**. L’installation Home Assistant a également détecté 378 photos sur un stockage réseau. La météo de la version 1.3.0 et l’installation depuis le dépôt n’ont pas été validées indépendamment sur tous les appareils compatibles. Aucune mesure CPU/RAM n’est annoncée.

## Fonctionnement

```mermaid
flowchart LR
    subgraph HA["Home Assistant"]
        MEDIA["Stockage média<br/>dossier local ou montage NAS"]
        AUTO["Automatisations HA facultatives"]
        INGRESS["Proxy Ingress"]
    end
    APP["Serveur PhotoFlow<br/>accès photos en lecture seule"]
    BROWSER["Navigateur / Fully Kiosk"]
    OWM["Open-Meteo<br/>géocodage + prévisions"]
    MEDIA -->|"lecture des photos originales"| APP
    BROWSER -->|"GET URL directe<br/>port 8098 + clé du diaporama"| APP
    BROWSER -->|"GET via Ingress authentifié"| INGRESS
    INGRESS -->|"port interne 8099"| APP
    APP -->|"liste, images et données d’affichage"| BROWSER
    AUTO -.->|"POST /api/temperature facultatif<br/>port 8098 + clé Bearer distincte"| APP
    APP <-->|"uniquement si Open-Meteo est sélectionné"| OWM
```

Home Assistant monte le dossier média en lecture seule dans PhotoFlow. Le serveur liste et transmet les fichiers originaux ; le navigateur gère le diaporama, l’orientation, l’association des portraits, le recadrage, les animations, les fondus et l’horloge. L’interface est accessible via Ingress authentifié (port interne 8099) ou directement sur le port 8098 avec la clé du diaporama. Le navigateur gère le défilement aléatoire, la détection de l’orientation, l’association des portraits, le recadrage, les zooms, les panoramiques, les fondus et l’horloge. Cela évite les traitements d’image côté serveur ; le trafic réseau et la mémoire du navigateur dépendent néanmoins de la taille des fichiers originaux.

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

### HTTP local (Home Assistant)

Choisir `weather_source: local_http` et conserver `show_weather: true`. Ce mode n’effectue aucune requête directe vers Open-Meteo ou son géocodage. Exemple de réglages :

```yaml
show_weather: true
weather_source: local_http
weather_unit: celsius
local_temperature_key: REPLACE_WITH_A_SEPARATE_RANDOM_KEY
local_expiry_minutes: 15
local_show_conditions: true
local_http_logging: true
```

La clé `local_temperature_key` doit être aléatoire, de 16 à 128 caractères, et différente de `access_key`. Le récepteur est uniquement disponible sur le port HTTP direct 8098 à `POST /api/temperature`, jamais via Ingress. Envoyer `Content-Type: application/json` et `Authorization: Bearer VOTRE_CLE_LOCALE`. Exemples de corps : `{"temperature":4.2,"unit":"°C"}` et `{"condition":"rainy","is_day":false}`. Les deux relevés peuvent être envoyés ensemble ; température et conditions expirent indépendamment. Un champ omis reste inchangé, `null` efface ce champ. Les conditions acceptées sont `clear-night`, `cloudy`, `exceptional`, `fog`, `hail`, `lightning`, `lightning-rainy`, `partlycloudy`, `pouring`, `rainy`, `snowy`, `snowy-rainy`, `sunny`, `windy` et `windy-variant`. HTTP n’est pas chiffré : réseau local de confiance uniquement, ne jamais exposer le port sur Internet. Voir [les exemples Home Assistant](examples/README.md).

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
| Météo Open-Meteo absente | Vérifier `show_weather`, `weather_source`, ville/code postal, pays, Internet et le lieu trouvé dans les journaux. |
| Météo HTTP locale absente | Vérifier `weather_source`, `local_temperature_key`, le préfixe Bearer, le port 8098 et la trace de l’automatisation Home Assistant. |
| Photos lentes | Taille des originaux, réseau NAS et ressources de la tablette. |
| Anciens réglages toujours visibles | Enregistrer, redémarrer PhotoFlow et recharger la page. |

## Licence et crédits

PhotoFlow est distribué sous [licence MIT](LICENSE). Les données météo et géographiques conservent leurs propres licences et conditions d’utilisation. PhotoFlow est un projet communautaire indépendant, sans affiliation avec Google, Samsung, Fully Kiosk ou Home Assistant. Le mode ambiant de Google TV constitue uniquement une inspiration visuelle.

Consulter l’[historique des versions](photoflow/CHANGELOG.md). Pour signaler un problème, utiliser l’onglet Issues du dépôt et indiquer la version, l’architecture et les journaux utiles en masquant les clés et informations personnelles.

## Nouveautés de la 1.3.7

Huit catégories de configuration, cinq positions d’affichage, journal des actualisations et température HTTP locale avec conditions météo facultatives. Voir [la procédure et les exemples YAML génériques](examples/README.md) et [la documentation complète](photoflow/DOCS.md). Aucun jeton API Home Assistant ni requête météo externe directe en mode HTTP local.

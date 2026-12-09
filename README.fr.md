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
    A[Photos locales ou NAS] --> B[Stockage média Home Assistant]
    B --> C[Serveur HTTP PhotoFlow]
    C --> D[Navigateur / Fully Kiosk]
    E[Open-Meteo] -. météo facultative .-> C
```

Le serveur liste et transmet les fichiers originaux depuis un dossier média en lecture seule. Le navigateur gère le défilement aléatoire, la détection de l’orientation, l’association des portraits, le recadrage, les zooms, les panoramiques, les fondus et l’horloge. Cela évite les traitements d’image côté serveur ; le trafic réseau et la mémoire du navigateur dépendent néanmoins de la taille des fichiers originaux.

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
|---|---|---|
| `photo_dir` | `/media/DIAPORAMA` | Sous-dossier de /media contenant les photos. |
| `access_key` | vide | Obligatoire : 16 à 128 lettres, chiffres, tirets ou underscores. Utiliser une clé aléatoire unique. |
| `display_seconds` | `15` | Durée par diapositive, de 5 à 300 secondes. |
| `fade_seconds` | `2` | De 0 à 5 secondes, limitée à la moitié de la durée d’affichage. |
| `refresh_seconds` | `300` | Relire la liste des photos toutes les 30 à 3600 secondes. |
| `show_date_time` | true | Afficher ensemble la date et l’heure. |
| `time_format` | `24h` | `12h` (5:30 PM) ou `24h` (17:30). Utilise le fuseau horaire de l’appareil, indépendamment de son format horaire système. Actif uniquement si `show_date_time` est vrai. |
| `date_time_size` | `medium` | `small` (75 %), `medium` (100 %, taille d’origine) ou `big` (140 %). S’applique à la date, à l’heure et à la météo activée uniquement lorsque `show_date_time` est vrai. La météo seule garde la taille medium. |
| `crop_to_fill` | true | Recadrer les photos pour remplir leur zone sans les déformer. |
| `enable_zoom` | true | Activer les zooms avant et arrière progressifs et aléatoires. |
| `enable_tilt` | true | Activer les déplacements horizontaux et verticaux, sans rotation. |
| `zoom_percent` | `12` | Amplitude de 0 à 100 %. Zéro désactive le zoom. |
| `pan_horizontal_percent` | `10` | Distance totale, de 0 à 100 % de la largeur de la zone photo. |
| `pan_vertical_percent` | `10` | Distance totale, de 0 à 100 % de la hauteur de la zone photo. |
| `show_weather` | false | Activer Open-Meteo. Désactivé : aucune requête météo ou de géolocalisation externe. |
| `weather_city` | vide | Obligatoire lorsque la météo est activée. |
| `weather_country` | vide | Code pays à deux lettres (FR, DE, US…). Obligatoire si la météo est activée. |
| `weather_unit` | `celsius` | Choisir Celsius ou Fahrenheit. |
| `weather_refresh_minutes` | `30` | Intervalle de mise à jour du cache partagé, de 15 à 180 minutes. |
| `weather_show_location` | false | Afficher le nom du lieu trouvé. |
| `weather_show_description` | false | Afficher les conditions météorologiques sous forme de texte. |
| `language` | `fr` | Français (fr) ou anglais (en) pour la date, la météo et les messages. |

### Exemple YAML complet

Remplacer le chemin et la clé d’accès avant le démarrage. La clé ci-dessous est un simple exemple à remplacer.

```yaml
photo_dir: /media/DIAPORAMA
access_key: REPLACE_WITH_YOUR_RANDOM_KEY
display_seconds: 15
fade_seconds: 2
refresh_seconds: 300
show_date_time: true
time_format: "24h"
date_time_size: medium
crop_to_fill: true
enable_zoom: true
enable_tilt: true
zoom_percent: 12
pan_horizontal_percent: 10
pan_vertical_percent: 10
show_weather: false
weather_city: ""
weather_country: ""
weather_unit: celsius
weather_refresh_minutes: 30
weather_show_location: false
weather_show_description: false
language: fr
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

Le bouton **Ouvrir l’interface utilisateur Web** utilise Ingress et l’authentification Home Assistant (port interne 8099 non publié sur l’hôte), avec un panneau latéral facultatif réservé aux administrateurs. L’accès direct sur 8098 exige toujours la clé. Cet accès HTTP n’est pas chiffré : le réserver à un réseau local de confiance. Ne jamais exposer le port 8098 sur Internet, publier l’URL ou enregistrer de véritables identifiants dans Git. Le stockage média est monté en lecture seule ; PhotoFlow ne modifie ni ne supprime les photos. Si l’accès direct est inutile, le port hôte peut rester non publié dans les paramètres réseau de l’application lorsque cette possibilité existe.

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

## Licence et crédits

PhotoFlow est distribué sous [licence MIT](LICENSE). Les données météo et géographiques conservent leurs propres licences et conditions d’utilisation. PhotoFlow est un projet communautaire indépendant, sans affiliation avec Google, Samsung, Fully Kiosk ou Home Assistant. Le mode ambiant de Google TV constitue uniquement une inspiration visuelle.

Consulter l’[historique des versions](photoflow/CHANGELOG.md). Pour signaler un problème, utiliser l’onglet Issues du dépôt et indiquer la version, l’architecture et les journaux utiles en masquant les clés et informations personnelles.

## Nouveautés de la 1.3.7

Huit catégories de configuration, cinq positions d’affichage, journal des actualisations et température HTTP locale avec conditions météo facultatives. Voir [la procédure et les exemples YAML génériques](examples/README.md) et [la documentation complète](photoflow/DOCS.md). Aucun jeton API Home Assistant ni requête météo externe directe en mode HTTP local.

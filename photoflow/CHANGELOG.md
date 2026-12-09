# Changelog / Historique

## 1.3.7

- Organize native configuration into eight consecutive categories using numbered bilingual labels. Keep all existing option keys, defaults and validation unchanged. No runtime or automation changes. Categories are labels, not collapsible panels.
- Réorganisation de la configuration native en huit catégories consécutives avec libellés bilingues numérotés. Clés, valeurs par défaut et validation inchangées. Aucun changement du serveur, de l’affichage ou des automatisations. Catégories sous forme de libellés, non de panneaux repliables.

## 1.3.6

- Optional English logging of validated HTTP readings, display conversions, clears and ignored weather conditions. Always log receiver errors and one warning per expired reading, without logging credentials or raw payloads. Existing HA automations unchanged.
- Journal anglais facultatif des données HTTP validées, conversions, effacements et conditions ignorées. Erreurs et expirations (une fois par valeur) toujours journalisées, sans clé ni corps brut. Automatisations HA inchangées.

## 1.3.5

- Add a local HTTP temperature source with a separate authenticated receive key, decimal temperature, optional HA weather state and independent cache expiry. No direct external requests or Open-Meteo attribution in local mode. Include two HA example packages and bilingual setup instructions. Preserve all 1.3.4 features and default Open-Meteo behavior.
- Ajout de la température HTTP locale avec clé de réception distincte, décimales, état météo HA facultatif et expiration indépendante. Aucune requête externe directe ni attribution Open-Meteo en mode local. Deux paquets HA et documentation bilingue. Fonctionnalités 1.3.4 et comportement Open-Meteo par défaut conservés.

## 1.3.4

- Add five configurable overlay positions: top left, top right, bottom left (default and original), bottom right and center. Adjust the dark gradient and alignment, including weather-only mode. Existing size and time format settings remain unchanged.
- Ajout de cinq positions pour le bloc heure, date et météo : haut gauche, haut droite, bas gauche (position d’origine et par défaut), bas droite et centre. Dégradé et alignement adaptés, y compris pour la météo seule. Tailles et formats horaires inchangés.

## 1.3.3

- Add configurable photo library refresh summaries in English (`disabled`, `changes_only` by default, `always`). Report total photos and added/removed paths, including simultaneous changes. Reuse existing scans, retain the last successful snapshot on errors, and keep startup/error logging enabled. Update bilingual configuration labels and documentation.
- Ajout des résumés d’actualisation en anglais (`disabled`, `changes_only` par défaut, `always`). Nombre total de photos, ajouts et suppressions, y compris simultanés. Réutilisation des parcours existants, conservation du dernier état valide en cas d’erreur et maintien des journaux de démarrage et d’erreur. Documentation et libellés bilingues actualisés.

## 1.3.2

- Add a configurable 12-hour or 24-hour clock. Defaults to 24h for compatibility; ignored when the clock is hidden. Uses the displaying device’s local time and requires no network requests. Update English and French configuration labels and documentation.
- Ajout du format horaire 12 h ou 24 h, avec 24h par défaut pour conserver le comportement précédent. Réglage ignoré si l’horloge est masquée. Heure locale de l’appareil, sans requête réseau. Documentation et libellés français/anglais actualisés.

## 1.3.1

- Add three date/time and weather overlay sizes: small (75%), medium (unchanged) and big (140%). The option is effective only when date/time is enabled; weather-only mode keeps medium size. Existing settings remain compatible.
- Ajout de trois tailles d’affichage : small (75 %), medium (inchangé) et big (140 %). Le réglage agit uniquement si la date et l’heure sont activées ; la météo seule garde la taille medium. Configuration précédente compatible.

## 1.3.0

- Optional Open-Meteo weather with city/postal code and country, day/night icons, units and optional text. No external weather or geocoding requests when disabled. Shared server cache and stale-data handling. French/English date and weather.
- Météo Open-Meteo facultative avec ville/code postal et pays, icônes jour/nuit, unités et texte optionnel. Aucune requête météo ou géographique si désactivée. Cache partagé et gestion des données périmées. Date et météo en français/anglais.
- Publication package: bilingual documentation, repository manifest and translated configuration labels. Application runtime unchanged from 1.3.0.
- Dossier de publication : documentation bilingue, manifeste du dépôt et traduction des paramètres. Code applicatif 1.3.0 inchangé.

## 1.2.1

- Authenticated Ingress Web UI, optional admin sidebar and English logs.
- Interface Web via Ingress, panneau administrateur facultatif et journaux en anglais.

## 1.2.0

- Rename Diaporama NAS to PhotoFlow; optional date/time overlay and personal access key.
- Nouveau nom PhotoFlow ; date/heure facultatives et clé personnelle.

## 1.1.2

- Configurable zoom and horizontal/vertical pan amplitudes.
- Amplitudes du zoom et des panoramiques configurables.

## 1.1.1

- Pan instead of rotation. / Déplacements panoramiques sans rotation.

## 1.1.0

- Edge-to-edge crop and optional motion. / Recadrage plein écran et animations facultatives.

## 1.0.0

- Local slideshow, paired portraits, date/time and automatic refresh.
- Diaporama local, portraits par deux, heure/date et actualisation automatique.

# PhotoFlow 1.3.7 — Home Assistant / HTTP local

## Français

1. Installer/mettre à jour le dossier `photoflow` dans Home Assistant. Conserver la clé du diaporama et les réglages existants.
2. Dans PhotoFlow : `show_weather: true`, `weather_source: local_http`, `local_temperature_key`: une nouvelle clé aléatoire de 16 à 128 caractères (lettres, chiffres, tirets, underscores), distincte de `access_key`. Laisser `local_expiry_minutes: 15`. Pour les conditions météo, activer `local_show_conditions`. `weather_show_description` permet d'afficher le texte en plus de l'icône. Enregistrer et redémarrer PhotoFlow.
3. Dans `configuration.yaml`, activer les packages si nécessaire, sans dupliquer la section `homeassistant:` :

```yaml
homeassistant:
  packages: !include_dir_named packages
```

4. Copier `photoflow_temperature.yaml` dans `/config/packages/`. Remplacer toutes les occurrences de `sensor.example_temperature` par votre propre capteur de température. Le paquet facultatif `photoflow_conditions.yaml` est à copier seulement pour utiliser les conditions météo. Remplacer toutes les occurrences de `weather.example` par l'entité de votre intégration météo. `sun.sun` est facultatif pour adapter les icônes jour/nuit ; les états `sunny` et `clear-night` restent explicites.
5. Ajouter les deux valeurs de `secrets.example.yaml` à `/config/secrets.yaml` ; remplacer l'IP et la clé (garder le préfixe `Bearer `). Vérifier la configuration de Home Assistant, redémarrer et recharger le diaporama.
6. Les deux automatisations envoient les valeurs au démarrage, aux changements d'état et toutes les 5 minutes. Si l'entité est indisponible, la valeur correspondante est effacée sans toucher à l'autre. Sans réception, chaque valeur expire séparément. La température de l'entité météo n'est jamais utilisée.

Sans packages : copier les sections `rest_command:` dans `configuration.yaml` (fusionner sous une seule clé) et chaque automatisation individuellement dans l'éditeur YAML, sans `automation:` ni le tiret initial.

## English

Enable `show_weather` and select `weather_source: local_http`. Set a separate random `local_temperature_key` (16–128 ASCII letters/digits/underscore/hyphen) and restart PhotoFlow. Enable `local_show_conditions` only when desired. Set `weather_show_description` to show weather text. Enable HA packages as above, copy the temperature package and optionally the conditions package into `/config/packages/`, replace `sensor.example_temperature` and `weather.example` with your own HA entities. Merge the two example secrets into `/config/secrets.yaml`, replace host and key, keep the Bearer prefix, validate HA config and restart HA. Reload the slideshow. The HA weather entity contributes its state only, never its temperature. Independent updates, independent expiration. Unavailable data clears its respective reading. Optional `sun.sun` supplies day/night.

## HTTP

POST `http://HOME_ASSISTANT_IP:8098/api/temperature` with `Content-Type: application/json` and `Authorization: Bearer YOUR_LOCAL_KEY`.

```json
{"temperature": 4.2, "unit": "°C"}
```

```json
{"condition": "partlycloudy", "is_day": true}
```

Both can also be sent together. Omitted fields leave the corresponding value and timestamp unchanged; explicit `null` clears that value. Accepted condition values are HA's standard states (see YAML). Temperature accepts Celsius or Fahrenheit and is converted to the configured display unit. Invalid requests return HTTP 400, incorrect key 401, disabled receiver 404. Last readings are kept in RAM and lost on restart. The browser polls PhotoFlow every 10 seconds in local mode. No HA access token, no direct Open-Meteo or geocoding traffic, and no Open-Meteo branding in local mode. Your HA weather integration may itself use the internet; respect its data attribution requirements. HTTP is not encrypted: use only on a trusted LAN, never forward port 8098 to the public internet. The receive key is not a HA or slideshow credential.

## Diagnostic / Troubleshooting

Set `local_http_logging: true` in PhotoFlow, save and restart the app. Run the existing HA automations manually and open the PhotoFlow Log tab. No HA YAML changes are required when upgrading from 1.3.5. The received validated values, any conversion and cleared/ignored values are logged; authentication, invalid request and expiry warnings remain enabled when success logging is off. Browser GET polling is not logged. No credentials or raw request bodies are logged.

FR : activer `local_http_logging: true`, enregistrer et redémarrer PhotoFlow. Exécuter manuellement les automatisations existantes et consulter l’onglet Journal du module. Aucun changement de YAML HA depuis la 1.3.5. Si aucune réception ni erreur ne paraît, vérifier la trace HA, l’adresse, le port et la connectivité. Les erreurs HTTP 401 indiquent une clé incorrecte ou le préfixe Bearer manquant ; 400 un contenu invalide ; 404 le mode local désactivé (ou une URL incorrecte).

```text
[INFO] Local HTTP temperature received: 4.2 °C (display: 4.2 °C)
[INFO] Local HTTP weather received: rainy (is_day=false; display: night)
[WARNING] Local HTTP authentication failed (HTTP 401)
[WARNING] Local temperature data expired
```

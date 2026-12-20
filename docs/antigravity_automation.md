# Automatisation Cloud avec Google Antigravity

Ce guide explique comment exécuter **Automated Quran and Hadith Bot** de façon autonome via les automatisations cloud (`/automation`) de Google Antigravity, sur une VM Linux fraîche à chaque déclenchement.

---

## 1. Pourquoi 1 seule étape au lieu de Prepare / Publish ?

Sur Windows ([`scripts/setup_task_scheduler.ps1`](../scripts/setup_task_scheduler.ps1)), la planification est découpée en **2 tâches** sur la même machine :
1. **`FacebookQuranHadithPrepare`** (`LeadMinutes = 15`) : pré-génère les Reels/Stories HyperFrames dans le staging local.
2. **`FacebookQuranHadithPublisher`** (`08:00`, `13:30`, `20:15`) : publie le média déjà préparé à l'heure exacte.

Dans les **automatisations cloud Antigravity**, **chaque exécution démarre dans une nouvelle VM vierge** : le staging local produit par un job `Prepare` ne serait pas conservé pour le job `Publish`.

Le script [`scripts/run_cloud_automation.sh`](../scripts/run_cloud_automation.sh) fusionne donc le tout en **1 seule étape** :
1. Vérifie les variables d'environnement requises (`FB_PAGE_ID`, `FB_ACCESS_TOKEN`) hors `--dry-run` (sans jamais afficher leurs valeurs).
2. Synchronise l'historique depuis `origin/main` (`git fetch` + `git pull --ff-only` si le dépôt est propre).
3. Lance `./scripts/run_local.sh --no-prepared` (génération + publication immédiate).
4. En cas de succès en mode réel, commite et pousse **uniquement** `state/published_history.json` (`vMAJOR.MINOR.PATCH chore(state): record automated post <id>`) sur `origin/main` via une chaîne d'authentification **non mutante** (sans jamais appeler `gh auth setup-git` ni modifier `.git/config`) :
   1. `GH_STATE_TOKEN` (s'il est défini, via un script `GIT_ASKPASS` éphémère) ;
   2. Authentification Git ambiante (connecteur Antigravity, helper déjà configuré, `extraheader` ou clé SSH) ;
   3. `GITHUB_TOKEN`, puis `GH_TOKEN` (dédupliqués, via `GIT_ASKPASS` éphémère) ;
   4. `gh` CLI (`!gh auth git-credential` injecté uniquement sur la commande `git push`).
   - En cas de rejet `non-fast-forward`, le script tente **une seule** reprise après `git pull --rebase origin main` (jamais sur HTTP 401/403).
   - Si tous les push Git échouent en HTTP 401/403 et qu'un token est présent, un repli tente de fusionner et mettre à jour `state/published_history.json` via l'API **GitHub Contents** (sans jamais écraser les IDs existants).
   - **Filet de sécurité fail-open :** au début de chaque exécution réelle, la réconciliation Facebook relit les posts/Reels récents via Graph API pour éviter les doublons même si la synchronisation Git précédente a échoué.

Les dépendances système et Python (`ffmpeg`, `hyperframes`, `requirements.txt`) sont installées automatiquement à chaque démarrage grâce à `.agents/environment.json`.

### Options du script

```bash
./scripts/run_cloud_automation.sh [options]
  --dry-run        Génère localement sans publier ni pousser l'état
  --type <TYPE>    Force le type : quran, hadith, dua, rabbana_dua, seerah, calendar, misconception
  --no-push        Désactive le commit/push automatique de state/published_history.json
  -h, --help       Affiche l'aide
```

### Codes de sortie

| Code | Signification | Action requise |
| --- | --- | --- |
| `0` | Exécution réussie (`--dry-run`, `--no-push`, ou publication + état synchronisé) | Aucune. |
| `1` | Échec avant ou pendant la publication (aucun post confirmé en ligne) | Corriger la cause et relancer si nécessaire. |
| `2` | **Publication Facebook réussie**, mais synchronisation de `state/published_history.json` échouée | **NE PAS relancer `./scripts/run_cloud_automation.sh`** (le post est déjà en ligne). Vérifier les diagnostics assainis / `GH_STATE_TOKEN` ; la réconciliation Facebook protégera le prochain run. |

---

## 2. Credentials du Projet (Variables vs Network Secrets)

Dans les paramètres du projet Antigravity (**Credentials**), configurez :

| Variable | Type recommandé | Requis | Usage / `allowed-hosts` |
| --- | --- | --- | --- |
| `FB_PAGE_ID` | **Environment Variable** | Oui | ID de la page Facebook (utilisé dans le chemin d'URL Graph API `v25.0`) |
| `FB_ACCESS_TOKEN` | **Network Secret** (`http_secret`) | Oui | Token d'accès Page (`Authorization: Bearer`). `allowed-hosts` : `graph.facebook.com,graph-video.facebook.com,rupload.facebook.com` |
| `GEMINI_API_KEY` | **Network Secret** / Variable | Optionnel | TTS arabe Gemini pour les Reels Hadith / Dua / Seerah (`src/sources/tts_client.py`). Alias accepté : `GOOGLE_API_KEY`. |
| `GEMINI_BACKUP_API_KEYS` | **Network Secret** / Variable | Optionnel | Clés Gemini de secours séparées par des virgules en cas de quota/erreur. |
| `GH_STATE_TOKEN` | **Network Secret** / Variable | Optionnel (recommandé) | Fine-grained PAT limité au dépôt `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith` avec la permission **`Contents: Read and write`** pour persister `state/published_history.json`. Si le repli via l'API GitHub Contents est utilisé, `api.github.com` doit être autorisé. |

> **Hôtes Graph API vérifiés dans `src/facebook_client.py` :**
> - `graph.facebook.com` (photos, feed, stories, `video_reels` start/finish)
> - `graph-video.facebook.com` (upload vidéo standard `/{page_id}/videos`)
> - `rupload.facebook.com` (transfert binaire des Reels et Video Stories)

> **GitHub :** Le dépôt `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith` doit rester attaché au projet avec accès en écriture sur `main` afin que le script puisse persister `state/published_history.json` entre deux VMs (ou fournir `GH_STATE_TOKEN` avec `Contents: Read and write`).

---

## 3. Prompts `/automation` prêts à copier

### Choix 1 — Horaires exacts de `setup_task_scheduler.ps1` (3 automatisations, ~5 min d'avance pour le rendu)

Créez **3 automatisations distinctes** pour publier au plus près de `08:00`, `13:30` et `20:15` (heure du Maroc, `Africa/Casablanca`) :

**1. Matin (~08:00)** — cron : `CRON_TZ=Africa/Casablanca 55 7 * * *`

```text
/automation Schedule: CRON_TZ=Africa/Casablanca 55 7 * * *
Run the morning Facebook publication from the repository root:
./scripts/run_cloud_automation.sh
Do not modify any code files and never print secret values.
Report the exit code, published post ID (or skip reason), and whether state/published_history.json was pushed to origin/main.
If exit code is 2, do NOT re-run because the post is already live on Facebook.
```

**2. Midi (~13:30)** — cron : `CRON_TZ=Africa/Casablanca 25 13 * * *`

```text
/automation Schedule: CRON_TZ=Africa/Casablanca 25 13 * * *
Run the midday Facebook publication from the repository root:
./scripts/run_cloud_automation.sh
Do not modify any code files and never print secret values.
Report the exit code, published post ID (or skip reason), and whether state/published_history.json was pushed to origin/main.
If exit code is 2, do NOT re-run because the post is already live on Facebook.
```

**3. Soir (~20:15)** — cron : `CRON_TZ=Africa/Casablanca 10 20 * * *`

```text
/automation Schedule: CRON_TZ=Africa/Casablanca 10 20 * * *
Run the evening Facebook publication from the repository root:
./scripts/run_cloud_automation.sh
Do not modify any code files and never print secret values.
Report the exit code, published post ID (or skip reason), and whether state/published_history.json was pushed to origin/main.
If exit code is 2, do NOT re-run because the post is already live on Facebook.
```

### Choix 2 — Une seule automatisation (horaires alignés)

Si vous préférez gérer une seule automatisation centralisée :

- **À l'heure pile (`08:00`, `13:00`, `20:00`)** : `CRON_TZ=Africa/Casablanca 0 8,13,20 * * *`
- **Ou avec 5 min d'avance (`07:55`, `12:55`, `19:55`)** : `CRON_TZ=Africa/Casablanca 55 7,12,19 * * *`

```text
/automation Schedule: CRON_TZ=Africa/Casablanca 0 8,13,20 * * *
Run the scheduled Facebook publication from the repository root:
./scripts/run_cloud_automation.sh
Do not modify any code files and never print secret values.
Report the exit code, published post ID (or skip reason), and whether state/published_history.json was pushed to origin/main.
If exit code is 2, do NOT re-run because the post is already live on Facebook.
```

*(Pour déclencher avec 5 minutes d'avance, remplacez `0 8,13,20 * * *` par `55 7,12,19 * * *`.)*

---

## 4. Modèle recommandé & activation

1. **Modèle recommandé :** dans l'onglet **Automations**, sélectionnez **`Flash`** ou **`Flash Lite`**. La tâche consiste uniquement à exécuter `./scripts/run_cloud_automation.sh` et à résumer le résultat, ce qui réduit le coût et le temps de démarrage.
2. **Activer depuis l'état `Paused` :** toute nouvelle automatisation peut être créée en état **`Paused`**. Ouvrez le tableau de bord **Automations**, vérifiez le cron (`CRON_TZ=Africa/Casablanca`) et les credentials attachés, puis cliquez sur **Activate / Resume** pour passer l'automatisation en état actif.
3. **Test recommandé avant activation :** lancez une première exécution de vérification avec `./scripts/run_cloud_automation.sh --dry-run` (aucune publication Facebook, aucun push Git).

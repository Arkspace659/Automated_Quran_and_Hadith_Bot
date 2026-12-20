# Guide Interface Google Antigravity — Configurer les publications automatiques

Ce guide pas-à-pas vous montre exactement où cliquer et quoi coller dans l'interface **Google Antigravity** pour programmer vos publications Facebook quotidiennes (**Matin ~08:00**, **Midi ~13:30**, **Soir ~20:15**, fuseau horaire `Africa/Casablanca`), même lorsque votre ordinateur est éteint.

---

## Vue d'ensemble & prérequis

Avant de commencer, vérifiez ces 2 points dans votre projet Antigravity :

1. **Dépôt GitHub connecté** : `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith` doit être attaché au projet dans **Paramètres du projet → Ressources**, avec l'extension **GitHub** connectée (accès en écriture sur la branche `main` pour enregistrer `state/published_history.json` après chaque publication), ou via le secret optionnel `GH_STATE_TOKEN` (`Contents: Read and write`).
2. **Fichiers déjà synchronisés sur `origin/main`** :
   - [`.agents/environment.json`](../.agents/environment.json) — installe automatiquement `ffmpeg`, `hyperframes` et `requirements.txt` (y compris `faster-whisper`) à chaque nouvelle VM cloud.
   - [`scripts/run_cloud_automation.sh`](../scripts/run_cloud_automation.sh) — vérifie les secrets, synchronise l'historique Git, génère et publie le contenu, puis pousse `state/published_history.json` sur `origin/main` via une chaîne d'authentification non mutante (avec repli via l'API GitHub Contents et code de sortie `2` si la publication a réussi mais que la sync d'état échoue).

> [!NOTE]
> Chaque exécution d'automatisation cloud démarre dans une **VM Linux vierge**. C'est pourquoi la préparation et la publication (séparées sur Windows dans [`scripts/setup_task_scheduler.ps1`](../scripts/setup_task_scheduler.ps1)) sont fusionnées en **1 seule commande** (`./scripts/run_cloud_automation.sh`), déclenchée **5 minutes avant** l'heure cible pour laisser le temps au rendu.

---

## Étape 1 — Configurer les identifiants (Credentials) du projet

Ouvrez **Paramètres du projet → Environnement / Credentials** (ou la section **Secrets réseau et Variables d'environnement** de votre projet) et ajoutez les entrées suivantes :

| Nom de la variable | Type dans l'interface | Requis | Configuration / Hôtes autorisés |
| --- | --- | --- | --- |
| `FB_PAGE_ID` | **Variable d'environnement** | Oui | ID numérique de votre page Facebook (`Daily Guidance • هداية يومية`). |
| `FB_ACCESS_TOKEN` | **Secret réseau** (`http_secret`) | Oui | Jeton d'accès de la page. `allowed-hosts` : `graph.facebook.com,graph-video.facebook.com,rupload.facebook.com` |
| `GEMINI_API_KEY` | **Secret réseau** ou Variable d'environnement | Optionnel | Nécessaire pour la narration vocale **Gemini TTS** des Reels *Hadith*, *Dua*, *Rabbana Dua* et *Seerah*. *(Alias accepté : `GOOGLE_API_KEY`)* |
| `GEMINI_BACKUP_API_KEYS` | **Secret réseau** ou Variable d'environnement | Optionnel | Clés Gemini de secours séparées par des virgules en cas de `ServerError` ou de quota dépassé. |
| `GH_STATE_TOKEN` | **Secret réseau** ou Variable d'environnement | Optionnel (recommandé) | Fine-grained PAT restreint à `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith` avec **`Contents: Read and write`** pour synchroniser `state/published_history.json` (évite tout blocage HTTP 403 si le connecteur GitHub est en lecture seule ; le repli API nécessite l'accès à `api.github.com`). |

> [!CAUTION]
> Ne mettez **jamais** vos tokens ou clés API directement dans un fichier du dépôt GitHub, dans `.agents/environment.json`, ni dans le texte du prompt d'automatisation.

---

## Étape 2 — Créer les 3 automatisations dans l'onglet `Automations`

Dans l'interface Google Antigravity :

1. Dans la **barre latérale gauche**, cliquez sur **`Automations`**.
2. Cliquez sur **`New Automation`** (ou **`Create with Prompt`** si vous passez par le formulaire guidé).
3. Sélectionnez le **projet** contenant `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith`.
4. Répétez l'opération pour créer les **3 créneaux quotidiens** ci-dessous (reproduisant [`scripts/setup_task_scheduler.ps1`](../scripts/setup_task_scheduler.ps1) avec 5 min d'avance pour le rendu) :

| Nom suggéré | Expression Cron (`Africa/Casablanca`) | Heure de déclenchement | Publication visée |
| --- | --- | --- | --- |
| `Daily Guidance — Matin` | `CRON_TZ=Africa/Casablanca 55 7 * * *` | `07:55` | `~08:00` |
| `Daily Guidance — Midi` | `CRON_TZ=Africa/Casablanca 25 13 * * *` | `13:25` | `~13:30` |
| `Daily Guidance — Soir` | `CRON_TZ=Africa/Casablanca 10 20 * * *` | `20:10` | `~20:15` |

5. **Modèle recommandé** : dans le sélecteur de modèle de l'automatisation, choisissez **`Flash`** ou **`Flash Lite`** (amplement suffisant pour exécuter le script et résumer le résultat, tout en économisant votre quota).
6. **Prompt à coller** (identique dans les 3 automatisations) :

```text
Run ./scripts/run_cloud_automation.sh from /home/antigravity/Arkspace659/automated_facebook_page_that_upload_verses_and_hadith. Do not modify any code files and never print secret values. Report the exit code, published post ID, media format, and whether state/published_history.json was pushed to origin/main. If exit code is 2, do NOT re-run because the post is already live on Facebook.
```

### Variante — 1 seule automatisation (horaires alignés)

Si vous préférez n'avoir qu'**une seule automatisation** à gérer au lieu de trois, alignez les minutes :

- **À l'heure pile (`08:00`, `13:00`, `20:00`)** : `CRON_TZ=Africa/Casablanca 0 8,13,20 * * *`
- **Ou 5 minutes avant (`07:55`, `12:55`, `19:55`)** : `CRON_TZ=Africa/Casablanca 55 7,12,19 * * *`

Utilisez exactement le même prompt que ci-dessus.

### Variante de test sans publication réelle (`--dry-run`)

Pour vérifier qu'une automatisation démarre correctement **sans publier sur Facebook ni pousser sur GitHub**, utilisez temporairement cette commande dans le prompt :

```text
Run ./scripts/run_cloud_automation.sh --dry-run from /home/antigravity/Arkspace659/automated_facebook_page_that_upload_verses_and_hadith. Do not modify any code files and never print secret values. Report the exit code, generated post ID, and media format.
```

*(Une fois le test réussi, retirez `--dry-run` pour passer en publication réelle.)*

---

## Étape 3 — Activer les automatisations et tester avec `Run Now`

Par sécurité, toute nouvelle automatisation démarre en état **`Paused`** :

1. Dans l'onglet **`Automations`**, repérez vos 3 automatisations (`Matin`, `Midi`, `Soir`).
2. Vérifiez pour chacune :
   - Le **fuseau horaire** (`CRON_TZ=Africa/Casablanca`) et les heures (`55 7`, `25 13`, `10 20`).
   - Le **projet** rattaché (`automated_facebook_page_that_upload_verses_and_hadith`).
   - Les **permissions** accordées (lancement de `./scripts/run_cloud_automation.sh`, lecture/écriture Git pour `state/published_history.json`, accès réseau vers Facebook et les APIs de contenu).
   - Le **modèle** (`Flash` ou `Flash Lite`).
3. Cliquez sur **`Activate`** / **`Resume`** (ou activez l'interrupteur) pour passer chaque automatisation de **`Paused`** à **`Active`**.
4. Lancez un test immédiat en cliquant sur **`Run Now`** sur l'une d'elles.
5. Vérifiez le résultat dans la conversation générée dans la barre latérale :
   - Code de sortie : **`0`** (succès complet ; si **`2`**, la publication est **déjà en ligne sur Facebook** mais la synchronisation Git a échoué — **ne pas relancer**)
   - ID publié (ex. `quran:...`, `hadith:...`, `misconception:...`)
   - Format : `photo`, `carousel` ou `reel`
   - Confirmation que **`state/published_history.json`** a bien été poussé sur `origin/main`

> [!TIP]
> Si une exécution automatique est bloquée sur une demande de permission lors du premier **`Run Now`**, ouvrez la conversation créée par l'automatisation pour approuver la permission ciblée ou ajustez les permissions dans les paramètres de l'automatisation.

---

## Étape 4 — Suivi & dépannage rapide

| Symptôme | Cause probable | Solution dans l'interface |
| --- | --- | --- |
| `FB_PAGE_ID` ou `FB_ACCESS_TOKEN` manquant | Credential non attaché au projet | **Paramètres du projet → Credentials** : vérifiez la présence et les noms exacts des variables. |
| Erreur Graph API `code=190` | Jeton Facebook expiré ou révoqué | Générez un nouveau token de Page longue durée et mettez à jour `FB_ACCESS_TOKEN` dans les **Credentials** du projet (avec `allowed-hosts` : `graph.facebook.com,graph-video.facebook.com,rupload.facebook.com`). |
| Un Reel *Hadith / Dua / Seerah* retombe en `photo` | `GEMINI_API_KEY` absent ou erreur `ServerError` | Ajoutez/mettez à jour `GEMINI_API_KEY` (et éventuellement `GEMINI_BACKUP_API_KEYS`) dans les **Credentials** du projet. *(Les Reels Coran utilisent la récitation authentique Al-Minshawi et ne nécessitent pas Gemini TTS.)* |
| `state/published_history.json` non poussé / Code de sortie `2` (HTTP 403) | Droits GitHub en lecture seule, helper/header incompatible, ou plugin déconnecté | **Le post est déjà en ligne — NE PAS relancer `./scripts/run_cloud_automation.sh`.** Consultez le diagnostic assaini (`PUBLISH_STATUS=succeeded`, sources tentées, drapeaux booléens, `permissions.push`), puis configurez `GH_STATE_TOKEN` (`Contents: Read and write` sur `Arkspace659/automated_facebook_page_that_upload_verses_and_hadith`) ou vérifiez les droits du connecteur **GitHub**. Au prochain run réel, la réconciliation Facebook (fail-open) relira les posts/Reels récents pour éviter les doublons. |
| Délai d'exécution de plusieurs minutes | VM vierge + installation + rendu Reel 9:16 + `faster-whisper` | Comportement normal (d'où le déclenchement 5 min avant l'heure cible : `07:55`, `13:25`, `20:10`). |
| L'automatisation ne se déclenche pas | Toujours en état `Paused` ou mauvais fuseau | Dans **`Automations`**, vérifiez que l'état est **`Active`** et que le cron commence bien par `CRON_TZ=Africa/Casablanca`. |

---

## Références associées

- Guide technique & architecture : [`docs/antigravity_automation.md`](antigravity_automation.md)
- Script cloud principal : [`scripts/run_cloud_automation.sh`](../scripts/run_cloud_automation.sh)
- Script local Linux : [`scripts/run_local.sh`](../scripts/run_local.sh)
- Configuration d'environnement automatique : [`.agents/environment.json`](../.agents/environment.json)
- Ancienne planification Windows (référence des horaires) : [`scripts/setup_task_scheduler.ps1`](../scripts/setup_task_scheduler.ps1)

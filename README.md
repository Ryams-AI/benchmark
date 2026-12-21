# BENCHMARK — one-page AI model benchmark, live

Une **page web unique, statique et sans backend** qui compare 29 modèles IA de 7 labos sur :

- **la qualité** : scores LiveBench 2.0 (0–100) sur 7 suites, avec un score global pondéré ;
- **le coût réel** : coût API estimé par tâche réussie (et non le prix au token), pondéré par les mêmes poids de suites que le score global ;
- **la génération média** : Elo des Arènes Artificial Analysis (avec intervalle de confiance à 95 %) pour 4 modèles d'image et 2 modèles vidéo, avec leur rang AA ;
- **un conseiller de projet** : le visiteur décrit son projet (en français, en anglais ou en arabe), répond à deux questions, et obtient le modèle le plus adapté à son besoin et à son budget.

La page est disponible en **français, anglais et arabe** (avec mise en page de droite à gauche pour l'arabe) : un sélecteur `FR / EN / AR` dans l'en-tête, dans le menu mobile et dans le conseiller change toute l'interface. Le choix est mémorisé dans le navigateur (`localStorage`) et, dans le conseiller, la langue du texte saisi est détectée automatiquement.

Les amis consultent et manipulent la page (filtres, graphique, kill zone, classements, fiches modèles, conseiller) sans compte ni installation. Une fois hébergée, la page **se met à jour toute seule** dès que les scores LiveBench ou les Elo des Arènes changent : le workflow planifié reconstruit les données, redéploie, et les pages déjà ouvertes remplacent leurs données **sans rechargement**.

![Aperçu de BENCHMARK](preview.png)

![Aperçu du conseiller de projet](preview-advisor.png)

## Lancer la page

Aucune installation, aucun build :

```text
Ouvrir index.html dans un navigateur
```

Pour un rendu identique à la version en ligne, servir le dossier avec n'importe quel serveur statique :

```bash
# Python 3
python -m http.server 8080
# puis ouvrir http://localhost:8080
```

> En `file://`, la synchronisation live est désactivée (il n'y a pas de serveur à interroger). Elle s'active automatiquement dès que la page est servie en `http://` ou `https://`.

## Ce que contient la page

| Section | Contenu |
|---|---|
| **Insights** | Graphique `Qualité vs coût` (échelle log), frontière de valeur, *kill zone* au clic, classement des coûts, 4 cartes « meilleurs choix ». |
| **Advisor** | Le visiteur décrit son projet, précise sa priorité (rapport qualité/prix, qualité, coût, open weights) et son volume mensuel ; la page recommande le modèle adapté, une alternative, un modèle complémentaire et un budget API estimé. FR / EN / AR. |
| **Media** | Onglets Image / Vidéo : Elo vs coût, frontière, classement, modèle dominant. |
| **Models** | Les 29 modèles par labo (5 maximum par labo), recherche, filtres, fiche détaillée au clic. |
| **Methodology** | Poids des 7 suites, formule du coût par tâche réussie, sources, dates et licence. |

### Interactions

- Changer d'onglet **Quality view** (All domains, Long agentic, Research, Reasoning, Coding, Browser, Data analysis, Design) recalcule le graphique, la frontière, le classement et les cartes.
- Cliquer un point (ou une ligne, ou une carte) épingle le modèle et affiche sa **kill zone** : tout ce qui coûte plus cher et rapporte moins.
- Le sélecteur « Highlight a model… » centre le choix sur un modèle.
- Les pastilles de la légende affichent/masquent un labo ; le filtre `All / Open weights / Proprietary` filtre les LLM.
- Dans **Models**, cliquer une puce ouvre la fiche du modèle : prix, contexte, licence, 8 lignes LiveBench, lien source et bouton « Show on chart ».
- Le sélecteur de langue **FR / EN / AR** traduit toute la page (y compris les fiches modèles, les graphiques et le conseiller). En arabe, l'interface passe en RTL (`dir="rtl"`), les graphiques et les nombres restent lisibles de gauche à droite. La langue est détectée depuis le navigateur au premier chargement, puis mémorisée via `localStorage` (`benchmark-lang`).
- Utilisable au clavier (points focusables, `Entrée`/`Espace` pour sélectionner, `Échap` pour fermer une fiche).

### Advisor — « Quel modèle pour mon projet ? »

Le conseiller est **100 % côté navigateur** : aucune donnée n'est envoyée à un serveur, aucun appel à une API d'IA n'est nécessaire.

1. Le visiteur écrit son projet en une phrase (français, anglais ou arabe), ou clique sur un exemple. Les mots-clés (dans les trois langues) sont analysés localement pour détecter le besoin principal : vidéo, image, code, automatisation/agents, données, recherche, présentation, navigateur, raisonnement ou rédaction. Si plusieurs pistes se croisent (ex. « site e-commerce avec des vidéos »), la page demande le livrable principal. Si le texte saisi est dans une autre langue que l'interface, la page bascule automatiquement dans cette langue.
2. Deux questions affinent la réponse : la **priorité** (meilleur rapport qualité/prix, qualité maximale, coût le plus bas, open weights uniquement) et le **volume mensuel** (tâches, images ou minutes de vidéo).
3. La recommandation est calculée à partir des mêmes données que les graphiques :
   - pour les LLM, score LiveBench pondéré selon le profil du projet (les suites proches du besoin sont renforcées) et coût par tâche réussie ; sélection sur la **frontière de valeur** (point d'équilibre, meilleur score, coût le plus bas ou meilleur open weights) ;
   - pour l'image et la vidéo, Elo des Arènes et prix API ; même logique de frontière ;
   - le budget mensuel est estimé à partir du volume indiqué (par exemple 10 min de vidéo × 6,26 $/min ≈ 62,60 $/mois pour Gemini Omni 1.2 Flash) ;
   - un modèle complémentaire est proposé quand le projet mêle plusieurs besoins (ex. vidéos e-commerce → GPT-6.2 Sol pour les scripts et descriptions produits).
4. Le résultat affiche le modèle principal, une ou deux alternatives, le budget estimé et des boutons « Voir sur la page » / « Voir la fiche complète ». Les boutons `Modifier mes réponses` et `Recommencer` permettent de changer les réponses ; en cas de mise à jour live des données, une recommandation affichée est recalculée automatiquement.

Exemple : « Mon projet est la création de vidéos professionnelles pour l'e-commerce. » → en meilleur rapport qualité/prix, **Gemini Omni 1.2 Flash** (1148 ±11 Elo, 6,26 $/min, ≈ 62,60 $/mois pour 10 min) ; en qualité maximale, **HappyWan** (1197 ±14 Elo, 12 $/min) ; en complément, **GPT-6.2 Sol** pour les scripts et descriptions produits.

## Mise à jour automatique (« live »)

### Principe

```text
LiveBench 2.0 (table.csv, cost.csv)  ─┐
                                      ├─► scripts/build_data.py ─► data.js / data.json / version.json
Artificial Analysis Arenas (image, video) ─┘          │
                                                        ├─ si dataHash change : commit + redéploiement
                                                        ▼
                         page ouverte : check version.json toutes les 30 s
                         → si dataHash différent : fetch data.json → hot-swap sans reload
```

1. **Toutes les 15 minutes**, GitHub Actions exécute `.github/workflows/live.yml` :
   - `python scripts/build_data.py` récupère la dernière release LiveBench 2.0, les Elo/prix des Arènes image et vidéo, recalcule les scores et coûts ;
   - le script calcule un **`dataHash`** stable (scores, coûts, Elo, prix liste du catalogue, release) et l'écrit dans `data.json`, `data.js` et `version.json`.
2. S'il y a un changement, le workflow **commit** les fichiers de données puis **déploie** le site sur GitHub Pages. Sans changement, rien n'est commité ni redéployé.
3. Une page déjà ouverte interroge **`version.json` toutes les 30 secondes** (et immédiatement quand l'onglet redevient visible ou que le réseau revient). Si le `dataHash` diffère, elle charge `data.json` et **remplace les données en place** : graphiques, classements, cartes, annuaire et compteurs sont recalculés ; les filtres, le labo masqué, l'onglet média et le modèle sélectionné sont conservés quand c'est encore pertinent. Un toast « Live update applied » (traduit dans la langue active) confirme la mise à jour.
4. Si l'onglet était fermé, il chargera de toute façon la dernière version au prochain chargement.

### Ce qui est automatique… et ce qui ne l'est pas

| Donnée | Mise à jour |
|---|---|
| Scores et coûts par tâche LiveBench 2.0 | **Automatique** (dernière release LiveBench, toutes les 15 min) |
| Elo image / vidéo, prix API et mois de sortie des 6 modèles média | **Automatique** depuis les pages des Arènes Artificial Analysis ; si une page est indisponible, le build réutilise les dernières valeurs Arena en cache (`scripts/cache/arena_latest.json`), puis le catalogue en dernier recours |
| Modèles `PENDING` → classés | **Automatique** dès que LiveBench publie leurs résultats |
| Prix listes des LLM (par 1M de tokens) | **Catalogue versionné** dans `scripts/catalog.py` (vérifiés le 2026-12-19). À revérifier et mettre à jour manuellement lors d'une revue de prix ; un commit du catalogue déclenche la même mise à jour live |
| `generatedAt` seul | Ne change pas le `dataHash` : une page ouverte ne se met pas à jour pour un simple horodatage |

**Délai typique** : de quelques minutes à ~15–20 min après un changement de score (délai d'exécution du cron GitHub Actions + déploiement CDN). GitHub peut retarder les crons aux heures de pointe. Pour réduire l'intervalle, remplacer `"*/15 * * * *"` par `"*/5 * * * *"` dans `.github/workflows/live.yml` (GitHub autorise 5 minutes minimum).

### Forcer une vérification manuelle

- Côté GitHub : onglet **Actions → Live data + deploy → Run workflow**.
- Côté navigateur : dans la console, `BENCHMARK_LIVE.checkNow()` renvoie une promesse (`true` si de nouvelles données ont été appliquées).

## Données et méthodologie

### Qualité LLM — LiveBench 2.0

Source : [LiveBench 2.0](https://livebench.ai/), release **2026-12-16**, données publiées sous licence **CC BY 4.0**.
Les 7 suites sont : Long Agentic, Reasoning, Coding, Browser, Data Analysis, Research et Design.

Le score « All domains » est la moyenne pondérée de LiveBench :
Long Agentic ×2 ; Coding ×1,5 ; Design ×1,5 ; Reasoning, Browser, Data Analysis, Research ×1.
Un score manquant n'est jamais remplacé par 0 : le modèle est simplement absent du graphique et du classement.

Tous les modèles viennent de la même release et du même harnais LiveBench (`20261216`). LiveBench précise que ses scores ne sont comparables qu'au sein d'un même harnais, d'une même image sandbox et d'un même jeu de tâches ; les jeux de tâches sont privés pour limiter la contamination, et les tâches de recherche interrogent le web en direct. Un écart d'un ou deux points n'est donc pas significatif.

### Coût par tâche réussie

Source : fichier `cost.csv` de LiveBench 2.0 (dépense estimée à partir des tokens mesurés et des prix listes enregistrés par LiveBench).

```text
coût par tâche réussie = coût par tâche ÷ score (en %)
coût global par tâche = Σ(poids de la suite × coût par tâche de la suite) ÷ Σ(poids)
                       (mêmes poids que le score global : Long Agentic ×2,
                        Coding et Design ×1,5, les autres ×1)
```

**Pourquoi ce choix ?** Additionner brutalement les coûts de toutes les questions donnerait un coût global dominé par les suites à nombreuses questions peu chères (raisonnement, analyse de données) et sous-pondérerait les tâches agentiques longues, alors que celles-ci comptent double dans le score global. Pondérer le coût avec les mêmes poids que le score — comme le fait Artificial Analysis pour son « cost per task » — rend la comparaison qualité/prix cohérente. Les vues par domaine utilisent le coût de la suite sélectionnée.

Le coût suit l'usage réel des tokens : un modèle qui raisonne plus longtemps ou répond plus verbeusement coûte plus cher, même à prix au token égal. Il inclut entrée, sortie, raisonnement et cache. Les prix des fiches modèles sont les prix listes officiels actuels par million de tokens (prix « peak » pour DeepSeek ; le off-peak est 50 % moins cher). Les coûts du graphique utilisent les prix de tokens capturés par LiveBench (API du fournisseur, ou médiane des API hébergées pour certains modèles open weights), qui peuvent légèrement différer des prix listes de l'annuaire. Les modèles open weights utilisent les prix des API hébergées, pas le coût d'un GPU auto-hébergé.

### Média — Artificial Analysis Arenas

- **Image** : [AA-Image-T2I v2.1](https://artificialanalysis.ai/image/leaderboard/text-to-image) (Elo issu de votes humains en aveugle, intervalle de confiance à 95 %), prix API pour 1 000 images en 1024×1024. La ligne GPT Image 2.6 Sunburst correspond au mode qualité « max » d'OpenAI Images (prompts précédés d'une consigne d'image carrée).
- **Vidéo** : [AA-Video-T2V v2.1](https://artificialanalysis.ai/video/leaderboard/text-to-video) (Elo texte-vers-vidéo avec audio, intervalle de confiance à 95 %), prix API par minute aux réglages évalués (1080p si disponible).

La page ne suit qu'une **sélection partielle** des classements Artificial Analysis (4 modèles image, 2 modèles vidéo) ; chaque modèle affiche son rang AA et son intervalle de confiance `±`. L'interface précise « parmi les modèles suivis » et signale lorsque deux intervalles de confiance se chevauchent (écart non significatif). Les modèles média ne sont pas mélangés avec les scores LLM.

### Périmètre des 29 modèles

| Labo | Modèles | Total |
|---|---|---:|
| Anthropic | Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 | 4 |
| OpenAI | GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna, GPT Image 2.6 Sunburst | 5 |
| Google | Gemini 4 Carbon, Gemini 4 Neon, Gemini Helium, Nano Banana 3, Gemini Omni 1.2 Flash | 5 |
| DeepSeek | DeepSeek V4.1 Flash 1214, DeepSeek V4 Pro 0813 | 2 |
| Moonshot | Kimi K3.1 Pro, Kimi K3.1 Pro Highspeed, Kimi K3 | 3 |
| Qwen | Qwen4 Max, Qwen3.8 Flash, Qwen4 35B A3B, Qwen-Image-3.0-Pro, HappyWan | 5 |
| NVIDIA | Nemotron 3.5 Super VL, Nemotron 3 Ultra 550B A55B, Nemotron 3.5 Lightning, Nemotron 3 Nano Omni, Cosmos3 Super | 5 |

État au dernier build :

- **16 LLM notés** sur LiveBench 2.0 (présents dans le graphique et les classements) ;
- **7 LLM en attente** d'une publication LiveBench 2.0 (listés dans l'annuaire, exclus des classements) : DeepSeek V4 Pro 0813, Kimi K3.1 Pro Highspeed, Kimi K3, Qwen3.8 Flash, Nemotron 3 Ultra 550B A55B, Nemotron 3.5 Lightning 30B A3B, Nemotron 3 Nano Omni 30B A3B ;
- **6 modèles média** (4 image, 2 vidéo).

Aucun score n'est inventé : un modèle sans résultat publié est marqué `PENDING`.

## Structure du projet

```text
index.html                    page unique (structure sémantique + <dialog> pour les fiches)
styles.css                    design responsive (desktop, tablette, mobile) + styles RTL arabe
i18n.js                       traductions FR / EN / AR (interface, catégories, rôles et notes des modèles)
app.js                        filtres, graphiques SVG, frontière, kill zone, annuaire, fiches, conseiller, langues, live sync
data.js                       données générées, chargées au premier rendu (window.BENCHMARK_DATA)
data.json                     même contenu, lu par la page lors d'une mise à jour live
version.json                  petit fichier de contrôle : dataHash, date, release, compteurs
preview.png                   capture d'écran de la page finale
preview-advisor.png           capture d'écran du conseiller de projet (exemple vidéos e-commerce)
scripts/catalog.py            catalogue des modèles, rôles, prix LLM, liens, instantané média
scripts/build_data.py         LiveBench + Arènes → scores, coûts, hash → data.js / data.json / version.json
scripts/cache/                fichiers LiveBench bruts (table.csv, cost.csv, categories.json) + arena_latest.json
.github/workflows/live.yml    cron 15 min : refresh → commit si changement → deploy GitHub Pages
_headers                      en-têtes de sécurité/cache (Cloudflare Pages / Netlify)
.nojekyll                     pour GitHub Pages
```

## Mettre à jour les données à la main

Prérequis : Python 3.10+ (aucune dépendance externe).

```bash
python scripts/build_data.py              # LiveBench + Arènes + hash + version.json
python scripts/build_data.py --no-media   # LiveBench seulement (garde l'instantané média)
python scripts/build_data.py --offline    # aucun appel réseau : LiveBench en cache + catalogue média
```

Le script :

1. détecte la dernière release LiveBench 2.0 publiée ;
2. télécharge `table.csv`, `cost.csv`, `categories.json` et les met en cache dans `scripts/cache/` ;
3. calcule les scores, le score global pondéré et les coûts par tâche / par tâche réussie ;
4. récupère les Elo, prix et mois de sortie des modèles média sur les deux pages Artificial Analysis (avec repli sur le cache Arena puis sur `scripts/catalog.py` si indisponible) ;
5. fusionne le tout avec `scripts/catalog.py` ;
6. vérifie les invariants (29 modèles, unicité des identifiants, 5 modèles maximum par labo, coûts > 0) ;
7. calcule `dataHash` et réécrit `data.js`, `data.json` et `version.json`.

### Ajouter un modèle, changer un prix LLM ou un média

1. Modifier `scripts/catalog.py` (prix vérifiés sur les pages officielles ; mettre à jour `PRICING_VERIFIED`).
2. Pour un LLM : renseigner `lb_id` avec l'identifiant exact LiveBench (ex. `claude-opus-5.5`) s'il existe ; sinon laisser `None` → le modèle sera `PENDING`.
3. Pour un média : renseigner `aa_name` avec le nom exact de la ligne Artificial Analysis ; le script rafraîchira Elo, prix et date de sortie aux builds suivants.
4. Lancer `python scripts/build_data.py`.
5. Vérifier `data.json`, `version.json` et recharger la page.

## Déployer et partager un lien

### Option A (recommandée) — GitHub Pages + live automatique, 0 secret

Le dépôt doit être **public** (GitHub Pages gratuit sur offre GitHub Free) et son dossier peut rester tel quel : il n'y a ni build ni dépendance.

1. Créer un dépôt GitHub public (par exemple `benchmark`) et pousser le dossier :

   ```bash
   git init -b main
   git add .
   git commit -m "Initial BENCHMARK page"
   git remote add origin https://github.com/<ton-pseudo>/benchmark.git
   git push -u origin main
   ```

2. Sur GitHub : **Settings → Pages → Build and deployment → Source = GitHub Actions**.
3. Onglet **Actions** : vérifier que « Live data + deploy » est activé, puis lancer **Run workflow** une première fois. Si le premier run déclenché par le push a échoué avant l'activation de Pages, ce nouveau run passera.
4. Une fois le workflow vert, le lien est :
   `https://<ton-pseudo>.github.io/benchmark/`
5. C'est tout : le cron `*/15 * * * *` relance le build, committe les changements de scores et redéploie. Les pages ouvertes se mettent à jour toutes les 30 s.

Le workflow a besoin des permissions `contents: write`, `pages: write` et `id-token: write` (déjà déclarées dans `live.yml`). Aucun secret ni clé API n'est nécessaire. Si le dépôt est privé, GitHub Pages nécessite une offre payante ; dans ce cas, utilise l'option B.

> GitHub peut retarder les tâches planifiées aux heures de pointe. Pour un dépôt sans activité humaine pendant 60 jours, GitHub peut aussi désactiver le cron (un commit ou une exécution manuelle le réactive).

### Option B — Cloudflare Pages ou Vercel (lien `*.pages.dev` / `*.vercel.app`)

Cloudflare Pages donne un lien plus court et ne limite pas le cron à 15 min, mais demande un compte supplémentaire.

1. Importer le dépôt sur Cloudflare Pages (ou Vercel).
2. Réglages : framework `None`, commande de build **vide**, répertoire de sortie `/` (racine).
3. Déployer : le lien ressemble à `https://<nom-du-projet>.pages.dev` ou `https://<projet>.vercel.app`.
4. Pour le live automatique : garder le workflow `.github/workflows/live.yml` (il committe les données quand elles changent ; le push du bot déclenche le redéploiement Cloudflare/Vercel). Si GitHub Pages n'est pas activé, supprimer les quatre dernières étapes `Configure GitHub Pages` → `Deploy to GitHub Pages` du workflow pour qu'il ne tente pas de déployer sur Pages.
5. Le fichier `_headers` ajoute des en-têtes de sécurité et `Cache-Control: no-store` sur `version.json` / `data.json` (Cloudflare Pages uniquement).

### Nom de domaine personnalisé (payant, optionnel)

- Un **vrai domaine** (`benchmark-models.com`, `benchmark-ai.fr`, etc.) coûte de l'ordre de **10–15 €/an** chez un registrar (Cloudflare Registrar, Porkbun, OVH, Namecheap…). Les `.ai` sont nettement plus chers.
- L'hébergement statique reste gratuit et HTTPS est inclus.
- Tu peux commencer avec le lien gratuit, puis ajouter le domaine plus tard dans **Custom domains** de GitHub Pages / Cloudflare Pages / Vercel : l'ancien lien peut rediriger vers le nouveau, sans reconstruire la page.
- L'achat du domaine se fait par toi-même chez le registrar.

## Confidentialité et limites

- Aucun compte, aucun cookie, aucun tracker, aucun backend : tout le calcul et les interactions se font dans le navigateur. La langue choisie est stockée uniquement dans le `localStorage` du visiteur.
- Les seules requêtes automatiques sont `version.json` (toutes les 30 s) et, si le hash change, `data.json` — sur le même domaine que la page. Les liens externes ne s'ouvrent que sur clic.
- 7 LLM ne sont pas encore classés faute de résultats LiveBench 2.0 publiés.
- Les prix listes des LLM sont mis à jour manuellement dans `scripts/catalog.py` ; les scores LiveBench et les données média sont rafraîchis automatiquement.
- BENCHMARK est un projet indépendant, non affilié aux fournisseurs de modèles ni à LiveBench ou Artificial Analysis.

## Sources et attribution

- **LiveBench 2.0** — [livebench.ai](https://livebench.ai/), résultats publiés sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Release utilisée : 2026-12-16.
- **Artificial Analysis** — [Image Arena](https://artificialanalysis.ai/image/leaderboard/text-to-image) (AA-Image-T2I v2.1) et [Video Arena](https://artificialanalysis.ai/video/leaderboard/text-to-video) (AA-Video-T2V v2.1).
- **Prix et spécifications LLM** — pages officielles Anthropic, OpenAI, Google, DeepSeek, Moonshot/Kimi, Alibaba Cloud (Qwen) et NVIDIA (prix hébergeurs médians via Artificial Analysis), vérifiées le 2026-12-19.

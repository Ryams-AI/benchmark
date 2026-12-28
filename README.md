# BENCHMARK v2.2 — 4 categories of AI models & creative tools, live

Une **page web unique, statique et sans backend** qui compare **51 modèles et outils** répartis dans **4 catégories**, avec en plus des **sections par métier** (« Je suis… »), un catalogue d’**applications grand public** (prix mensuels, limites gratuites, pays et cartes), un **comparateur 2–3 outils**, des **exemples réels** et un bloc **« What changed this week »** :

| Catégorie | Ce qui est comparé | Qualité | Coût affiché | Modèles suivis |
|---|---|---|---|---|
| **Texte & raisonnement** | LLM — raisonnement, recherche, analyse de données, documents/design | Score pondéré LiveBench 2.0 (0–100) | Coût API par tâche réussie | 18 LLM classés (7 en attente) |
| **Code & agents** | LLM — code, agents de longue durée, navigateur | Score pondéré LiveBench 2.0 (0–100) | Coût API par tâche réussie | 18 LLM classés (7 en attente) |
| **Création d’images** | Outils texte-vers-image | Elo Artificial Analysis AA-Image-T2I v2.1 (± IC 95 %) | Prix liste API pour 1 000 images (1024×1024) | 14 outils image |
| **Création de vidéos** | Outils texte-vers-vidéo avec audio | Elo Artificial Analysis AA-Video-T2V v2.1 (± IC 95 %) | Prix liste API par minute (réglages évalués, 1080p si disponible) | 12 outils vidéo |

La page est **bilingue FR / EN / AR** (RTL pour l’arabe), **100 % côté navigateur**, et **se met à jour toute seule** toutes les 15 minutes via GitHub Actions + hot-swap `data.json` toutes les 30 secondes — sans rechargement.

![Aperçu de BENCHMARK v2](preview.png)

![Aperçu du conseiller de projet](preview-advisor.png)

## Lancer la page

Aucune installation, aucun build :

```text
Ouvrir index.html dans un navigateur
```

Pour un rendu identique à la version en ligne :

```bash
python -m http.server 8080
# puis ouvrir http://localhost:8080
```

> En `file://`, la synchronisation live est désactivée. Elle s’active automatiquement en `http://` ou `https://`.

## Ce que contient la page

| Section | Contenu |
|---|---|
| **Benchmark** | Sélecteur des 4 catégories, graphique `Qualité vs coût` (échelle log), frontière de valeur, *kill zone* au clic, classement par coût, 4 cartes « meilleurs choix » (meilleur global, meilleur rapport qualité/prix, meilleur open weights, meilleur budget), filtres `Tous / Open weights / Propriétaire` et légende par fournisseur. En tête : **What changed this week** (nouveaux modèles de la fenêtre de 14 jours + baisses de prix/promos). |
| **For you (« Je suis… »)** | 7 profils métier (e-commerce, marketing & créateurs, étudiants & enseignants, développeurs, designers, bureaux & comptabilité, traducteurs) ; pour chacun : besoins, **3 picks — best, best value, free** (avec offre et prix de l’app), **2 prompts prêts à copier** et un **exemple réel** du même prompt (image générée pour la page). |
| **Apps & prices** | 12 applications grand public (ChatGPT, Claude, Google AI, Canva, CapCut, Pika, Gemini Notebook/NotebookLM, DeepL, Ideogram, Runway, Midjourney, ElevenLabs) avec **prix mensuels des abonnements**, **limites gratuites**, notes de vigilance, et sélecteur **« Can I use it in my country? »** (12 pays, disponibilité, cartes/moyens de paiement globaux et locaux, prix local DZ pour Google AI). |
| **Compare** | Comparateur **2 ou 3 outils** côte à côte : catégorie, qualité (scores LiveBench ou Elo ± IC), coût, prix liste, accès (open weights/contexte ou date), « idéal pour » et sources. |
| **Advisor** | Le visiteur décrit son projet (français, anglais ou arabe) ; la page détecte le besoin, pose deux questions (priorité + volume) et recommande le modèle adapté, une alternative, un modèle complémentaire et un budget mensuel. |
| **Models & tools** | Annuaire des 51 modèles/outils par fournisseur, recherche, filtres par catégorie (`Texte & raisonnement`, `Code & agents`, `Création d’images`, `Création de vidéos`, `Open weights`) et fiches détaillées : prix, contexte, scores v2, détail LiveBench, Elo ± IC, rang AA, réglages, sources certifiées. |
| **Sources** | Les **20 liens sources vérifiés** (classements, méthodologies, articles, pages officielles de tarifs/modèles) avec lien, éditeur, date de vérification, statut HTTP 200 et usage. |
| **Methodology** | Poids des catégories, formule du coût, intervalles de confiance, limites de comparabilité, dates et synchronisation live. |

### Les 4 catégories en détail

- **Texte & raisonnement** = moyenne pondérée LiveBench 2.0 : raisonnement ×2, recherche ×1,5, analyse de données ×1,5, design ×1.
- **Code & agents** = moyenne pondérée LiveBench 2.0 : code ×2, agents longue durée ×2, navigateur ×1,5.
- **Création d’images** = Elo AA-Image-T2I v2.1 (votes humains en aveugle par paires) + prix API liste pour 1 000 images en 1024×1024.
- **Création de vidéos** = Elo AA-Video-T2V v2.1 (vidéo avec audio) + prix API liste par minute aux réglages évalués (1080p si disponible).

### Nouveautés v2.1 — apps grand public, profils, exemples, comparateur

- **Profil « Je suis… »** : les picks `best`, `best value` et `free` sont des apps ou suites du catalogue grand public (catalogue `APPS` dans `scripts/catalog.py`), distincts des classements API des 51 modèles. Les prompts sont fournis en FR / EN / AR et copiables en un clic.
- **Apps & prix** : les prix sont ceux des pages officielles des éditeurs (vérifiés le 28 décembre 2026), pas les prix API. Exemples : ChatGPT Free 0 $ / Go 5 $ / Plus 20 $ / Pro dès 100 $ par mois ; Claude Free / Pro 20 $ (17 $ en annuel) / Max 100 $ / Ultra 200 $ ; Google AI Plus / Pro / Ultra (675 / 2 700 / 13 500 DZD par mois en Algérie) ; Canva Pro dès 6,50 $ en annuel ; CapCut Pro 11 $ ; Pika Starter 10 $ ; DeepL Individual 7,49 € en annuel ; ElevenLabs Starter 5–6 $ ; Ideogram à l’acte dès 10 $ ou Plus 24 $ de crédits/mois ; Runway Standard 12–15 $ ; Midjourney Basic 10 $ ; Pika Creator 35 $ / Fancy 95 $. Deux apps n’ont pas d’offre gratuite : Ideogram et Midjourney.
- **Pays et paiement** : le sélecteur couvre 12 pays (France, Maroc, Algérie, Tunisie, États-Unis, Canada, Royaume-Uni, Allemagne, Espagne, Arabie saoudite, Émirats arabes unis, Égypte). La disponibilité et les moyens de paiement sont fondés sur les listes pays et pages d’aide des éditeurs (OpenAI, Anthropic, Canva, Google, etc.) ; les options locales connues sont signalées (Fawry en Égypte et Klarna en France/Espagne pour Canva, SEPA en France/Allemagne/Espagne pour DeepL, Sofort en Allemagne pour Canva). La vérification finale reste celle du paiement.
- **Comparateur 2–3 outils** : sélection dans les 51 modèles/outils (18 LLM classés + 7 en attente + 14 image + 12 vidéo) ; colonnes alignées sur les mêmes lignes, avec la métrique propre à chaque type (score 0–100 et coût par tâche réussie pour les LLM ; Elo ± IC et prix image/minute pour les médias).
- **Exemples réels** : 7 prompts (un par profil), chacun illustré par une image réellement générée pour cette page avec **Sana** via la démo gratuite **Pollinations** (seed 42, 1:1, WebP 960 px, filigrane Pollinations visible). Les images sont dans `examples/` et servent aussi de base aux outils cités dans les profils. La génération via les API payantes du catalogue n’était pas disponible dans cet environnement (crédits/quota épuisés) ; ces exemples sont donc des sorties réelles d’un moteur de démo ouvert, pas des sorties des endpoints commerciaux classés.
- **What changed this week** : fenêtre de 14 jours au 28 décembre 2026 (nouveaux modèles : Claude Opus 5.6, Claude Sonnet 5.6, Muse Video 2 720p, Muse Image 2, Dreamina Seedance 2.6, PixVerse V7) + LiveBench 20261216 et promos/prix (lancement Claude 5.6, Pika, ElevenLabs, Canva, Runway). Les données sont recalculées par `scripts/build_data.py` (`weekly`).
- Le total passe à **51 modèles/outils** (25 LLM dont 18 classés + 7 en attente, 14 outils image, 12 outils vidéo), **4 catégories** et **20 sources vérifiées** ; la formule de coût, les libellés « Lien vérifié », « / tâche réussie », « 1 modèle » et les notes Claude 5.5 / 5.6 (les deux générations restent affichées et distinguées) sont inchangés.

### Mise à jour v2.2 — 28 décembre 2026 : Claude Opus 5.6 et Claude Sonnet 5.6

- **Nouveaux modèles inclus** : Claude Opus 5.6 (`claude-opus-5-6`, 4 $/20 $ par MTok, 1M de contexte, 128K de sortie) et Claude Sonnet 5.6 (`claude-sonnet-5-6`, 2 $/10 $ par MTok, 1M de contexte, 128K de sortie), lancés le **21 décembre 2026** (prix et fiches vérifiés sur les pages officielles Anthropic le 28 décembre 2026). Les deux sont évalués dans LiveBench 2.0 release **2026-12-16** et remplacent Opus 5.5 / Sonnet 5.5 comme modèles courants ; Opus 5.5, Sonnet 5.5 et Haiku 5.5 restent dans l’annuaire pour comparaison.
- **Impact sur le classement** : Claude Opus 5.6 prend la **1re place des deux catégories LLM** — Texte & raisonnement **89,2** (devant Gemini 4 Carbon 88,4 et Gemini 4 Neon 88,4) et Code & agents **87,8** (devant GPT-6.3 Astra 85,6). Sonnet 5.6 obtient 84,4 en Texte & raisonnement et 82,2 en Code & agents, pour 2/10 $ par MTok.
- **What changed this week** est recalé au 28 décembre 2026 (fenêtre 14 jours : 15–28 décembre) et inclut le lancement Claude 5.6 en tête des nouveautés.
- Les 20 liens sources ont été revérifiés le **2026-12-28** (HTTP 200) ; `META.version` passe à **2.2.0** ; le hash de données devient `a501072ab5a35ab4` (recalculé par le workflow si nécessaire).

### Interactions

- Changer de **catégorie** recalcule instantanément le graphique, la frontière, le classement, les cartes et la légende des fournisseurs concernés.
- Cliquer un point (ou une ligne, ou une carte) épingle le modèle et affiche sa **kill zone** : tout ce qui coûte plus cher et rapporte moins.
- Le sélecteur « Mettre un modèle en évidence… » centre le choix sur un modèle.
- Les pastilles de la légende affichent/masquent un fournisseur ; le filtre `Tous / Open weights / Propriétaire` s’applique à la catégorie active.
- Dans **Models & tools**, cliquer une puce ouvre la fiche : pour un LLM, scores des 2 catégories + détail des 7 suites LiveBench ; pour un outil image/vidéo, Elo ± IC 95 %, rang AA, prix, réglage et note méthodologique.
- Dans une fiche, le bouton « Voir sur le graphique » bascule sur la bonne catégorie et sélectionne le modèle.
- Sélecteur de langue **FR / EN / AR** unique dans l’en-tête (et dans le menu mobile sur petit écran) ; en arabe l’interface passe en RTL et les graphiques restent lisibles de gauche à droite.
- Utilisable au clavier (points focusables, `Entrée`/`Espace`, `Échap` pour fermer une fiche).

### Advisor — « Quel modèle pour mon projet ? »

Le conseiller est **100 % côté navigateur** : aucune donnée n’est envoyée à un serveur.

1. Le visiteur écrit son projet en une phrase (français, anglais ou arabe) ou clique sur un exemple. Les mots-clés sont analysés localement : vidéo, image, code, automatisation/agents, données, recherche, présentation, navigateur, raisonnement ou rédaction. Si plusieurs pistes se croisent, la page demande le livrable principal.
2. Deux questions affinent la réponse : **priorité** (meilleur rapport qualité/prix, qualité maximale, coût le plus bas, open weights uniquement) et **volume mensuel** (tâches, images ou minutes de vidéo).
3. La recommandation utilise les données v2 :
   - LLM : score LiveBench pondéré selon le profil et coût par tâche réussie ; sélection sur la frontière de valeur ;
   - image/vidéo : Elo des Arènes et prix API ; sélection sur la frontière parmi les **14 outils image** et **12 outils vidéo** suivis ;
   - budget mensuel estimé à partir du volume ;
   - modèle complémentaire quand le projet mêle plusieurs besoins (ex. vidéos e-commerce → GPT-6.2 Sol pour les scripts et descriptions produits).

Exemples avec les données du 28 décembre 2026 :

- **« Mon projet est la création de vidéos professionnelles pour l’e-commerce. »**
  - Meilleur rapport qualité/prix : **Muse Video 2 (720p)** — 1262 ±13 Elo, 4,80 $/min, ≈ 48 $/mois pour 10 min (≈ 67 % moins cher que Kling 4.5 Preview).
  - Qualité maximale : **Kling 4.5 Preview** — 1269 ±15 Elo, 14,76 $/min.
  - Open weights uniquement : **MiniMax H3 (768p)** — 1162 ±11 Elo, 4,80 $/min.
  - Complément : **GPT-6.2 Sol** pour les scripts, descriptions produits et annonces.
- **« Je cherche à créer des visuels et des images produits pour ma boutique en ligne. »**
  - Meilleur rapport qualité/prix : **Muse Image 2** — 1186 ±15 Elo, 10 $/1 000 images, ≈ 1 $/mois pour 100 images.
  - Qualité maximale : **GPT Image 2.6 Sunburst** — 1265 ±13 Elo, 210,72 $/1 000 images.
  - Open weights : **Ming-Image-0.2-Design** — 1094 ±12 Elo, 14,97 $/1 000 images.

## Les 20 sources (liens vérifiés)

Les 20 liens ci-dessous ont répondu **HTTP 200** le **2026-12-28** (vérification de disponibilité du lien, pas une certification du contenu) ; ils sont listés dans la section **Sources** de la page et dans `data.json` (`sources`).

| # | Source | Éditeur | Usage |
|---|---|---|---|
| S01 | [LiveBench 2.0 Leaderboard](https://livebench.ai/) | LiveBench | Scores et coûts mesurés par tâche des LLM |
| S02 | [LiveBench — GitHub](https://github.com/LiveBench/LiveBench) | LiveBench | Harnais, catégories, comparabilité |
| S03 | [LiveBench paper (arXiv:2406.19314)](https://arxiv.org/abs/2406.19314) | arXiv / LiveBench | Conception du benchmark |
| S04 | [Artificial Analysis Methodology](https://artificialanalysis.ai/methodology) | Artificial Analysis | Coût par tâche, Elo, IC, prix |
| S05 | [AA-Image-T2I v2.1 Leaderboard](https://artificialanalysis.ai/image/leaderboard/text-to-image) | Artificial Analysis | Elo image, IC 95 %, rangs, prix / 1 000 images |
| S06 | [AA-Video-T2V v2.1 Leaderboard](https://artificialanalysis.ai/video/leaderboard/text-to-video) | Artificial Analysis | Elo vidéo avec audio, IC 95 %, rangs, prix / minute |
| S07 | [AA-Video-I2V v2.1 Leaderboard](https://artificialanalysis.ai/video/leaderboard/image-to-video) | Artificial Analysis | Contrôle croisé image-vers-vidéo |
| S08 | [Artificial Analysis LLM Leaderboard](https://artificialanalysis.ai/leaderboards/models) | Artificial Analysis | Contrôle croisé prix / contexte / intelligence LLM |
| S09 | [Does Style Matter?](https://news.lmarena.ai/style-control/) | Arena Intelligence | Biais de style/longueur des votes humains |
| S10 | [OpenAI API Pricing](https://platform.openai.com/docs/pricing) | OpenAI | Tarifs GPT-6.x et GPT Image 2.6 |
| S11 | [OpenAI API Models](https://platform.openai.com/docs/models) | OpenAI | Familles GPT-6 / GPT Image |
| S12 | [Google Gemini API Pricing](https://ai.google.dev/gemini-api/docs/pricing) | Google AI Studio | Tarifs Gemini 4, Nano Banana, Gemini Omni |
| S13 | [Google Gemini API Models](https://ai.google.dev/gemini-api/docs/models) | Google AI Studio | Fiches Gemini 4, Nano Banana, Gemini Omni |
| S14 | [Anthropic Claude Pricing](https://platform.claude.com/docs/en/about-claude/pricing) | Anthropic | Tarifs Claude Fable / Opus / Sonnet / Haiku |
| S15 | [DeepSeek Models & Pricing](https://api-docs.deepseek.com/quick_start/pricing) | DeepSeek | Tarifs V4.1 Flash 1214 / V4 Pro (pointe et hors pointe) |
| S16 | [Alibaba Cloud Model Studio](https://www.alibabacloud.com/help/en/model-studio/models) | Alibaba Cloud | Catalogue Qwen4, Qwen-Image, HappyWan, Wan |
| S17 | [Kimi API Platform Pricing](https://platform.kimi.ai/docs/pricing/chat) | Moonshot AI | Tarifs Kimi K3.1 Pro / K3 |
| S18 | [NVIDIA NIM Models](https://build.nvidia.com/models) | NVIDIA | Catalogue Nemotron / Cosmos |
| S19 | [Black Forest Labs Pricing](https://bfl.ai/pricing) | Black Forest Labs | Tarifs FLUX 3.1 Image / FLUX 3 vidéo |
| S20 | [Kling AI](https://klingai.com/) | KlingAI | Pages officielles Kling 4.5 Preview et Kling Image 4.0 |

## Données et méthodologie

### Qualité LLM — LiveBench 2.0

Source : [LiveBench 2.0](https://livebench.ai/), release **2026-12-16**, licence **CC BY 4.0**. Les 7 suites sont : Long Agentic, Reasoning, Coding, Browser, Data Analysis, Research et Design. LiveBench 2.0 (release 2026-12-16) évalue désormais les deux générations : Claude Opus 5.5 et Sonnet 5.5, mais aussi **Claude Opus 5.6** (lancé le 21 décembre 2026) et **Claude Sonnet 5.6**. Les fiches distinguent la génération courante (5.6) de la précédente (5.5), toutes deux inclues et classées ; Opus 5.6 mène les deux catégories LLM de cette page (89,2 et 87,8). Tous les LLM viennent de la même release et du même harnais ; LiveBench précise que les scores ne sont comparables qu’au sein d’un même harnais, d’une même image sandbox et d’un même jeu privé de tâches. Les tâches de recherche interrogent le web en direct : un écart d’un ou deux points n’est pas significatif. Un score manquant n’est jamais remplacé par 0 : le modèle est `PENDING` et exclu des classements.

### Coût par tâche réussie (catégories LLM)

Source : `cost.csv` de LiveBench 2.0 (dépense estimée à partir des tokens mesurés et des prix listes enregistrés par LiveBench).

```text
coût par tâche réussie = coût par tâche ÷ (score de la catégorie / 100)
                       = coût par tâche × 100 ÷ score
coût par tâche (catégorie) = Σ(poids suite × coût par tâche de la suite) ÷ Σ(poids)
```

Les poids sont ceux de la catégorie (ex. Texte & raisonnement : raisonnement 2×, recherche 1,5×, analyse de données 1,5×, design 1×), pas une moyenne brute sur les questions. Le coût suit l’usage réel des tokens : un raisonnement plus long coûte plus cher à prix au token égal. Les coûts du graphique utilisent les prix de tokens capturés par LiveBench (API du fournisseur, ou médiane des API hébergées pour certains modèles open weights), qui peuvent légèrement différer des prix listes de l’annuaire. DeepSeek : tarif de pointe affiché, hors pointe −50 %. Open weights : prix des API hébergées, pas le coût d’un GPU auto-hébergé.

### Média — Artificial Analysis Arenas

- **Image** : [AA-Image-T2I v2.1](https://artificialanalysis.ai/image/leaderboard/text-to-image) — Elo issu de votes humains en aveugle, intervalle de confiance à 95 % (`±`), rang AA, prix API liste pour 1 000 images en 1024×1024. GPT Image 2.6 Sunburst / Flare correspondent au mode qualité « max » d’OpenAI Images ; Kling Image 4.0 est évalué en 2048×2048 ; Ming-Image-0.2-Design en 2048×2048 avec thinking activé.
- **Vidéo** : [AA-Video-T2V v2.1](https://artificialanalysis.ai/video/leaderboard/text-to-video) — Elo texte-vers-vidéo avec audio, IC 95 %, rang AA, prix API liste par minute aux réglages évalués (1080p si disponible). MiniMax H3 est évalué en 768p (seules résolutions 768p / 2K disponibles) ; Runway Gen-4.5 sur les 58 % de prompts ≤ 1 000 caractères.

L’Elo des Arènes mesure la **préférence humaine**, pas l’exactitude factuelle (biais de style et de longueur documentés par Arena.ai). Les échelles Elo image et vidéo sont indépendantes et ne se comparent pas entre elles. Chaque modèle affiche son rang AA et son IC ; si deux intervalles se chevauchent, l’écart est signalé comme non significatif.

## Mise à jour automatique (« live »)

1. **Toutes les 15 minutes**, GitHub Actions exécute `.github/workflows/live.yml` : `python scripts/build_data.py` récupère la dernière release LiveBench 2.0 et les Elo / IC / rangs / prix des Arènes Artificial Analysis, recalcule les 4 catégories et le `dataHash`.
2. S’il y a un changement, le workflow committe `data.js`, `data.json`, `version.json` (et `scripts/cache/arena_latest.json`) puis redéploie GitHub Pages.
3. Une page ouverte interroge `version.json` **toutes les 30 secondes** (et au retour de l’onglet / du réseau). Si le hash diffère, elle charge `data.json` et remplace les données en place : graphiques, classements, cartes, annuaire, sources et compteurs sont recalculés ; filtres, fournisseurs masqués et modèle sélectionné sont conservés quand c’est pertinent, et le conseiller est recalculé.
4. Les prix listes LLM restent dans `scripts/catalog.py` et sont revérifiés avant chaque mise à jour ; les Elo/prix/IC/rangs média et les scores/coûts LiveBench sont rafraîchis automatiquement.

### Forcer une vérification manuelle

- GitHub : onglet **Actions → Live data + deploy → Run workflow**.
- Navigateur : dans la console, `BENCHMARK_LIVE.checkNow()` renvoie une promesse (`true` si de nouvelles données ont été appliquées).

## Structure du projet

```text
index.html                    page unique (4 catégories, conseiller, annuaire, 20 sources, méthodologie)
styles.css                    design responsive (desktop, tablette, mobile) + RTL arabe
i18n.js                       traductions FR / EN / AR (interface, catégories, rôles et notes des 51 modèles)
app.js                        graphiques SVG, frontière, kill zone, annuaire, fiches, conseiller, 4 catégories, live sync
data.js                       données générées, chargées au premier rendu (window.BENCHMARK_DATA)
data.json                     même contenu, lu lors d’une mise à jour live
version.json                  contrôle : version, dataHash, dates, compteurs
preview.png                   capture d’écran de la page (haut de page v2)
preview-advisor.png           capture d’écran du conseiller (exemple vidéos e-commerce)
scripts/catalog.py            catalogue v2.2 : 18 fournisseurs, 4 catégories, 20 sources, 25 LLM (Claude Opus/Sonnet 5.6 inclus), 14 outils image, 12 outils vidéo
scripts/build_data.py          LiveBench + Arènes → catégories, scores, coûts, hash → data.js / data.json / version.json
scripts/cache/                fichiers LiveBench bruts + arena_latest.json (Elo, IC, rangs, prix)
.github/workflows/live.yml    cron 15 min : refresh → commit si changement → deploy GitHub Pages
_headers                      en-têtes de sécurité/cache (Cloudflare Pages / Netlify)
.nojekyll                     pour GitHub Pages
```

## Mettre à jour les données à la main

Prérequis : Python 3.10+ (aucune dépendance externe).

```bash
python scripts/build_data.py              # LiveBench + Arènes + hash + version.json
python scripts/build_data.py --no-media   # LiveBench seulement (garde l’instantané média)
python scripts/build_data.py --offline    # aucun appel réseau : cache LiveBench + catalogue média
```

Ajouter un modèle ou un outil : modifier `scripts/catalog.py` (fournisseur, rôle, prix, `lb_id` pour un LLM ou `aa_name` pour un média, `ci`, `aa_rank`, `sourceIds`), puis lancer `python scripts/build_data.py`.

## Déployer et partager

- **Option A (recommandée)** : dépôt GitHub public + **Settings → Pages → Source = GitHub Actions** ; le workflow planifié rafraîchit et redéploie. Le lien est `https://<pseudo>.github.io/benchmark/`.
- **Option B** : Cloudflare Pages ou Vercel (framework `None`, commande de build vide, répertoire de sortie `/`) ; garder le workflow pour les commits de données. `_headers` ajoute `Cache-Control: no-store` sur `version.json` / `data.json`.

## Confidentialité et limites

- Aucun compte, aucun cookie, aucun tracker, aucun backend : tout le calcul se fait dans le navigateur. La langue choisie est stockée uniquement dans le `localStorage` du visiteur.
- Les seules requêtes automatiques sont `version.json` (toutes les 30 s) et, si le hash change, `data.json`, sur le même domaine. Les liens externes ne s’ouvrent que sur clic.
- 7 LLM ne sont pas encore classés faute de résultats LiveBench 2.0 publiés (DeepSeek V4 Pro 0813, Kimi K3.1 Pro Highspeed, Kimi K3, Qwen3.8 Flash, Nemotron 3 Ultra 550B A55B, Nemotron 3.5 Lightning 30B A3B, Nemotron 3 Nano Omni 30B A3B).
- La sélection média est partielle (14 outils image, 12 outils vidéo) parmi les classements Artificial Analysis complets ; les rangs AA affichés situent chaque outil dans le classement complet.
- Les prix listes LLM sont mis à jour manuellement dans `scripts/catalog.py` ; scores LiveBench, Elo, IC, rangs et prix média sont rafraîchis automatiquement.
- BENCHMARK est un projet indépendant, non affilié aux fournisseurs de modèles ni à LiveBench ou Artificial Analysis.

## Sources et attribution

- **LiveBench 2.0** — [livebench.ai](https://livebench.ai/), résultats publiés sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Release utilisée : 2026-12-16.
- **Artificial Analysis** — [Image Arena](https://artificialanalysis.ai/image/leaderboard/text-to-image) (AA-Image-T2I v2.1), [Video Arena](https://artificialanalysis.ai/video/leaderboard/text-to-video) (AA-Video-T2V v2.1) et [méthodologie](https://artificialanalysis.ai/methodology).
- **Arena Intelligence** — [Does Style Matter?](https://news.lmarena.ai/style-control/).
- **Pages officielles des fournisseurs** — OpenAI, Google, Anthropic, DeepSeek, Alibaba Cloud, Moonshot AI, NVIDIA, Black Forest Labs, KlingAI (liste complète : 20 sources ci-dessus, vérifiées le 2026-12-28).

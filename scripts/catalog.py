"""Static catalogue for the BENCHMARK v2 one-page site.

Everything curated lives here: providers, the 4 benchmark categories, the 20
certified web sources, model copy, LLM list prices and the Artificial Analysis
Arena snapshot for image and video tools. LiveBench scores/task costs and fresh
Arena values are merged in by build_data.py.
"""

PRICING_VERIFIED = "2026-12-28"
SOURCES_VERIFIED = "2026-12-28"

PROVIDERS = {
    "anthropic": {"name": "Anthropic", "color": "#D97757"},
    "openai": {"name": "OpenAI", "color": "#1F2937"},
    "google": {"name": "Google", "color": "#2F9E6B"},
    "deepseek": {"name": "DeepSeek", "color": "#2563EB"},
    "moonshot": {"name": "Moonshot", "color": "#D6409F"},
    "qwen": {"name": "Alibaba Qwen", "color": "#7C3AED"},
    "nvidia": {"name": "NVIDIA", "color": "#65A30D"},
    "meta": {"name": "Meta", "color": "#0866FF"},
    "microsoft": {"name": "Microsoft AI", "color": "#00A4EF"},
    "bfl": {"name": "Black Forest Labs", "color": "#0F172A"},
    "kling": {"name": "KlingAI", "color": "#E11D48"},
    "bytedance": {"name": "ByteDance Seed", "color": "#06B6D4"},
    "inclusion": {"name": "InclusionAI", "color": "#0D9488"},
    "ideogram": {"name": "Ideogram", "color": "#EC4899"},
    "minimax": {"name": "MiniMax", "color": "#F59E0B"},
    "pixverse": {"name": "PixVerse", "color": "#C026D3"},
    "runway": {"name": "Runway", "color": "#84CC16"},
    "pika": {"name": "Pika Art", "color": "#F472B6"},
}

# --------------------------------------------------------------------------- categories
# The v2 benchmark is organised around four categories. LLM categories are
# weighted means of LiveBench 2.0 suites; image/video categories use the
# Artificial Analysis Arenas (Elo from blind pairwise human votes).
CATEGORIES = [
    {
        "id": "text_reasoning",
        "kind": "llm",
        "label": "Text & reasoning",
        "short": "Text & reasoning",
        "topLabel": "Best in Text & reasoning",
        "weight": None,
        "weightPct": 100,
        "unit": "Weighted score",
        "description": "Reasoning, research, data analysis and document/design work, weighted from LiveBench 2.0 suites.",
        "weights": {"reasoning": 2.0, "research": 1.5, "data_analysis": 1.5, "design": 1.0},
        "qualitySource": "LiveBench 2.0",
        "costUnit": "successful task",
        "sources": ["S01", "S02", "S03", "S04", "S08"],
    },
    {
        "id": "coding_agents",
        "kind": "llm",
        "label": "Coding & agents",
        "short": "Coding & agents",
        "topLabel": "Best in Coding & agents",
        "weight": None,
        "weightPct": 100,
        "unit": "Weighted score",
        "description": "Software engineering, long-horizon agentic work and browser use, weighted from LiveBench 2.0 suites.",
        "weights": {"coding": 2.0, "long_agentic": 2.0, "browser": 1.5},
        "qualitySource": "LiveBench 2.0",
        "costUnit": "successful task",
        "sources": ["S01", "S02", "S03", "S04", "S08"],
    },
    {
        "id": "image_generation",
        "kind": "image",
        "label": "Image creation",
        "short": "Image creation",
        "topLabel": "Best in image creation",
        "weight": None,
        "weightPct": 100,
        "unit": "Elo (AA-Image-T2I v2.1)",
        "description": "Text-to-image models ranked by blind human preference Elo (95% CI) against API price per 1,000 images at 1024×1024.",
        "weights": None,
        "qualitySource": "AA-Image-T2I v2.1",
        "costUnit": "1,000 images",
        "sources": ["S04", "S05", "S09", "S10", "S12", "S19", "S20"],
    },
    {
        "id": "video_generation",
        "kind": "video",
        "label": "Video creation",
        "short": "Video creation",
        "topLabel": "Best in video creation",
        "weight": None,
        "weightPct": 100,
        "unit": "Elo (AA-Video-T2V v2.1)",
        "description": "Text-to-video with audio models ranked by blind human preference Elo (95% CI) against API price per minute at benchmarked settings.",
        "weights": None,
        "qualitySource": "AA-Video-T2V v2.1",
        "costUnit": "minute",
        "sources": ["S04", "S06", "S07", "S09", "S12", "S19", "S20"],
    },
]

LIVEBENCH_WEIGHTS = {
    "long_agentic": 2.0,
    "reasoning": 1.0,
    "coding": 1.5,
    "browser": 1.0,
    "data_analysis": 1.0,
    "research": 1.0,
    "design": 1.5,
}

# --------------------------------------------------------------------------- 20 certified sources
SOURCES = [
    {
        "id": "S01", "name": "LiveBench 2.0 Leaderboard", "publisher": "LiveBench",
        "url": "https://livebench.ai/", "type": "leaderboard", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "LiveBench 2.0 task scores and measured task costs for LLMs.",
            "fr": "Scores par tâche et coûts mesurés LiveBench 2.0 pour les LLM.",
            "ar": "درجات مهام LiveBench 2.0 وتكاليف المهام المقيسة للنماذج اللغوية.",
        },
    },
    {
        "id": "S02", "name": "LiveBench — GitHub repository (README & harness)", "publisher": "LiveBench",
        "url": "https://github.com/LiveBench/LiveBench", "type": "methodology", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Harness, categories, private task sets and score comparability rules.",
            "fr": "Harnais, catégories, jeux de tâches privés et règles de comparabilité des scores.",
            "ar": "الهيكل والفئات ومجموعات المهام الخاصة وقواعد قابلية مقارنة الدرجات.",
        },
    },
    {
        "id": "S03", "name": "LiveBench: A Challenging, Contamination-Limited LLM Benchmark (arXiv:2406.19314)", "publisher": "arXiv / LiveBench authors",
        "url": "https://arxiv.org/abs/2406.19314", "type": "paper", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Benchmark design: contamination-limited, diverse verifiable task categories.",
            "fr": "Conception du benchmark : tâches vérifiables et variées, limitées en contamination.",
            "ar": "تصميم المعيار: فئات مهام متنوعة قابلة للتحقق ومحدودة التلوث.",
        },
    },
    {
        "id": "S04", "name": "Artificial Analysis Benchmarking Methodology", "publisher": "Artificial Analysis",
        "url": "https://artificialanalysis.ai/methodology", "type": "methodology", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Cost-per-task weighting, price rules, Elo, confidence intervals and open-weights definitions.",
            "fr": "Pondération du coût par tâche, règles de prix, Elo, intervalles de confiance et définition open weights.",
            "ar": "ترجيح تكلفة المهمة وقواعد الأسعار وElo وفترات الثقة وتعريف الأوزان المفتوحة.",
        },
    },
    {
        "id": "S05", "name": "AA-Image-T2I v2.1 Leaderboard (Text to Image)", "publisher": "Artificial Analysis",
        "url": "https://artificialanalysis.ai/image/leaderboard/text-to-image", "type": "leaderboard", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Image Elo, 95% CI, ranks, release dates and API prices per 1,000 images.",
            "fr": "Elo image, IC 95 %, rangs, dates de sortie et prix API pour 1 000 images.",
            "ar": "Elo الصور وفترة ثقة 95% والترتيب وتواريخ الإصدار وأسعار API لكل 1000 صورة.",
        },
    },
    {
        "id": "S06", "name": "AA-Video-T2V v2.1 Leaderboard (Text to Video with Audio)", "publisher": "Artificial Analysis",
        "url": "https://artificialanalysis.ai/video/leaderboard/text-to-video", "type": "leaderboard", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Video-with-audio Elo, 95% CI, ranks, release dates and API prices per minute.",
            "fr": "Elo vidéo avec audio, IC 95 %, rangs, dates de sortie et prix API par minute.",
            "ar": "Elo الفيديو مع الصوت وفترة ثقة 95% والترتيب وتواريخ الإصدار وأسعار API لكل دقيقة.",
        },
    },
    {
        "id": "S07", "name": "AA-Video-I2V v2.1 Leaderboard (Image to Video)", "publisher": "Artificial Analysis",
        "url": "https://artificialanalysis.ai/video/leaderboard/image-to-video", "type": "leaderboard", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Image-to-video Elo cross-check for video tools and benchmark settings.",
            "fr": "Contrôle croisé Elo image-vers-vidéo pour les outils vidéo et les réglages d'évaluation.",
            "ar": "مقارنة مرجعية Elo لتحويل الصورة إلى فيديو وأدوات الفيديو وإعدادات التقييم.",
        },
    },
    {
        "id": "S08", "name": "Artificial Analysis LLM Leaderboard", "publisher": "Artificial Analysis",
        "url": "https://artificialanalysis.ai/leaderboards/models", "type": "leaderboard", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Independent cross-check of LLM prices, context windows and intelligence rankings.",
            "fr": "Contrôle indépendant des prix LLM, fenêtres de contexte et classements d'intelligence.",
            "ar": "تحقق مستقل من أسعار النماذج اللغوية ونوافذ السياق وترتيبات الذكاء.",
        },
    },
    {
        "id": "S09", "name": "Does Style Matter? Disentangling style and substance in Chatbot Arena", "publisher": "Arena Intelligence (LMArena)",
        "url": "https://news.lmarena.ai/style-control/", "type": "research", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Shows length/markdown bias in pairwise human votes: Elo measures preference, not factual accuracy.",
            "fr": "Montre le biais de longueur/format dans les votes humains : l'Elo mesure la préférence, pas l'exactitude.",
            "ar": "يُظهر تحيّز الطول والتنسيق في التصويت البشري: Elo يقيس التفضيل لا الدقة الواقعية.",
        },
    },
    {
        "id": "S10", "name": "OpenAI API Pricing", "publisher": "OpenAI",
        "url": "https://platform.openai.com/docs/pricing", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official GPT-6.x token prices and GPT Image 2.6 input/output prices.",
            "fr": "Prix officiels des tokens GPT-6.x et des entrées/sorties GPT Image 2.6.",
            "ar": "الأسعار الرسمية لرموز GPT-6.x ومدخلات/مخرجات GPT Image 2.6.",
        },
    },
    {
        "id": "S11", "name": "OpenAI API Models", "publisher": "OpenAI",
        "url": "https://platform.openai.com/docs/models", "type": "models", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official GPT-6 and GPT Image model families, context and capabilities.",
            "fr": "Familles officielles GPT-6 et GPT Image, contexte et capacités.",
            "ar": "العائلات الرسمية GPT-6 وGPT Image والسياق والقدرات.",
        },
    },
    {
        "id": "S12", "name": "Google Gemini API Pricing", "publisher": "Google AI Studio",
        "url": "https://ai.google.dev/gemini-api/docs/pricing", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Gemini 4, Nano Banana 3 / 2.1 and Gemini Omni 1.2 Flash prices.",
            "fr": "Prix officiels Gemini 4, Nano Banana 3 / 2.1 et Gemini Omni 1.2 Flash.",
            "ar": "الأسعار الرسمية لـGemini 4 وNano Banana 3/2.1 وGemini Omni 1.2 Flash.",
        },
    },
    {
        "id": "S13", "name": "Google Gemini API Models", "publisher": "Google AI Studio",
        "url": "https://ai.google.dev/gemini-api/docs/models", "type": "models", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Gemini 4, Nano Banana and Gemini Omni model cards.",
            "fr": "Fiches officielles des modèles Gemini 4, Nano Banana et Gemini Omni.",
            "ar": "البطاقات الرسمية لنماذج Gemini 4 وNano Banana وGemini Omni.",
        },
    },
    {
        "id": "S14", "name": "Anthropic Claude Platform Pricing", "publisher": "Anthropic",
        "url": "https://platform.claude.com/docs/en/about-claude/pricing", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Claude Fable, Opus, Sonnet and Haiku token prices.",
            "fr": "Prix officiels des tokens Claude Fable, Opus, Sonnet et Haiku.",
            "ar": "الأسعار الرسمية لرموز Claude Fable وOpus وSonnet وHaiku.",
        },
    },
    {
        "id": "S15", "name": "DeepSeek API Models & Pricing", "publisher": "DeepSeek",
        "url": "https://api-docs.deepseek.com/quick_start/pricing", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official DeepSeek V4.1 Flash 1214 and V4 Pro peak / off-peak prices.",
            "fr": "Prix officiels DeepSeek V4.1 Flash 1214 et V4 Pro, pointe et hors pointe.",
            "ar": "الأسعار الرسمية لـDeepSeek V4.1 Flash 1214 وV4 Pro في الذروة وخارجها.",
        },
    },
    {
        "id": "S16", "name": "Alibaba Cloud Model Studio — Models", "publisher": "Alibaba Cloud",
        "url": "https://www.alibabacloud.com/help/en/model-studio/models", "type": "models", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Qwen4, Qwen-Image 3.0 Pro, HappyWan and Wan model catalogue.",
            "fr": "Catalogue officiel Qwen4, Qwen-Image 3.0 Pro, HappyWan et Wan.",
            "ar": "الكتالوج الرسمي لنماذج Qwen4 وQwen-Image 3.0 Pro وHappyWan وWan.",
        },
    },
    {
        "id": "S17", "name": "Kimi API Platform — Model Pricing", "publisher": "Moonshot AI",
        "url": "https://platform.kimi.ai/docs/pricing/chat", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Kimi K3.1 Pro and K3 pricing, context and batch rules.",
            "fr": "Prix officiels Kimi K3.1 Pro et K3, contexte et règles de lot.",
            "ar": "الأسعار الرسمية لـKimi K3.1 Pro وK3 والسياق وقواعد الدفعات.",
        },
    },
    {
        "id": "S18", "name": "NVIDIA NIM — Models", "publisher": "NVIDIA",
        "url": "https://build.nvidia.com/models", "type": "models", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Nemotron and Cosmos model catalogue and hosted endpoints.",
            "fr": "Catalogue officiel Nemotron et Cosmos et points de terminaison hébergés.",
            "ar": "الكتالوج الرسمي لنماذج Nemotron وCosmos ونقاط الوصول المستضافة.",
        },
    },
    {
        "id": "S19", "name": "Black Forest Labs Pricing", "publisher": "Black Forest Labs",
        "url": "https://bfl.ai/pricing", "type": "pricing", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official FLUX 3.1 Image, FLUX 3 / 3 Max video and FLUX 3 Image Klein pricing.",
            "fr": "Prix officiels FLUX 3.1 Image, vidéo FLUX 3 / 3 Max et FLUX 3 Image Klein.",
            "ar": "الأسعار الرسمية لـFLUX 3.1 Image وفيديو FLUX 3 / 3 Max وFLUX 3 Image Klein.",
        },
    },
    {
        "id": "S20", "name": "Kling AI — Official platform", "publisher": "KlingAI",
        "url": "https://klingai.com/", "type": "models", "verifiedOn": SOURCES_VERIFIED, "status": 200,
        "use": {
            "en": "Official Kling 4.5 Preview video and Kling Image 4.0 model pages.",
            "fr": "Pages officielles Kling 4.5 Preview (vidéo) et Kling Image 4.0.",
            "ar": "الصفحات الرسمية لـKling 4.5 Preview للفيديو وKling Image 4.0.",
        },
    },
]

URLS = {
    "anthropic_models": "https://platform.claude.com/docs/en/models/overview",
    "anthropic_pricing": "https://platform.claude.com/docs/en/about-claude/pricing",
    "openai_models": "https://platform.openai.com/docs/models",
    "openai_pricing": "https://platform.openai.com/docs/pricing",
    "google_pricing": "https://ai.google.dev/gemini-api/docs/pricing",
    "google_models": "https://ai.google.dev/gemini-api/docs/models",
    "deepseek_pricing": "https://api-docs.deepseek.com/quick_start/pricing",
    "kimi_pricing": "https://platform.kimi.ai/docs/pricing/chat",
    "qwen_models": "https://www.alibabacloud.com/help/en/model-studio/models",
    "qwen_flash_pricing": "https://www.alibabacloud.com/help/en/model-studio/qwen3-8-flash",
    "nvidia_models": "https://build.nvidia.com/models",
    "livebench": "https://livebench.ai/",
    "livebench_github": "https://github.com/LiveBench/LiveBench",
    "aa_methodology": "https://artificialanalysis.ai/methodology",
    "aa_image": "https://artificialanalysis.ai/image/leaderboard/text-to-image",
    "aa_video": "https://artificialanalysis.ai/video/leaderboard/text-to-video",
    "aa_video_i2v": "https://artificialanalysis.ai/video/leaderboard/image-to-video",
    "aa_models": "https://artificialanalysis.ai/leaderboards/models",
    "bfl_pricing": "https://bfl.ai/pricing",
    "ideogram_pricing": "https://ideogram.ai/pricing",
    "kling": "https://klingai.com/",
}


def llm(
    id, name, provider, price_in, price_out, context, role, lb_id=None, open=False,
    tag=None, price_note=None, pricing_url=None, note=None, variant=None, source_ids=None,
):
    return {
        "id": id,
        "name": name,
        "provider": provider,
        "kind": "llm",
        "open": open,
        "price": {"in": price_in, "out": price_out, "note": price_note},
        "context": context,
        "role": role,
        "tag": tag,
        "livebenchId": lb_id,
        "variant": variant,
        "pricingUrl": pricing_url,
        "note": note,
        "sourceIds": source_ids or ["S01", "S02", "S03", "S04", "S08"],
    }


def media(
    id, name, provider, kind, elo, cost, cost_unit, unit_cost, unit_label, role, tag,
    release, source_url, open=False, note=None, aa_name=None, ci=None, aa_rank=None,
    pricing_url=None, source_ids=None, setting=None,
):
    return {
        "id": id,
        "name": name,
        "provider": provider,
        "kind": kind,  # "image" | "video"
        "open": open,
        "tag": tag,
        "role": role,
        "livebenchId": None,
        "pricingUrl": pricing_url or source_url,
        "note": note,
        "sourceIds": source_ids or (["S04", "S05"] if kind == "image" else ["S04", "S06"]),
        "media": {
            "elo": elo,
            "ci": ci,
            "aaRank": aa_rank,
            "cost": cost,
            "costUnit": cost_unit,
            "unitCost": unit_cost,
            "unitLabel": unit_label,
            "release": release,
            "sourceUrl": source_url,
            "aaName": aa_name or name,
            "setting": setting,
        },
    }


MODELS = [
    # ================================================================== Anthropic
    llm(
        "claude-fable-5-2", "Claude Fable 5.2", "anthropic", 8, 40, "1M",
        "Frontier reasoning and long-horizon agent work", "claude-fable-5.2",
        tag="FLAGSHIP", pricing_url=URLS["anthropic_pricing"],
        note="LiveBench evaluates Fable 5.2 at xhigh effort (its max-effort run scored lower overall in the previous release).",
        source_ids=["S01", "S02", "S03", "S04", "S08", "S14"],
    ),
    llm(
        "claude-opus-5-6", "Claude Opus 5.6", "anthropic", 4, 20, "1M",
        "Daily driver for complex coding and enterprise work", "claude-opus-5.6",
        tag="LATEST", pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="Launched December 21, 2026 at $4/$20 per MTok (same list price as Opus 5.5), with 1M context and 128K output. Scored in LiveBench 2.0 release 2026-12-16.",
    ),
    llm(
        "claude-opus-5-5", "Claude Opus 5.5", "anthropic", 4, 20, "1M",
        "Previous generation: agentic coding and knowledge work", "claude-opus-5.5",
        pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="Previous generation, superseded on December 21, 2026 by Claude Opus 5.6. Both Opus 5.5 and Opus 5.6 are scored in LiveBench 2.0 release 2026-12-16.",
    ),
    llm(
        "claude-sonnet-5-6", "Claude Sonnet 5.6", "anthropic", 2, 10, "1M",
        "High-performance model for everyday coding and knowledge work", "claude-sonnet-5.6",
        tag="LATEST", pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="Launched December 21, 2026 at $2/$10 per MTok, with 1M context and 128K output. Scored in LiveBench 2.0 release 2026-12-16.",
    ),
    llm(
        "claude-sonnet-5-5", "Claude Sonnet 5.5", "anthropic", 2, 10, "1M",
        "Previous generation: balanced speed and intelligence", "claude-sonnet-5.5",
        pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="Previous generation, superseded on December 21, 2026 by Claude Sonnet 5.6. Both Sonnet 5.5 and Sonnet 5.6 are scored in LiveBench 2.0 release 2026-12-16.",
    ),
    llm(
        "claude-haiku-5-5", "Claude Haiku 5.5", "anthropic", 0.10, 0.50, "1M",
        "Fast, low-cost work at high volume", "claude-haiku-5.5",
        pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
    ),
    # ===================================================================== OpenAI
    llm(
        "gpt-6-3-astra", "GPT-6.3 Astra", "openai", 8, 40, "1.05M",
        "Flagship for complex reasoning and coding", "gpt-6.3-astra",
        tag="FLAGSHIP", pricing_url=URLS["openai_pricing"],
        source_ids=["S01", "S02", "S04", "S08", "S10", "S11"],
    ),
    llm(
        "gpt-6-2-sol", "GPT-6.2 Sol", "openai", 2, 10, "1.05M",
        "Everyday work, coding and agents at scale", "gpt-6.2-sol",
        pricing_url=URLS["openai_pricing"], source_ids=["S01", "S02", "S04", "S08", "S10", "S11"],
    ),
    llm(
        "gpt-6-1-terra", "GPT-6.1 Terra", "openai", 1, 5, "1.05M",
        "Fast visual reasoning and computer use", "gpt-6.1-terra",
        pricing_url=URLS["openai_pricing"], source_ids=["S01", "S02", "S04", "S08", "S10", "S11"],
    ),
    llm(
        "gpt-6-luna", "GPT-6 Luna", "openai", 0.10, 0.50, "1.05M",
        "Efficient high-volume tasks", "gpt-6-luna",
        pricing_url=URLS["openai_pricing"], source_ids=["S01", "S02", "S04", "S08", "S10", "S11"],
    ),
    # ===================================================================== Google
    llm(
        "gemini-4-carbon", "Gemini 4 Carbon", "google", 4, 20, "1M",
        "Complex reasoning, software engineering and science", "gemini-4-carbon",
        tag="FLAGSHIP", pricing_url=URLS["google_pricing"],
        source_ids=["S01", "S02", "S04", "S08", "S12", "S13"],
    ),
    llm(
        "gemini-4-neon", "Gemini 4 Neon", "google", 3, 15, "1M",
        "Frontier intelligence with fast task completion", "gemini-4-neon",
        pricing_url=URLS["google_pricing"], source_ids=["S01", "S02", "S04", "S08", "S12", "S13"],
    ),
    llm(
        "gemini-helium", "Gemini Helium", "google", 1.50, 7.50, "1M",
        "Efficient frontier for high-volume and parallel work", "gemini-helium",
        pricing_url=URLS["google_pricing"], source_ids=["S01", "S02", "S04", "S08", "S12", "S13"],
    ),
    # =================================================================== DeepSeek
    llm(
        "deepseek-v4-1-flash-1214", "DeepSeek V4.1 Flash 1214", "deepseek", 0.30, 1.20, "1M",
        "Latest DeepSeek: 1M context, vision input, open weights", "deepseek-v4.1-flash-1214",
        open=True, tag="LATEST",
        price_note="Peak rate shown. Off-peak is 50% off: $0.15 in / $0.60 out.",
        pricing_url=URLS["deepseek_pricing"], source_ids=["S01", "S02", "S04", "S08", "S15"],
    ),
    llm(
        "deepseek-v4-pro-0813", "DeepSeek V4 Pro 0813", "deepseek", 1.32, 3.96, "1M",
        "1.6T-parameter MoE for deep reasoning; text-only", None,
        open=True, tag="OPEN", price_note="Peak rate shown. Off-peak: $0.66 in / $1.98 out.",
        pricing_url=URLS["deepseek_pricing"], source_ids=["S01", "S02", "S04", "S08", "S15"],
    ),
    # =================================================================== Moonshot
    llm(
        "kimi-k3-1-pro", "Kimi K3.1 Pro", "moonshot", 2, 10, "1M",
        "Open-weight flagship for coding, 3D and finance", "kimi-k3.1-pro",
        open=True, tag="FLAGSHIP", pricing_url=URLS["kimi_pricing"],
        source_ids=["S01", "S02", "S04", "S08", "S17"],
    ),
    llm(
        "kimi-k3-1-pro-highspeed", "Kimi K3.1 Pro Highspeed", "moonshot", 4, 20, "1M",
        "Same intelligence as K3.1 Pro, 2–3× faster", None,
        open=True, price_note="High-speed variant of K3.1 Pro; not yet evaluated separately by LiveBench.",
        pricing_url=URLS["kimi_pricing"], variant="kimi-k3-1-pro",
        source_ids=["S02", "S04", "S08", "S17"],
    ),
    llm(
        "kimi-k3", "Kimi K3", "moonshot", 3, 15, "1M",
        "Previous-generation open-weight flagship", None,
        open=True, tag="OPEN", pricing_url=URLS["kimi_pricing"],
        source_ids=["S02", "S04", "S08", "S17"],
    ),
    # ===================================================================== Qwen
    llm(
        "qwen4-max", "Qwen4 Max", "qwen", 1.50, 4.50, "1M",
        "Flagship reasoning, coding and multimodal input", "qwen4-max",
        tag="FLAGSHIP", pricing_url=URLS["qwen_models"],
        source_ids=["S01", "S02", "S04", "S08", "S16"],
    ),
    llm(
        "qwen3-8-flash", "Qwen3.8 Flash", "qwen", 0.15, 0.47, "1M",
        "Fast, cost-first model with text, image and video input", None,
        price_note="Singapore / International price. Global scope is $0.113 in / $0.382 out.",
        pricing_url=URLS["qwen_flash_pricing"], source_ids=["S02", "S04", "S08", "S16"],
    ),
    llm(
        "qwen4-35b-a3b", "Qwen4 35B A3B", "qwen", 0.06, 0.36, "984K",
        "Open-weight multimodal model: 35B total / 3B active", "qwen4-35b-a3b",
        open=True, tag="OPEN", pricing_url=URLS["qwen_models"],
        source_ids=["S01", "S02", "S04", "S08", "S16"],
    ),
    # =================================================================== NVIDIA
    llm(
        "nemotron-3-5-super-vl", "Nemotron 3.5 Super VL", "nvidia", 0.15, 0.50, "1M",
        "Latest Nemotron reasoning model with vision input", "nemotron-super-vl-3.5",
        open=True, tag="LATEST", price_note="Median hosted API price across providers.",
        pricing_url="https://artificialanalysis.ai/models/nemotron-3-5-super-vl",
        source_ids=["S01", "S02", "S04", "S08", "S18"],
    ),
    llm(
        "nemotron-3-ultra-550b-a55b", "Nemotron 3 Ultra 550B A55B", "nvidia", 0.55, 2.30, "262K",
        "Largest Nemotron: 550B total / 55B active", None,
        open=True, tag="OPEN", price_note="Median hosted API price across providers.",
        pricing_url="https://artificialanalysis.ai/models/nemotron-3-ultra-550b-a55b",
        source_ids=["S04", "S08", "S18"],
    ),
    llm(
        "nemotron-3-5-lightning-30b-a3b", "Nemotron 3.5 Lightning 30B A3B", "nvidia", 0.06, 0.20, "1M",
        "Fast, low-cost reasoning for agentic tasks", None,
        open=True, tag="OPEN", price_note="Median hosted API price across providers.",
        pricing_url="https://artificialanalysis.ai/models/nemotron-3-5-lightning",
        source_ids=["S04", "S08", "S18"],
    ),
    llm(
        "nemotron-3-nano-omni-30b-a3b", "Nemotron 3 Nano Omni 30B A3B", "nvidia", None, None, None,
        "Compact omni-modal model: image, video, audio and text understanding", None,
        open=True, tag="OMNI", price_note="Hosted API pricing varies by provider. Open weights available.",
        pricing_url=URLS["nvidia_models"], source_ids=["S04", "S18"],
    ),

    # ============================================================ Media: image tools
    media(
        "gpt-image-2-6-sunburst", "GPT Image 2.6 Sunburst", "openai", "image",
        1266, 210.72, "1k images", 0.21072, "image",
        "Top-ranked text-to-image model in blind human preference tests (quality “max” mode)",
        "IMAGE", "Nov 2026", URLS["aa_image"], aa_name="GPT Image 2.6 Sunburst (max)",
        ci=13, aa_rank=1, pricing_url=URLS["openai_pricing"],
        source_ids=["S04", "S05", "S09", "S10", "S11"],
        note="Artificial Analysis row: GPT Image 2.6 Sunburst (max), generated at quality “max” on OpenAI’s Images API; prompts are prefixed with a square-image instruction.",
        setting="quality “max”",
    ),
    media(
        "gpt-image-2-6-flare", "GPT Image 2.6 Flare", "openai", "image",
        1229, 210.72, "1k images", 0.21072, "image",
        "Faster sibling of GPT Image 2.6 Sunburst at the same list price (quality “max” mode)",
        "IMAGE", "Nov 2026", URLS["aa_image"], aa_name="GPT Image 2.6 Flare (max)",
        ci=11, aa_rank=2, pricing_url=URLS["openai_pricing"],
        source_ids=["S04", "S05", "S10", "S11"],
        note="Artificial Analysis row: GPT Image 2.6 Flare (max), generated at quality “max” on OpenAI’s Images API.",
        setting="quality “max”",
    ),
    media(
        "nano-banana-3", "Nano Banana 3", "google", "image",
        1213, 33.60, "1k images", 0.0336, "image",
        "High-efficiency image generation and editing with native transparency and up to 8K output",
        "IMAGE", "Dec 2026", URLS["aa_image"], ci=13, aa_rank=5,
        pricing_url=URLS["google_pricing"], source_ids=["S04", "S05", "S12", "S13"],
    ),
    media(
        "mai-image-2-7", "MAI-Image-2.7", "microsoft", "image",
        1206, 34.82, "1k images", 0.034816, "image",
        "Microsoft AI’s frontier text-to-image model",
        "IMAGE", "Nov 2026", URLS["aa_image"], ci=12, aa_rank=6,
        source_ids=["S04", "S05", "S09"],
    ),
    media(
        "muse-image-2", "Muse Image 2", "meta", "image",
        1186, 10.00, "1k images", 0.010, "image",
        "Meta’s image generation model: strong quality at the lowest cost in the top tier",
        "IMAGE", "Dec 2026", URLS["aa_image"], ci=15, aa_rank=8,
        source_ids=["S04", "S05", "S09"],
    ),
    media(
        "flux-3-1-image-fast", "FLUX 3.1 Image (Fast)", "bfl", "image",
        1185, 15.00, "1k images", 0.015, "image",
        "Black Forest Labs’ lower-cost fast mode of FLUX 3.1 Image",
        "IMAGE", "Dec 2026", URLS["aa_image"], aa_name="FLUX 3.1 Image (Fast)",
        ci=12, aa_rank=9, pricing_url=URLS["bfl_pricing"], source_ids=["S04", "S05", "S19"],
    ),
    media(
        "flux-3-1-image-quality", "FLUX 3.1 Image (Quality)", "bfl", "image",
        1183, 30.00, "1k images", 0.030, "image",
        "Black Forest Labs’ quality mode of FLUX 3.1 Image",
        "IMAGE", "Dec 2026", URLS["aa_image"], aa_name="FLUX 3.1 Image (Quality)",
        ci=12, aa_rank=10, pricing_url=URLS["bfl_pricing"], source_ids=["S04", "S05", "S19"],
    ),
    media(
        "kling-image-4-0", "Kling Image 4.0", "kling", "image",
        1178, 63.00, "1k images", 0.063, "image",
        "Kling’s 2K image generation model from KlingAI",
        "IMAGE", "Nov 2026", URLS["aa_image"], ci=11, aa_rank=11,
        pricing_url=URLS["kling"], source_ids=["S04", "S05", "S20"],
        note="Benchmarked at 2048×2048 (smallest output the Kling API supports, priced for 2K), then downscaled to 1024×1024 for the Arena.",
        setting="2048×2048",
    ),
    media(
        "seedream-5-5", "Seedream 5.5", "bytedance", "image",
        1134, 20.00, "1k images", 0.020, "image",
        "ByteDance Seed’s high-resolution text-to-image model",
        "IMAGE", "Nov 2026", URLS["aa_image"], ci=11, aa_rank=18,
        source_ids=["S04", "S05", "S09"],
    ),
    media(
        "nano-banana-2-1", "Nano Banana 2.1", "google", "image",
        1169, 33.60, "1k images", 0.0336, "image",
        "Efficient Nano Banana text-to-image and conversational editing model",
        "IMAGE", "Oct 2026", URLS["aa_image"], ci=11, aa_rank=12,
        pricing_url=URLS["google_pricing"], source_ids=["S04", "S05", "S12", "S13"],
    ),
    media(
        "ming-image-0-2-design", "Ming-Image-0.2-Design", "inclusion", "image",
        1094, 14.97, "1k images", 0.014968, "image",
        "Open-weight design-focused image model from InclusionAI (Ant Group)",
        "IMAGE", "Nov 2026", URLS["aa_image"], open=True, aa_name="Ming-Image-0.2-Design",
        ci=12, aa_rank=27, source_ids=["S04", "S05", "S09"],
        note="Generated through Ant Group’s API at 2048×2048 with enable_thinking enabled; open-weights results used Ant’s released prompt enhancer.",
        setting="2048×2048 · thinking on",
    ),
    media(
        "qwen-image-3-0-pro", "Qwen-Image-3.0-Pro", "qwen", "image",
        1092, 40.00, "1k images", 0.040, "image",
        "Alibaba’s image model with strong text rendering and image editing",
        "IMAGE", "Jul 2026", URLS["aa_image"], ci=11, aa_rank=28,
        pricing_url=URLS["qwen_models"], source_ids=["S04", "S05", "S16"],
    ),
    media(
        "ideogram-4-5-high", "Ideogram 4.5 (High)", "ideogram", "image",
        1018, 100.00, "1k images", 0.100, "image",
        "Typography-focused image model from Ideogram (High quality mode)",
        "IMAGE", "Sep 2026", URLS["aa_image"], aa_name="Ideogram 4.5 (High)",
        ci=13, aa_rank=51, pricing_url=URLS["ideogram_pricing"],
        source_ids=["S04", "S05", "S09"],
    ),
    media(
        "cosmos3-super", "Cosmos3 Super", "nvidia", "image",
        986, 40.00, "1k images", 0.040, "image",
        "NVIDIA’s open-weights text-to-image world model",
        "IMAGE", "May 2026", URLS["aa_image"], open=True,
        aa_name="Cosmos3-Super-Text2Image", ci=10, aa_rank=67,
        pricing_url=URLS["nvidia_models"], source_ids=["S04", "S05", "S18"],
        note="Open weights on Hugging Face. AA leaderboard row: Cosmos3-Super-Text2Image.",
    ),

    # ============================================================ Media: video tools
    media(
        "kling-4-5-preview", "Kling 4.5 Preview", "kling", "video",
        1269, 14.76, "min", 14.76, "minute",
        "Top-ranked text-to-video model with audio in the Arena (preview)",
        "VIDEO", "Dec 2026", URLS["aa_video"], ci=15, aa_rank=1,
        pricing_url=URLS["kling"], source_ids=["S04", "S06", "S07", "S20"],
    ),
    media(
        "muse-video-2-720p", "Muse Video 2 (720p)", "meta", "video",
        1262, 4.80, "min", 4.80, "minute",
        "Meta’s video model: near-top quality at the lowest price in the top tier",
        "VIDEO", "Dec 2026", URLS["aa_video"], aa_name="Muse Video 2 (720p)",
        ci=13, aa_rank=2, source_ids=["S04", "S06", "S07"],
    ),
    media(
        "dreamina-seedance-2-6", "Dreamina Seedance 2.6", "bytedance", "video",
        1238, 37.32, "min", 37.32, "minute",
        "ByteDance Seed’s cinematic video generation model with audio",
        "VIDEO", "Dec 2026", URLS["aa_video"], aa_name="Dreamina Seedance 2.6",
        ci=14, aa_rank=3, source_ids=["S04", "S06", "S07"],
    ),
    media(
        "pixverse-v7", "PixVerse V7", "pixverse", "video",
        1208, 8.45, "min", 8.448, "minute",
        "PixVerse’s generative video model with audio",
        "VIDEO", "Dec 2026", URLS["aa_video"], ci=13, aa_rank=4,
        source_ids=["S04", "S06", "S07"],
    ),
    media(
        "happywan", "HappyWan", "qwen", "video",
        1197, 12.00, "min", 12.00, "minute",
        "Alibaba’s cinematic video model with synchronized audio",
        "VIDEO", "Dec 2026", URLS["aa_video"], aa_name="HappyWan",
        ci=14, aa_rank=5, pricing_url=URLS["qwen_models"],
        source_ids=["S04", "S06", "S07", "S16"],
    ),
    media(
        "wan-3-0", "Wan 3.0", "qwen", "video",
        1168, 12.00, "min", 12.00, "minute",
        "Alibaba’s Wan video generation model",
        "VIDEO", "Aug 2026", URLS["aa_video"], aa_name="Wan 3.0",
        ci=11, aa_rank=8, pricing_url=URLS["qwen_models"],
        source_ids=["S04", "S06", "S16"],
    ),
    media(
        "minimax-h3-768p", "MiniMax H3 (768p)", "minimax", "video",
        1162, 4.80, "min", 4.80, "minute",
        "MiniMax’s open-weight video model (768p)",
        "VIDEO", "Jul 2026", URLS["aa_video"], open=True,
        aa_name="MiniMax H3 (768p)", ci=11, aa_rank=9,
        source_ids=["S04", "S06", "S07"],
        note="MiniMax H3 is offered in 768p or 2K; benchmarked at 768p, the highest standard resolution at or below 1080p.",
        setting="768p",
    ),
    media(
        "flux-3-max", "FLUX 3 Max", "bfl", "video",
        1150, 8.70, "min", 8.70, "minute",
        "Black Forest Labs’ FLUX 3 video model (Max tier, hosted via Fal)",
        "VIDEO", "Oct 2026", URLS["aa_video"], aa_name="FLUX 3 Max",
        ci=12, aa_rank=12, pricing_url=URLS["bfl_pricing"],
        source_ids=["S04", "S06", "S19"],
    ),
    media(
        "gemini-omni-1-2-flash", "Gemini Omni 1.2 Flash", "google", "video",
        1148, 6.26, "min", 6.26, "minute",
        "Fast video generation and editing up to 15 s with native audio",
        "VIDEO", "Nov 2026", URLS["aa_video"], aa_name="Gemini Omni Flash 1.2",
        ci=11, aa_rank=13, pricing_url=URLS["google_pricing"],
        source_ids=["S04", "S06", "S07", "S12", "S13"],
    ),
    media(
        "runway-gen-4-5-720p", "Runway Gen-4.5 (720p)", "runway", "video",
        910, 7.20, "min", 7.20, "minute",
        "Runway’s Gen-4.5 text-to-video model",
        "VIDEO", "Dec 2025", URLS["aa_video"], aa_name="Runway Gen-4.5 (720p)",
        ci=14, aa_rank=41, source_ids=["S04", "S06", "S07"],
        note="Runway’s API accepts prompts up to 1,000 characters: evaluated on the 58% of prompts within that limit.",
        setting="720p · prompts ≤ 1,000 chars",
    ),
    media(
        "pika-h3-flex", "Pika H3 Flex", "pika", "video",
        1119, 2.10, "min", 2.10, "minute",
        "Pika’s open-weight flexible video generation model",
        "VIDEO", "Oct 2026", URLS["aa_video"], open=True,
        aa_name="Pika H3 Flex", ci=11, aa_rank=23,
        source_ids=["S04", "S06", "S07"],
    ),
    media(
        "veo-3-1", "Veo 3.1", "google", "video",
        962, 24.00, "min", 24.00, "minute",
        "Google DeepMind’s Veo 3.1 video generation model",
        "VIDEO", "Jan 2026", URLS["aa_video"], aa_name="Veo 3.1",
        ci=12, aa_rank=37, pricing_url=URLS["google_pricing"],
        source_ids=["S04", "S06", "S12", "S13"],
    ),
]

RELEASED_AT = {
    "gpt-image-2-6-sunburst": "2026-11-04", "gpt-image-2-6-flare": "2026-11-04",
    "nano-banana-3": "2026-12-08", "mai-image-2-7": "2026-11-17", "muse-image-2": "2026-12-16",
    "flux-3-1-image-fast": "2026-12-03", "flux-3-1-image-quality": "2026-12-03",
    "kling-image-4-0": "2026-11-17", "seedream-5-5": "2026-11-09", "nano-banana-2-1": "2026-10-06",
    "ming-image-0-2-design": "2026-11-25", "qwen-image-3-0-pro": "2026-07-21",
    "ideogram-4-5-high": "2026-09-30", "cosmos3-super": "2026-05-31",
    "kling-4-5-preview": "2026-12-14", "muse-video-2-720p": "2026-12-16",
    "dreamina-seedance-2-6": "2026-12-16", "pixverse-v7": "2026-12-15", "happywan": "2026-12-07",
    "wan-3-0": "2026-08-19", "minimax-h3-768p": "2026-07-30", "flux-3-max": "2026-10-19",
    "gemini-omni-1-2-flash": "2026-11-05", "runway-gen-4-5-720p": "2025-12-01",
    "pika-h3-flex": "2026-10-29", "veo-3-1": "2026-01-30",
}
LLM_RELEASED_AT = {
    "claude-opus-5-6": "2026-12-21",
    "claude-sonnet-5-6": "2026-12-21",
}
for _m in MODELS:
    if _m["kind"] in ("image", "video"):
        _m["media"]["releasedAt"] = RELEASED_AT.get(_m["id"])
    elif _m["id"] in LLM_RELEASED_AT:
        _m["releasedAt"] = LLM_RELEASED_AT[_m["id"]]

# ===========================================================================
# v2.1 — "Je suis…" profiles, consumer apps, countries, comparison & weekly
# ===========================================================================

COUNTRIES = [
    {"code": "FR", "flag": "\U0001F1EB\U0001F1F7", "label": {"en": "France", "fr": "France", "ar": "\u0641\u0631\u0646\u0633\u0627"}},
    {"code": "MA", "flag": "\U0001F1F2\U0001F1E6", "label": {"en": "Morocco", "fr": "Maroc", "ar": "\u0627\u0644\u0645\u063A\u0631\u0628"}},
    {"code": "DZ", "flag": "\U0001F1E9\U0001F1FF", "label": {"en": "Algeria", "fr": "Alg\u00e9rie", "ar": "\u0627\u0644\u062C\u0632\u0627\u0626\u0631"}},
    {"code": "TN", "flag": "\U0001F1F9\U0001F1F3", "label": {"en": "Tunisia", "fr": "Tunisie", "ar": "\u062A\u0648\u0646\u0633"}},
    {"code": "US", "flag": "\U0001F1FA\U0001F1F8", "label": {"en": "United States", "fr": "\u00c9tats-Unis", "ar": "\u0627\u0644\u0648\u0644\u0627\u064A\u0627\u062A \u0627\u0644\u0645\u062A\u062D\u062F\u0629"}},
    {"code": "CA", "flag": "\U0001F1E8\U0001F1E6", "label": {"en": "Canada", "fr": "Canada", "ar": "\u0643\u0646\u062F\u0627"}},
    {"code": "GB", "flag": "\U0001F1EC\U0001F1E7", "label": {"en": "United Kingdom", "fr": "Royaume-Uni", "ar": "\u0627\u0644\u0645\u0645\u0644\u0643\u0629 \u0627\u0644\u0645\u062A\u062D\u062F\u0629"}},
    {"code": "DE", "flag": "\U0001F1E9\U0001F1EA", "label": {"en": "Germany", "fr": "Allemagne", "ar": "\u0623\u0644\u0645\u0627\u0646\u064A\u0627"}},
    {"code": "ES", "flag": "\U0001F1EA\U0001F1F8", "label": {"en": "Spain", "fr": "Espagne", "ar": "\u0625\u0633\u0628\u0627\u0646\u064A\u0627"}},
    {"code": "SA", "flag": "\U0001F1F8\U0001F1E6", "label": {"en": "Saudi Arabia", "fr": "Arabie saoudite", "ar": "\u0627\u0644\u0633\u0639\u0648\u062F\u064A\u0629"}},
    {"code": "AE", "flag": "\U0001F1E6\U0001F1EA", "label": {"en": "United Arab Emirates", "fr": "\u00c9mirats arabes unis", "ar": "\u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062A"}},
    {"code": "EG", "flag": "\U0001F1EA\U0001F1EC", "label": {"en": "Egypt", "fr": "\u00c9gypte", "ar": "\u0645\u0635\u0631"}},
]

PAYMENTS = {
    "visa": "Visa", "mastercard": "Mastercard", "amex": "American Express", "paypal": "PayPal",
    "klarna": "Klarna", "link": "Stripe Link", "google_play": "Google Play", "app_store": "App Store",
    "sepa": "SEPA", "ideal": "iDEAL", "sofort": "Sofort", "fawry": "Fawry", "mpesa": "M-Pesa",
}


def _loc(en, fr, ar):
    return {"en": en, "fr": fr, "ar": ar}


CARD_NOTE = _loc(
    "International credit/debit card issued in a supported country; 3-D Secure may be requested.",
    "Carte de cr\u00e9dit/d\u00e9bit internationale \u00e9mise dans un pays support\u00e9 ; 3-D Secure peut \u00eatre demand\u00e9.",
    "\u0628\u0637\u0627\u0642\u0629 \u0627\u0626\u062a\u0645\u0627\u0646/\u062e\u0635\u0645 \u062f\u0648\u0644\u064a\u0629 \u0635\u0627\u062f\u0631\u0629 \u0641\u064a \u0628\u0644\u062f \u0645\u062f\u0639\u0648\u0645\u061b \u0642\u062f \u064a\u064f\u0637\u0644\u0628 3-D Secure.",
)

APPS = [
    {
        "id": "chatgpt", "name": "ChatGPT", "vendor": "OpenAI", "category": "assistant",
        "url": "https://chatgpt.com/pricing",
        "free": _loc(
            "Free $0: unlimited text chats with GPT-6; limited uploads, image creation, voice, deep research and Codex.",
            "Gratuit 0 $ : chats texte illimités avec GPT-6 ; envois, cr\u00e9ation d\u2019images, voix, deep research et Codex limit\u00e9s.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0645\u062d\u0627\u062f\u062b\u0627\u062a \u0646\u0635\u064a\u0629 \u063a\u064a\u0631 \u0645\u062d\u062f\u0648\u062f\u0629 \u0645\u0639 GPT-6\u061b \u0631\u0641\u0639 \u0627\u0644\u0645\u0644\u0641\u0627\u062a \u0648\u062a\u0648\u0644\u064a\u062f \u0627\u0644\u0635\u0648\u0631 \u0648\u0627\u0644\u0635\u0648\u062a \u0648\u0627\u0644\u0628\u062d\u062b \u0627\u0644\u0639\u0645\u064a\u0642 \u0648Codex \u0628\u062d\u062f\u0648\u062f.",
        ),
        "paid": _loc(
            "Go $5/mo \u00b7 Plus $20/mo \u00b7 Pro from $100/mo",
            "Go 5 $/mois \u00b7 Plus 20 $/mois \u00b7 Pro d\u00e8s 100 $/mois",
            "Go 5 $/\u0634\u0647\u0631 \u00b7 Plus 20 $/\u0634\u0647\u0631 \u00b7 Pro \u0627\u0628\u062a\u062f\u0627\u0621\u064b \u0645\u0646 100 $/\u0634\u0647\u0631",
        ),
        "models": ["GPT-6.3 Astra", "GPT-6.2 Sol", "GPT Image 2.6 Sunburst", "GPT Image 2.6 Flare"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "No video generation in ChatGPT; pair it with a video tool for video ads.",
            "Pas de g\u00e9n\u00e9ration vid\u00e9o dans ChatGPT ; associez-le \u00e0 un outil vid\u00e9o pour les publicit\u00e9s.",
            "\u0644\u0627 \u064a\u0648\u0644\u0651\u062f ChatGPT \u0627\u0644\u0641\u064a\u062f\u064a\u0648\u061b \u0627\u0633\u062a\u062e\u062f\u0645 \u0645\u0639\u0647 \u0623\u062f\u0627\u0629 \u0641\u064a\u062f\u064a\u0648 \u0644\u0644\u0625\u0639\u0644\u0627\u0646\u0627\u062a.",
        ),
        "sourceUrl": "https://chatgpt.com/pricing",
    },
    {
        "id": "claude", "name": "Claude", "vendor": "Anthropic", "category": "assistant",
        "url": "https://claude.com/pricing",
        "free": _loc(
            "Free $0: limited usage every 5 hours and every week; Sonnet & Haiku models (no Opus/Fable, no Claude Code).",
            "Gratuit 0 $ : usage limit\u00e9 toutes les 5 h et chaque semaine ; mod\u00e8les Sonnet et Haiku (pas d\u2019Opus/Fable, pas de Claude Code).",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0645\u062d\u062f\u0648\u062f \u0643\u0644 5 \u0633\u0627\u0639\u0627\u062a \u0648\u0643\u0644 \u0623\u0633\u0628\u0648\u0639\u061b \u0646\u0645\u0627\u0630\u062c Sonnet \u0648Haiku (\u0628\u062f\u0648\u0646 Opus/Fable \u0648\u0628\u062f\u0648\u0646 Claude Code).",
        ),
        "paid": _loc(
            "Pro $20/mo ($17 annual) \u00b7 Max $100/mo \u00b7 Ultra $200/mo",
            "Pro 20 $/mois (17 $ en annuel) \u00b7 Max 100 $/mois \u00b7 Ultra 200 $/mois",
            "Pro 20 $/\u0634\u0647\u0631 (17 $ \u0633\u0646\u0648\u064a\u064b\u0627) \u00b7 Max 100 $/\u0634\u0647\u0631 \u00b7 Ultra 200 $/\u0634\u0647\u0631",
        ),
        "models": ["Claude Opus 5.6 (LiveBench)", "Claude Sonnet 5.6 (LiveBench)", "Claude Opus 5.5 (LiveBench)", "Claude Sonnet 5.5 (LiveBench)", "Claude Haiku 5.5", "Claude Fable 5.2"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "Opus 5.6 and Sonnet 5.6 (launched December 21, 2026) are the current models; 5.5 stays in the directory for comparison. Fable 5.2 is paid with usage credits on Pro and included up to half the weekly limit on Max/Ultra.",
            "Opus 5.6 et Sonnet 5.6 (sortis le 21 décembre 2026) sont les modèles actuels ; 5.5 reste dans l’annuaire pour comparaison. Fable 5.2 se paie en crédits d’usage sur Pro et est inclus jusqu’à la moitié de la limite hebdomadaire sur Max/Ultra.",
            "Opus 5.6 وSonnet 5.6 (صدرا في 21 ديسمبر 2026) هما النموذجان الحاليان؛ ويبقى 5.5 في الدليل للمقارنة. يُدفع لـFable 5.2 برصيد استخدام على Pro ويُدرج حتى نصف الحد الأسبوعي على Max/Ultra.",
        ),
        "sourceUrl": "https://claude.com/pricing",
    },
    {
        "id": "google_ai", "name": "Google AI (Gemini)", "vendor": "Google", "category": "assistant",
        "url": "https://one.google.com/about/google-ai-plans/?hl=en",
        "free": _loc(
            "Free $0: standard Gemini access and Gemini Notebook (NotebookLM) with up to 50 sources per notebook.",
            "Gratuit 0 $ : acc\u00e8s standard \u00e0 Gemini et Gemini Notebook (NotebookLM) jusqu\u2019\u00e0 50 sources par carnet.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0648\u0635\u0648\u0644 \u0642\u064a\u0627\u0633\u064a \u0625\u0644\u0649 Gemini \u0648Gemini Notebook (NotebookLM) \u062d\u062a\u0649 50 \u0645\u0635\u062f\u0631\u064b\u0627 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631.",
        ),
        "paid": _loc(
            "AI Plus \u2248 $5/mo (DZD 675) \u00b7 AI Pro \u2248 $20/mo (DZD 2,700) \u00b7 Ultra \u2248 $100/mo (DZD 13,500); local price varies by country.",
            "AI Plus \u2248 5 $/mois (675 DZD) \u00b7 AI Pro \u2248 20 $/mois (2 700 DZD) \u00b7 Ultra \u2248 100 $/mois (13 500 DZD) ; prix local variable selon le pays.",
            "AI Plus \u2248 5 $/\u0634\u0647\u0631 (675 DZD) \u00b7 AI Pro \u2248 20 $/\u0634\u0647\u0631 (2700 DZD) \u00b7 Ultra \u2248 100 $/\u0634\u0647\u0631 (13500 DZD)\u061b \u0627\u0644\u0633\u0639\u0631 \u0627\u0644\u0645\u062d\u0644\u064a \u064a\u062e\u062a\u0644\u0641 \u062d\u0633\u0628 \u0627\u0644\u0628\u0644\u062f.",
        ),
        "models": ["Gemini 4 Neon", "Gemini Helium", "Nano Banana 3", "Veo 3.1", "Gemini Omni 1.2 Flash", "Gemini Notebook"],
        "payments": ["visa", "mastercard", "amex", "google_play"],
        "paymentNote": _loc(
            "Card via Google Payments or Google Play; currency and taxes vary by country.",
            "Carte via Google Payments ou Google Play ; devise et taxes varient selon le pays.",
            "\u0628\u0637\u0627\u0642\u0629 \u0639\u0628\u0631 Google Payments \u0623\u0648 Google Play\u061b \u0627\u0644\u0639\u0645\u0644\u0629 \u0648\u0627\u0644\u0636\u0631\u0627\u0626\u0628 \u062a\u062e\u062a\u0644\u0641 \u062d\u0633\u0628 \u0627\u0644\u0628\u0644\u062f.",
        ),
        "watch": _loc(
            "Video (Veo) limits depend on plan and country; Gemini Notebook free tier is limited to 50 sources per notebook.",
            "Les limites vid\u00e9o (Veo) d\u00e9pendent de l\u2019offre et du pays ; Gemini Notebook gratuit est limit\u00e9 \u00e0 50 sources par carnet.",
            "\u062d\u062f\u0648\u062f \u0627\u0644\u0641\u064a\u062f\u064a\u0648 (Veo) \u062a\u0639\u062a\u0645\u062f \u0639\u0644\u0649 \u0627\u0644\u062e\u0637\u0629 \u0648\u0627\u0644\u0628\u0644\u062f\u061b \u0648Gemini Notebook \u0627\u0644\u0645\u062c\u0627\u0646\u064a \u0645\u062d\u062f\u0648\u062f \u0628\u0640 50 \u0645\u0635\u062f\u0631\u064b\u0627 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631.",
        ),
        "sourceUrl": "https://one.google.com/about/google-ai-plans/",
    },
    {
        "id": "canva", "name": "Canva", "vendor": "Canva", "category": "design",
        "url": "https://www.canva.com/pricing/",
        "free": _loc(
            "Free $0: 1,000+ design types, 1.6M+ templates, 5 GB storage, limited AI quota.",
            "Gratuit 0 $ : plus de 1 000 types de designs, 1,6 M de mod\u00e8les, 5 Go de stockage, quota IA limit\u00e9.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0623\u0643\u062b\u0631 \u0645\u0646 1000 \u0646\u0648\u0639 \u062a\u0635\u0645\u064a\u0645\u060c \u06488\u0641\u0629 \u0642\u0627\u0644\u0628\u060c \u06485 \u062c\u064a\u062c\u0627\u0628\u0627\u064a\u062a \u062a\u062e\u0632\u064a\u0646\u060c \u0648\u062d\u0635\u0629 \u0630\u0643\u0627\u0621 \u0645\u062d\u062f\u0648\u062f\u0629.",
        ),
        "paid": _loc(
            "Pro from $6.50/mo billed annually \u00b7 Pro+ from $9.50/mo per person billed annually.",
            "Pro \u00e0 partir de 6,50 $/mois en annuel \u00b7 Pro+ \u00e0 partir de 9,50 $/mois par personne en annuel.",
            "Pro \u0627\u0628\u062a\u062f\u0627\u0621\u064b \u0645\u0646 6.50 $/\u0634\u0647\u0631 \u0628\u0627\u0644\u062f\u0641\u0639 \u0627\u0644\u0633\u0646\u0648\u064a \u00b7 Pro+ \u0627\u0628\u062a\u062f\u0627\u0621\u064b \u0645\u0646 9.50 $ \u0644\u0643\u0644 \u0634\u062e\u0635 \u0634\u0647\u0631\u064a\u064b\u0627.",
        ),
        "models": ["Canva AI", "Magic Media", "Background Remover", "Brand Kit", "Social scheduler"],
        "payments": ["visa", "mastercard", "amex", "paypal", "klarna", "link"],
        "localPayments": {"EG": ["fawry"], "DE": ["sofort"], "FR": ["klarna"], "ES": ["klarna"]},
        "paymentNote": _loc(
            "Global: card, PayPal, Stripe Link, Klarna; local options (e.g. Fawry in Egypt, Sofort in Germany, iDEAL in the Netherlands).",
            "Global : carte, PayPal, Stripe Link, Klarna ; options locales (ex. Fawry en \u00c9gypte, Sofort en Allemagne, iDEAL aux Pays-Bas).",
            "\u0639\u0627\u0644\u0645\u064a\u064b\u0627: \u0628\u0637\u0627\u0642\u0629 \u0623\u0648 PayPal \u0623\u0648 Stripe Link \u0623\u0648 Klarna\u061b \u0648\u062e\u064a\u0627\u0631\u0627\u062a \u0645\u062d\u0644\u064a\u0629 (\u0645\u062b\u0644 Fawry \u0641\u064a \u0645\u0635\u0631 \u0648Sofort \u0641\u064a \u0623\u0644\u0645\u0627\u0646\u064a\u0627).",
        ),
        "watch": _loc(
            "AI credits are metered and largely separate from the Pro subscription.",
            "Les cr\u00e9dits IA sont compt\u00e9s \u00e0 part et largement distincts de l\u2019abonnement Pro.",
            "\u0631\u0635\u064a\u062f \u0627\u0644\u0630\u0643\u0627\u0621 \u0627\u0644\u0627\u0635\u0637\u0646\u0627\u0639\u064a \u0645\u062d\u0627\u0633\u0628 \u0628\u0634\u0643\u0644 \u0645\u0646\u0641\u0635\u0644 \u0648\u0645\u0633\u062a\u0642\u0644 \u0625\u0644\u0649 \u062d\u062f \u0643\u0628\u064a\u0631 \u0639\u0646 \u0627\u0634\u062a\u0631\u0627\u0643 Pro.",
        ),
        "sourceUrl": "https://www.canva.com/pricing/",
    },
    {
        "id": "capcut", "name": "CapCut", "vendor": "ByteDance", "category": "video",
        "url": "https://www.capcut.com/pricing",
        "free": _loc(
            "Free $0: basic editing tools, free templates and basic AI features.",
            "Gratuit 0 $ : outils de montage de base, mod\u00e8les gratuits et fonctions IA de base.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0623\u062f\u0648\u0627\u062a \u0645\u0648\u0646\u062a\u0627\u062c \u0623\u0633\u0627\u0633\u064a\u0629 \u0648\u0642\u0648\u0627\u0644\u0628 \u0645\u062c\u0627\u0646\u064a\u0629 \u0648\u0645\u064a\u0632\u0627\u062a \u0630\u0643\u0627\u0621 \u0623\u0633\u0627\u0633\u064a\u0629.",
        ),
        "paid": _loc(
            "Pro $11/mo (1,200 AI credits) \u00b7 Ultra $79/mo (8,645 credits) \u00b7 Team $28/seat/mo.",
            "Pro 11 $/mois (1 200 cr\u00e9dits IA) \u00b7 Ultra 79 $/mois (8 645 cr\u00e9dits) \u00b7 Team 28 $/si\u00e8ge/mois.",
            "Pro 11 $/\u0634\u0647\u0631 (1200 \u0631\u0635\u064a\u062f \u0630\u0643\u0627\u0621) \u00b7 Ultra 79 $/\u0634\u0647\u0631 (8645 \u0631\u0635\u064a\u062f\u064b\u0627) \u00b7 Team 28 $ \u0644\u0644\u0645\u0642\u0639\u062f \u0634\u0647\u0631\u064a\u064b\u0627.",
        ),
        "models": ["Seedance 2.6", "Seedance 2.0 Mini", "Auto captions", "Background remover", "Templates"],
        "payments": ["visa", "mastercard", "amex", "paypal", "app_store", "google_play"],
        "paymentNote": _loc(
            "Via CapCut web or app stores; card/PayPal availability varies by country.",
            "Via CapCut web ou les boutiques d\u2019applications ; la disponibilit\u00e9 carte/PayPal varie selon le pays.",
            "\u0639\u0628\u0631 \u0648\u064a\u0628 CapCut \u0623\u0648 \u0645\u062a\u0627\u062c\u0631 \u0627\u0644\u062a\u0637\u0628\u064a\u0642\u0627\u062a\u061b \u062a\u0648\u0641\u0631 \u0627\u0644\u0628\u0637\u0627\u0642\u0629/PayPal \u064a\u062e\u062a\u0644\u0641 \u062d\u0633\u0628 \u0627\u0644\u0628\u0644\u062f.",
        ),
        "watch": _loc(
            "AI credits reset monthly and do not roll over.",
            "Les cr\u00e9dits IA sont mensuels et ne se reportent pas.",
            "\u0631\u0635\u064a\u062f \u0627\u0644\u0630\u0643\u0627\u0621 \u0627\u0644\u0627\u0635\u0637\u0646\u0627\u0639\u064a \u0634\u0647\u0631\u064a \u0648\u0644\u0627 \u064a\u064f\u0631\u062d\u0651\u0644 \u0644\u0644\u0634\u0647\u0631 \u0627\u0644\u062a\u0627\u0644\u064a.",
        ),
        "sourceUrl": "https://www.capcut.com/pricing",
    },
    {
        "id": "pika", "name": "Pika", "vendor": "Pika Art", "category": "video",
        "url": "https://pika.art/pricing",
        "free": _loc(
            "Free $0: limited trial credits, all models, 2 video + 2 image generations in parallel, no watermark; no commercial license.",
            "Gratuit 0 $ : cr\u00e9dits d\u2019essai limit\u00e9s, tous les mod\u00e8les, 2 vid\u00e9os + 2 images en parall\u00e8le, sans filigrane ; licence commerciale non incluse.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u0631\u0635\u064a\u062f \u062a\u062c\u0631\u064a\u0628\u064a \u0645\u062d\u062f\u0648\u062f\u060c \u062c\u0645\u064a\u0639 \u0627\u0644\u0646\u0645\u0627\u0630\u062c\u060c \u0648\u0644\u064a\u062f\u0629 \u0641\u064a\u062f\u064a\u0648 + \u0644\u064a\u062f\u062a\u0627 \u0635\u0648\u0631\u062a\u064a\u0646 \u0645\u062a\u0648\u0627\u0632\u064a\u062a\u064a\u0646\u060c \u0628\u062f\u0648\u0646 \u0639\u0644\u0627\u0645\u0629 \u0645\u0627\u0626\u064a\u0629\u061b \u0628\u062f\u0648\u0646 \u062a\u0631\u062e\u064a\u0635 \u062a\u062c\u0627\u0631\u064a.",
        ),
        "paid": _loc(
            "Starter $10/mo (600 credits) \u00b7 Creator $35/mo (2,600 credits, 19% off) \u00b7 Fancy $95/mo (8,550 credits, 33% off).",
            "Starter 10 $/mois (600 cr\u00e9dits) \u00b7 Creator 35 $/mois (2 600 cr\u00e9dits, \u221219 %) \u00b7 Fancy 95 $/mois (8 550 cr\u00e9dits, \u221233 %).",
            "Starter 10 $/\u0634\u0647\u0631 (600 \u0631\u0635\u064a\u062f) \u00b7 Creator 35 $/\u0634\u0647\u0631 (2600 \u0631\u0635\u064a\u062f\u060c \u062e\u0635\u0645 19%) \u00b7 Fancy 95 $/\u0634\u0647\u0631 (8550 \u0631\u0635\u064a\u062f\u064b\u0627\u060c \u062e\u0635\u0645 33%).",
        ),
        "models": ["Pika H3 Flex", "Seedance 2.5/2.6", "Nano Banana 2.1", "HappyWan", "Wan 3.0", "Kling"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "Free plan is not licensed for commercial use; verify local taxes at checkout.",
            "L\u2019offre gratuite n\u2019est pas sous licence commerciale ; v\u00e9rifiez les taxes locales au paiement.",
            "\u0627\u0644\u062e\u0637\u0629 \u0627\u0644\u0645\u062c\u0627\u0646\u064a\u0629 \u063a\u064a\u0631 \u0645\u0631\u062e\u0651\u0635\u0629 \u0644\u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0627\u0644\u062a\u062c\u0627\u0631\u064a\u061b \u062a\u062d\u0642\u0642 \u0645\u0646 \u0627\u0644\u0636\u0631\u0627\u0626\u0628 \u0627\u0644\u0645\u062d\u0644\u064a\u0629 \u0639\u0646\u062f \u0627\u0644\u062f\u0641\u0639.",
        ),
        "sourceUrl": "https://pika.art/pricing",
    },
    {
        "id": "notebooklm", "name": "Gemini Notebook (NotebookLM)", "vendor": "Google", "category": "notes",
        "url": "https://notebooklm.google/plans",
        "free": _loc(
            "Free $0: standard limits, up to 50 sources per notebook, summaries, slides, mind maps, audio & video overviews.",
            "Gratuit 0 $ : limites standard, jusqu\u2019\u00e0 50 sources par carnet, r\u00e9sum\u00e9s, diapositives, cartes mentales, aper\u00e7us audio et vid\u00e9o.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: \u062d\u062f\u0648\u062f \u0642\u064a\u0627\u0633\u064a\u0629\u060c \u062d\u062a\u0649 50 \u0645\u0635\u062f\u0631\u064b\u0627 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631\u060c \u0645\u0644\u062e\u0635\u0627\u062a \u0648\u0634\u0631\u0627\u0626\u062d \u0648\u062e\u0631\u0627\u0626\u0637 \u0630\u0647\u0646\u064a\u0629 \u0648\u0645\u0644\u062e\u0635\u0627\u062a \u0635\u0648\u062a\u064a\u0629 \u0648\u0645\u0631\u0626\u064a\u0629.",
        ),
        "paid": _loc(
            "Upgraded via Google AI Plus/Pro/Ultra: up to 100 / 300 / 600 sources per notebook and higher limits.",
            "Renforc\u00e9 via Google AI Plus/Pro/Ultra : jusqu\u2019\u00e0 100 / 300 / 600 sources par carnet et limites plus \u00e9lev\u00e9es.",
            "\u0645\u0639\u0632\u0632 \u0639\u0628\u0631 Google AI Plus/Pro/Ultra: \u062d\u062a\u0649 100 / 300 / 600 \u0645\u0635\u062f\u0631 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631 \u0648\u062d\u062f\u0648\u062f \u0623\u0639\u0644\u0649.",
        ),
        "models": ["Gemini Notebook (NotebookLM)", "Gemini models", "Audio Overviews", "Video Overviews", "Mind Maps"],
        "payments": ["visa", "mastercard", "amex", "google_play"],
        "paymentNote": _loc(
            "Free with a Google account; paid upgrades are billed through Google AI plans.",
            "Gratuit avec un compte Google ; les am\u00e9liorations payantes passent par les offres Google AI.",
            "\u0645\u062c\u0627\u0646\u064a \u0628\u062d\u0633\u0627\u0628 Google\u061b \u0648\u0627\u0644\u062a\u0631\u0642\u064a\u0627\u062a \u0627\u0644\u0645\u062f\u0641\u0648\u0639\u0629 \u062a\u064f\u062d\u0633\u0628 \u0639\u0628\u0631 \u062e\u0637\u0637 Google AI.",
        ),
        "watch": _loc(
            "Answers stay grounded in the files you upload; it is not a general image or video generator.",
            "Les r\u00e9ponses restent fond\u00e9es sur les fichiers fournis ; ce n\u2019est pas un g\u00e9n\u00e9rateur g\u00e9n\u00e9ral d\u2019images ou de vid\u00e9os.",
            "\u062a\u0628\u0642\u0649 \u0627\u0644\u0625\u062c\u0627\u0628\u0627\u062a \u0645\u0633\u062a\u0646\u062f\u0629 \u0625\u0644\u0649 \u0627\u0644\u0645\u0644\u0641\u0627\u062a \u0627\u0644\u062a\u064a \u062a\u0631\u0641\u0639\u0647\u0627\u061b \u0648\u0644\u064a\u0633 \u0645\u0648\u0644\u0651\u062f \u0635\u0648\u0631 \u0623\u0648 \u0641\u064a\u062f\u064a\u0648 \u0639\u0627\u0645\u064b\u0627.",
        ),
        "sourceUrl": "https://notebooklm.google/plans",
    },
    {
        "id": "deepl", "name": "DeepL", "vendor": "DeepL", "category": "translation",
        "url": "https://www.deepl.com/pro",
        "free": _loc(
            "Free web translator: text translation with limits (no document translation, glossaries or DeepL Voice).",
            "Traducteur web gratuit : traduction de texte avec limites (pas de traduction de documents, glossaires ni DeepL Voice).",
            "\u0645\u062a\u0631\u062c\u0645 ويب \u0645\u062c\u0627\u0646\u064a: \u062a\u0631\u062c\u0645\u0629 \u0646\u0635\u0648\u0635 \u0628\u062d\u062f\u0648\u062f (\u0628\u062f\u0648\u0646 \u062a\u0631\u062c\u0645\u0629 \u0645\u0633\u062a\u0646\u062f\u0627\u062a \u0623\u0648 \u0642\u0648\u0627\u0645\u064a\u0633 \u0645\u0635\u0637\u0644\u062d\u0627\u062a \u0623\u0648 DeepL Voice).",
        ),
        "paid": _loc(
            "Individual \u20ac7.49/mo billed annually (300k chars + 3 files/mo) \u00b7 Team \u20ac24.99 \u00b7 Business \u20ac49.99.",
            "Individual 7,49 \u20ac/mois en annuel (300k caract\u00e8res + 3 fichiers/mois) \u00b7 Team 24,99 \u20ac \u00b7 Business 49,99 \u20ac.",
            "Individual 7.49 \u20ac/\u0634\u0647\u0631 \u0633\u0646\u0648\u064a\u064b\u0627 (300 \u0623\u0644\u0641 \u062d\u0631\u0641 + 3 \u0645\u0644\u0641\u0627\u062a \u0634\u0647\u0631\u064a\u064b\u0627) \u00b7 Team 24.99 \u20ac \u00b7 Business 49.99 \u20ac.",
        ),
        "models": ["DeepL Translator", "DeepL Write add-on", "DeepL Voice (30 min/mo)", "Glossaries"],
        "payments": ["visa", "mastercard", "amex", "sepa"],
        "paymentNote": _loc(
            "Credit/debit card via Stripe; SEPA in the eurozone; invoices available for teams.",
            "Carte de cr\u00e9dit/d\u00e9bit via Stripe ; SEPA en zone euro ; facturation disponible pour les \u00e9quipes.",
            "\u0628\u0637\u0627\u0642\u0629 \u0627\u0626\u062a\u0645\u0627\u0646/\u062e\u0635\u0645 \u0639\u0628\u0631 Stripe\u061b SEPA \u0641\u064a \u0645\u0646\u0637\u0642\u0629 \u0627\u0644\u064a\u0648\u0631\u0648\u061b \u0648\u0641\u0648\u0627\u062a\u064a\u0631 \u0645\u062a\u0627\u062d\u0629 \u0644\u0644\u0641\u0631\u0642.",
        ),
        "watch": _loc(
            "Arabic (standard) and French are supported; Moroccan Darija is not a listed translator language.",
            "L\u2019arabe standard et le fran\u00e7ais sont pris en charge ; la darija marocaine n\u2019est pas une langue list\u00e9e du traducteur.",
            "\u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0641\u0635\u062d\u0649 \u0648\u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629 \u0645\u062f\u0639\u0648\u0645\u062a\u0627\u0646\u061b \u0623\u0645\u0627 \u0627\u0644\u062f\u0627\u0631\u062c\u0629 \u0627\u0644\u0645\u063a\u0631\u0628\u064a\u0629 \u0641\u0644\u064a\u0633\u062a \u0644\u063a\u0629 \u0645\u062f\u0631\u062c\u0629 \u0641\u064a \u0627\u0644\u0645\u062a\u0631\u062c\u0645.",
        ),
        "sourceUrl": "https://www.deepl.com/pro",
    },
    {
        "id": "ideogram", "name": "Ideogram", "vendor": "Ideogram", "category": "image",
        "url": "https://ideogram.ai/pricing",
        "free": _loc(
            "No free tier shown: pay-as-you-go credits from $10 (1\u00a2 per credit); unused credits last one year.",
            "Pas d\u2019offre gratuite affich\u00e9e : cr\u00e9dits \u00e0 l\u2019acte d\u00e8s 10 $ (1 \u00a2 par cr\u00e9dit) ; cr\u00e9dits valables un an.",
            "\u0644\u0627 \u062a\u0639\u0631\u0636 \u062e\u0637\u0629 \u0645\u062c\u0627\u0646\u064a\u0629: \u0631\u0635\u064a\u062f \u062f\u0641\u0639 \u0639\u0646\u062f \u0627\u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0645\u0646 10 $ (\u0633\u0646\u062a \u0644\u0643\u0644 \u0631\u0635\u064a\u062f)\u061b \u0648\u0627\u0644\u0631\u0635\u064a\u062f \u0635\u0627\u0644\u062d \u0644\u0633\u0646\u0629.",
        ),
        "paid": _loc(
            "Pay-as-you-go $10\u2013$1,000 \u00b7 Plus plan $24 in credits/mo.",
            "\u00c0 l\u2019acte 10\u20131 000 $ \u00b7 Offre Plus : 24 $ de cr\u00e9dits/mois.",
            "\u062f\u0641\u0639 \u0639\u0646\u062f \u0627\u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645 10\u20131000 $ \u00b7 \u062e\u0637\u0629 Plus: 24 $ \u0631\u0635\u064a\u062f\u064b\u0627 \u0634\u0647\u0631\u064a\u064b\u0627.",
        ),
        "models": ["Ideogram 4.6", "Ideogram 4.5", "Ideogram Vector", "GPT Image 2.6", "Nano Banana 2.1", "Seedance 2.5"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "No free tier; credits are consumed per generation.",
            "Pas d\u2019offre gratuite ; les cr\u00e9dits sont consomm\u00e9s \u00e0 chaque g\u00e9n\u00e9ration.",
            "\u0644\u0627 \u062a\u0648\u062c\u062f \u062e\u0637\u0629 \u0645\u062c\u0627\u0646\u064a\u0629\u061b \u0648\u064a\u064f\u0633\u062a\u0647\u0644\u0643 \u0627\u0644\u0631\u0635\u064a\u062f \u0645\u0639 \u0643\u0644 \u062a\u0648\u0644\u064a\u062f.",
        ),
        "sourceUrl": "https://ideogram.ai/pricing",
    },
    {
        "id": "runway", "name": "Runway", "vendor": "Runway", "category": "video",
        "url": "https://runwayml.com/pricing",
        "free": _loc(
            "Free $0: 125 one-time credits, a selection of generative models and 5 GB storage.",
            "Gratuit 0 $ : 125 cr\u00e9dits uniques, une s\u00e9lection de mod\u00e8les g\u00e9n\u00e9ratifs et 5 Go de stockage.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: 125 \u0631\u0635\u064a\u062f\u064b\u0627 \u0644\u0645\u0631\u0629 \u0648\u0627\u062d\u062f\u0629\u060c \u0648\u0645\u062c\u0645\u0648\u0639\u0629 \u0645\u062e\u062a\u0627\u0631\u0629 \u0645\u0646 \u0627\u0644\u0646\u0645\u0627\u0630\u062c\u060c \u06485 \u062c\u064a\u062c\u0627\u0628\u0627\u064a\u062a \u062a\u062e\u0632\u064a\u0646.",
        ),
        "paid": _loc(
            "Standard $12/mo annual ($15 monthly, 625 credits) \u00b7 Pro $28/$35 (2,250 credits) \u00b7 Max $76/$95 (9,500 credits).",
            "Standard 12 $/mois en annuel (15 $ mensuel, 625 cr\u00e9dits) \u00b7 Pro 28/35 $ (2 250 cr\u00e9dits) \u00b7 Max 76/95 $ (9 500 cr\u00e9dits).",
            "Standard 12 $/\u0634\u0647\u0631 \u0633\u0646\u0648\u064a\u064b\u0627 (15 $ \u0634\u0647\u0631\u064a\u064b\u0627\u060c 625 \u0631\u0635\u064a\u062f\u064b\u0627) \u00b7 Pro 28/35 $ (2250 \u0631\u0635\u064a\u062f\u064b\u0627) \u00b7 Max 76/95 $ (9500 \u0631\u0635\u064a\u062f).",
        ),
        "models": ["Gen-4.5", "HappyWan", "Kling 4.5", "Seedance 2.6", "Nano Banana Pro", "Runway Agent"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "Free credits are one-time only; they do not refresh monthly.",
            "Les cr\u00e9dits gratuits sont uniques ; ils ne se renouvellent pas chaque mois.",
            "\u0631\u0635\u064a\u062f \u0627\u0644\u062e\u0637\u0629 \u0627\u0644\u0645\u062c\u0627\u0646\u064a\u0629 \u0644\u0645\u0631\u0629 \u0648\u0627\u062d\u062f\u0629 \u0641\u0642\u0637 \u0648\u0644\u0627 \u064a\u062a\u062c\u062f\u062f \u0634\u0647\u0631\u064a\u064b\u0627.",
        ),
        "sourceUrl": "https://runwayml.com/pricing",
    },
    {
        "id": "midjourney", "name": "Midjourney", "vendor": "Midjourney", "category": "image",
        "url": "https://www.midjourney.com/plans",
        "free": _loc(
            "No free plan: paid subscription required.",
            "Pas d\u2019offre gratuite : abonnement payant requis.",
            "\u0644\u0627 \u062a\u0648\u062c\u062f \u062e\u0637\u0629 \u0645\u062c\u0627\u0646\u064a\u0629: \u064a\u0644\u0632\u0645 \u0627\u0634\u062a\u0631\u0627\u0643 \u0645\u062f\u0641\u0648\u0639.",
        ),
        "paid": _loc(
            "Basic $10/mo \u00b7 Standard $30/mo \u00b7 Pro $60/mo \u00b7 Mega $120/mo (annual \u221220%).",
            "Basic 10 $/mois \u00b7 Standard 30 $/mois \u00b7 Pro 60 $/mois \u00b7 Mega 120 $/mois (annuel \u221220 %).",
            "Basic 10 $/\u0634\u0647\u0631 \u00b7 Standard 30 $/\u0634\u0647\u0631 \u00b7 Pro 60 $/\u0634\u0647\u0631 \u00b7 Mega 120 $/\u0634\u0647\u0631 (\u0633\u0646\u0648\u064a\u064b\u0627 \u221220%).",
        ),
        "models": ["Midjourney images", "Midjourney video (Pro/Mega)", "Stealth Mode", "Style & character references"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "No free tier; images and videos are public unless you use Stealth Mode (Pro/Mega).",
            "Pas d\u2019offre gratuite ; images et vid\u00e9os sont publiques sauf en mode furtif (Pro/Mega).",
            "\u0644\u0627 \u062a\u0648\u062c\u062f \u062e\u0637\u0629 \u0645\u062c\u0627\u0646\u064a\u0629\u061b \u0648\u0627\u0644\u0635\u0648\u0631 \u0648\u0627\u0644\u0641\u064a\u062f\u064a\u0648\u0647\u0627\u062a \u0639\u0627\u0645\u0629 \u0625\u0644\u0627 \u0641\u064a \u0648\u0636\u0639 \u0627\u0644\u062a\u062e\u0641\u064a (Pro/Mega).",
        ),
        "sourceUrl": "https://docs.midjourney.com/hc/en-us/articles/27870484040333-Comparing-Midjourney-Plans",
    },
    {
        "id": "elevenlabs", "name": "ElevenLabs", "vendor": "ElevenLabs", "category": "audio",
        "url": "https://elevenlabs.io/pricing",
        "free": _loc(
            "Free $0: 10,000 credits/month, 3 Studio projects, voice design & SFX; non-commercial use.",
            "Gratuit 0 $ : 10 000 cr\u00e9dits/mois, 3 projets Studio, design de voix et SFX ; usage non commercial.",
            "\u0645\u062c\u0627\u0646\u064a 0 $: 10000 \u0631\u0635\u064a\u062f \u0634\u0647\u0631\u064a\u064b\u0627\u060c 3 \u0645\u0634\u0627\u0631\u064a\u0639 Studio\u060c \u062a\u0635\u0645\u064a\u0645 \u0623\u0635\u0648\u0627\u062a \u0648\u0645\u0624\u062b\u0631\u0627\u062a\u061b \u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u063a\u064a\u0631 \u062a\u062c\u0627\u0631\u064a.",
        ),
        "paid": _loc(
            "Starter $5/mo annual ($6 monthly, 30k credits) \u00b7 Creator $18.33/$22 (121k credits) \u00b7 Pro $82.50/$99.",
            "Starter 5 $/mois en annuel (6 $ mensuel, 30k cr\u00e9dits) \u00b7 Creator 18,33/22 $ (121k cr\u00e9dits) \u00b7 Pro 82,50/99 $.",
            "Starter 5 $/\u0634\u0647\u0631 \u0633\u0646\u0648\u064a\u064b\u0627 (6 $ \u0634\u0647\u0631\u064a\u064b\u0627\u060c 30 \u0623\u0644\u0641 \u0631\u0635\u064a\u062f) \u00b7 Creator 18.33/22 $ (121 \u0623\u0644\u0641 \u0631\u0635\u064a\u062f) \u00b7 Pro 82.50/99 $.",
        ),
        "models": ["Eleven v4", "Speech to Text", "Voice Cloning", "Dubbing Studio", "Music & SFX"],
        "payments": ["visa", "mastercard", "amex"], "paymentNote": CARD_NOTE,
        "watch": _loc(
            "Free credits are non-commercial; voice cloning requires explicit consent.",
            "Les cr\u00e9dits gratuits sont non commerciaux ; le clonage de voix exige un consentement explicite.",
            "\u0631\u0635\u064a\u062f \u0627\u0644\u062e\u0637\u0629 \u0627\u0644\u0645\u062c\u0627\u0646\u064a\u0629 \u063a\u064a\u0631 \u062a\u062c\u0627\u0631\u064a\u061b \u0648\u0627\u0633\u062a\u0646\u0633\u0627\u062e \u0627\u0644\u0635\u0648\u062a \u064a\u062a\u0637\u0644\u0628 \u0645\u0648\u0627\u0641\u0642\u0629 \u0635\u0631\u064a\u062d\u0629.",
        ),
        "sourceUrl": "https://elevenlabs.io/pricing",
    },
]

ALL_COUNTRY_CODES = [c["code"] for c in COUNTRIES]
for _app in APPS:
    _app["hasFree"] = _app["id"] not in {"ideogram", "midjourney"}
    _app.setdefault("countries", list(ALL_COUNTRY_CODES))
    if _app["id"] == "deepl":
        _app["localPayments"] = {"FR": ["sepa"], "DE": ["sepa"], "ES": ["sepa"]}
    if _app["id"] == "google_ai":
        _app["localPricing"] = {
            "DZ": _loc(
                "Plus DZD 675/mo · Pro DZD 2,700/mo · Ultra from DZD 13,500/mo (local price)",
                "Plus 675 DZD/mois · Pro 2 700 DZD/mois · Ultra dès 13 500 DZD/mois (prix local)",
                "Plus 675 DZD/شهر · Pro 2700 DZD/شهر · Ultra ابتداءً من 13500 DZD/شهر (السعر المحلي)",
            )
        }

# Ready-to-copy prompts, needs and picks per profile
PROFILES = [
    {
        "id": "ecommerce",
        "label": _loc("E-commerce", "E-commerce", "\u0627\u0644\u062a\u062c\u0627\u0631\u0629 \u0627\u0644\u0625\u0644\u0643\u062a\u0631\u0648\u0646\u064a\u0629"),
        "icon": "\U0001F6D2",
        "needs": [
            _loc("Product photos", "Photos produit", "\u0635\u0648\u0631 \u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a"),
            _loc("Video ads", "Publicit\u00e9s vid\u00e9o", "\u0625\u0639\u0644\u0627\u0646\u0627\u062a \u0641\u064a\u062f\u064a\u0648"),
            _loc("Product descriptions", "Descriptions produit", "\u0623\u0648\u0635\u0627\u0641 \u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a"),
            _loc("Customer replies", "R\u00e9ponses clients", "\u0631\u062f\u0648\u062f \u0627\u0644\u0639\u0645\u0644\u0627\u0621"),
        ],
        "picks": {
            "best": {"app": "google_ai", "why": _loc(
                "Gemini 4 Neon + Nano Banana 3 for product photos, Veo for video ads, Gemini in Gmail for customer replies.",
                "Gemini 4 Neon + Nano Banana 3 pour les photos produit, Veo pour les publicit\u00e9s vid\u00e9o, Gemini dans Gmail pour les r\u00e9ponses clients.",
                "Gemini 4 Neon \u0648Nano Banana 3 \u0644\u0635\u0648\u0631 \u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a\u060c \u0648Veo \u0644\u0644\u0625\u0639\u0644\u0627\u0646\u0627\u062a\u060c \u0648Gemini \u0641\u064a Gmail \u0644\u0644\u0631\u062f\u0648\u062f.",
            )},
            "value": {"app": "canva", "why": _loc(
                "Cheap all-in-one studio: product photo cleanup, templates, video ads and social posts with limited AI credits.",
                "Studio tout-en-un \u00e9conomique : retouche photo produit, mod\u00e8les, publicit\u00e9s vid\u00e9o et posts sociaux avec cr\u00e9dits IA limit\u00e9s.",
                "\u0627\u0633\u062a\u0648\u062f\u064a\u0648 \u0634\u0627\u0645\u0644 \u0627\u0642\u062a\u0635\u0627\u062f\u064a: \u062a\u0646\u0642\u064a\u062d \u0635\u0648\u0631 \u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a \u0648\u0642\u0648\u0627\u0644\u0628 \u0648\u0625\u0639\u0644\u0627\u0646\u0627\u062a \u0641\u064a\u062f\u064a\u0648 \u0648\u0645\u0646\u0634\u0648\u0631\u0627\u062a \u0628\u0631\u0635\u064a\u062f \u0630\u0643\u0627\u0621 \u0645\u062d\u062f\u0648\u062f.",
            )},
            "free": {"app": "chatgpt", "why": _loc(
                "Free GPT-6 chats for product descriptions and customer replies, plus limited image creation.",
                "Chats GPT-6 gratuits pour les descriptions produit et r\u00e9ponses clients, plus cr\u00e9ation d\u2019images limit\u00e9e.",
                "\u0645\u062d\u0627\u062f\u062b\u0627\u062a GPT-6 \u0645\u062c\u0627\u0646\u064a\u0629 \u0644\u0623\u0648\u0635\u0627\u0641 \u0627\u0644\u0645\u0646\u062a\u062c\u0627\u062a \u0648\u0631\u062f\u0648\u062f \u0627\u0644\u0639\u0645\u0644\u0627\u0621\u060c \u0645\u0639 \u062a\u0648\u0644\u064a\u062f \u0635\u0648\u0631 \u0645\u062d\u062f\u0648\u062f.",
            )},
        },
        "prompts": [
            {"title": _loc("Premium product photo", "Photo produit premium", "\u0635\u0648\u0631\u0629 \u0645\u0646\u062a\u062c \u0627\u062d\u062a\u0631\u0627\u0641\u064a\u0629"),
             "text": _loc(
                "Create a square 1:1 e-commerce product photo of [PRODUCT] on a light stone podium, soft studio lighting, natural shadow, clean beige background, readable label, high-end commercial photography.",
                "Cr\u00e9e une photo produit e-commerce carr\u00e9e 1:1 de [PRODUIT] sur un podium en pierre claire, lumi\u00e8re studio douce, ombre naturelle, fond beige \u00e9pur\u00e9, \u00e9tiquette lisible, photographie commerciale haut de gamme.",
                "\u0623\u0646\u0634\u0626 \u0635\u0648\u0631\u0629 \u0645\u0646\u062a\u062c \u062a\u062c\u0627\u0631\u0629 \u0625\u0644\u0643\u062a\u0631\u0648\u0646\u064a\u0629 \u0645\u0631\u0628\u0639\u0629 1:1 \u0644\u0640[PRODUIT] \u0639\u0644\u0649 \u0645\u0646\u0635\u0629 \u062d\u062c\u0631\u064a\u0629 \u0641\u0627\u062a\u062d\u0629\u060c \u0625\u0636\u0627\u0621\u0629 \u0627\u0633\u062a\u0648\u062f\u064a\u0648 \u0646\u0627\u0639\u0645\u0629\u060c \u0638\u0644 \u0637\u0628\u064a\u0639\u064a\u060c \u062e\u0644\u0641\u064a\u0629 \u0628\u064a\u062c\u0629 \u0646\u0638\u064a\u0641\u0629\u060c \u0645\u0644\u0635\u0642 \u0648\u0627\u0636\u062d\u060c \u062a\u0635\u0648\u064a\u0631 \u062a\u062c\u0627\u0631\u064a \u0631\u0627\u0642\u064a.",
             )},
            {"title": _loc("Product listing + customer reply", "Fiche produit + r\u00e9ponse client", "\u0628\u0637\u0627\u0642\u0629 \u0645\u0646\u062a\u062c + \u0631\u062f \u0639\u0644\u0649 \u0639\u0645\u064a\u0644"),
             "text": _loc(
                "Write a French e-commerce listing for [PRODUCT]: SEO title (max 60 characters), 5 benefit bullets, a 120-word description and a 3-question FAQ. Then write an empathetic reply to a customer asking where their order is.",
                "R\u00e9dige une fiche produit e-commerce en fran\u00e7ais pour [PRODUIT] : titre SEO (60 caract\u00e8res max), 5 puces b\u00e9n\u00e9fices, description de 120 mots, FAQ de 3 questions. Puis r\u00e9dige une r\u00e9ponse empathique \u00e0 un client qui demande o\u00f9 en est sa commande.",
                "\u0627\u0643\u062a\u0628 \u0628\u0637\u0627\u0642\u0629 \u0645\u0646\u062a\u062c \u0644\u0645\u062a\u062c\u0631 \u0625\u0644\u0643\u062a\u0631\u0648\u0646\u064a \u0644\u0640[PRODUIT]: \u0639\u0646\u0648\u0627\u0646 SEO (\u062d\u062a\u0649 60 \u062d\u0631\u0641\u064b\u0627)\u060c 5 \u0646\u0642\u0627\u0637 \u0641\u0627\u0626\u062f\u0629\u060c \u0648\u0635\u0641 \u0645\u0646 120 \u0643\u0644\u0645\u0629\u060c \u0648\u0623\u0633\u0626\u0644\u0629 \u0634\u0627\u0626\u0639\u0629 (3). \u062b\u0645 \u0627\u0643\u062a\u0628 \u0631\u062f\u064b\u0627 \u0645\u062a\u0639\u0627\u0637\u0641\u064b\u0627 \u0644\u0639\u0645\u064a\u0644 \u064a\u0633\u0623\u0644 \u0639\u0646 \u0637\u0644\u0628\u064a\u062a\u0647.",
             )},
        ],
        "example": "product",
    },
    {
        "id": "marketing",
        "label": _loc("Marketing & creators", "Marketing & cr\u00e9ateurs", "\u0627\u0644\u062a\u0633\u0648\u064a\u0642 \u0648\u0635\u0646\u0627\u0639 \u0627\u0644\u0645\u062d\u062a\u0648\u0649"),
        "icon": "\U0001F3AC",
        "needs": [
            _loc("Social posts", "Posts r\u00e9seaux sociaux", "\u0645\u0646\u0634\u0648\u0631\u0627\u062a \u0627\u0644\u062a\u0648\u0627\u0635\u0644"),
            _loc("Voice-over", "Voix off", "\u062a\u0639\u0644\u064a\u0642 \u0635\u0648\u062a\u064a"),
            _loc("Subtitles", "Sous-titres", "\u062a\u0631\u062c\u0645\u0629 \u0633\u0631\u064a\u0629/\u0645\u0644\u0627\u062d\u0642"),
            _loc("Editing", "Montage", "\u0645\u0648\u0646\u062a\u0627\u062c"),
        ],
        "picks": {
            "best": {"app": "canva", "why": _loc(
                "One studio for social posts, templates, video editing, background removal and AI voice tools.",
                "Un seul studio pour les posts sociaux, mod\u00e8les, montage vid\u00e9o, d\u00e9tourage et voix IA.",
                "\u0627\u0633\u062a\u0648\u062f\u064a\u0648 \u0648\u0627\u062d\u062f \u0644\u0645\u0646\u0634\u0648\u0631\u0627\u062a \u0627\u0644\u062a\u0648\u0627\u0635\u0644 \u0648\u0627\u0644\u0642\u0648\u0627\u0644\u0628 \u0648\u0645\u0648\u0646\u062a\u0627\u062c \u0627\u0644\u0641\u064a\u062f\u064a\u0648 \u0648\u0625\u0632\u0627\u0644\u0629 \u0627\u0644\u062e\u0644\u0641\u064a\u0629 \u0648\u0627\u0644\u0623\u0635\u0648\u0627\u062a.",
            )},
            "value": {"app": "capcut", "why": _loc(
                "Fast editing, automatic subtitles, templates and Seedance video generation for $11/month.",
                "Montage rapide, sous-titres automatiques, mod\u00e8les et g\u00e9n\u00e9ration vid\u00e9o Seedance pour 11 $/mois.",
                "\u0645\u0648\u0646\u062a\u0627\u062c \u0633\u0631\u064a\u0639 \u0648\u062a\u0631\u062c\u0645\u0629 \u062a\u0644\u0642\u0627\u0626\u064a\u0629 \u0648\u0642\u0648\u0627\u0644\u0628 \u0648\u062a\u0648\u0644\u064a\u062f \u0641\u064a\u062f\u064a\u0648 Seedance \u0628\u0640 11 $/u0634\u0647\u0631.",
            )},
            "free": {"app": "pika", "why": _loc(
                "Free trial credits to test top video and image models with no watermark before upgrading.",
                "Cr\u00e9dits d\u2019essai gratuits pour tester les meilleurs mod\u00e8les vid\u00e9o/image sans filigrane avant de payer.",
                "\u0631\u0635\u064a\u062f \u062a\u062c\u0631\u064a\u0628\u064a \u0645\u062c\u0627\u0646\u064a \u0644\u0627\u062e\u062a\u0628\u0627\u0631 \u0623\u0641\u0636\u0644 \u0646\u0645\u0627\u0630\u062c \u0627\u0644\u0641\u064a\u062f\u064a\u0648 \u0648\u0627\u0644\u0635\u0648\u0631 \u0628\u062f\u0648\u0646 \u0639\u0644\u0627\u0645\u0629 \u0645\u0627\u0626\u064a\u0629 \u0642\u0628\u0644 \u0627\u0644\u0627\u0634\u062a\u0631\u0627\u0643.",
            )},
        },
        "prompts": [
            {"title": _loc("5-post social calendar", "Calendrier de 5 posts", "\u062e\u0637\u0629 5 \u0645\u0646\u0634\u0648\u0631\u0627\u062a"),
             "text": _loc(
                "Create a 5-post Instagram/TikTok calendar for [BRAND/PRODUCT]: hook, caption, 5 hashtags, visual idea and on-screen text for each post. Keep the tone [TONE].",
                "Cr\u00e9e un calendrier de 5 posts Instagram/TikTok pour [MARQUE/PRODUIT] : accroche, l\u00e9gende, 5 hashtags, id\u00e9e visuelle et texte \u00e0 l\u2019\u00e9cran pour chaque post. Ton : [TON].",
                "\u0623\u0646\u0634\u0626 \u062e\u0637\u0629 5 \u0645\u0646\u0634\u0648\u0631\u0627\u062a \u0644\u0640Instagram/TikTok \u0644\u0640[\u0627\u0644\u0639\u0644\u0627\u0645\u0629/\u0627\u0644\u0645\u0646\u062a\u062c]: \u062c\u0645\u0644\u0629 \u062c\u0630\u0628\u060c \u0646\u0635\u060c 5 \u0647\u0627\u0634\u062a\u0627\u063a\u0627\u062a\u060c \u0641\u0643\u0631\u0629 \u0628\u0635\u0631\u064a\u0629 \u0648\u0646\u0635 \u0639\u0644\u0649 \u0627\u0644\u0634\u0627\u0634\u0629 \u0644\u0643\u0644 \u0645\u0646\u0634\u0648\u0631. \u0627\u0644\u0646\u0628\u0631\u0629: [\u0627\u0644\u0646\u0628\u0631\u0629].",
             )},
            {"title": _loc("30-second voice-over + SRT", "Voix off 30 s + SRT", "\u062a\u0639\u0644\u064a\u0642 30 \u062b\u0627\u0646\u064a\u0629 + SRT"),
             "text": _loc(
                "Write a 30-second video ad script for [PRODUCT] with 3 shots, an energetic voice-over and an on-screen text line per shot. Then output the matching SRT subtitles (max 42 characters per line).",
                "\u00c9cris un script de pub vid\u00e9o de 30 secondes pour [PRODUIT] avec 3 plans, une voix off dynamique et une phrase \u00e0 l\u2019\u00e9cran par plan. Puis g\u00e9n\u00e8re les sous-titres SRT correspondants (42 caract\u00e8res max par ligne).",
                "\u0627\u0643\u062a\u0628 \u0633\u0643\u0631\u064a\u0628\u062a \u0625\u0639\u0644\u0627\u0646 \u0641\u064a\u062f\u064a\u0648 \u0645\u062f\u062a\u0647 30 \u062b\u0627\u0646\u064a\u0629 \u0644\u0640[PRODUIT] \u0628\u0640 3 \u0645\u0634\u0627\u0647\u062f \u0648\u062a\u0639\u0644\u064a\u0642 \u0635\u0648\u062a\u064a \u0646\u0634\u0637 \u0648\u0646\u0635 \u0639\u0644\u0649 \u0627\u0644\u0634\u0627\u0634\u0629 \u0644\u0643\u0644 \u0645\u0634\u0647\u062f. \u062b\u0645 \u0623\u0646\u062a\u062c \u0645\u0644\u0641 \u0627\u0644\u062a\u0631\u062c\u0645\u0629 SRT (42 \u062d\u0631\u0641\u064b\u0627 \u0643\u062d\u062f \u0623\u0642\u0635\u0649 \u0644\u0643\u0644 \u0633\u0637\u0631).",
             )},
        ],
        "example": "social",
    },
    {
        "id": "students",
        "label": _loc("Students & teachers", "\u00c9tudiants & enseignants", "\u0627\u0644\u0637\u0644\u0627\u0628 \u0648\u0627\u0644\u0645\u0639\u0644\u0645\u0648\u0646"),
        "icon": "\U0001F393",
        "needs": [
            _loc("Explanations", "Explications", "\u0634\u0631\u0648\u062d\u0627\u062a"),
            _loc("Summaries", "R\u00e9sum\u00e9s", "\u0645\u0644\u062e\u0635\u0627\u062a"),
            _loc("Exercises", "Exercices", "\u062a\u0645\u0627\u0631\u064a\u0646"),
            _loc("Slides", "Diapositives", "\u0634\u0631\u0627\u0626\u062d"),
        ],
        "picks": {
            "best": {"app": "chatgpt", "why": _loc(
                "GPT-6.3 explains step by step, generates exercises with answers and helps turn notes into slides.",
                "GPT-6.3 explique pas \u00e0 pas, g\u00e9n\u00e8re des exercices corrig\u00e9s et transforme les notes en diapositives.",
                "GPT-6.3 \u064a\u0634\u0631\u062d \u062e\u0637\u0648\u0629 \u0628\u062e\u0637\u0648\u0629 \u0648\u064a\u0648\u0644\u0651\u062f \u062a\u0645\u0627\u0631\u064a\u0646 \u0645\u0639 \u0627\u0644\u062d\u0644\u0648\u0644 \u0648\u064a\u0633\u0627\u0639\u062f \u0641\u064a \u062a\u062d\u0648\u064a\u0644 \u0627\u0644\u0645\u0644\u0627\u062d\u0638\u0627\u062a \u0625\u0644\u0649 \u0634\u0631\u0627\u0626\u062d.",
            )},
            "value": {"app": "google_ai", "why": _loc(
                "Google AI Plus brings Gemini Helium, Gemini in Docs/Slides and upgraded Gemini Notebook for about $5/month.",
                "Google AI Plus apporte Gemini Helium, Gemini dans Docs/Slides et Gemini Notebook renforc\u00e9 pour environ 5 $/mois.",
                "\u064a\u0648\u0641\u0631 Google AI Plus \u0646\u0645\u0648\u0630\u062c Gemini Helium \u0648Gemini \u0641\u064a Docs/Slides \u0648Gemini Notebook \u0645\u0639\u0632\u0632\u064b\u0627 \u0628\u0646\u062d\u0648 5 $/\u0634\u0647\u0631.",
            )},
            "free": {"app": "notebooklm", "why": _loc(
                "Upload your course PDFs: source-grounded summaries, study guides, mind maps and audio overviews, up to 50 sources per notebook.",
                "Importez vos PDF de cours : r\u00e9sum\u00e9s fond\u00e9s sur vos sources, fiches de r\u00e9vision, cartes mentales et aper\u00e7us audio, jusqu\u2019\u00e0 50 sources par carnet.",
                "\u0627\u0631\u0641\u0639 \u0645\u0644\u0641\u0627\u062a PDF \u0644\u0644\u062f\u0631\u0648\u0633: \u0645\u0644\u062e\u0635\u0627\u062a \u0645\u0633\u062a\u0646\u062f\u0629 \u0625\u0644\u0649 \u0645\u0635\u0627\u062f\u0631\u0643\u060c \u0648\u0623\u062f\u0644\u0629 \u0645\u0631\u0627\u062c\u0639\u0629\u060c \u0648\u062e\u0631\u0627\u0626\u0637 \u0630\u0647\u0646\u064a\u0629\u060c \u0648\u0645\u0644\u062e\u0635\u0627\u062a \u0635\u0648\u062a\u064a\u0629\u060c \u062d\u062a\u0649 50 \u0645\u0635\u062f\u0631\u064b\u0627 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631.",
            )},
        },
        "prompts": [
            {"title": _loc("Explain simply", "Expliquer simplement", "\u0634\u0631\u062d \u0628\u0628\u0633\u0627\u0637\u0629"),
             "text": _loc(
                "Explain [CONCEPT] to a 15-year-old: a 2-sentence definition, a concrete analogy, a worked example step by step, then 3 common mistakes and how to avoid them.",
                "Explique [CONCEPT] \u00e0 un \u00e9l\u00e8ve de 15 ans : d\u00e9finition en 2 phrases, analogie concr\u00e8te, exemple r\u00e9solu \u00e9tape par \u00e9tape, puis 3 erreurs fr\u00e9quentes et comment les \u00e9viter.",
                "\u0627\u0634\u0631\u062d [\u0627\u0644\u0645\u0641\u0647\u0648\u0645] \u0644\u0637\u0627\u0644\u0628 \u0639\u0645\u0631\u0647 15 \u0633\u0646\u0629: \u062a\u0639\u0631\u064a\u0641 \u0641\u064a \u062c\u0645\u0644\u062a\u064a\u0646\u060c \u0645\u0642\u0627\u0631\u0646\u0629 \u0645\u0644\u0645\u0648\u0633\u0629\u060c \u0645\u062b\u0627\u0644 \u0645\u062d\u0644\u0648\u0644 \u062e\u0637\u0648\u0629 \u0628\u062e\u0637\u0648\u0629\u060c \u062b\u0645 3 \u0623\u062e\u0637\u0627\u0621 \u0634\u0627\u0626\u0639\u0629 \u0648\u0637\u0631\u064a\u0642\u0629 \u062a\u062c\u0646\u0628\u0647\u0627.",
             )},
            {"title": _loc("Revision sheet + exercises", "Fiche de r\u00e9vision + exercices", "\u0628\u0637\u0627\u0642\u0629 \u0645\u0631\u0627\u062c\u0639\u0629 + \u062a\u0645\u0627\u0631\u064a\u0646"),
             "text": _loc(
                "From [DOCUMENT/CHAPTER], create a 10-point revision sheet, 5 comprehension questions, 3 progressive exercises with answers and an 8-slide lesson outline.",
                "\u00c0 partir de [DOCUMENT/CHAPITRE], cr\u00e9e une fiche de r\u00e9vision de 10 points cl\u00e9s, 5 questions de compr\u00e9hension, 3 exercices progressifs avec corrig\u00e9s et un plan de 8 diapositives pour la classe.",
                "\u0627\u0646\u0637\u0644\u0627\u0642\u064b\u0627 \u0645\u0646 [\u0627\u0644\u0645\u0633\u062a\u0646\u062f/\u0627\u0644\u0641\u0635\u0644]\u060c \u0623\u0646\u0634\u0626 \u0628\u0637\u0627\u0642\u0629 \u0645\u0631\u0627\u062c\u0639\u0629 \u0645\u0646 10 \u0646\u0642\u0627\u0637\u060c \u06485 \u0623\u0633\u0626\u0644\u0629 \u0641\u0647\u0645\u060c \u06483 \u062a\u0645\u0627\u0631\u064a\u0646 \u0645\u062a\u062f\u0631\u062c\u0629 \u0645\u0639 \u0627\u0644\u062d\u0644\u0648\u0644\u060c \u0648\u062e\u0637\u0629 \u062f\u0631\u0633 \u0645\u0646 8 \u0634\u0631\u0627\u0626\u062d.",
             )},
        ],
        "example": "study",
    },
    {
        "id": "developers",
        "label": _loc("Developers", "D\u00e9veloppeurs", "\u0627\u0644\u0645\u0637\u0648\u0631\u0648\u0646"),
        "icon": "\U0001F4BB",
        "needs": [
            _loc("Websites", "Sites web", "\u0645\u0648\u0627\u0642\u0639 \u0648\u064a\u0628"),
            _loc("Debugging", "D\u00e9bogage", "\u062a\u0635\u062d\u064a\u062d \u0627\u0644\u0623\u062e\u0637\u0627\u0621"),
            _loc("Automation", "Automatisation", "\u0623\u062a\u0645\u062a\u0629"),
        ],
        "picks": {
            "best": {"app": "claude", "why": _loc(
                "Claude Pro adds Opus 5.6 and Claude Code for long coding sessions, refactors and agentic debugging.",
                "Claude Pro ajoute Opus 5.6 et Claude Code pour les longues sessions de code, les refactorings et le débogage agentique.",
                "يضيف Claude Pro نموذج Opus 5.6 وClaude Code لجلسات البرمجة الطويلة وإعادة الهيكلة وتصحيح الأخطاء الوكيلي.",
            )},
            "value": {"app": "chatgpt", "why": _loc(
                "ChatGPT Go at $5/month: GPT-6 models, more messages and Codex access for everyday coding and automation.",
                "ChatGPT Go \u00e0 5 $/mois : mod\u00e8les GPT-6, plus de messages et acc\u00e8s Codex pour le code et l\u2019automatisation au quotidien.",
                "ChatGPT Go \u0628\u0640 5 $/\u0634\u0647\u0631: \u0646\u0645\u0627\u0630\u062c GPT-6 \u0648\u0631\u0633\u0627\u0626\u0644 \u0623\u0643\u062b\u0631 \u0648\u0648\u0635\u0648\u0644 Codex \u0644\u0644\u0628\u0631\u0645\u062c\u0629 \u0648\u0627\u0644\u0623\u062a\u0645\u062a\u0629 \u0627\u0644\u064a\u0648\u0645\u064a\u0629.",
            )},
            "free": {"app": "google_ai", "why": _loc(
                "Free Gemini access for code snippets, error explanations, regex and simple script automation.",
                "Acc\u00e8s Gemini gratuit pour les extraits de code, explications d\u2019erreurs, regex et scripts d\u2019automatisation simples.",
                "\u0648\u0635\u0648\u0644 \u0645\u062c\u0627\u0646\u064a \u0625\u0644\u0649 Gemini \u0644\u0645\u0642\u0627\u0637\u0639 \u0627\u0644\u0634\u0641\u0631\u0629 \u0648\u0634\u0631\u062d \u0627\u0644\u0623\u062e\u0637\u0627\u0621 \u0648\u0627\u0644\u062a\u0639\u0628\u064a\u0631\u0627\u062a \u0627\u0644\u0646\u0645\u0637\u064a\u0629 \u0648\u0627\u0644\u0623\u062a\u0645\u062a\u0629 \u0627\u0644\u0628\u0633\u064a\u0637\u0629.",
            )},
        },
        "prompts": [
            {"title": _loc("Root-cause debugging", "D\u00e9bogage par cause racine", "\u062a\u0635\u062d\u064a\u062d \u0627\u0644\u062e\u0637\u0623"),
             "text": _loc(
                "Act as a senior developer. Here is the error and code: [PASTE]. 1) explain the root cause in 3 sentences, 2) give the minimal fix as a diff, 3) add a test that fails before and passes after.",
                "Agis comme un d\u00e9veloppeur senior. Voici l\u2019erreur et le code : [COLLER]. 1) explique la cause racine en 3 phrases, 2) propose le correctif minimal sous forme de diff, 3) ajoute un test qui \u00e9choue avant et passe apr\u00e8s.",
                "\u062a\u0635\u0631\u0641 \u0643\u0645\u0637\u0648\u0631 \u0628\u0631\u0645\u062c\u0629 \u0623\u0648\u0644: \u0647\u0630\u0627 \u0627\u0644\u062e\u0637\u0623 \u0648\u0627\u0644\u0643\u0648\u062f [\u0627\u0644\u0635\u0642]. 1) \u0627\u0634\u0631\u062d \u0627\u0644\u0633\u0628\u0628 \u0627\u0644\u062c\u0630\u0631\u064a \u0641\u064a 3 \u062c\u0645\u0644\u060c 2) \u0627\u0642\u062a\u0631\u062d \u0623\u0635\u063a\u0631 \u0625\u0635\u0644\u0627\u062d \u0639\u0644\u0649 \u0634\u0643\u0644 diff\u060c 3) \u0623\u0636\u0641 \u0627\u062e\u062a\u0628\u0627\u0631\u064b\u0627 \u064a\u0641\u0634\u0644 \u0642\u0628\u0644 \u0648\u064a\u0646\u062c\u062d \u0628\u0639\u062f.",
             )},
            {"title": _loc("Landing page + automation", "Landing page + automatisation", "\u0635\u0641\u062d\u0629 \u0647\u0628\u0648\u0637 + \u0623\u062a\u0645\u062a\u0629"),
             "text": _loc(
                "Build a responsive HTML/CSS/JS landing page for [PRODUCT] with hero, benefits, testimonials and a signup form. Add a script that sends each signup to [TOOL] and document the environment variables.",
                "Cr\u00e9e une landing page responsive HTML/CSS/JS pour [PRODUIT] avec h\u00e9ros, b\u00e9n\u00e9fices, t\u00e9moignages et formulaire d\u2019inscription. Ajoute un script qui envoie chaque inscription vers [OUTIL] et documente les variables d\u2019environnement.",
                "\u0623\u0646\u0634\u0626 \u0635\u0641\u062d\u0629 \u0647\u0628\u0648\u0637 \u0645\u062a\u062c\u0627\u0648\u0628\u0629 HTML/CSS/JS \u0644\u0640[PRODUIT] \u0645\u0639 \u0642\u0633\u0645 \u0631\u0626\u064a\u0633\u064a \u0648\u0641\u0648\u0627\u0626\u062f \u0648\u0634\u0647\u0627\u062f\u0627\u062a \u0648\u0646\u0645\u0648\u0630\u062c \u062a\u0633\u062c\u064a\u0644. \u0623\u0636\u0641 \u0633\u0643\u0631\u064a\u0628\u062a\u064b\u0627 \u064a\u0631\u0633\u0644 \u0643\u0644 \u062a\u0633\u062c\u064a\u0644 \u0625\u0644\u0649 [\u0627\u0644\u0623\u062f\u0627\u0629] \u0648\u0648\u062b\u0651\u0642 \u0645\u062a\u063a\u064a\u0631\u0627\u062a \u0627\u0644\u0628\u064a\u0626\u0629.",
             )},
        ],
        "example": "developers",
    },
    {
        "id": "designers",
        "label": _loc("Designers", "Designers", "\u0627\u0644\u0645\u0635\u0645\u0645\u0648\u0646"),
        "icon": "\U0001F3A8",
        "needs": [
            _loc("Logos", "Logos", "\u0634\u0639\u0627\u0631\u0627\u062a"),
            _loc("Mockups", "Mockups", "\u0646\u0645\u0627\u0630\u062c \u0639\u0631\u0636"),
            _loc("Text inside images", "Texte dans les images", "\u0646\u0635\u0648\u0635 \u062f\u0627\u062e\u0644 \u0627\u0644\u0635\u0648\u0631"),
        ],
        "picks": {
            "best": {"app": "chatgpt", "why": _loc(
                "GPT Image 2.6 Sunburst & Flare top the Arena Elo for image quality; strong at mockups and legible text in images.",
                "GPT Image 2.6 Sunburst et Flare dominent l\u2019Elo de l\u2019Ar\u00e8ne image ; solides sur les mockups et le texte lisible dans les images.",
                "\u064a\u062a\u0635\u062f\u0631 GPT Image 2.6 Sunburst \u0648Flare \u062a\u0631\u062a\u064a\u0628 Elo \u0644\u0644\u0635\u0648\u0631\u061b \u0648\u0647\u0645\u0627 \u0642\u0648\u064a\u0627\u0646 \u0641\u064a \u0646\u0645\u0627\u0630\u062c \u0627\u0644\u0639\u0631\u0636 \u0648\u0627\u0644\u0646\u0635\u0648\u0635 \u0627\u0644\u0648\u0627\u0636\u062d\u0629 \u062f\u0627\u062e\u0644 \u0627\u0644\u0635\u0648\u0631.",
            )},
            "value": {"app": "google_ai", "why": _loc(
                "Nano Banana 3 is #5 in image Elo at about one-sixth the API price of the leader, bundled in Google AI Plus for ~$5/month.",
                "Nano Banana 3 est n\u00b0 5 de l\u2019Elo image pour environ un sixi\u00e8me du prix API du leader, inclus dans Google AI Plus pour ~5 $/mois.",
                "Nano Banana 3 \u0641\u064a \u0627\u0644\u0645\u0631\u062a\u0628\u0629 5 \u0641\u064a Elo \u0627\u0644\u0635\u0648\u0631 \u0628\u0646\u062d\u0648 \u0633\u062f\u0633 \u0633\u0639\u0631 API \u0644\u0644\u0645\u062a\u0635\u062f\u0631\u060c \u0648\u0645\u062a\u0627\u062d \u0636\u0645\u0646 Google AI Plus \u0628\u0646\u062d\u0648 5 $/\u0634\u0647\u0631.",
            )},
            "free": {"app": "canva", "why": _loc(
                "Free design editor with templates, mockups, logo tools and limited AI credits for quick explorations.",
                "\u00c9diteur gratuit avec mod\u00e8les, mockups, outils logo et cr\u00e9dits IA limit\u00e9s pour explorer rapidement.",
                "\u0645\u062d\u0631\u0631 \u0645\u062c\u0627\u0646\u064a \u0628\u0642\u0648\u0627\u0644\u0628 \u0648\u0646\u0645\u0627\u0630\u062c \u0639\u0631\u0636 \u0648\u0623\u062f\u0648\u0627\u062a \u0634\u0639\u0627\u0631\u0627\u062a \u0648\u0631\u0635\u064a\u062f \u0630\u0643\u0627\u0621 \u0645\u062d\u062f\u0648\u062f \u0644\u0644\u0627\u0633\u062a\u0643\u0634\u0627\u0641 \u0627\u0644\u0633\u0631\u064a\u0639.",
            )},
        },
        "prompts": [
            {"title": _loc("Logo + app icon", "Logo + ic\u00f4ne d\u2019app", "\u0634\u0639\u0627\u0631 + \u0623\u064a\u0642\u0648\u0646\u0629"),
             "text": _loc(
                "Design a minimalist logo for [BRAND]: simple geometric symbol + wordmark, 3 black-and-white concepts on transparent background, vector style; then derive a banner and an app icon.",
                "Con\u00e7ois un logo minimaliste pour [MARQUE] : symbole g\u00e9om\u00e9trique simple + wordmark, 3 propositions noir et blanc sur fond transparent, style vectoriel ; puis d\u00e9cline en banni\u00e8re et ic\u00f4ne d\u2019application.",
                "\u0635\u0645\u0651\u0645 \u0634\u0639\u0627\u0631\u064b\u0627 \u0628\u0633\u064a\u0637\u064b\u0627 \u0644\u0640[\u0627\u0644\u0639\u0644\u0627\u0645\u0629]: \u0631\u0645\u0632 \u0647\u0646\u062f\u0633\u064a \u0628\u0633\u064a\u0637 + \u0627\u0633\u0645\u060c 3 \u0645\u0642\u062a\u0631\u062d\u0627\u062a \u0623\u0628\u064a\u0636 \u0648\u0623\u0633\u0648\u062f \u0639\u0644\u0649 \u062e\u0644\u0641\u064a\u0629 \u0634\u0641\u0627\u0641\u0629\u060c \u0628\u0623\u0633\u0644\u0648\u0628 \u0645\u062a\u062c\u0647\u060c \u062b\u0645 \u0627\u0634\u062a\u0642 \u0644\u0627\u0641\u062a\u0629 \u0648\u0623\u064a\u0642\u0648\u0646\u0629 \u062a\u0637\u0628\u064a\u0642.",
             )},
            {"title": _loc("Mockup with exact text", "Mockup avec texte exact", "\u0646\u0645\u0648\u0630\u062c \u0639\u0631\u0636 \u0628\u0646\u0635 \u062f\u0642\u064a\u0642"),
             "text": _loc(
                "Generate a realistic mockup of [PRODUCT] on a light wooden desk, natural window light, with the exact text \u201c[TEXT]\u201d perfectly legible on the label, 4:5 framing, advertising photo style.",
                "G\u00e9n\u00e8re un mockup r\u00e9aliste de [PRODUIT] sur un bureau en bois clair, lumi\u00e8re naturelle de fen\u00eatre, avec le texte exact \u00ab [TEXTE] \u00bb parfaitement lisible sur l\u2019\u00e9tiquette, cadrage 4:5, style photo publicitaire.",
                "\u0648\u0644\u0651\u062f \u0646\u0645\u0648\u0630\u062c \u0639\u0631\u0636 \u0648\u0627\u0642\u0639\u064a\u064b\u0627 \u0644\u0640[PRODUIT] \u0639\u0644\u0649 \u0645\u0643\u062a\u0628 \u062e\u0634\u0628\u064a \u0641\u0627\u062a\u062d\u060c \u0628\u0625\u0636\u0627\u0621\u0629 \u0646\u0627\u0641\u0630\u0629 \u0637\u0628\u064a\u0639\u064a\u0629\u060c \u0645\u0639 \u0627\u0644\u0646\u0635 \u0627\u0644\u062f\u0642\u064a\u0642 \u00ab[TEXT]\u00bb \u0648\u0627\u0636\u062d\u064b\u0627 \u062a\u0645\u0627\u0645\u064b\u0627 \u0639\u0644\u0649 \u0627\u0644\u0645\u0644\u0635\u0642\u060c \u0625\u0637\u0627\u0631 4:5\u060c \u0623\u0633\u0644\u0648\u0628 \u062a\u0635\u0648\u064a\u0631 \u0625\u0639\u0644\u0627\u0646\u064a.",
             )},
        ],
        "example": "design",
    },
    {
        "id": "office",
        "label": _loc("Office & accounting", "Bureaux & comptabilit\u00e9", "\u0627\u0644\u0645\u0643\u062a\u0628 \u0648\u0627\u0644\u0645\u062d\u0627\u0633\u0628\u0629"),
        "icon": "\U0001F4CA",
        "needs": [
            _loc("Spreadsheets", "Tableurs", "\u062c\u062f\u0627\u0648\u0644"),
            _loc("Reports", "Rapports", "\u062a\u0642\u0627\u0631\u064a\u0631"),
            _loc("Document reading", "Lecture de documents", "\u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0645\u0633\u062a\u0646\u062f\u0627\u062a"),
        ],
        "picks": {
            "best": {"app": "google_ai", "why": _loc(
                "Google AI Pro adds Gemini 4 Neon and Gemini inside Sheets, Docs, Drive and Gmail for reports and spreadsheets.",
                "Google AI Pro ajoute Gemini 4 Neon et Gemini dans Sheets, Docs, Drive et Gmail pour les rapports et tableurs.",
                "\u064a\u0636\u064a\u0641 Google AI Pro \u0646\u0645\u0648\u0630\u062c Gemini 4 Neon \u0648Gemini \u062f\u0627\u062e\u0644 Sheets \u0648Docs \u0648Drive \u0648Gmail \u0644\u0644\u062a\u0642\u0627\u0631\u064a\u0631 \u0648\u0627\u0644\u062c\u062f\u0627\u0648\u0644.",
            )},
            "value": {"app": "chatgpt", "why": _loc(
                "ChatGPT Go at $5/month gives GPT-6, more uploads/messages and file analysis for everyday office tasks.",
                "ChatGPT Go \u00e0 5 $/mois donne GPT-6, plus d\u2019envois/messages et l\u2019analyse de fichiers pour le bureau au quotidien.",
                "\u064a\u0648\u0641\u0631 ChatGPT Go \u0628\u0640 5 $/\u0634\u0647\u0631 \u0646\u0645\u0648\u0630\u062c GPT-6 \u0648\u0645\u0632\u064a\u062f\u064b\u0627 \u0645\u0646 \u0627\u0644\u0631\u0641\u0639 \u0648\u0627\u0644\u0631\u0633\u0627\u0626\u0644 \u0648\u062a\u062d\u0644\u064a\u0644 \u0627\u0644\u0645\u0644\u0641\u0627\u062a \u0644\u0644\u0639\u0645\u0644 \u0627\u0644\u064a\u0648\u0645\u064a.",
            )},
            "free": {"app": "notebooklm", "why": _loc(
                "Free document reading grounded in your files: summaries, key figures, tables and study/meeting notes, up to 50 sources per notebook.",
                "Lecture gratuite de documents fond\u00e9e sur vos fichiers : r\u00e9sum\u00e9s, chiffres cl\u00e9s, tableaux et notes, jusqu\u2019\u00e0 50 sources par carnet.",
                "\u0642\u0631\u0627\u0621\u0629 \u0645\u062c\u0627\u0646\u064a\u0629 \u0644\u0644\u0645\u0633\u062a\u0646\u062f\u0627\u062a \u0645\u0633\u062a\u0646\u062f\u0629 \u0625\u0644\u0649 \u0645\u0644\u0641\u0627\u062a\u0643: \u0645\u0644\u062e\u0635\u0627\u062a \u0648\u0623\u0631\u0642\u0627\u0645 \u0631\u0626\u064a\u0633\u064a\u0629 \u0648\u062c\u062f\u0627\u0648\u0644 \u0648\u0645\u0644\u0627\u062d\u0638\u0627\u062a\u060c \u062d\u062a\u0649 50 \u0645\u0635\u062f\u0631\u064b\u0627 \u0644\u0643\u0644 \u062f\u0641\u062a\u0631.",
            )},
        },
        "prompts": [
            {"title": _loc("Spreadsheet analysis", "Analyse de tableur", "\u062a\u062d\u0644\u064a\u0644 \u062c\u062f\u0648\u0644"),
             "text": _loc(
                "Here is a spreadsheet extract: [PASTE]. 1) identify columns, missing values and anomalies, 2) propose 5 KPIs, 3) write a 150-word summary and an Excel formula to compute [KPI].",
                "Voici un extrait de tableur : [COLLER]. 1) identifie les colonnes, valeurs manquantes et anomalies, 2) propose 5 indicateurs cl\u00e9s, 3) r\u00e9dige une synth\u00e8se de 150 mots et une formule Excel pour calculer [INDICATEUR].",
                "\u0647\u0630\u0627 \u0645\u0642\u062a\u0637\u0641 \u0645\u0646 \u062c\u062f\u0648\u0644 \u0628\u064a\u0627\u0646\u0627\u062a: [\u0627\u0644\u0635\u0642]. 1) \u062d\u062f\u062f \u0627\u0644\u0623\u0639\u0645\u062f\u0629 \u0648\u0627\u0644\u0642\u064a\u0645 \u0627\u0644\u0646\u0627\u0642\u0635\u0629 \u0648\u0627\u0644\u0634\u0630\u0648\u0630\u060c 2) \u0627\u0642\u062a\u0631\u062d 5 \u0645\u0624\u0634\u0631\u0627\u062a \u0631\u0626\u064a\u0633\u064a\u0629\u060c 3) \u0627\u0643\u062a\u0628 \u0645\u0644\u062e\u0635\u064b\u0627 \u0645\u0646 150 \u0643\u0644\u0645\u0629 \u0648\u0645\u0639\u0627\u062f\u0644\u0629 Excel \u0644\u062d\u0633\u0627\u0628 [\u0627\u0644\u0645\u0624\u0634\u0631].",
             )},
            {"title": _loc("Document summary + report", "R\u00e9sum\u00e9 + rapport", "\u0645\u0644\u062e\u0635 + \u062a\u0642\u0631\u064a\u0631"),
             "text": _loc(
                "Summarize this document in 10 points, list key figures, risks and important dates, then draft a one-page report with recommendations and next steps.",
                "R\u00e9sume ce document en 10 points, liste les chiffres cl\u00e9s, les risques et les dates importantes, puis r\u00e9dige un rapport d\u2019une page avec recommandations et prochaines \u00e9tapes.",
                "\u0644\u062e\u0651\u0635 \u0647\u0630\u0627 \u0627\u0644\u0645\u0633\u062a\u0646\u062f \u0641\u064a 10 \u0646\u0642\u0627\u0637\u060c \u0648\u0627\u0630\u0643\u0631 \u0627\u0644\u0623\u0631\u0642\u0627\u0645 \u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629 \u0648\u0627\u0644\u0645\u062e\u0627\u0637\u0631 \u0648\u0627\u0644\u062a\u0648\u0627\u0631\u064a\u062e \u0627\u0644\u0645\u0647\u0645\u0629\u060c \u062b\u0645 \u0627\u0643\u062a\u0628 \u062a\u0642\u0631\u064a\u0631\u064b\u0627 \u0645\u0646 \u0635\u0641\u062d\u0629 \u0645\u0639 \u062a\u0648\u0635\u064a\u0627\u062a \u0648\u062e\u0637\u0648\u0627\u062a \u062a\u0627\u0644\u064a\u0629.",
             )},
        ],
        "example": "office",
    },
    {
        "id": "translators",
        "label": _loc("Translators", "Traducteurs", "\u0627\u0644\u0645\u062a\u0631\u062c\u0645\u0648\u0646"),
        "icon": "\U0001F310",
        "needs": [
            _loc("French", "Fran\u00e7ais", "\u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629"),
            _loc("Arabic", "Arabe", "\u0627\u0644\u0639\u0631\u0628\u064a\u0629"),
            _loc("Darija", "Darija", "\u0627\u0644\u062f\u0627\u0631\u062c\u0629"),
            _loc("Transcription", "Transcription", "\u062a\u0641\u0631\u064a\u063a \u0635\u0648\u062a\u064a"),
        ],
        "picks": {
            "best": {"app": "chatgpt", "why": _loc(
                "GPT-6.3 handles French, Modern Standard Arabic and Moroccan Darija, transcription, subtitle timing and terminology notes.",
                "GPT-6.3 g\u00e8re le fran\u00e7ais, l\u2019arabe standard et la darija marocaine, la transcription, le calage des sous-titres et les notes terminologiques.",
                "\u064a\u062a\u0639\u0627\u0645\u0644 GPT-6.3 \u0645\u0639 \u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629 \u0648\u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0641\u0635\u062d\u0649 \u0648\u0627\u0644\u062f\u0627\u0631\u062c\u0629 \u0627\u0644\u0645\u063a\u0631\u0628\u064a\u0629\u060c \u0645\u0639 \u0627\u0644\u062a\u0641\u0631\u064a\u063a \u0627\u0644\u0635\u0648\u062a\u064a \u0648\u0636\u0628\u0637 \u0627\u0644\u062a\u0631\u062c\u0645\u0629 \u0648\u0645\u0644\u0627\u062d\u0638\u0627\u062a \u0627\u0644\u0645\u0635\u0637\u0644\u062d\u0627\u062a.",
            )},
            "value": {"app": "deepl", "why": _loc(
                "DeepL Individual: €7.49/month annual for 300k characters, document translation and glossaries; Arabic standard and French supported.",
                "DeepL Individual : 7,49 \u20ac/mois en annuel pour 300k caract\u00e8res, traduction de documents et glossaires ; arabe standard et fran\u00e7ais pris en charge.",
                "DeepL Individual: 7.49 \u20ac/\u0634\u0647\u0631 \u0633\u0646\u0648\u064a\u064b\u0627 \u0644\u0640 300 \u0623\u0644\u0641 \u062d\u0631\u0641 \u0648\u062a\u0631\u062c\u0645\u0629 \u0645\u0633\u062a\u0646\u062f\u0627\u062a \u0648\u0642\u0648\u0627\u0645\u064a\u0633\u061b \u064a\u062f\u0639\u0645 \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0641\u0635\u062d\u0649 \u0648\u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629.",
            )},
            "free": {"app": "google_ai", "why": _loc(
                "Free Gemini access for French, Arabic and Darija drafts, plus voice typing/transcription on mobile.",
                "Acc\u00e8s Gemini gratuit pour les brouillons en fran\u00e7ais, arabe et darija, plus la dict\u00e9e/transcription vocale sur mobile.",
                "\u0648\u0635\u0648\u0644 \u0645\u062c\u0627\u0646\u064a \u0625\u0644\u0649 Gemini \u0644\u0645\u0633\u0648\u062f\u0627\u062a \u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629 \u0648\u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0648\u0627\u0644\u062f\u0627\u0631\u062c\u0629\u060c \u0645\u0639 \u0627\u0644\u0625\u0645\u0644\u0627\u0621 \u0627\u0644\u0635\u0648\u062a\u064a/\u0627\u0644\u062a\u0641\u0631\u064a\u063a \u0639\u0644\u0649 \u0627\u0644\u0647\u0627\u062a\u0641.",
            )},
        },
        "prompts": [
            {"title": _loc("FR \u2192 AR + Darija", "FR \u2192 AR + Darija", "FR \u2192 AR + \u062f\u0627\u0631\u062c\u0629"),
             "text": _loc(
                "Translate this text from French into Modern Standard Arabic, then provide a Moroccan Darija version in Arabic script and a Latin transliteration. Keep the tone, and explain 3 vocabulary choices. Text: [TEXT].",
                "Traduis ce texte du fran\u00e7ais vers l\u2019arabe standard moderne, puis propose une version en darija marocaine en caract\u00e8res arabes et une translitt\u00e9ration latine. Conserve le ton et explique 3 choix de vocabulaire. Texte : [TEXTE].",
                "\u062a\u0631\u062c\u0645 \u0647\u0630\u0627 \u0627\u0644\u0646\u0635 \u0645\u0646 \u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629 \u0625\u0644\u0649 \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0641\u0635\u062d\u0649\u060c \u062b\u0645 \u0642\u062f\u0645 \u0646\u0633\u062e\u0629 \u0628\u0627\u0644\u062f\u0627\u0631\u062c\u0629 \u0627\u0644\u0645\u063a\u0631\u0628\u064a\u0629 \u0628\u0627\u0644\u062d\u0631\u0648\u0641 \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0648\u0623\u062e\u0631\u0649 \u0628\u062d\u0631\u0648\u0641 \u0644\u0627\u062a\u064a\u0646\u064a\u0629. \u062d\u0627\u0641\u0638 \u0639\u0644\u0649 \u0627\u0644\u0646\u0628\u0631\u0629 \u0648\u0627\u0634\u0631\u062d 3 \u0627\u062e\u062a\u064a\u0627\u0631\u0627\u062a \u0644\u0641\u0638\u064a\u0629. \u0627\u0644\u0646\u0635: [\u0627\u0644\u0646\u0635].",
             )},
            {"title": _loc("Transcribe + subtitle", "Transcrire + sous-titrer", "\u062a\u0641\u0631\u064a\u063a + \u062a\u0631\u062c\u0645\u0629"),
             "text": _loc(
                "Transcribe this audio faithfully in [LANGUAGE], fix punctuation, split it into SRT subtitles (max 42 characters per line), then translate the subtitles into French.",
                "Transcris fid\u00e8lement cet audio en [LANGUE], corrige la ponctuation, segmente-le en sous-titres SRT (42 caract\u00e8res max par ligne), puis traduis les sous-titres en fran\u00e7ais.",
                "\u0641\u0631\u0651\u063a \u0647\u0630\u0627 \u0627\u0644\u0635\u0648\u062a \u0628\u0623\u0645\u0627\u0646\u0629 \u0628\u0627\u0644\u0644\u063a\u0629 [\u0627\u0644\u0644\u063a\u0629] \u0645\u0639 \u062a\u0635\u062d\u064a\u062d \u0639\u0644\u0627\u0645\u0627\u062a \u0627\u0644\u062a\u0631\u0642\u064a\u0645\u060c \u0648\u0642\u0633\u0651\u0645\u0647 \u0625\u0644\u0649 \u062a\u0631\u062c\u0645\u0627\u062a SRT (42 \u062d\u0631\u0641\u064b\u0627 \u0643\u062d\u062f \u0623\u0642\u0635\u0649 \u0644\u0643\u0644 \u0633\u0637\u0631)\u060c \u062b\u0645 \u062a\u0631\u062c\u0645 \u0627\u0644\u062a\u0631\u062c\u0645\u0627\u062a \u0625\u0644\u0649 \u0627\u0644\u0641\u0631\u0646\u0633\u064a\u0629.",
             )},
        ],
        "example": "translation",
    },
]

EXAMPLES = {
    "product": {
        "prompt": _loc(
            "Create a square 1:1 e-commerce product photo of a premium amber skincare serum bottle on a light stone podium, soft studio lighting, clean beige background, legible label.",
            "Cr\u00e9e une photo produit e-commerce carr\u00e9e 1:1 d\u2019un flacon de s\u00e9rum premium en verre ambr\u00e9 sur un podium en pierre claire, lumi\u00e8re studio douce, fond beige \u00e9pur\u00e9, \u00e9tiquette lisible.",
            "\u0623\u0646\u0634\u0626 \u0635\u0648\u0631\u0629 \u0645\u0646\u062a\u062c \u0645\u0631\u0628\u0639\u0629 1:1 \u0644\u0632\u062c\u0627\u062c\u0629 \u0633\u064a\u0631\u0648\u0645 \u0639\u0646\u0627\u064a\u0629 \u0643\u0647\u0645\u0627\u0646\u064a \u0641\u0627\u062e\u0631 \u0639\u0644\u0649 \u0645\u0646\u0635\u0629 \u062d\u062c\u0631\u064a\u0629 \u0641\u0627\u062a\u062d\u0629\u060c \u0625\u0636\u0627\u0621\u0629 \u0627\u0633\u062a\u0648\u062f\u064a\u0648 \u0646\u0627\u0639\u0645\u0629\u060c \u062e\u0644\u0641\u064a\u0629 \u0628\u064a\u062c\u0629 \u0646\u0638\u064a\u0641\u0629\u060c \u0645\u0644\u0635\u0642 \u0648\u0627\u0636\u062d.",
        ),
        "tools": ["nano-banana-3", "muse-image-2", "gpt-image-2-6-sunburst"],
    },
    "social": {
        "prompt": _loc(
            "Social media post 4:5 for a specialty coffee shop: iced latte on a terracotta table, warm morning light, bold headline \u201cSUMMER LATTE\u201d and a small price badge.",
            "Post r\u00e9seaux sociaux 4:5 pour un coffee shop : latte glac\u00e9 sur table en terre cuite, lumi\u00e8re chaude du matin, titre \u00ab SUMMER LATTE \u00bb et petit badge prix.",
            "\u0645\u0646\u0634\u0648\u0631 4:5 \u0644\u0645\u0642\u0647\u0649 \u0642\u0647\u0648\u0629 \u062e\u0627\u0635: \u0644\u0627\u062a\u064a\u0647 \u0645\u062b\u0644\u062c \u0639\u0644\u0649 \u0637\u0627\u0648\u0644\u0629 \u0641\u062e\u0627\u0631\u064a\u0629\u060c \u0636\u0648\u0621 \u0635\u0628\u0627\u062d\u064a \u062f\u0627\u0641\u0626\u060c \u0639\u0646\u0648\u0627\u0646 \u00abSUMMER LATTE\u00bb \u0648\u0634\u0627\u0631\u0629 \u0633\u0639\u0631 \u0635\u063a\u064a\u0631\u0629.",
        ),
        "tools": ["flux-3-1-image-quality", "nano-banana-3", "gpt-image-2-6-flare"],
    },
    "study": {
        "prompt": _loc(
            "Classroom slide 16:9 explaining photosynthesis: clean diagram with sun, leaf, CO2/O2 arrows, 3 short bullet points in simple language.",
            "Diapositive de cours 16:9 expliquant la photosynth\u00e8se : sch\u00e9ma clair avec soleil, feuille, fl\u00e8ches CO2/O2, 3 puces courtes en langage simple.",
            "\u0634\u0631\u064a\u062d\u0629 \u062f\u0631\u0633 16:9 \u062a\u0634\u0631\u062d \u0627\u0644\u0628\u0646\u0627\u0621 \u0627\u0644\u0636\u0648\u0626\u064a: \u0645\u062e\u0637\u0637 \u0648\u0627\u0636\u062d \u0645\u0639 \u0634\u0645\u0633 \u0648\u0648\u0631\u0642\u0629 \u0648\u0623\u0633\u0647\u0645 CO2/O2 \u06488 \u0646\u0642\u0627\u0637 \u0642\u0635\u064a\u0631\u0629 \u0628\u0644\u063a\u0629 \u0628\u0633\u064a\u0637\u0629.",
        ),
        "tools": ["nano-banana-3", "gpt-image-2-6-sunburst", "seedream-5-5"],
    },
    "developers": {
        "prompt": _loc(
            "Landing page hero mockup for a developer tool: dark UI card, code snippet panel, clean typography, green accent, product name \u201cBenchKit\u201d.",
            "Maquette de h\u00e9ros de landing page pour un outil d\u00e9veloppeur : carte UI sombre, panneau d\u2019extrait de code, typographie nette, accent vert, nom \u00ab BenchKit \u00bb.",
            "\u0646\u0645\u0648\u0630\u062c \u0648\u0627\u062c\u0647\u0629 \u0631\u0626\u064a\u0633\u064a\u0629 \u0644\u0635\u0641\u062d\u0629 \u0647\u0628\u0648\u0637 \u0644\u0623\u062f\u0627\u0629 \u0645\u0637\u0648\u0631\u064a\u0646: \u0628\u0637\u0627\u0642\u0629 \u0648\u0627\u062c\u0647\u0629 \u062f\u0627\u0643\u0646\u0629\u060c \u0644\u0648\u062d\u0629 \u0645\u0642\u0637\u0639 \u0643\u0648\u062f\u060c \u062e\u0637 \u0646\u0638\u064a\u0641\u060c \u0644\u0645\u0633\u0629 \u062e\u0636\u0631\u0627\u0621\u060c \u0627\u0633\u0645 \u00abBenchKit\u00bb.",
        ),
        "tools": ["gpt-image-2-6-sunburst", "nano-banana-3", "flux-3-1-image-fast"],
    },
    "design": {
        "prompt": _loc(
            "Minimal logo sheet for a specialty coffee brand \u201cNOIR\u201d: 3 geometric marks, dark brown on cream, flat vector style, generous white space.",
            "Planche de logos minimaliste pour une marque de caf\u00e9 \u00ab NOIR \u00bb : 3 symboles g\u00e9om\u00e9triques, brun fonc\u00e9 sur cr\u00e8me, style vectoriel plat, beaucoup d\u2019espace blanc.",
            "\u0644\u0648\u062d\u0629 \u0634\u0639\u0627\u0631\u0627\u062a \u0628\u0633\u064a\u0637\u0629 \u0644\u0639\u0644\u0627\u0645\u0629 \u0642\u0647\u0648\u0629 \u00abNOIR\u00bb: 3 \u0631\u0645\u0648\u0632 \u0647\u0646\u062f\u0633\u064a\u0629\u060c \u0628\u0646\u064a \u062f\u0627\u0643\u0646 \u0639\u0644\u0649 \u0643\u0631\u064a\u0645\u064a\u060c \u0628\u0623\u0633\u0644\u0648\u0628 \u0645\u062a\u062c\u0647 \u0645\u0633\u0637\u062d\u060c \u0648\u0645\u0633\u0627\u062d\u0629 \u0628\u064a\u0636\u0627\u0621 \u0648\u0627\u0633\u0639\u0629.",
        ),
        "tools": ["gpt-image-2-6-sunburst", "ideogram-4-5-high", "flux-3-1-image-quality"],
    },
    "office": {
        "prompt": _loc(
            "Monthly sales dashboard visual: clean table, 3 KPI cards, bar chart, calm blue-grey palette, readable numbers for a finance report.",
            "Visuel de tableau de bord commercial mensuel : tableau propre, 3 cartes KPI, graphique en barres, palette bleu-gris calme, chiffres lisibles pour un rapport financier.",
            "\u0645\u0631\u0626\u064a\u0629 \u0644\u0648\u062d\u0629 \u0645\u0628\u064a\u0639\u0627\u062a \u0634\u0647\u0631\u064a\u0629: \u062c\u062f\u0648\u0644 \u0646\u0638\u064a\u0641\u060c 3 \u0628\u0637\u0627\u0642\u0627\u062a \u0645\u0624\u0634\u0631\u0627\u062a\u060c \u0645\u062e\u0637\u0637 \u0623\u0639\u0645\u062f\u0629\u060c \u0623\u0644\u0648\u0627\u0646 \u0623\u0632\u0631\u0642 \u0631\u0645\u0627\u062f\u064a\u0629 \u0647\u0627\u062f\u0626\u0629\u060c \u0623\u0631\u0642\u0627\u0645 \u0648\u0627\u0636\u062d\u0629 \u0644\u062a\u0642\u0631\u064a\u0631 \u0645\u0627\u0644\u064a.",
        ),
        "tools": ["gpt-image-2-6-sunburst", "mai-image-2-7", "nano-banana-3"],
    },
    "translation": {
        "prompt": _loc(
            "Bilingual menu card design: French and Arabic lines side by side, elegant serif titles, warm sand background, dish names aligned cleanly.",
            "Carte de menu bilingue : lignes fran\u00e7aises et arabes c\u00f4te \u00e0 c\u00f4te, titres \u00e9l\u00e9gants en serif, fond sable chaud, noms de plats align\u00e9s proprement.",
            "\u062a\u0635\u0645\u064a\u0645 \u0642\u0627\u0626\u0645\u0629 \u062b\u0646\u0627\u0626\u064a\u0629 \u0627\u0644\u0644\u063a\u0629: \u0633\u0637\u0648\u0631 \u0641\u0631\u0646\u0633\u064a\u0629 \u0648\u0639\u0631\u0628\u064a\u0629 \u062c\u0646\u0628\u064b\u0627 \u0625\u0644\u0649 \u062c\u0646\u0628\u060c \u0639\u0646\u0627\u0648\u064a\u0646 \u0623\u0646\u064a\u0642\u0629\u060c \u062e\u0644\u0641\u064a\u0629 \u0631\u0645\u0644\u064a\u0629 \u062f\u0627\u0641\u0626\u0629\u060c \u0648\u0623\u0633\u0645\u0627\u0621 \u0623\u0637\u0628\u0627\u0642 \u0645\u0631\u062a\u0628\u0629.",
        ),
        "tools": ["nano-banana-3", "muse-image-2", "qwen-image-3-0-pro"],
    },
}

# Real outputs generated for this page with the SAME prompt on open/free demo
# engines (not the proprietary leaderboard endpoints). Files live in examples/.
EXAMPLE_ENGINES = {
    "sana": {
        "name": "Sana", "vendor": "NVIDIA / Pollinations", "kind": "image",
        "demo": "Pollinations (free demo)",
        "demoUrl": "https://pollinations.ai",
    },
}
EXAMPLE_ENGINE_MAP = {
    "product": ["sana"],
    "social": ["sana"],
    "study": ["sana"],
    "developers": ["sana"],
    "design": ["sana"],
    "office": ["sana"],
    "translation": ["sana"],
}
EXAMPLES_AS_OF = "2026-12-25"
EXAMPLES_NOTE = _loc(
    "Same prompt, real output generated for this page with Sana (free demo via Pollinations). Seed 42, 1:1, resized to 960 px WebP.",
    "M\u00eame prompt, sortie r\u00e9elle g\u00e9n\u00e9r\u00e9e pour cette page avec Sana (d\u00e9mo gratuite via Pollinations). Seed 42, 1:1, redimensionn\u00e9e en WebP 960 px.",
    "\u0646\u0641\u0633 \u0627\u0644\u0640prompt\u060c \u0645\u062e\u0631\u062c \u062d\u0642\u064a\u0642\u064a \u0645\u0648\u0644\u0651\u062f \u0644\u0647\u0630\u0647 \u0627\u0644\u0635\u0641\u062d\u0629 \u0628\u0640Sana (\u062a\u062c\u0631\u0628\u0629 \u0645\u062c\u0627\u0646\u064a\u0629 \u0639\u0628\u0631 Pollinations). Seed 42\u060c 1:1\u060c WebP 960 px.",
)
for _key, _example in EXAMPLES.items():
    _example["engines"] = [
        {"id": eid, **EXAMPLE_ENGINES[eid], "file": f"examples/{_key}-{eid}.webp"}
        for eid in EXAMPLE_ENGINE_MAP.get(_key, [])
    ]

WEEKLY_AS_OF = "2026-12-28"
WEEKLY_WINDOW_DAYS = 14

WEEKLY_PROMOS = [
    {
        "app": None, "kind": "model", "date": "2026-12-21",
        "title": _loc(
            "Claude Opus 5.6 & Claude Sonnet 5.6 launch",
            "Lancement de Claude Opus 5.6 et Claude Sonnet 5.6",
            "إطلاق Claude Opus 5.6 وClaude Sonnet 5.6",
        ),
        "text": _loc(
            "Opus 5.6 ($4/$20 per MTok) and Sonnet 5.6 ($2/$10), both with 1M context. Scored in LiveBench 2.0 release 20261216; Opus 5.6 leads both LLM categories here.",
            "Opus 5.6 (4/20 $ par MTok) et Sonnet 5.6 (2/10 $), tous deux avec 1M de contexte. Évalués dans LiveBench 2.0 version 20261216 ; Opus 5.6 mène les deux catégories LLM ici.",
            "Opus 5.6 (4/20 $ لكل مليون رمز) وSonnet 5.6 (2/10 $)، وكلاهما بسياق 1M. قُيّما في LiveBench 2.0 إصدار 20261216؛ وOpus 5.6 يتصدّر فئتي النماذج اللغوية هنا.",
        ),
        "url": "https://www.anthropic.com/news/claude-opus-5-6-and-sonnet-5-6",
    },
    {
        "app": None, "kind": "benchmark", "date": "2026-12-16",
        "title": _loc("LiveBench 2.0 release 20261216", "LiveBench 2.0 : version 20261216", "LiveBench 2.0: \u0625\u0635\u062f\u0627\u0631 20261216"),
        "text": _loc(
            "New LiveBench scores and task costs pulled; LLM category scores and cost per successful task recomputed.",
            "Nouveaux scores et co\u00fbts par t\u00e2che LiveBench r\u00e9cup\u00e9r\u00e9s ; scores des cat\u00e9gories LLM et co\u00fbt par t\u00e2che r\u00e9ussie recalcul\u00e9s.",
            "\u062a\u0645 \u0633\u062d\u0628 \u0646\u062a\u0627\u0626\u062c LiveBench \u0648\u062a\u0643\u0627\u0644\u064a\u0641 \u0627\u0644\u0645\u0647\u0627\u0645 \u0627\u0644\u062c\u062f\u064a\u062f\u0629\u061b \u0648\u0623\u064f\u0639\u064a\u062f \u062d\u0633\u0627\u0628 \u062f\u0631\u062c\u0627\u062a \u0641\u0626\u0627\u062a LLM \u0648\u062a\u0643\u0644\u0641\u0629 \u0627\u0644\u0645\u0647\u0645\u0629 \u0627\u0644\u0646\u0627\u062c\u062d\u0629.",
        ),
        "url": "https://livebench.ai",
    },
    {
        "app": "pika", "kind": "promo", "date": "2026-12-25",
        "title": _loc("Pika plans discounted", "Offres Pika en baisse", "\u062e\u0635\u0648\u0645\u0627\u062a Pika"),
        "text": _loc(
            "Creator $35/mo (\u221219%) and Fancy $95/mo (\u221233%) vs Starter credit rate.",
            "Creator 35 $/mois (\u221219 %) et Fancy 95 $/mois (\u221233 %) par rapport au tarif Starter.",
            "Creator 35 $/\u0634\u0647\u0631 (\u221219%) \u0648Fancy 95 $/\u0634\u0647\u0631 (\u221233%) \u0645\u0642\u0627\u0631\u0646\u0629 \u0628\u0633\u0639\u0631 Starter.",
        ),
        "url": "https://pika.art/pricing",
    },
    {
        "app": "elevenlabs", "kind": "promo", "date": "2026-12-25",
        "title": _loc("ElevenLabs first month $1", "ElevenLabs : premier mois \u00e0 1 $", "ElevenLabs: \u0627\u0644\u0634\u0647\u0631 \u0627\u0644\u0623\u0648\u0644 \u0628\u0640 1 $"),
        "text": _loc(
            "First month for $1 on paid plans; offer ends January 12.",
            "Premier mois \u00e0 1 $ sur les offres payantes ; offre jusqu\u2019au 12 janvier.",
            "\u0627\u0644\u0634\u0647\u0631 \u0627\u0644\u0623\u0648\u0644 \u0628\u0640 1 $ \u0639\u0644\u0649 \u0627\u0644\u062e\u0637\u0637 \u0627\u0644\u0645\u062f\u0641\u0648\u0639\u0629\u061b \u0627\u0644\u0639\u0631\u0636 \u062d\u062a\u0649 12 \u064a\u0646\u0627\u064a\u0631.",
        ),
        "url": "https://elevenlabs.io/pricing",
    },
    {
        "app": "canva", "kind": "promo", "date": "2026-12-25",
        "title": _loc("Canva annual billing \u221216%", "Canva annuel : \u221216 %", "Canva \u0633\u0646\u0648\u064a\u064b\u0627: \u221216%"),
        "text": _loc(
            "Pro $6.50/mo and Pro+ $9.50/mo when billed annually.",
            "Pro 6,50 $/mois et Pro+ 9,50 $/mois en facturation annuelle.",
            "Pro 6.50 $/\u0634\u0647\u0631 \u0648Pro+ 9.50 $/\u0634\u0647\u0631 \u0639\u0646\u062f \u0627\u0644\u062f\u0641\u0639 \u0627\u0644\u0633\u0646\u0648\u064a.",
        ),
        "url": "https://www.canva.com/pricing/",
    },
    {
        "app": "runway", "kind": "promo", "date": "2026-12-25",
        "title": _loc("Runway annual plans \u221220%", "Runway annuel : \u221220 %", "Runway \u0633\u0646\u0648\u064a\u064b\u0627: \u221220%"),
        "text": _loc(
            "Standard $12/mo instead of $15, Pro $28 instead of $35, Max $76 instead of $95.",
            "Standard 12 $/mois au lieu de 15 $, Pro 28 $ au lieu de 35 $, Max 76 $ au lieu de 95 $.",
            "Standard 12 $/\u0634\u0647\u0631 \u0628\u062f\u0644\u0627\u064b \u0645\u0646 15 $ \u0648Pro 28 $ \u0628\u062f\u0644\u0627\u064b \u0645\u0646 35 $ \u0648Max 76 $ \u0628\u062f\u0644\u0627\u064b \u0645\u0646 95 $.",
        ),
        "url": "https://runwayml.com/pricing",
    },
]

META = {
    "name": "BENCHMARK",
    "version": "2.2.0",
    "pricingVerified": PRICING_VERIFIED,
    "sourcesVerified": SOURCES_VERIFIED,
    "tagline": "Four categories. One page. All the signal.",
    "livebenchHome": URLS["livebench"],
}

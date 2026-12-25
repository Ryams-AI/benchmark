"""Static catalogue for the BENCHMARK v2 one-page site.

Everything curated lives here: providers, the 4 benchmark categories, the 20
certified web sources, model copy, LLM list prices and the Artificial Analysis
Arena snapshot for image and video tools. LiveBench scores/task costs and fresh
Arena values are merged in by build_data.py.
"""

PRICING_VERIFIED = "2026-12-25"
SOURCES_VERIFIED = "2026-12-25"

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
        "claude-opus-5-5", "Claude Opus 5.5", "anthropic", 4, 20, "1M",
        "Recommended flagship for agentic coding and knowledge work", "claude-opus-5.5",
        pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="LiveBench 2.0 release 2026-12-16 scored Claude Opus 5.5. Anthropic now lists Claude Opus 5.6, which is not yet scored in this LiveBench release.",
    ),
    llm(
        "claude-sonnet-5-5", "Claude Sonnet 5.5", "anthropic", 2, 10, "1M",
        "Balanced speed and intelligence", "claude-sonnet-5.5",
        pricing_url=URLS["anthropic_pricing"], source_ids=["S01", "S02", "S04", "S08", "S14"],
        note="LiveBench 2.0 release 2026-12-16 scored Claude Sonnet 5.5. Anthropic now lists Claude Sonnet 5.6, which is not yet scored in this LiveBench release.",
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

META = {
    "name": "BENCHMARK",
    "version": "2.0.0",
    "pricingVerified": PRICING_VERIFIED,
    "sourcesVerified": SOURCES_VERIFIED,
    "tagline": "Four categories. One page. All the signal.",
    "livebenchHome": URLS["livebench"],
}

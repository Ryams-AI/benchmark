#!/usr/bin/env python3
"""Build BENCHMARK v2's data.js / data.json / version.json.

Merges the static catalogue (scripts/catalog.py) with:
- the latest published LiveBench 2.0 scores and task-cost data
  (https://livebench.ai, CC BY 4.0), aggregated into the two LLM categories;
- fresh Elo, 95% CI, rank, release and list prices for the image/video tools
  from the Artificial Analysis Arenas (https://artificialanalysis.ai).

Usage:
    python scripts/build_data.py            # fetch LiveBench + Arenas
    python scripts/build_data.py --offline  # cached LiveBench + catalogue media snapshot
    python scripts/build_data.py --no-media # skip the Arena refresh
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from catalog import (
    APPS,
    CATEGORIES,
    COUNTRIES,
    EXAMPLES,
    EXAMPLES_AS_OF,
    EXAMPLES_NOTE,
    LIVEBENCH_WEIGHTS,
    META,
    MODELS,
    PAYMENTS,
    PROFILES,
    PROVIDERS,
    SOURCES,
    URLS,
    WEEKLY_AS_OF,
    WEEKLY_PROMOS,
    WEEKLY_WINDOW_DAYS,
)

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(__file__).resolve().parent / "cache"
LIVEBENCH_BASE = "https://livebench.ai"
LIVEBENCH_DATA = LIVEBENCH_BASE + "/data"
CATEGORY_IDS = [c["id"] for c in CATEGORIES if c["kind"] == "llm"]
LB_SUITES = ["long_agentic", "reasoning", "coding", "browser", "data_analysis", "research", "design"]
UA = {"User-Agent": "Mozilla/5.0 (compatible; BENCHMARK-data-builder/2.0)"}
FALLBACK_RELEASE = "20261216"


# --------------------------------------------------------------------------- fetch helpers
def http_get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def discover_latest_release() -> str:
    """Read the release list embedded in the LiveBench web app bundle."""
    try:
        html = http_get(LIVEBENCH_BASE + "/").decode("utf-8", "replace")
        m = re.search(r'src="\./(static/js/main\.[^"]+\.js)"', html)
        if not m:
            return FALLBACK_RELEASE
        bundle = http_get(LIVEBENCH_BASE + "/" + m.group(1)).decode("utf-8", "replace")
        m = re.search(r"Yt=\[([^\]]+)\]", bundle)
        if m:
            releases = re.findall(r'"(\d{8})"', m.group(1))
            if releases:
                return releases[-1]
        releases = re.findall(r'"(2026(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01]))"', bundle)
        if releases:
            return sorted(set(releases))[-1]
    except Exception as exc:  # pragma: no cover - network dependent
        print(f"[warn] could not discover latest LiveBench release: {exc}", file=sys.stderr)
    return FALLBACK_RELEASE


def fetch_livebench_file(release: str, name: str, offline: bool) -> str:
    cache = CACHE_DIR / f"livebench_{release}_{name}"
    if offline:
        if not cache.exists():
            raise FileNotFoundError(f"Missing cache file: {cache}")
        return cache.read_text(encoding="utf-8-sig")
    url = f"{LIVEBENCH_DATA}/{release}/{name}"
    try:
        raw = http_get(url)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(raw)
        return raw.decode("utf-8-sig")
    except Exception as exc:
        if cache.exists():
            print(f"[warn] network fetch failed for {name}; using cache ({exc})", file=sys.stderr)
            return cache.read_text(encoding="utf-8-sig")
        raise


# --------------------------------------------------------------------------- media Arena helpers
def fetch_arena_page(url: str) -> str | None:
    try:
        return http_get(url, timeout=60).decode("utf-8", "replace")
    except Exception as exc:  # pragma: no cover - network dependent
        print(f"[warn] could not fetch Arena page {url}: {exc}", file=sys.stderr)
        return None


def month_label(iso_date: str) -> str:
    """'2026-12-08' -> 'Dec 2026'."""
    try:
        d = dt.date.fromisoformat(iso_date)
        return d.strftime("%b %Y")
    except Exception:
        return iso_date


def parse_arena_model(html: str, aa_name: str, kind: str) -> dict | None:
    """Read the first matching leaderboard row from the Arena's embedded data."""
    if not html:
        return None
    txt = html.replace('\\"', '"')
    price_key = "pricePer1kImages" if kind == "image" else "pricePerMinute"
    pattern = re.compile(r'"name":"' + re.escape(aa_name) + r'","url":')
    starts = [m.start() for m in pattern.finditer(txt)]
    for pos in starts[:8]:
        seg = txt[pos:pos + 2400]
        m_elo = re.search(r'"elo":([0-9.]+)', seg)
        m_date = re.search(r'"releaseDate":"([0-9]{4}-[0-9]{2}-[0-9]{2})"', seg)
        m_price = re.search(r'"' + price_key + r'":(null|[0-9.]+)', seg)
        m_rank = re.search(r'"rank":(-?\d+)', seg)
        m_ci = re.search(r'"ciDelta":([0-9.]+)', seg)
        if not (m_elo and m_date):
            continue
        if m_price is None:
            continue
        return {
            "elo": int(round(float(m_elo.group(1)))),
            "release": month_label(m_date.group(1)),
            "price": None if m_price.group(1) == "null" else float(m_price.group(1)),
            "aaRank": int(m_rank.group(1)) + 1 if m_rank else None,
            "ci": int(round(float(m_ci.group(1)))) if m_ci else None,
        }
    return None


def refresh_media_from_arenas(models: list, offline: bool = False) -> int:
    """Refresh media Elo, CI, rank, release month and price from AA Arenas.

    In offline mode no network call is made, but the last cached Arena values
    (scripts/cache/arena_latest.json) are still applied so offline builds match
    the latest online snapshot.
    """
    cache_path = CACHE_DIR / "arena_latest.json"
    cache: dict[str, dict] = {}
    if cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(cached, dict):
                cache = cached
        except Exception:
            cache = {}

    if not offline:
        pages: dict[str, str | None] = {}
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {
                "image": pool.submit(fetch_arena_page, URLS["aa_image"]),
                "video": pool.submit(fetch_arena_page, URLS["aa_video"]),
            }
            for mode, fut in futures.items():
                pages[mode] = fut.result()

        for mode in ("image", "video"):
            html = pages.get(mode)
            if not html:
                print(f"[warn] no Arena page for {mode}; reusing the last cached Arena values", file=sys.stderr)
                continue
            fresh: dict[str, dict] = {}
            for model in models:
                if model.get("kind") != mode or not model.get("media"):
                    continue
                media = model["media"]
                parsed = parse_arena_model(html, media.get("aaName") or model["name"], mode)
                if parsed:
                    fresh[model["id"]] = parsed
                else:
                    print(f"[warn] no Arena row found for {model['name']} ({media.get('aaName')}); reusing cached value", file=sys.stderr)
            if fresh:
                merged = dict(cache.get(mode, {}))
                merged.update(fresh)
                cache[mode] = merged

    updated = 0
    for model in models:
        kind = model.get("kind")
        if kind not in ("image", "video") or not model.get("media"):
            continue
        media = model["media"]
        parsed = cache.get(kind, {}).get(model["id"])
        if not parsed:
            print(f"[warn] no cached Arena value for {model['name']}; keeping the catalogue snapshot", file=sys.stderr)
            continue
        changed = False
        if parsed["elo"] != media["elo"]:
            media["elo"] = parsed["elo"]
            changed = True
        if parsed.get("price") is not None:
            new_cost = round(parsed["price"], 4)
            if abs(new_cost - media["cost"]) > 1e-9:
                media["cost"] = new_cost
                if kind == "image":
                    media["unitCost"] = round(new_cost / 1000.0, 6)
                else:
                    media["unitCost"] = new_cost
                changed = True
        if parsed.get("release") and parsed["release"] != media.get("release"):
            media["release"] = parsed["release"]
            changed = True
        if parsed.get("ci") is not None and parsed["ci"] != media.get("ci"):
            media["ci"] = parsed["ci"]
            changed = True
        if parsed.get("aaRank") is not None and parsed["aaRank"] != media.get("aaRank"):
            media["aaRank"] = parsed["aaRank"]
            changed = True
        if changed:
            updated += 1
            print(
                f"  arena update · {model['name']}: Elo {media['elo']} ±{media.get('ci')}, "
                f"${media['cost']:.2f} / {media['costUnit']}, rank {media.get('aaRank')}"
            )

    if cache:
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return updated


# --------------------------------------------------------------------------- data build
def compute_data_hash(release: str, models: list, extra: dict | None = None) -> str:
    core = {
        "livebenchRelease": release,
        "pricingVerified": META["pricingVerified"],
        "sourcesVerified": META["sourcesVerified"],
        "providers": PROVIDERS,
        "categories": CATEGORIES,
        "sources": SOURCES,
        "models": models,
        "apps": APPS,
        "profiles": PROFILES,
        "examples": EXAMPLES,
        "weekly": (extra or {}).get("weekly"),
        "countries": COUNTRIES,
    }
    blob = json.dumps(core, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def build_weekly(models: list) -> dict:
    """'What changed this week': new media models (release window) + price news."""
    as_of = dt.date.fromisoformat(WEEKLY_AS_OF)
    start = as_of - dt.timedelta(days=WEEKLY_WINDOW_DAYS)
    new_models = []
    for m in models:
        released = (m.get("media") or {}).get("releasedAt") or m.get("releasedAt")
        if not released:
            continue
        try:
            day = dt.date.fromisoformat(released)
        except ValueError:
            continue
        if start < day <= as_of:
            new_models.append({
                "id": m["id"],
                "name": m["name"],
                "kind": m["kind"],
                "provider": m["provider"],
                "releasedAt": released,
                "elo": (m.get("media") or {}).get("elo"),
                "ranked": bool(m.get("livebench")) if m["kind"] == "llm" else True,
            })
    # Newest first; on the same day, LLMs first and names A→Z (Claude Opus before Sonnet).
    new_models.sort(key=lambda x: x["name"])
    new_models.sort(key=lambda x: (x["releasedAt"], x["kind"] == "llm"), reverse=True)
    return {
        "asOf": WEEKLY_AS_OF,
        "since": start.isoformat(),
        "newModels": new_models,
        "changes": WEEKLY_PROMOS,
    }


def as_float(value):
    if value is None:
        return None
    value = str(value).strip()
    if value == "" or value.lower() in {"n/a", "na", "-", "null", "none"}:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def weighted_mean(values: dict, weights: dict):
    total_w = 0.0
    total = 0.0
    for cid, w in weights.items():
        val = values.get(cid)
        if val is None:
            continue
        total += val * w
        total_w += w
    if not total_w:
        return None
    return total / total_w


def compute_livebench(lb_id: str, release: str, table_row: dict, cost_row: dict) -> dict | None:
    if table_row is None or cost_row is None:
        return None
    scores: dict[str, float | None] = {}
    for cid in LB_SUITES:
        scores[cid] = as_float(table_row.get(cid))
    overall = weighted_mean(scores, LIVEBENCH_WEIGHTS)
    if overall is None:
        return None
    scores["overall"] = round(overall, 1)

    costs: dict[str, dict | None] = {}
    for cid in LB_SUITES:
        score = scores.get(cid)
        c = as_float(cost_row.get(cid))
        nq = as_float(cost_row.get("nq_" + cid))
        if score is not None and c is not None and nq is not None and nq > 0 and score > 0:
            cost_task = c / nq
            costs[cid] = {
                "task": round(cost_task, 4),
                "success": round(cost_task / (score / 100.0), 4),
            }
        else:
            costs[cid] = None

    return {
        "id": lb_id,
        "release": release,
        "scores": {k: (round(v, 1) if v is not None else None) for k, v in scores.items()},
        "costs": costs,
    }


def compute_category_stats(lb: dict, category: dict) -> dict | None:
    """Aggregate LiveBench suites into a v2 LLM category.

    Quality is the weighted mean of suite scores; cost per task is the weighted
    mean of suite task costs with the SAME weights (Artificial Analysis style),
    and cost per successful task divides by the category score.
    """
    if not lb or not category.get("weights"):
        return None
    scores = lb["scores"]
    costs = lb["costs"]
    total_w = 0.0
    total_score = 0.0
    total_cost = 0.0
    for cid, w in category["weights"].items():
        s = scores.get(cid)
        co = costs.get(cid)
        if s is None or not co or co.get("task") is None:
            continue
        total_w += w
        total_score += s * w
        total_cost += co["task"] * w
    if total_w <= 0:
        return None
    quality = total_score / total_w
    cost_task = total_cost / total_w
    if quality <= 0 or cost_task <= 0:
        return None
    return {
        "quality": round(quality, 1),
        "cost": {
            "task": round(cost_task, 4),
            "success": round(cost_task / (quality / 100.0), 4),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build BENCHMARK v2 data files")
    parser.add_argument("--offline", action="store_true", help="use cached LiveBench files only; skip all network calls")
    parser.add_argument("--release", default=None, help="LiveBench release, e.g. 20261216")
    parser.add_argument("--generated-at", default=None, help="override build timestamp (ISO 8601)")
    parser.add_argument("--no-media", action="store_true", help="skip refreshing image/video Arena data")
    args = parser.parse_args()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    release = args.release or (None if args.offline else discover_latest_release())
    if not release:
        cached = sorted(CACHE_DIR.glob("livebench_*_table.csv"))
        if not cached:
            print("No cached LiveBench release found; run without --offline first.", file=sys.stderr)
            return 2
        release = cached[-1].name.split("_")[1]

    print(f"LiveBench release: {release}")
    table_text = fetch_livebench_file(release, "table.csv", args.offline)
    cost_text = fetch_livebench_file(release, "cost.csv", args.offline)
    fetch_livebench_file(release, "categories.json", args.offline)

    table = {r["model"]: r for r in csv.DictReader(io.StringIO(table_text))}
    costs = {r["model"]: r for r in csv.DictReader(io.StringIO(cost_text))}

    llm_categories = [c for c in CATEGORIES if c["kind"] == "llm"]
    models = []
    for source in MODELS:
        model = json.loads(json.dumps(source))  # deep copy
        lb_data = None
        category_stats: dict[str, dict] = {}
        lb_id = model.get("livebenchId")
        if model["kind"] == "llm" and lb_id:
            if lb_id in table:
                lb_data = compute_livebench(lb_id, release, table[lb_id], costs.get(lb_id))
            if lb_data is None:
                print(f"[warn] no LiveBench score/cost row for {model['id']} (lb id: {lb_id})", file=sys.stderr)
            else:
                for cat in llm_categories:
                    stats = compute_category_stats(lb_data, cat)
                    if stats:
                        category_stats[cat["id"]] = stats
                if len(category_stats) != len(llm_categories):
                    print(f"[warn] incomplete category stats for {model['id']}", file=sys.stderr)
        model["livebench"] = lb_data
        model["categoryStats"] = category_stats
        models.append(model)

    if not args.no_media:
        media_updated = refresh_media_from_arenas(models, offline=args.offline)
        source = "cached Arena" if args.offline else "Arena refresh"
        print(f"Media {source}: {media_updated} model(s) changed versus the catalogue snapshot")
    else:
        print("Media Arena refresh: skipped (catalogue snapshot)")

    # ------------------------------------------------------------------ validation
    ids = [m["id"] for m in models]
    assert len(ids) == len(set(ids)), "Model ids must be unique"
    assert len(SOURCES) == 20, f"Expected exactly 20 certified sources, got {len(SOURCES)}"
    source_ids = [s["id"] for s in SOURCES]
    assert len(source_ids) == len(set(source_ids)), "Source ids must be unique"
    for s in SOURCES:
        assert s["status"] == 200 and s["url"].startswith("https://"), f"bad source {s['id']}"
        assert set(s["use"].keys()) == {"en", "fr", "ar"}, f"source {s['id']} needs en/fr/ar use copy"
    assert len(CATEGORIES) == 4, "v2 benchmark must have exactly 4 categories"
    assert len({c["id"] for c in CATEGORIES}) == 4, "Category ids must be unique"
    for cat in CATEGORIES:
        for sid in cat["sources"]:
            assert sid in source_ids, f"unknown source {sid} in category {cat['id']}"
    for m in models:
        assert m["provider"] in PROVIDERS, f"unknown provider {m['provider']} for {m['id']}"
        for sid in m.get("sourceIds", []):
            assert sid in source_ids, f"unknown source {sid} on {m['id']}"

    # v2.1 — consumer apps, profiles, examples and weekly changes
    model_ids = set(ids)
    app_ids = [a["id"] for a in APPS]
    assert len(app_ids) == len(set(app_ids)), "App ids must be unique"
    for app in APPS:
        for key in ("free", "paid", "watch", "paymentNote"):
            assert set(app[key].keys()) == {"en", "fr", "ar"}, f"app {app['id']} needs en/fr/ar {key}"
        assert app["payments"], f"app {app['id']} needs payment methods"
        for pid in app["payments"]:
            assert pid in PAYMENTS, f"unknown payment {pid} on {app['id']}"
        for pid in (app.get("localPayments") or {}):
            assert pid in {c["code"] for c in COUNTRIES}, f"unknown country {pid} on {app['id']}"
            for pay in app["localPayments"][pid]:
                assert pay in PAYMENTS, f"unknown local payment {pay} on {app['id']}"
    assert len(PROFILES) == 7, "v2.1 expects 7 profiles"
    profile_ids = [p["id"] for p in PROFILES]
    assert len(profile_ids) == len(set(profile_ids)), "Profile ids must be unique"
    for p in PROFILES:
        assert set(p["label"].keys()) == {"en", "fr", "ar"}
        assert set(p["picks"].keys()) == {"best", "value", "free"}, f"picks missing on {p['id']}"
        for pick in p["picks"].values():
            assert pick["app"] in app_ids, f"unknown app {pick['app']} on profile {p['id']}"
            assert set(pick["why"].keys()) == {"en", "fr", "ar"}
        assert p["example"] in EXAMPLES, f"unknown example {p['example']} on {p['id']}"
        assert len(p["prompts"]) >= 2, f"profile {p['id']} needs at least 2 ready-to-copy prompts"
        for pr in p["prompts"]:
            assert set(pr["title"].keys()) == {"en", "fr", "ar"}
            assert set(pr["text"].keys()) == {"en", "fr", "ar"}
    for key, ex in EXAMPLES.items():
        assert set(ex["prompt"].keys()) == {"en", "fr", "ar"}
        for tool_id in ex.get("tools", []):
            assert tool_id in model_ids, f"unknown tool {tool_id} in example {key}"
        for eng in ex.get("engines", []):
            assert eng["file"].startswith("examples/"), f"bad example file {eng['file']}"
            if not (ROOT / eng["file"]).exists():
                print(f"[warn] example image not generated yet: {eng['file']}", file=sys.stderr)
    for wc in WEEKLY_PROMOS:
        assert set(wc["title"].keys()) == {"en", "fr", "ar"}
        assert set(wc["text"].keys()) == {"en", "fr", "ar"}
        if wc.get("app"):
            assert wc["app"] in app_ids, f"unknown app {wc['app']} in weekly changes"
    weekly = build_weekly(models)

    counts_per_provider: dict[str, int] = {pid: 0 for pid in PROVIDERS}
    for m in models:
        counts_per_provider[m["provider"]] += 1

    llms = [m for m in models if m["kind"] == "llm"]
    ranked_llms = [m for m in llms if m.get("livebench")]
    pending_llms = [m for m in llms if not m.get("livebench")]
    media = [m for m in models if m["kind"] in ("image", "video")]
    image_models = [m for m in media if m["kind"] == "image"]
    video_models = [m for m in media if m["kind"] == "video"]
    open_models = [m for m in models if m.get("open")]
    open_llms = [m for m in llms if m.get("open")]

    for m in ranked_llms:
        lb = m["livebench"]
        for cid in LB_SUITES:
            assert 0 <= lb["scores"][cid] <= 100, f"bad score for {m['id']} / {cid}"
            assert lb["costs"][cid] and lb["costs"][cid]["task"] > 0, f"bad cost for {m['id']} / {cid}"
        for cat in llm_categories:
            st = m["categoryStats"].get(cat["id"])
            assert st and 0 < st["quality"] <= 100 and st["cost"]["success"] > 0, f"bad category stats {m['id']} / {cat['id']}"
    for m in pending_llms:
        assert m["livebench"] is None and not m["categoryStats"], f"pending model {m['id']} should have no LiveBench data"
    for m in media:
        md = m["media"]
        assert md["elo"] > 0 and md["cost"] > 0, f"bad media data for {m['id']}"
        assert md.get("ci") is not None and md.get("aaRank") is not None, f"missing CI/rank for {m['id']}"
        assert m["kind"] in (c["kind"] for c in CATEGORIES), f"media kind not in categories: {m['id']}"

    # ------------------------------------------------------------------ output
    data_hash = compute_data_hash(release, models, {"weekly": weekly})

    previous_generated_at = None
    previous_path = ROOT / "version.json"
    if not args.generated_at and previous_path.exists():
        try:
            previous_version = json.loads(previous_path.read_text(encoding="utf-8"))
            if previous_version.get("dataHash") == data_hash and previous_version.get("generatedAt"):
                previous_generated_at = previous_version["generatedAt"]
        except Exception:
            previous_generated_at = None

    if args.generated_at:
        generated_at = args.generated_at
    elif previous_generated_at:
        generated_at = previous_generated_at
    else:
        generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    counts_summary = {
        "total": len(models),
        "llms": len(llms),
        "rankedLlms": len(ranked_llms),
        "pendingLlms": len(pending_llms),
        "media": len(media),
        "images": len(image_models),
        "videos": len(video_models),
        "openLlms": len(open_llms),
        "openModels": len(open_models),
        "categories": len(CATEGORIES),
        "sources": len(SOURCES),
        "apps": len(APPS),
        "profiles": len(PROFILES),
        "examples": len(EXAMPLES),
        "perProvider": counts_per_provider,
    }

    payload = {
        "meta": {
            **META,
            "generatedAt": generated_at,
            "dataHash": data_hash,
            "livebenchRelease": release,
            "counts": counts_summary,
            "attribution": {
                "livebench": {
                    "name": "LiveBench 2.0",
                    "url": URLS["livebench"],
                    "release": release,
                    "license": "CC BY 4.0",
                    "note": "Scores and task-cost data from livebench.ai. LLM categories are weighted aggregates of its seven suites.",
                },
                "imageArena": {
                    "name": "Artificial Analysis Image Arena — Text to Image (AA-Image-T2I v2.1)",
                    "url": URLS["aa_image"],
                },
                "videoArena": {
                    "name": "Artificial Analysis Video Arena — Text to Video (AA-Video-T2V v2.1)",
                    "url": URLS["aa_video"],
                },
            },
            "urls": URLS,
        },
        "sources": SOURCES,
        "providers": PROVIDERS,
        "categories": CATEGORIES,
        "models": models,
        "apps": APPS,
        "profiles": PROFILES,
        "countries": COUNTRIES,
        "payments": PAYMENTS,
        "examples": {
            "meta": {"asOf": EXAMPLES_AS_OF, "note": EXAMPLES_NOTE},
            "items": EXAMPLES,
        },
        "weekly": weekly,
    }

    (ROOT / "data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    version_payload = {
        "dataHash": data_hash,
        "generatedAt": generated_at,
        "version": META["version"],
        "livebenchRelease": release,
        "pricingVerified": META["pricingVerified"],
        "sourcesVerified": META["sourcesVerified"],
        "counts": counts_summary,
    }
    (ROOT / "version.json").write_text(json.dumps(version_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    banner = (
        "/* AUTO-GENERATED by scripts/build_data.py — do not edit by hand.\n"
        f"   BENCHMARK v{META['version']} · dataHash {data_hash} · LiveBench 2.0 release {release} (CC BY 4.0).\n"
        "   Image/video Arena data: Artificial Analysis. 20 certified sources listed in window.BENCHMARK_DATA.sources. */\n"
    )
    (ROOT / "data.js").write_text(
        banner + "window.BENCHMARK_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )

    print(
        f"Built v{META['version']} · {len(models)} models | ranked LLMs: {len(ranked_llms)} | pending LLMs: {len(pending_llms)} | "
        f"image tools: {len(image_models)} | video tools: {len(video_models)} | categories: {len(CATEGORIES)} | sources: {len(SOURCES)} | "
        f"apps: {len(APPS)} | profiles: {len(PROFILES)} | examples: {len(EXAMPLES)} | dataHash: {data_hash}"
    )
    print("Per-provider counts:", ", ".join(f"{PROVIDERS[k]['name']} {v}" for k, v in counts_per_provider.items() if v))
    for cat in CATEGORIES:
        if cat["kind"] == "llm":
            ranked = [(m["name"], m["categoryStats"][cat["id"]]) for m in ranked_llms if cat["id"] in m["categoryStats"]]
            if ranked:
                top = max(ranked, key=lambda x: x[1]["quality"])
                print(f"  {cat['label']}: {len(ranked)} models · top {top[0]} ({top[1]['quality']:.1f})")
        else:
            tools = [m for m in media if m["kind"] == cat["kind"]]
            top = max(tools, key=lambda m: m["media"]["elo"])
            print(f"  {cat['label']}: {len(tools)} tools · top {top['name']} ({top['media']['elo']} Elo)")
    if pending_llms:
        print("Pending LiveBench:", ", ".join(m["name"] for m in pending_llms))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

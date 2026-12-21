#!/usr/bin/env python3
"""Build BENCHMARK's data.js / data.json.

Merges the static catalogue (scripts/catalog.py) with the latest published
LiveBench 2.0 scores and task-cost data (https://livebench.ai, CC BY 4.0).

Usage:
    python scripts/build_data.py            # fetch the latest LiveBench release
    python scripts/build_data.py --offline  # use cached release files only
    python scripts/build_data.py --release 20261216 --offline

The generated files at the project root are what the static page loads.
No third-party Python packages are required.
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
    CATEGORIES,
    LIVEBENCH_WEIGHTS,
    META,
    MODELS,
    PROVIDERS,
    URLS,
)

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = Path(__file__).resolve().parent / "cache"
LIVEBENCH_BASE = "https://livebench.ai"
LIVEBENCH_DATA = LIVEBENCH_BASE + "/data"
CATEGORY_IDS = [c["id"] for c in CATEGORIES if c["id"] != "overall"]
UA = {"User-Agent": "Mozilla/5.0 (compatible; BENCHMARK-data-builder/1.0)"}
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
        # Current bundle: Yt=["20261014","20261025","20261106","20261216"]
        m = re.search(r"Yt=\[([^\]]+)\]", bundle)
        if m:
            releases = re.findall(r'"(\d{8})"', m.group(1))
            if releases:
                return releases[-1]
        # More tolerant fallback: last 2026xxxx-looking release near "data/" logic.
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
    """Read the first matching leaderboard row from the Arena's embedded data.

    Artificial Analysis server-renders its leaderboard rows and also embeds the
    raw values (elo, releaseDate, price) in the page payload. Rows repeat for
    sub-leaderboards, so we take the first exact name match — the Overall table.
    """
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
            # Different row shape or a missing price: keep looking.
            continue
        return {
            "elo": int(round(float(m_elo.group(1)))),
            "release": month_label(m_date.group(1)),
            "price": None if m_price.group(1) == "null" else float(m_price.group(1)),
            # AA embeds zero-based rank and the 95% Elo interval half-width (ciDelta).
            "aaRank": int(m_rank.group(1)) + 1 if m_rank else None,
            "ci": int(round(float(m_ci.group(1)))) if m_ci else None,
        }
    return None


def refresh_media_from_arenas(models: list) -> int:
    """Refresh media Elo, release month and list price from the AA Arenas.

    Successful fetches update a small cache (scripts/cache/arena_latest.json).
    If a page cannot be fetched or parsed on a later run, the last successful
    Arena values are reused instead of reverting to the catalogue snapshot;
    the catalogue remains the fallback when no cache exists yet.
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
                f"  arena update · {model['name']}: Elo {media['elo']}, "
                f"${media['cost']:.2f} / {media['costUnit']}, {media['release']}"
            )

    if cache:
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return updated


# --------------------------------------------------------------------------- data build
def compute_data_hash(release: str, models: list) -> str:
    """Stable fingerprint of everything that changes what the page displays.

    generatedAt is deliberately excluded: rebuilding the same scores keeps the
    same hash, so open pages do not hot-swap for a timestamp-only change.
    """
    core = {
        "livebenchRelease": release,
        "pricingVerified": META["pricingVerified"],
        "providers": PROVIDERS,
        "categories": CATEGORIES,
        "models": models,
    }
    blob = json.dumps(core, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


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


def weighted_overall(scores: dict) -> float | None:
    total_w = 0.0
    total = 0.0
    for cid in CATEGORY_IDS:
        val = scores.get(cid)
        if val is None:
            continue
        w = LIVEBENCH_WEIGHTS[cid]
        total += val * w
        total_w += w
    if not total_w:
        return None
    return total / total_w


def compute_livebench(lb_id: str, release: str, table_row: dict, cost_row: dict) -> dict | None:
    if table_row is None or cost_row is None:
        return None
    scores: dict[str, float | None] = {}
    for cid in CATEGORY_IDS:
        scores[cid] = as_float(table_row.get(cid))
    overall = weighted_overall(scores)
    if overall is None:
        return None
    scores["overall"] = overall

    costs: dict[str, dict] = {}
    for scope in ["overall"] + CATEGORY_IDS:
        if scope == "overall":
            # Overall cost per task is averaged across suites with the SAME
            # weights as the overall score (Long Agentic 2x, Coding & Design
            # 1.5x, others 1x), following Artificial Analysis' "cost per task"
            # methodology. Pooling raw question counts instead would let the
            # high-volume, low-cost reasoning/data questions drown out the
            # long-horizon suites that carry the most weight in the score.
            total_w = 0.0
            weighted_task = 0.0
            valid = True
            for cid in CATEGORY_IDS:
                if scores.get(cid) is None:
                    continue
                c = as_float(cost_row.get(cid))
                nq = as_float(cost_row.get("nq_" + cid))
                if c is None or nq is None or nq <= 0:
                    valid = False
                    break
                w = LIVEBENCH_WEIGHTS[cid]
                weighted_task += w * (c / nq)
                total_w += w
            cost_task = weighted_task / total_w if valid and total_w > 0 else None
        else:
            if scores.get(scope) is None:
                continue
            c = as_float(cost_row.get(scope))
            nq = as_float(cost_row.get("nq_" + scope))
            cost_task = c / nq if c is not None and nq is not None and nq > 0 else None

        score = scores.get(scope)
        if cost_task is not None and score is not None and score > 0:
            cost_success = cost_task / (score / 100.0)
            costs[scope] = {
                "task": round(cost_task, 4),
                "success": round(cost_success, 4),
            }
        else:
            costs[scope] = None

    return {
        "id": lb_id,
        "release": release,
        "scores": {k: (round(v, 1) if v is not None else None) for k, v in scores.items()},
        "costs": costs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build BENCHMARK data files")
    parser.add_argument("--offline", action="store_true", help="use cached LiveBench files only; skip all network calls")
    parser.add_argument("--release", default=None, help="LiveBench release, e.g. 20261216")
    parser.add_argument("--generated-at", default=None, help="override build timestamp (ISO 8601)")
    parser.add_argument("--no-media", action="store_true", help="skip refreshing image/video Elo from the Artificial Analysis Arenas")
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

    models = []
    for source in MODELS:
        model = json.loads(json.dumps(source))  # deep copy
        lb_data = None
        lb_id = model.get("livebenchId")
        if model["kind"] == "llm" and lb_id:
            if lb_id in table:
                lb_data = compute_livebench(lb_id, release, table[lb_id], costs.get(lb_id))
            if lb_data is None:
                print(f"[warn] no LiveBench score/cost row for {model['id']} (lb id: {lb_id})", file=sys.stderr)
        model["livebench"] = lb_data
        models.append(model)

    # Media Elo/pricing follows the two Artificial Analysis Arenas. Offline
    # builds keep the values captured in catalog.py.
    if not args.offline and not args.no_media:
        media_updated = refresh_media_from_arenas(models)
        print(f"Media Arena refresh: {media_updated} model(s) changed versus the catalogue snapshot")
    else:
        print("Media Arena refresh: skipped (catalogue snapshot)")

    # ------------------------------------------------------------------ validation
    ids = [m["id"] for m in models]
    assert len(ids) == len(set(ids)), "Model ids must be unique"
    counts: dict[str, int] = {pid: 0 for pid in PROVIDERS}
    for m in models:
        counts[m["provider"]] += 1
    for pid, count in counts.items():
        assert count <= 5, f"{pid} has {count} models; the cap is 5"
    assert len(models) == 29, f"Expected 29 models, got {len(models)}"

    llms = [m for m in models if m["kind"] == "llm"]
    ranked_llms = [m for m in llms if m.get("livebench")]
    pending_llms = [m for m in llms if not m.get("livebench")]
    media = [m for m in models if m["kind"] != "llm"]
    image_models = [m for m in media if m["kind"] == "image"]
    video_models = [m for m in media if m["kind"] == "video"]
    open_llms = [m for m in llms if m["open"]]

    # Sanity-check the core chart data.
    for m in ranked_llms:
        lb = m["livebench"]
        for scope in ["overall"] + CATEGORY_IDS:
            assert 0 <= lb["scores"][scope] <= 100, f"bad score for {m['id']} / {scope}"
            assert lb["costs"][scope] and lb["costs"][scope]["success"] > 0, f"bad cost for {m['id']} / {scope}"

    # ------------------------------------------------------------------ output
    data_hash = compute_data_hash(release, models)

    # Keep the previous timestamp when nothing that affects the page changed.
    # This makes scheduled rebuilds byte-identical on no-op runs, so the live
    # workflow does not create timestamp-only commits.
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
        "perProvider": counts,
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
                    "note": "Scores and task-cost data from livebench.ai. Overall is the weighted mean of the seven suites.",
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
        "providers": PROVIDERS,
        "categories": CATEGORIES,
        "models": models,
    }

    (ROOT / "data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    version_payload = {
        "dataHash": data_hash,
        "generatedAt": generated_at,
        "livebenchRelease": release,
        "pricingVerified": META["pricingVerified"],
        "counts": {k: v for k, v in counts_summary.items() if k != "perProvider"},
    }
    (ROOT / "version.json").write_text(json.dumps(version_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    banner = (
        "/* AUTO-GENERATED by scripts/build_data.py — do not edit by hand.\n"
        f"   dataHash {data_hash} · LiveBench 2.0 release {release} (CC BY 4.0, https://livebench.ai).\n"
        "   Image/video Arena data: Artificial Analysis. Prices: official provider pages. */\n"
    )
    (ROOT / "data.js").write_text(
        banner + "window.BENCHMARK_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )

    print(
        f"Built {len(models)} models | ranked LLMs: {len(ranked_llms)} | pending LLMs: {len(pending_llms)} | "
        f"media: {len(media)} | open LLMs: {len(open_llms)} | dataHash: {data_hash}"
    )
    print("Per-provider counts:", ", ".join(f"{PROVIDERS[k]['name']} {v}" for k, v in counts.items()))
    for m in ranked_llms:
        lb = m["livebench"]
        print(
            f"  {m['name']:32s} overall={lb['scores']['overall']:5.1f} "
            f"cost/success=${lb['costs']['overall']['success']:.4f}"
        )
    if pending_llms:
        print("Pending LiveBench:", ", ".join(m["name"] for m in pending_llms))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

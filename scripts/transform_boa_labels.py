"""
Transform the Forge platform label export (benchmark_extension.json) into the
mg-vau LABEL_SCHEMA and merge the 9 new videos into labels/boa-labels.json.

The Forge export comes in two shapes:
  - NESTED (e.g. sciplay tenant): already has audio{}/content{}/visuals{}/... dicts
  - FLAT  (classic/ubisoft/metacore): all fields at top level with Forge names

Both are mapped to the mg-vau nested schema used by the original 13 Boa labels,
so boa-labels.json stays uniform and is directly comparable to dolaseed-labels.json.

Per user decision, "Boa" = reviewer_label_data (final human-verified labels).

Usage:
  python transform_boa_labels.py [--field reviewer_label_data|labeler_label_data]
"""

import json
import sys
from pathlib import Path

EXPORT = Path.home() / "Downloads" / "benchmark_extension.json"
PROJECT_ROOT = Path(__file__).parent.parent
BOA_PATH = PROJECT_ROOT / "labels" / "boa-labels.json"

# Forge creative_group_id (UUID / metacore id)  ->  benchmark filename stem.
# Mapped by ad content (game + creative) confirmed against the question ground truth.
ID_MAP = {
    "4ffc62ae-0a3e-4734-8895-6641dbbf2633": "raid-shadow-legends-1",   # Raid - Cheshire / KITTYCUT
    "bef8ecfa-f44b-41a7-8649-7c6e760298d5": "quick-hit-slots-1",       # Quick Hit Slots - Planet Moolah
    "f801e333-872b-4907-83af-37c6d1c328d5": "legendary-turvold-1",     # Raid - Legendary Turvold / BIGDAWG
    "18310b69-6e7f-40f1-9d19-aeaed6604763": "merge-dragons-1",         # Merge Dragons - lonely dragon
    "4da13deb-96de-4544-a576-7935430d0c51": "raid-shadow-legends-2",   # Raid - Assassin's Creed / Ezio
    "5eb57812-af47-4618-a1ef-dbc2ab4bdb50": "roblox-1",                # Roblox - Squid Game
    "2e3bf04c-eec7-4f29-927c-ed84e46e0e90": "call-of-duty-mobile-1",   # CoD Mobile - DMZ Recon
    "1c8a9dd2-bdcd-4ce9-bcaa-dabb79c238b6": "last-war-1",              # Last War - gate runner
    "MM0642-59": "merge-mansion-1",                                    # Merge Mansion - cemetery / hot sauce
}


def first(*vals):
    """Return the first non-empty value."""
    for v in vals:
        if v not in (None, "", [], {}):
            return v
    return None


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def join(v, sep=", "):
    if v is None:
        return ""
    if isinstance(v, list):
        return sep.join(str(x) for x in v if x)
    return str(v)


def parse_chapters(rl):
    """Forge stores chapterization as a JSON string with 'chapterDescription' keys."""
    raw = rl.get("chapterization")
    if not raw:
        return []
    try:
        items = json.loads(raw) if isinstance(raw, str) else raw
    except json.JSONDecodeError:
        return []
    out = []
    for it in items:
        out.append({
            "endtime_offset": it.get("endtime_offset", ""),
            "starttime_offset": it.get("starttime_offset", ""),
            "chapter_description": it.get("chapter_description") or it.get("chapterDescription", ""),
        })
    return out


def transform(rl):
    """Map one Forge reviewer_label_data dict (flat or nested) -> mg-vau LABEL_SCHEMA."""
    # In the FLAT schema some of these keys exist as non-dicts (e.g. gameplay: true),
    # so only treat them as nested sections when they're actually dicts.
    def section(key):
        v = rl.get(key)
        return v if isinstance(v, dict) else {}

    audio = section("audio")
    content = section("content")
    visuals = section("visuals")
    emotions = section("emotions")
    end_card = section("end_card")
    gameplay = section("gameplay")

    return {
        "hook": {
            "hook_ad_tactics": as_list(first(rl.get("hook_ad_tactics"), rl.get("hook_category_flag"))),
            "hook_description": first(rl.get("hook_description")) or "",
            "hook_emotion_tags": as_list(first(rl.get("hook_emotion_tags"), rl.get("hook_emotion"))),
            "hook_endtime_offset": rl.get("hook_endtime_offset", ""),
            "hook_starttime_offset": rl.get("hook_starttime_offset", ""),
            "hook_psychological_tactics": as_list(first(rl.get("hook_psychological_tactics"), rl.get("hook_category_flag"))),
        },
        "audio": {
            "music_mood": first(audio.get("music_mood"), join(rl.get("music_mood"))) or "",
            "music_impact": first(audio.get("music_impact"), rl.get("music_impact")) or "",
            "audio_style_tags": as_list(first(audio.get("audio_style_tags"), rl.get("audio_style_tags"))),
            "audio_style_notes": first(audio.get("audio_style_notes"), rl.get("audio_style_notes")) or "",
            "background_music_genre": first(audio.get("background_music_genre"), join(rl.get("music_genres"))) or "",
        },
        "content": {
            "concept_tags": as_list(first(content.get("concept_tags"), rl.get("creative_strategy_tags"))),
            "scene_breakdown": first(content.get("scene_breakdown")) or "",
            "cultural_reference": first(content.get("cultural_reference")) or "",
            "persuasion_tactics": as_list(content.get("persuasion_tactics")),
            "concept_description": first(content.get("concept_description"), rl.get("creative_notes")) or "",
            "positioning_strategy": as_list(content.get("positioning_strategy")),
            "narrative_description": first(content.get("narrative_description"), rl.get("narrative_description")) or "",
            "player_motivation_tags": as_list(first(content.get("player_motivation_tags"), rl.get("motivation_category"))),
            "ad_psychological_tactics": as_list(content.get("ad_psychological_tactics")),
            "player_motivation_explained": first(content.get("player_motivation_explained"), rl.get("motivation_description")) or "",
            "persuasion_tactics_rationale": first(content.get("persuasion_tactics_rationale")) or "",
            "positioning_strategy_rationale": first(content.get("positioning_strategy_rationale")) or "",
            "ad_psychological_tactics_rationale": first(content.get("ad_psychological_tactics_rationale")) or "",
        },
        "visuals": {
            "primary_color": first(visuals.get("primary_color")) or "",
            "notable_objects": first(visuals.get("notable_objects")) or "",
            "overall_aesthetic": first(visuals.get("overall_aesthetic")) or "",
            "visual_style_tags": as_list(first(visuals.get("visual_style_tags"), rl.get("visual_style_tags"))),
            "notable_characters": first(visuals.get("notable_characters"), join(rl.get("notable_characters"), "; ")) or "",
            "visual_style_notes": first(visuals.get("visual_style_notes"), rl.get("visual_style_notes")) or "",
            "notable_object_display": first(visuals.get("notable_object_display")) or "",
        },
        "emotions": {
            "tone_of_voice": first(emotions.get("tone_of_voice")) or "",
            "emotional_tone_description": first(emotions.get("emotional_tone_description"), rl.get("emotion_description")) or "",
            "overarching_emotional_tone": as_list(first(emotions.get("overarching_emotional_tone"), rl.get("emotion_category"))),
        },
        "end_card": {
            "cta_buttons": first(end_card.get("cta_buttons"), rl.get("cta_description")) or "",
            "overlaying_text": first(end_card.get("overlaying_text")) or "",
            "branding_elements": as_list(first(end_card.get("branding_elements"), rl.get("brand_elements_present"))),
        },
        "gameplay": {
            "gameplay_duration": first(gameplay.get("gameplay_duration")) or "",
            "core_gameplay_notes": first(gameplay.get("core_gameplay_notes"), rl.get("core_gameplay_notes")) or "",
            "gameplay_moment_type": as_list(first(gameplay.get("gameplay_moment_type"), rl.get("mechanic_type_tags"))),
        },
        "ad_format": {
            "ad_format": as_list(first(rl.get("ad_format"), rl.get("ad_type"))),
            "ad_structure_rationale": first(rl.get("ad_structure_rationale"), rl.get("ad_type_rationale"), rl.get("creative_notes")) or "",
            "ad_structure_description": first(rl.get("ad_format_description"), rl.get("ad_structure_description")) or "",
            "ad_type": as_list(first(rl.get("ad_type"), rl.get("narrative_category"))),
            "ad_type_description": first(rl.get("ad_type_description")) or "",
        },
        "creative_url": "",
        "chapterization": parse_chapters(rl),
    }


def coverage(label):
    """Count empty string/list leaf fields, for a transparency report."""
    empty = []
    for section, val in label.items():
        if isinstance(val, dict):
            for k, v in val.items():
                if v in ("", []):
                    empty.append(f"{section}.{k}")
        elif val in ("", []):
            empty.append(section)
    return empty


def main():
    field = "reviewer_label_data"
    args = sys.argv[1:]
    if "--field" in args:
        field = args[args.index("--field") + 1]

    export = json.load(open(EXPORT))
    new_entries = {}
    print(f"Transforming '{field}' for {len(export['labels_by_url'])} videos\n")
    for url, entries in export["labels_by_url"].items():
        e = entries[0]
        cid = e["creative_group_id"]
        stem = ID_MAP.get(cid)
        if not stem:
            print(f"  WARNING: no benchmark mapping for {cid} — skipping")
            continue
        rl = e.get(field)
        if not rl:
            print(f"  WARNING: {stem} has no {field} — skipping")
            continue
        label = transform(rl)
        new_entries[stem] = {"creative_group_id": stem, "label": label}
        empties = coverage(label)
        print(f"  {stem:24} <- {cid[:18]}  (empty fields: {len(empties)})")
        if empties:
            print(f"      {', '.join(empties)}")

    # Merge into existing boa-labels.json (replace by stem, keep originals)
    existing = json.load(open(BOA_PATH))
    by_id = {x["creative_group_id"]: x for x in existing}
    by_id.update(new_entries)
    merged = sorted(by_id.values(), key=lambda x: x["creative_group_id"])
    with open(BOA_PATH, "w") as f:
        json.dump(merged, f, indent=2)
    print(f"\nWrote {BOA_PATH} ({len(merged)} total entries, {len(new_entries)} new)")


if __name__ == "__main__":
    main()

"""
MG-VAU v0.2 — Dola-Seed (ByteDance Seed 2.0 Lite) label generator

Mirror of generate_gemini_labels.py, but uses ByteDance ModelArk (BytePlus / Volcengine Ark)
to produce structured labels from video. Same LABEL_SCHEMA and prompt as the Gemini labeler,
so the output is directly comparable.

Pipeline per video:
  1. Upload the local .mp4 via the Files API  -> file_id
  2. Call the Responses API with [input_video(file_id), input_text(prompt)]
  3. Parse the JSON labels and write labels/dolaseed-labels.json

Reads scripts/.env:
  ARK_API_KEY   (required)
  ARK_BASE_URL  (default https://ark.ap-southeast.bytepluses.com/api/v3)
  ARK_MODEL     (default seed-2-0-lite-260428)

Usage:
  python generate_dolaseed_labels.py                 # label every video found in ../questions/q*/
  python generate_dolaseed_labels.py --only merge-dragons-1   # (re)label one creative, merge into output
  python generate_dolaseed_labels.py --limit 1       # smoke test: label just the first discovered video
"""

import os
import sys
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

DEFAULT_BASE_URL = "https://ark.ap-southeast.bytepluses.com/api/v3"
DEFAULT_MODEL = "seed-2-0-lite-260428"

# Same schema as the Gemini labeler so the two label sets are directly comparable.
LABEL_SCHEMA = {
    "hook": {
        "hook_ad_tactics": ["<string: ad tactic used in the hook>"],
        "hook_description": "<string: describe what happens in the opening hook of the ad>",
        "hook_emotion_tags": ["<string: emotion evoked by the hook>"],
        "hook_endtime_offset": "<string: MM:SS when the hook ends>",
        "hook_starttime_offset": "<string: MM:SS when the hook starts>",
        "hook_psychological_tactics": ["<string: psychological tactic used in the hook>"],
    },
    "audio": {
        "music_mood": "<string: describe the overall mood of the music>",
        "music_impact": "<string: explain how the music affects the viewer experience>",
        "audio_style_tags": ["<string: tag describing the audio style>"],
        "audio_style_notes": "<string: detailed notes on the audio design and sound effects>",
        "background_music_genre": "<string: genre of the background music>",
    },
    "content": {
        "concept_tags": ["<string: high-level concept tag>"],
        "scene_breakdown": "<string: brief breakdown of the major scenes in order>",
        "cultural_reference": "<string: any cultural references present in the ad>",
        "persuasion_tactics": ["<string: persuasion tactic used>"],
        "concept_description": "<string: describe the central concept of the ad>",
        "positioning_strategy": ["<string: positioning strategy used>"],
        "narrative_description": "<string: describe the narrative arc of the ad>",
        "player_motivation_tags": ["<string: player motivation addressed>"],
        "ad_psychological_tactics": ["<string: psychological tactic used in the ad>"],
        "player_motivation_explained": "<string: explain how player motivations are addressed>",
        "persuasion_tactics_rationale": "<string: explain why the persuasion tactics are effective>",
        "positioning_strategy_rationale": "<string: explain the positioning strategy>",
        "ad_psychological_tactics_rationale": "<string: explain why the psychological tactics work>",
    },
    "visuals": {
        "primary_color": "<string: describe the dominant colors and their hex codes>",
        "notable_objects": "<string: list the notable objects visible in the ad>",
        "overall_aesthetic": "<string: describe the overall visual aesthetic>",
        "visual_style_tags": ["<string: tag describing the visual style>"],
        "notable_characters": "<string: describe the characters shown in the ad>",
        "visual_style_notes": "<string: detailed notes on camera work, pacing, and transitions>",
        "notable_object_display": "<string: describe how notable objects are displayed on screen>",
    },
    "emotions": {
        "tone_of_voice": "<string: describe the tone of voice of the ad>",
        "emotional_tone_description": "<string: describe the emotional arc of the ad>",
        "overarching_emotional_tone": ["<string: overall emotional tone tag>"],
    },
    "end_card": {
        "cta_buttons": "<string: describe any call-to-action buttons and when they appear>",
        "overlaying_text": "<string: describe any overlaying text and when it appears>",
        "branding_elements": ["<string: branding element shown>"],
    },
    "gameplay": {
        "gameplay_duration": "<string: how long gameplay is shown and the longest continuous segment>",
        "core_gameplay_notes": "<string: describe the core gameplay shown in the ad>",
        "gameplay_moment_type": ["<string: type of gameplay moment shown>"],
    },
    "ad_format": {
        "ad_format": ["<string: format category of the ad>"],
        "ad_structure_rationale": "<string: explain why this ad structure is effective>",
        "ad_structure_description": "<string: describe the overall structure of the ad>",
        "ad_type": ["<string: specific ad type if applicable>"],
        "ad_type_description": "<string: describe the ad type>",
    },
    "creative_url": "",
    "chapterization": [
        {
            "endtime_offset": "<string: MM:SS when this chapter ends>",
            "starttime_offset": "<string: MM:SS when this chapter starts>",
            "chapter_description": "<string: detailed description of what happens in this chapter>",
        }
    ],
}


def build_labeling_prompt() -> str:
    """Identical instruction to the Gemini labeler so outputs are comparable."""
    return (
        "You are an expert ad creative analyst. Watch the provided video ad carefully "
        "and produce structured labels in EXACTLY the following JSON schema.\n\n"
        "Return ONLY valid JSON with no markdown code fences, no explanation, no extra text.\n\n"
        "Each placeholder (e.g. '<string: ...>') must be replaced with your actual analysis. "
        "The JSON must have this exact structure with all fields populated:\n\n"
        f"{json.dumps(LABEL_SCHEMA, indent=2)}\n\n"
        "Important rules:\n"
        "- Every key shown above MUST appear in your output\n"
        "- Replace every placeholder string with your own detailed analysis\n"
        "- Array fields should contain as many relevant items as needed (not empty arrays)\n"
        '- Time offsets should be in "MM:SS" format\n'
        '- The "creative_url" field should be an empty string ""\n'
        "- The \"chapterization\" array should contain one entry per distinct scene/chapter in the video\n"
        "- Be thorough and detailed in descriptions"
    )


def discover_unique_videos(questions_dir: Path) -> dict:
    """Returns {creative_group_id: path_to_first_copy} for all unique videos in questions/q*/."""
    videos = {}
    for q_dir in sorted(questions_dir.glob("q*")):
        if not q_dir.is_dir():
            continue
        for mp4 in sorted(q_dir.glob("*.mp4")):
            cid = mp4.stem
            if cid not in videos:
                videos[cid] = mp4
    return videos


def upload_video(client: OpenAI, video_path: Path, poll_timeout: int = 300) -> str:
    """Upload a local video via the Files API, wait until it finishes processing,
    and return its file_id."""
    print(f"  Uploading {video_path.name} ({video_path.stat().st_size / 1e6:.1f} MB)...")
    with open(video_path, "rb") as f:
        uploaded = client.files.create(file=f, purpose="user_data")
    file_id = uploaded.id

    # Ark uploads land in 'processing'; calling Responses too early -> InvalidState.
    waited = 0
    status = getattr(uploaded, "status", None)
    while status == "processing" and waited < poll_timeout:
        time.sleep(5)
        waited += 5
        status = getattr(client.files.retrieve(file_id), "status", None)
        print(f"  ...processing ({waited}s, status={status})")
    return file_id


def video_content_part(file_id: str) -> dict:
    """Responses-API content part referencing an uploaded video.

    The Ark Responses API references uploaded video by file_id under the
    input_video content type. If the smoke test reveals a different shape
    (e.g. video_url, or a base64 data URL), this is the single place to change.
    """
    return {"type": "input_video", "file_id": file_id}


def extract_text(response) -> str:
    """Pull the assistant text out of a Responses-API result."""
    text = getattr(response, "output_text", None)
    if text:
        return text
    # Fallback: walk the output items
    parts = []
    for item in getattr(response, "output", []) or []:
        for c in getattr(item, "content", []) or []:
            t = getattr(c, "text", None)
            if t:
                parts.append(t)
    return "\n".join(parts)


def label_video(client: OpenAI, model: str, file_id: str, prompt: str, max_retries: int = 3) -> dict:
    """Call the Responses API with the uploaded video + prompt, parse JSON labels."""
    for attempt in range(max_retries):
        try:
            response = client.responses.create(
                model=model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            video_content_part(file_id),
                            {"type": "input_text", "text": prompt},
                        ],
                    }
                ],
                temperature=0.2,
            )
            text = extract_text(response).strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            return json.loads(text)
        except Exception as e:
            print(f"  Attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt == max_retries - 1:
                raise
            time.sleep(3)


def make_client() -> tuple:
    load_dotenv()
    api_key = os.environ.get("ARK_API_KEY")
    if not api_key:
        sys.exit("ERROR: ARK_API_KEY not set in scripts/.env")
    base_url = os.environ.get("ARK_BASE_URL", DEFAULT_BASE_URL)
    model = os.environ.get("ARK_MODEL", DEFAULT_MODEL)
    client = OpenAI(api_key=api_key, base_url=base_url)
    return client, model


def main():
    scripts_dir = Path(__file__).parent
    project_root = scripts_dir.parent
    questions_dir = project_root / "questions"
    output_path = project_root / "labels" / "dolaseed-labels.json"

    only_id = None
    limit = None
    force = False
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--only" and i + 1 < len(args):
            only_id = args[i + 1]; i += 1
        elif args[i] == "--limit" and i + 1 < len(args):
            limit = int(args[i + 1]); i += 1
        elif args[i] == "--force":
            force = True
        i += 1

    client, model = make_client()
    prompt = build_labeling_prompt()

    videos = discover_unique_videos(questions_dir)
    if not videos:
        sys.exit(f"No videos found under {questions_dir}/q*/. Place .mp4 files first.")
    print(f"Found {len(videos)} unique videos. Model: {model}")

    # Pick the working set
    if only_id:
        if only_id not in videos:
            sys.exit(f"ERROR: creative_id '{only_id}' not found in any q* folder")
        work = [(only_id, videos[only_id])]
    else:
        items = sorted(videos.items())
        work = items[:limit] if limit else items

    # Load existing results so --only / partial runs merge instead of overwrite
    existing = []
    if output_path.exists():
        with open(output_path) as f:
            existing = json.load(f)
    by_id = {e["creative_group_id"]: e for e in existing}

    # Skip videos that already have a good label (resumable runs), unless --force.
    if not force:
        before = len(work)
        work = [(cid, p) for cid, p in work
                if by_id.get(cid, {}).get("label") is None]
        skipped = before - len(work)
        if skipped:
            print(f"Skipping {skipped} already-labeled video(s); use --force to relabel.")

    if not work:
        print("Nothing to do — all targeted videos already labeled.")
        return

    for n, (cid, path) in enumerate(work, 1):
        print(f"\n[{n}/{len(work)}] {cid}")
        try:
            file_id = upload_video(client, path)
            print(f"  file_id={file_id}; generating labels...")
            label = label_video(client, model, file_id, prompt)
            by_id[cid] = {"creative_group_id": cid, "label": label}
            print(f"  Done: {cid}")
        except Exception as e:
            print(f"  FAILED: {cid} - {e}")
            by_id[cid] = {"creative_group_id": cid, "label": None, "error": str(e)}

    merged = sorted(by_id.values(), key=lambda x: x["creative_group_id"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(merged, f, indent=2)
    print(f"\nWrote {output_path} ({len(merged)} total entries)")


if __name__ == "__main__":
    main()

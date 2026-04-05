import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

MODEL = "gemini-3.1-pro-preview"

# Fixed schema skeleton — keys only, with type hints and short descriptions.
# No real values from any labeled ad are included.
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


def discover_unique_videos(project_root: Path) -> dict[str, Path]:
    """Returns {creative_group_id: path_to_first_copy} for all unique videos."""
    videos = {}
    for q_dir in sorted(project_root.glob("q*")):
        if not q_dir.is_dir():
            continue
        for mp4 in sorted(q_dir.glob("*.mp4")):
            creative_id = mp4.stem
            if creative_id not in videos:
                videos[creative_id] = mp4
    return videos


def build_labeling_prompt() -> str:
    """Build prompt instructing Gemini to produce labels matching the schema."""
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


def upload_and_label(client, video_path: Path, creative_id: str, prompt: str, max_retries: int = 3) -> dict:
    """Upload a video to Gemini File API, then request labels."""
    print(f"  Uploading {video_path.name}...")
    uploaded_file = client.files.upload(file=video_path)

    while uploaded_file.state.name == "PROCESSING":
        print(f"  Waiting for {video_path.name} to process...")
        time.sleep(5)
        uploaded_file = client.files.get(name=uploaded_file.name)

    if uploaded_file.state.name != "ACTIVE":
        raise RuntimeError(f"File {video_path.name} failed processing: {uploaded_file.state.name}")

    print(f"  Generating labels for {creative_id}...")

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_uri(
                                file_uri=uploaded_file.uri,
                                mime_type="video/mp4",
                            ),
                            types.Part.from_text(text=prompt),
                        ],
                    )
                ],
                config=types.GenerateContentConfig(
                    media_resolution=types.MediaResolution.MEDIA_RESOLUTION_MEDIUM,
                    temperature=0.2,
                    response_mime_type="application/json",
                ),
            )

            text = response.text.strip()
            # Strip markdown fences if present
            if text.startswith("```"):
                text = text.split("\n", 1)[1]
                text = text.rsplit("```", 1)[0].strip()

            label = json.loads(text)
            return label

        except Exception as e:
            print(f"  Attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt == max_retries - 1:
                raise
            time.sleep(2)


def main():
    import sys

    load_dotenv()
    project_root = Path(__file__).parent
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = build_labeling_prompt()

    # Parse --only flag for incremental labeling
    only_id = None
    if len(sys.argv) >= 3 and sys.argv[1] == "--only":
        only_id = sys.argv[2]

    # Discover unique videos
    videos = discover_unique_videos(project_root)
    print(f"Found {len(videos)} unique videos")

    output_path = project_root / "gemini-labeled-ads.json"

    if only_id:
        # Incremental mode: process only the specified video
        if only_id not in videos:
            print(f"ERROR: creative_id '{only_id}' not found in any q* folder")
            sys.exit(1)

        # Load existing results
        existing = []
        if output_path.exists():
            with open(output_path) as f:
                existing = json.load(f)

        print(f"\n[1/1] Processing {only_id}")
        try:
            label = upload_and_label(client, videos[only_id], only_id, prompt)
            new_entry = {"creative_group_id": only_id, "label": label}
            print(f"  Done: {only_id}")
        except Exception as e:
            print(f"  FAILED: {only_id} - {e}")
            new_entry = {"creative_group_id": only_id, "label": None, "error": str(e)}

        # Merge: replace existing entry or append
        replaced = False
        for i, item in enumerate(existing):
            if item["creative_group_id"] == only_id:
                existing[i] = new_entry
                replaced = True
                break
        if not replaced:
            existing.append(new_entry)

        # Sort by creative_group_id for consistency
        existing.sort(key=lambda x: x["creative_group_id"])

        with open(output_path, "w") as f:
            json.dump(existing, f, indent=2)
        print(f"\nUpdated {output_path} ({len(existing)} total entries)")
    else:
        # Full regeneration mode (original behavior)
        results = []
        for i, (creative_id, video_path) in enumerate(sorted(videos.items()), 1):
            print(f"\n[{i}/{len(videos)}] Processing {creative_id}")
            try:
                label = upload_and_label(client, video_path, creative_id, prompt)
                results.append({"creative_group_id": creative_id, "label": label})
                print(f"  Done: {creative_id}")
            except Exception as e:
                print(f"  FAILED: {creative_id} - {e}")
                results.append({"creative_group_id": creative_id, "label": None, "error": str(e)})

        with open(output_path, "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nWrote {len(results)} labels to {output_path}")


if __name__ == "__main__":
    main()

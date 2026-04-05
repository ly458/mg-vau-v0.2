"""
MG-VAU v0.1 — Competitor Benchmark Runner

Reproduces the 4 competitor benchmark pipelines from the MG-VAU benchmark.
Boa results are pre-computed and included in the questions/ folder as boa.txt.

Usage:
    python run_benchmarks.py                              # Run all benchmarks
    python run_benchmarks.py --questions=1,3              # Filter by question
    python run_benchmarks.py gemini-multimodal             # Run specific benchmark(s)

Requires a .env file with: GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY
Requires video files placed in ../questions/q*/ folders (see ../questions/videos.md)
"""

import os
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from openai import OpenAI
import anthropic

GEMINI_MODEL = "gemini-3.1-pro-preview"
GPT_MODEL = "gpt-5.4"
CLAUDE_MODEL = "claude-opus-4-6"

BENCHMARKS = [
    ("gemini-multimodal", "Gemini 3.1 Pro (multimodal)"),
    ("gemini-labels-gemini", "Gemini 3.1 Pro (label-based)"),
    ("gemini-labels-gpt", "GPT-5.4 (label-based)"),
    ("gemini-labels-claude", "Claude Opus 4.6 (label-based)"),
]


def setup_clients():
    load_dotenv()
    gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    anthropic_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return gemini_client, openai_client, anthropic_client


def load_labels(project_root: Path) -> dict:
    """Load Gemini labels and return lookup dict: {creative_id: label_dict}."""
    gemini_labels_path = project_root / "labels" / "gemini-labels.json"
    if not gemini_labels_path.exists():
        raise FileNotFoundError(
            "labels/gemini-labels.json not found. Ensure you're running from the mg-vau root."
        )
    with open(gemini_labels_path) as f:
        gemini_raw = json.load(f)
    return {
        item["creative_group_id"]: item["label"]
        for item in gemini_raw
        if item.get("label") is not None
    }


def discover_questions(project_root: Path) -> list[dict]:
    """Return sorted list of {dir, question, video_files, creative_ids}."""
    questions_dir = project_root / "questions"
    questions = []

    def _q_sort_key(p):
        parts = p.name[1:].split("-")
        return tuple(int(x) for x in parts)

    for q_dir in sorted(questions_dir.glob("q*"), key=_q_sort_key):
        if not q_dir.is_dir():
            continue
        question_file = q_dir / "question.txt"
        if not question_file.exists():
            continue
        question_text = question_file.read_text().strip()
        video_files = sorted(q_dir.glob("*.mp4"))
        creative_ids = [v.stem for v in video_files]
        questions.append({
            "dir": q_dir,
            "question": question_text,
            "video_files": video_files,
            "creative_ids": creative_ids,
        })
    return questions


class GeminiFileCache:
    """Cache Gemini File API uploads by video filename stem."""

    def __init__(self, client):
        self.client = client
        self._cache = {}

    def get_or_upload(self, video_path: Path):
        creative_id = video_path.stem
        if creative_id in self._cache:
            return self._cache[creative_id]

        print(f"    Uploading {video_path.name} to Gemini...")
        uploaded = self.client.files.upload(file=video_path)

        while uploaded.state.name == "PROCESSING":
            time.sleep(5)
            uploaded = self.client.files.get(name=uploaded.name)

        if uploaded.state.name != "ACTIVE":
            raise RuntimeError(f"Upload failed for {video_path.name}: {uploaded.state.name}")

        self._cache[creative_id] = uploaded
        return uploaded


def run_gemini_multimodal(gemini_client, file_cache, video_files, question):
    """Send video files + question to Gemini."""
    parts = []
    for vf in video_files:
        uploaded = file_cache.get_or_upload(vf)
        parts.append(types.Part.from_text(text=f"The following video is ad creative \"{vf.stem}\":"))
        parts.append(types.Part.from_uri(file_uri=uploaded.uri, mime_type="video/mp4"))
    parts.append(types.Part.from_text(text=question))

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[types.Content(role="user", parts=parts)],
        config=types.GenerateContentConfig(
            media_resolution=types.MediaResolution.MEDIA_RESOLUTION_MEDIUM,
        ),
    )
    return response.text


def format_labels_context(creative_ids, labels_dict, source_name):
    """Format labels for the relevant creatives as a text context block."""
    context_parts = []
    for cid in creative_ids:
        label = labels_dict.get(cid)
        if label is None:
            context_parts.append(f"## {cid}\n(Labels not available)\n")
        else:
            context_parts.append(f"## {cid}\n{json.dumps(label, indent=2)}\n")

    header = f"Below are the {source_name} labels for the video ad creatives referenced in the question:\n\n"
    return header + "\n".join(context_parts)


def _build_prompt(creative_ids, labels_dict, source_name, question):
    """Build the full prompt with labels context and question."""
    context = format_labels_context(creative_ids, labels_dict, source_name)
    return f"{context}\n\nQuestion: {question}"


def run_labels_gemini(gemini_client, creative_ids, labels_dict, source_name, question):
    """Send labels + question to Gemini (text only, no video)."""
    prompt = _build_prompt(creative_ids, labels_dict, source_name, question)

    response = gemini_client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[types.Content(role="user", parts=[types.Part.from_text(text=prompt)])],
    )
    return response.text


def run_labels_gpt(openai_client, creative_ids, labels_dict, source_name, question):
    """Send labels + question to GPT."""
    prompt = _build_prompt(creative_ids, labels_dict, source_name, question)

    response = openai_client.responses.create(
        model=GPT_MODEL,
        input=prompt,
    )
    return response.output_text


def run_labels_claude(anthropic_client, creative_ids, labels_dict, source_name, question):
    """Send labels + question to Claude."""
    prompt = _build_prompt(creative_ids, labels_dict, source_name, question)

    message = anthropic_client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16384,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )
    return message.content[0].text


def run_single_benchmark(benchmark_key, q_info, gemini_client, openai_client,
                         anthropic_client, file_cache, gemini_labels):
    """Run one benchmark for one question. Returns the response text."""
    question = q_info["question"]
    creative_ids = q_info["creative_ids"]
    video_files = q_info["video_files"]

    if benchmark_key == "gemini-multimodal":
        return run_gemini_multimodal(gemini_client, file_cache, video_files, question)
    elif benchmark_key == "gemini-labels-gemini":
        return run_labels_gemini(gemini_client, creative_ids, gemini_labels, "Gemini-generated", question)
    elif benchmark_key == "gemini-labels-gpt":
        return run_labels_gpt(openai_client, creative_ids, gemini_labels, "Gemini-generated", question)
    elif benchmark_key == "gemini-labels-claude":
        return run_labels_claude(anthropic_client, creative_ids, gemini_labels, "Gemini-generated", question)


def main():
    project_root = Path(__file__).parent.parent  # mg-vau/ root

    filter_questions = None
    filter_keys = None
    args = sys.argv[1:]
    if args and args[0].startswith("--questions="):
        filter_questions = {int(x) for x in args[0].split("=")[1].split(",")}
        args = args[1:]
    elif len(args) >= 2 and args[0] == "--questions":
        filter_questions = {int(x) for x in args[1].split(",")}
        args = args[2:]
    if args:
        filter_keys = set(args)

    gemini_client, openai_client, anthropic_client = setup_clients()
    gemini_labels = load_labels(project_root)
    file_cache = GeminiFileCache(gemini_client)
    questions = discover_questions(project_root)

    total = len(questions) * len(BENCHMARKS)
    completed = 0
    failures = []

    for q_info in questions:
        q_base = int(q_info["dir"].name[1:].split("-")[0])
        if filter_questions and q_base not in filter_questions:
            continue
        q_name = q_info["dir"].name
        print(f"\n{'=' * 60}")
        print(f"Question: {q_name} - {q_info['question'][:60]}...")
        print(f"Videos: {', '.join(q_info['creative_ids'])}")
        print(f"{'=' * 60}")

        for benchmark_key, benchmark_name in BENCHMARKS:
            if filter_keys and benchmark_key not in filter_keys:
                continue
            completed += 1
            output_file = q_info["dir"] / f"{benchmark_key}.txt"
            print(f"\n  [{completed}/{total}] {benchmark_name}...")

            try:
                result = run_single_benchmark(
                    benchmark_key, q_info,
                    gemini_client, openai_client, anthropic_client,
                    file_cache, gemini_labels,
                )
                output_file.write_text(result)
                print(f"    Saved to {output_file}")
            except Exception as e:
                print(f"    FAILED: {e}")
                failures.append((q_name, benchmark_key, str(e)))
                output_file.write_text(f"ERROR: {e}")

    print(f"\n{'=' * 60}")
    print(f"Completed: {completed - len(failures)}/{total} successful")
    if failures:
        print(f"Failures ({len(failures)}):")
        for q, b, err in failures:
            print(f"  - {q}/{b}: {err}")


if __name__ == "__main__":
    main()

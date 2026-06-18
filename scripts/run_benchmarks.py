"""
MG-VAU v0.1 — Competitor Benchmark Runner

Reproduces the 4 competitor benchmark pipelines from the MG-VAU benchmark.
Boa results are pre-computed and included in the questions/ folder as boa.txt.

Usage:
    python run_benchmarks.py                              # Run all v0.1 benchmarks
    python run_benchmarks.py --questions=1,3              # Filter by question
    python run_benchmarks.py gemini-multimodal             # Run specific benchmark(s)

Label-source comparison mode (v0.2) — run ONE reasoner over ONE label source,
holding the reasoner constant so score differences reflect label quality:

    python run_benchmarks.py --label-source=boa --reasoner=claude
    python run_benchmarks.py --label-source=dolaseed --reasoner=claude
    python run_benchmarks.py --label-source=dolaseed --reasoner=claude --questions=11,12

    label sources: any labels/<name>-labels.json  (e.g. gemini, boa, dolaseed)
    reasoners:     claude (default), gemini, gpt
    output:        <question>/<label-source>-labels-<reasoner>.txt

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

# Text-only reasoners available for the label-source comparison mode
# (--label-source). Each reads structured labels as text and answers the question.
REASONERS = {
    "claude": "Claude Opus 4.6",
    "gemini": "Gemini 3.1 Pro",
    "gpt": "GPT-5.4",
}


def setup_clients():
    """Build only the clients whose API keys are present.

    Comparison mode uses a single reasoner, so only that reasoner's key is
    required; a missing key yields a None client (errors only if actually used).
    """
    load_dotenv()
    gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"]) if os.environ.get("GEMINI_API_KEY") else None
    openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"]) if os.environ.get("OPENAI_API_KEY") else None
    anthropic_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"]) if os.environ.get("ANTHROPIC_API_KEY") else None
    return gemini_client, openai_client, anthropic_client


def load_labels(project_root: Path, label_source: str = "gemini") -> dict:
    """Load labels for a source and return lookup dict: {creative_id: label_dict}.

    label_source picks the file labels/<source>-labels.json (e.g. "gemini",
    "boa", "dolaseed"). All label files share the same shape:
    a list of {"creative_group_id": ..., "label": {...}}.
    """
    labels_path = project_root / "labels" / f"{label_source}-labels.json"
    if not labels_path.exists():
        raise FileNotFoundError(
            f"{labels_path.relative_to(project_root)} not found. "
            f"Ensure you're running from the mg-vau root and the '{label_source}' label file exists."
        )
    with open(labels_path) as f:
        raw = json.load(f)
    return {
        item["creative_group_id"]: item["label"]
        for item in raw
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


def run_reasoner(reasoner, q_info, gemini_client, openai_client, anthropic_client, labels):
    """Run one text-only reasoner over the given labels for one question.

    Uses a neutral source_name ("structured") so the reasoner is NOT told which
    system produced the labels — keeping a label-source comparison (e.g. Boa vs
    Dola-Seed) unbiased.
    """
    creative_ids = q_info["creative_ids"]
    question = q_info["question"]
    if reasoner == "gemini":
        return run_labels_gemini(gemini_client, creative_ids, labels, "structured", question)
    elif reasoner == "gpt":
        return run_labels_gpt(openai_client, creative_ids, labels, "structured", question)
    elif reasoner == "claude":
        return run_labels_claude(anthropic_client, creative_ids, labels, "structured", question)
    raise ValueError(f"Unknown reasoner: {reasoner!r} (choose from {', '.join(REASONERS)})")


def run_comparison(project_root, label_source, reasoner, filter_questions,
                   gemini_client, openai_client, anthropic_client, questions):
    """Label-source comparison mode: run ONE reasoner over ONE label source.

    Writes <label_source>-labels-<reasoner>.txt into each question folder, so
    e.g. boa-labels-claude.txt and dolaseed-labels-claude.txt sit side by side
    for scoring against the same criteria.
    """
    labels = load_labels(project_root, label_source)
    out_key = f"{label_source}-labels-{reasoner}"
    print(f"\nComparison mode: source='{label_source}'  reasoner='{reasoner}' ({REASONERS[reasoner]})")
    print(f"Output files: <question>/{out_key}.txt")

    targets = [q for q in questions
               if not filter_questions
               or int(q["dir"].name[1:].split("-")[0]) in filter_questions]
    failures = []
    for i, q_info in enumerate(targets, 1):
        q_name = q_info["dir"].name
        output_file = q_info["dir"] / f"{out_key}.txt"
        print(f"\n  [{i}/{len(targets)}] {q_name} ({', '.join(q_info['creative_ids'])})")
        try:
            result = run_reasoner(reasoner, q_info, gemini_client, openai_client,
                                  anthropic_client, labels)
            output_file.write_text(result)
            print(f"    Saved to {output_file}")
        except Exception as e:
            print(f"    FAILED: {e}")
            failures.append((q_name, str(e)))
            output_file.write_text(f"ERROR: {e}")

    print(f"\n{'=' * 60}")
    print(f"Completed: {len(targets) - len(failures)}/{len(targets)} successful")
    if failures:
        print(f"Failures ({len(failures)}):")
        for q, err in failures:
            print(f"  - {q}: {err}")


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
    label_source = None
    reasoner = "claude"

    args = sys.argv[1:]
    i = 0
    rest = []
    while i < len(args):
        a = args[i]
        if a.startswith("--questions="):
            filter_questions = {int(x) for x in a.split("=", 1)[1].split(",")}
        elif a == "--questions" and i + 1 < len(args):
            filter_questions = {int(x) for x in args[i + 1].split(",")}; i += 1
        elif a.startswith("--label-source="):
            label_source = a.split("=", 1)[1]
        elif a == "--label-source" and i + 1 < len(args):
            label_source = args[i + 1]; i += 1
        elif a.startswith("--reasoner="):
            reasoner = a.split("=", 1)[1]
        elif a == "--reasoner" and i + 1 < len(args):
            reasoner = args[i + 1]; i += 1
        else:
            rest.append(a)
        i += 1
    if rest:
        filter_keys = set(rest)

    gemini_client, openai_client, anthropic_client = setup_clients()
    questions = discover_questions(project_root)

    # Label-source comparison mode: run ONE reasoner over ONE label source
    # (e.g. Boa vs Dola-Seed labels through Claude, held constant).
    if label_source:
        if reasoner not in REASONERS:
            raise SystemExit(f"--reasoner must be one of: {', '.join(REASONERS)}")
        run_comparison(project_root, label_source, reasoner, filter_questions,
                       gemini_client, openai_client, anthropic_client, questions)
        return

    # Original v0.1 behavior: Gemini labels through the 4 competitor pipelines.
    gemini_labels = load_labels(project_root)
    file_cache = GeminiFileCache(gemini_client)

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

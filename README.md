# MG-VAU v0.2

**Mobile Gaming Video Ads Understanding Benchmark**

A benchmark for evaluating how well AI systems understand mobile game video advertisements — from describing what happens in an ad to extracting creative strategy insights that inform real production decisions.

## Overview

Creative strategists in mobile gaming analyze video ads daily: identifying hooks, comparing ad variations, extracting emotional strategies, and spotting cultural references. MG-VAU tests whether AI systems can perform these tasks at the level required for production creative workflows.

**v0.2** expands the benchmark from v0.1's 13 tasks and 65 criteria to **22 evaluation tasks** across **15 question types**, scored against **110 binary criteria** designed by experienced creative strategists. This round runs a head-to-head between two systems: [Boa](https://www.reforgedlabs.com/) (Reforged's purpose-built video understanding system) and **Dola-Seed** (ByteDance Seed 2.0 Lite), a multimodal model under evaluation for the Reforged Labs creative-analysis use case. Both systems received the same questions and were scored against identical criteria.

> **What's new in v0.2**
> - Five new question types (Q11–Q15): creative format & tactics, visual style, character portrayal, story structure, and character motivation — several run across two separate ads.
> - 9 new video ads, bringing the total to 22 evaluation tasks (110 criteria).
> - A new Boa-vs-Dola-Seed head-to-head, replacing v0.1's five-system comparison.
> - An interactive [`scoring-app.html`](scoring-app.html) for side-by-side scoring and video playback.
> - Tooling to regenerate Dola-Seed labels and rebuild the scoring workbook/app.

## What's included

| Component | Description |
|-----------|-------------|
| **22 video ads** | Real mobile game ads ([download from Google Drive](#video-ads)) |
| **22 evaluation tasks** | Questions spanning description, comparison, strategy, cultural, and structural analysis |
| **110 evaluation criteria** | Binary pass/fail criteria with specific evaluator questions |
| **Structured labels** | Boa-generated and Dola-Seed-generated labels for all videos (plus v0.1 Gemini labels) |
| **Model outputs** | Full text responses from both systems on all 22 tasks |
| **Human evaluation scores** | Completed scoring in the v0.2 evaluation workbook |
| **Scoring app** | Self-contained HTML app for side-by-side scoring and video review |
| **Benchmark report** | Full HTML report with results, charts, and analysis |

## Video ads

The benchmark uses 22 video ads from mobile games. Videos are hosted separately due to file size.

**Download:** [Google Drive](https://drive.google.com/drive/folders/1qJAJDj0qliIilzjl77uCWR7rKD2PVJnH?usp=sharing)

### v0.1 videos (Q1–Q10)

| Video | Game |
|-------|------|
| `gardenscapes-1.mp4` | Gardenscapes |
| `happy-color-1.mp4` | Happy Color |
| `kingshot-1.mp4` | Kingshot |
| `match-factory-1.mp4` | Match Factory |
| `monopoly-go-1.mp4` | Monopoly GO! |
| `monopoly-go-2.mp4` | Monopoly GO! |
| `monopoly-go-3.mp4` | Monopoly GO! |
| `rise-of-kingdoms-1.mp4` | Rise of Kingdoms |
| `royal-match-1.mp4` | Royal Match |
| `toon-blast-1.mp4` | Toon Blast |
| `whiteout-survival-1.mp4` | Whiteout Survival |
| `whiteout-survival-2.mp4` | Whiteout Survival |
| `wildlife_tennis_clash.mp4` | Tennis Clash |

### v0.2 videos (Q11–Q15)

| Video | Game |
|-------|------|
| `raid-shadow-legends-1.mp4` | Raid: Shadow Legends |
| `call-of-duty-mobile-1.mp4` | Call of Duty: Mobile |
| `quick-hit-slots-1.mp4` | Quick Hit Slots |
| `legendary-turvold-1.mp4` | Legendary: Turvold |
| `merge-mansion-1.mp4` | Merge Mansion |
| `roblox-1.mp4` | Roblox |
| `last-war-1.mp4` | Last War: Survival |
| `merge-dragons-1.mp4` | Merge Dragons |
| `raid-shadow-legends-2.mp4` | Raid: Shadow Legends |

After downloading, place each `.mp4` file in its respective `questions/q*/` folder. See [`questions/videos.md`](questions/videos.md) for the full video-to-folder mapping.

## Evaluation tasks

Tasks from v0.1 are organized into five capability categories. v0.2 adds five new question types (Q11–Q15), each scored **per video** — every video is its own task folder, answered and scored independently.

### v0.1 tasks (Q1–Q10)

| Category | Task | Question | Videos |
|----------|------|----------|--------|
| **Video Description** | Q1.1 | Describe exactly what is happening in this video | gardenscapes-1 |
| | Q1.2 | Describe exactly what is happening in this video | royal-match-1 |
| | Q1.3 | Describe exactly what is happening in this video | toon-blast-1 |
| | Q1.4 | Describe exactly what is happening in this video | wildlife_tennis_clash |
| **Multi-Ad Analysis** | Q2 | What type of gameplay moment performs best in hooks in Strategy game genre? | rise-of-kingdoms-1, whiteout-survival-1, whiteout-survival-2 |
| | Q3 | How long is gameplay displayed among these ads? | happy-color-1, match-factory-1, royal-match-1 |
| | Q4 | What are the common emotions targeted across these ads? | happy-color-1, match-factory-1, royal-match-1 |
| **Comparative Analysis** | Q5 | Compare the key differences in these 2 videos | whiteout-survival-1, whiteout-survival-2 |
| | Q6 | Compare the differences between these 2 ad variations | monopoly-go-1, monopoly-go-2 |
| **Strategic Understanding** | Q7 | What is the creative strategy in this video? | toon-blast-1 |
| | Q8 | What are shared in concept, hook, emotional theme, gameplay theme across these 2 videos? | whiteout-survival-1, whiteout-survival-2 |
| **Cultural & Motivational** | Q9 | What prominent pop culture references are used in each ad? | kingshot-1, monopoly-go-3 |
| | Q10 | How is player motivation demonstrated in this ad? | monopoly-go-3 |

### v0.2 tasks (Q11–Q15)

| Task | Question | Video |
|------|----------|-------|
| Q11.1 | How are creative format and tactics utilized in this ad? | raid-shadow-legends-1 |
| Q11.2 | How are creative format and tactics utilized in this ad? | call-of-duty-mobile-1 |
| Q12.1 | How would you describe the visual style of this ad? | quick-hit-slots-1 |
| Q12.2 | How would you describe the visual style of this ad? | legendary-turvold-1 |
| Q13 | How are the main characters or subjects visually portrayed in this ad? | merge-mansion-1 |
| Q14.1 | How is the story of this ad structured from the beginning to the end? | roblox-1 |
| Q14.2 | How is the story of this ad structured from the beginning to the end? | last-war-1 |
| Q15.1 | How is the main motivation of the central character shown in this ad? | merge-dragons-1 |
| Q15.2 | How is the main motivation of the central character shown in this ad? | raid-shadow-legends-2 |

Each task is scored against **5 binary criteria** (110 total). Criteria test accuracy, completeness, evidence grounding, strategic depth, and comparative reasoning. The full v0.1 criteria are in [`evaluation/Benchmark evaluation sheet.xlsx`](evaluation/Benchmark%20evaluation%20sheet.xlsx), the v0.2 criteria and ground-truth references are in [`evaluation/v0.2-criteria-and-ground-truth.md`](evaluation/v0.2-criteria-and-ground-truth.md), and the completed v0.2 scoring is in [`evaluation/Benchmark evaluation sheet v0.2 (Boa vs Dola-Seed).xlsx`](evaluation/Benchmark%20evaluation%20sheet%20v0.2%20%28Boa%20vs%20Dola-Seed%29.xlsx).

## Systems evaluated

| # | System | Description |
|---|--------|-------------|
| 1 | **Boa** | Reforged's purpose-built video understanding system for ad creatives. Processes video through a proprietary pipeline optimized for creative strategy analysis. |
| 2 | **Dola-Seed** | ByteDance Seed 2.0 Lite, a multimodal model under evaluation for the Reforged Labs creative-analysis use case. |

Each system extracts structured labels from the raw video; those labels are then reasoned over by **Claude Opus 4.6** to produce the final answer for each task. This mirrors the approach most teams attempt when building video understanding in-house: use a multimodal model to extract structured information from video, then use a strong reasoning model to analyze it. Holding the reasoning layer constant isolates the quality of each system's video understanding.

> v0.1 evaluated five systems (Boa, Gemini 3.1 Pro multimodal, Gemini 3.1 Pro label-based, GPT-5.4 label-based, and Claude Opus 4.6 label-based). Those results are preserved in [`benchmark_report.html`](benchmark_report.html).

## Results

### Overall scores

| System | Score | Criteria Passed |
|--------|-------|-----------------|
| **Boa** | **99.1%** | 109 / 110 |
| Dola-Seed | 80.9% | 89 / 110 |

Boa passed 109 of 110 criteria; Dola-Seed passed 89 of 110 — an 18-point gap. The two systems were closely matched on comparative and structural tasks, where both frequently scored full marks. The gap was concentrated in a few areas: identifying the hook in the opening seconds, reading emotional content, and describing how characters are portrayed.

### Full results by task

| Task | Boa | Dola-Seed |
|------|-----|-----------|
| Q1.1 – Describe video (ad 1) | 5/5 | 4/5 |
| Q1.2 – Describe video (ad 2) | 5/5 | 4/5 |
| Q1.3 – Describe video (ad 3) | 5/5 | 4/5 |
| Q1.4 – Describe video (ad 4) | 5/5 | 4/5 |
| Q2 – Best gameplay moment in hooks | 4/5 | 4/5 |
| Q3 – Duration patterns in gameplay | 5/5 | 3/5 |
| Q4 – Common emotions targeted | 5/5 | 3/5 |
| Q5 – Compare key differences | 5/5 | 5/5 |
| Q6 – Compare ad variances | 5/5 | 5/5 |
| Q7 – Creative strategy | 5/5 | 4/5 |
| Q8 – Shared concepts across videos | 5/5 | 4/5 |
| Q9 – Pop culture references | 5/5 | 4/5 |
| Q10 – Player motivation | 5/5 | 4/5 |
| Q11.1 – Creative format & tactics (ad 1) | 5/5 | 4/5 |
| Q11.2 – Creative format & tactics (ad 2) | 5/5 | 3/5 |
| Q12.1 – Visual style (ad 1) | 5/5 | 5/5 |
| Q12.2 – Visual style (ad 2) | 5/5 | 5/5 |
| Q13 – Character portrayal | 5/5 | 2/5 |
| Q14.1 – Story structure (ad 1) | 5/5 | 5/5 |
| Q14.2 – Story structure (ad 2) | 5/5 | 4/5 |
| Q15.1 – Character motivation (ad 1) | 5/5 | 5/5 |
| Q15.2 – Character motivation (ad 2) | 5/5 | 4/5 |
| **Total** | **109/110** | **89/110** |

For the full interactive report with charts and detailed analysis, open [`benchmark_report_v0.2.html`](benchmark_report_v0.2.html). The v0.1 report is preserved at [`benchmark_report.html`](benchmark_report.html). See also our [blog post](https://reforgedlabs.com/blog/boa-benchmark-video-understanding-creative-strategy).

## Methodology

### Question and criteria design

- **Designed by**: A small team of creative strategists with production experience in mobile game ad analysis
- **Categories defined upfront**: Capability categories were established before any benchmark runs
- **5 criteria per task**: Each criterion has a specific evaluator question (e.g., "Did the system correctly identify what happens in the first 1–3 seconds?") with a binary pass/fail answer
- **Per-video scoring (Q11–Q15)**: The five new question types are scored per video — each video is its own task folder, answered and scored independently, with ground-truth reference answers provided where available

### Evaluation process

- **Human scoring** against all 110 criteria for both systems (v0.2 results reflect Reviewer 1's scoring; the scoring app supports two reviewers)
- **Blind scoring**: Each system's output was scored independently
- **Interactive scoring app**: [`scoring-app.html`](scoring-app.html) presents the two answers side by side with per-criterion toggles, auto-tallies scores, plays the task videos, and exports JSON/CSV

### Model configuration

- **Single run** per system per task (no cherry-picking or averaging across multiple generations)
- **Default temperature** settings for all models
- **Same questions and evaluation criteria** applied identically to both systems
- **Shared reasoning layer**: Both systems' labels are reasoned over by the same model (Claude Opus 4.6) to isolate video-understanding quality

### Criteria types

Criteria were designed to capture the skills a creative strategist uses daily:

- **Accuracy** — correctly identifying hooks, gameplay mechanics, event sequences, and creative elements
- **Completeness / Coverage** — covering all ads, all major elements, and the full duration of each video
- **Evidence grounding / Reference** — referencing specific scenes, moments, or timestamps to support claims
- **Strategic depth** — identifying emotional strategies, narrative structures, player motivations, and cultural references
- **Comparative reasoning** — analyzing similarities and differences across multiple ad creatives

## Reproducing results

Boa results are pre-computed from its proprietary system. You can regenerate the Dola-Seed labels and the downstream answers, and rebuild the scoring workbook and app.

### Prerequisites

- Python 3.13+
- API keys as needed: `ARK_API_KEY` (Dola-Seed / ByteDance ModelArk), `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`
- Video files downloaded and placed in `questions/q*/` folders

### Setup

```bash
cd scripts/
pip install -r requirements.txt
```

Create a `.env` file in the `scripts/` directory (it is gitignored):

```
ARK_API_KEY=your-key
GEMINI_API_KEY=your-key
OPENAI_API_KEY=your-key
ANTHROPIC_API_KEY=your-key
```

### Scripts

| Script | Purpose |
|--------|---------|
| `run_benchmarks.py` | Run the label-based competitor benchmarks (v0.1) |
| `generate_gemini_labels.py` | Generate Gemini structured labels from videos (v0.1) |
| `generate_dolaseed_labels.py` | Generate Dola-Seed (ByteDance Seed 2.0 Lite) structured labels from videos |
| `transform_boa_labels.py` | Transform the Forge platform label export into the MG-VAU label schema |
| `build_scoring_sheet.py` | Build the v0.2 Boa-vs-Dola-Seed scoring workbook |
| `build_rating_app.py` | Build the self-contained `scoring-app.html` rating app |

### Run

```bash
# Generate Dola-Seed labels from the downloaded videos
python generate_dolaseed_labels.py

# Rebuild the scoring workbook and the interactive scoring app
python build_scoring_sheet.py
python build_rating_app.py

# Re-run v0.1 competitor benchmarks
python run_benchmarks.py
python run_benchmarks.py --questions=1,3
python run_benchmarks.py gemini-multimodal gemini-labels-claude
```

Available v0.1 benchmark keys: `gemini-multimodal`, `gemini-labels-gemini`, `gemini-labels-gpt`, `gemini-labels-claude`

## Label schema

Each video ad has structured labels with 10 sections:

| Section | Key fields |
|---------|------------|
| **hook** | tactics, description, emotion tags, time offsets, psychological tactics |
| **audio** | mood, impact, style tags, genre |
| **content** | concept tags, scene breakdown, persuasion tactics, narrative, player motivation |
| **visuals** | colors, objects, aesthetic, characters, camera notes |
| **emotions** | tone of voice, emotional arc, overarching tone |
| **end_card** | CTA buttons, overlay text, branding elements |
| **gameplay** | duration, core gameplay notes, moment types |
| **ad_format** | format categories, structure description, ad type |
| **chapterization** | array of chapters with time offsets and descriptions |
| **creative_url** | reference URL |

Label data:
- [`labels/boa-labels.json`](labels/boa-labels.json) — Boa-generated structured labels
- [`labels/dolaseed-labels.json`](labels/dolaseed-labels.json) — Dola-Seed-generated structured labels
- [`labels/gemini-labels.json`](labels/gemini-labels.json) — Gemini-generated structured labels (v0.1)

The benchmark scripts match videos to labels using the filename stem (e.g., `royal-match-1.mp4` matches `"creative_group_id": "royal-match-1"` in the label JSON files).

## Repository structure

```
mg-vau/
├── README.md                          # This file
├── benchmark_report_v0.2.html         # v0.2 interactive HTML report (Boa vs Dola-Seed)
├── benchmark_report.html              # v0.1 interactive HTML report (5 systems)
├── scoring-app.html                   # Interactive side-by-side scoring app
├── LICENSE
├── results/
│   └── Benchmark Results.xlsx         # v0.1 final human evaluation scores
├── evaluation/
│   ├── Benchmark evaluation sheet.xlsx                       # v0.1 criteria & scoring template
│   ├── Benchmark evaluation sheet v0.2 (Boa vs Dola-Seed).xlsx # v0.2 criteria & completed scoring
│   └── v0.2-criteria-and-ground-truth.md                    # v0.2 criteria + ground-truth references
├── labels/
│   ├── boa-labels.json                # Boa-generated structured labels
│   ├── dolaseed-labels.json           # Dola-Seed-generated structured labels
│   └── gemini-labels.json             # Gemini-generated structured labels (v0.1)
├── questions/
│   ├── videos.md                      # Video download link and placement instructions
│   ├── q1-1/ ... q10/                 # v0.1 question folders
│   ├── q11-1/ ... q15-2/              # v0.2 question folders, each containing:
│   │   ├── question.txt               #   The evaluation question
│   │   ├── boa-labels-claude.txt      #   Boa labels → Claude response
│   │   └── dolaseed-labels-claude.txt #   Dola-Seed labels → Claude response
└── scripts/
    ├── run_benchmarks.py              # Reproduce v0.1 competitor benchmarks
    ├── generate_gemini_labels.py      # Generate Gemini labels from videos
    ├── generate_dolaseed_labels.py    # Generate Dola-Seed labels from videos
    ├── transform_boa_labels.py        # Transform Forge label export into MG-VAU schema
    ├── build_scoring_sheet.py         # Build the v0.2 scoring workbook
    ├── build_rating_app.py            # Build the scoring-app.html rating app
    └── requirements.txt               # Python dependencies
```

## Citation

If you use MG-VAU in your research or work, please cite:

```
MG-VAU v0.2: Mobile Gaming Video Ads Understanding Benchmark
Reforged, 2026
https://github.com/Reforged-Labs/mg-vau
```

## License

This dataset is released under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. See [LICENSE](LICENSE) for details.

Video ads are property of their respective game publishers and are included for research and evaluation purposes.
</content>
</invoke>

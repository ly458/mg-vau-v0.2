# MG-VAU v0.1

**Mobile Gaming Video Ads Understanding Benchmark**

A benchmark for evaluating how well AI systems understand mobile game video advertisements — from describing what happens in an ad to extracting creative strategy insights that inform real production decisions.

## Overview

Creative strategists in mobile gaming analyze video ads daily: identifying hooks, comparing ad variations, extracting emotional strategies, and spotting cultural references. MG-VAU tests whether AI systems can perform these tasks at the level required for production creative workflows.

The benchmark includes **13 evaluation tasks** across **10 question types**, scored against **65 binary criteria** designed by experienced creative strategists. Five systems were evaluated, including [Boa](https://www.reforgedlabs.com/) (Reforged's purpose-built video understanding system) and four configurations using leading foundation models.

## What's included

| Component | Description |
|-----------|-------------|
| **13 video ads** | Real mobile game ads from 8 titles ([download from Google Drive](#video-ads)) |
| **13 evaluation tasks** | Questions spanning description, comparison, strategy, and cultural analysis |
| **65 evaluation criteria** | Binary pass/fail criteria with specific evaluator questions |
| **Structured labels** | Boa-generated and Gemini-generated labels for all 13 videos |
| **Model outputs** | Full text responses from all 5 systems on all 13 tasks |
| **Human evaluation scores** | Completed scoring from 2 independent evaluators with consensus |
| **Benchmark report** | Full HTML report with results, charts, and analysis |

## Video ads

The benchmark uses 13 video ads from 8 mobile games. Videos are hosted separately due to file size.

**Download:** [Google Drive](https://drive.google.com/drive/folders/1qJAJDj0qliIilzjl77uCWR7rKD2PVJnH?usp=sharing)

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

After downloading, place the `.mp4` files in their respective `questions/q*/` folders. See [`questions/videos.md`](questions/videos.md) for the full mapping.

## Evaluation tasks

Tasks are organized into five capability categories, defined before any benchmarks were run.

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

Each task is scored against **5 binary criteria** (65 total). Criteria test accuracy, completeness, evidence grounding, strategic depth, and comparative reasoning. The full criteria and evaluator questions are in [`evaluation/Benchmark evaluation sheet.xlsx`](evaluation/Benchmark%20evaluation%20sheet.xlsx).

## Systems evaluated

| # | System | Description |
|---|--------|-------------|
| 1 | **Boa** | Reforged's purpose-built video understanding system for ad creatives. Processes video through a proprietary pipeline optimized for creative strategy analysis. |
| 2 | **Gemini 3.1 Pro (multimodal)** | Raw video files sent directly to Google's Gemini 3.1 Pro — the best-case scenario for a pure multimodal approach. |
| 3 | **Gemini 3.1 Pro (label-based)** | Gemini-generated structured labels fed back into Gemini 3.1 Pro as text context. |
| 4 | **GPT-5.4 (label-based)** | Gemini-generated structured labels fed into OpenAI's GPT-5.4. |
| 5 | **Claude Opus 4.6 (label-based)** | Gemini-generated structured labels fed into Anthropic's Claude Opus 4.6. |

Systems 2–5 represent the approach most teams attempt when building video understanding in-house: use the best available model to extract structured information from video, then use the best available model to reason over it. We used Gemini 3.1 Pro for label extraction since it offers native video input support.

## Results

### Overall scores

| System | Score | Criteria Passed |
|--------|-------|-----------------|
| **Boa** | **98.5%** | 64 / 65 |
| Claude Opus 4.6 | 76.9% | 50 / 65 |
| Gemini 3.1 Pro | 72.3% | 47 / 65 |
| GPT-5.4 | 72.3% | 47 / 65 |
| Gemini 3.1 Pro (multimodal) | 46.2% | 30 / 65 |

### Performance by category

| Category | Boa | Claude 4.6 | Gemini 3.1 Pro | GPT-5.4 | Gemini Multimodal |
|----------|-----|------------|----------------|---------|-------------------|
| Video Description (20) | 100% | 55% | 55% | 55% | 45% |
| Multi-Ad Analysis (15) | 93% | 87% | 87% | 87% | 67% |
| Comparative Analysis (10) | 100% | 90% | 90% | 80% | 60% |
| Strategic Understanding (10) | 100% | 70% | 60% | 60% | 40% |
| Cultural & Motivational (10) | 100% | 100% | 80% | 90% | 10% |

### Full results by task

| Task | Boa | Gemini Multi. | Gemini 3.1 Pro | GPT-5.4 | Claude 4.6 |
|------|-----|---------------|----------------|---------|------------|
| Q1.1 – Describe video (ad 1) | 5/5 | 2/5 | 3/5 | 3/5 | 3/5 |
| Q1.2 – Describe video (ad 2) | 5/5 | 1/5 | 2/5 | 2/5 | 2/5 |
| Q1.3 – Describe video (ad 3) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Q1.4 – Describe video (ad 4) | 5/5 | 1/5 | 1/5 | 1/5 | 1/5 |
| Q2 – Best gameplay moment in hooks | 5/5 | 2/5 | 4/5 | 5/5 | 5/5 |
| Q3 – Duration patterns in gameplay | 5/5 | 4/5 | 5/5 | 4/5 | 4/5 |
| Q4 – Common emotions targeted | 4/5 | 4/5 | 4/5 | 4/5 | 4/5 |
| Q5 – Compare key differences | 5/5 | 4/5 | 5/5 | 5/5 | 5/5 |
| Q6 – Compare ad variances | 5/5 | 2/5 | 4/5 | 3/5 | 4/5 |
| Q7 – Creative strategy | 5/5 | 2/5 | 3/5 | 3/5 | 3/5 |
| Q8 – Shared concepts across videos | 5/5 | 2/5 | 3/5 | 3/5 | 4/5 |
| Q9 – Pop culture references | 5/5 | 1/5 | 4/5 | 4/5 | 5/5 |
| Q10 – Player motivation | 5/5 | 0/5 | 4/5 | 5/5 | 5/5 |
| **Total** | **64/65** | **30/65** | **47/65** | **47/65** | **50/65** |

For the full interactive report with charts and detailed analysis, open [`benchmark_report.html`](benchmark_report.html) or go to our [blog post](https://reforgedlabs.com/blog/boa-benchmark-video-understanding-creative-strategy).

## Methodology

### Question and criteria design

- **Designed by**: A small team of creative strategists with production experience in mobile game ad analysis
- **Categories defined upfront**: The five capability categories were established before any benchmark runs
- **5 criteria per task**: Each criterion has a specific evaluator question (e.g., "Did the system correctly identify what happens in the first 1–3 seconds?") with a binary pass/fail answer

### Evaluation process

- **2 independent evaluators** scored all 65 criteria across all 5 systems
- **Consensus process**: Disagreements were resolved through discussion between the two evaluators
- **Blind scoring**: Each system's output was scored independently, without knowledge of other systems' responses

### Model configuration

- **Single run** per system per task (no cherry-picking or averaging across multiple generations)
- **Default temperature** settings for all models
- **Same questions and evaluation criteria** applied identically to all 5 systems

### Criteria types

Criteria were designed to capture the skills a creative strategist uses daily:

- **Accuracy** — correctly identifying hooks, gameplay mechanics, event sequences, and creative elements
- **Completeness** — covering all ads, all major elements, and the full duration of each video
- **Evidence grounding** — referencing specific scenes, moments, or timestamps to support claims
- **Strategic depth** — identifying emotional strategies, narrative structures, player motivations, and cultural references
- **Comparative reasoning** — analyzing similarities and differences across multiple ad creatives

## Reproducing competitor results

You can re-run the 4 competitor benchmarks (Boa results are pre-computed from its proprietary system).

### Prerequisites

- Python 3.13+
- API keys: `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`
- Video files downloaded and placed in `questions/q*/` folders

### Setup

```bash
cd scripts/
pip install -r requirements.txt
```

Create a `.env` file in the `scripts/` directory:

```
GEMINI_API_KEY=your-key
OPENAI_API_KEY=your-key
ANTHROPIC_API_KEY=your-key
```

### Run

```bash
# Run all competitor benchmarks
python run_benchmarks.py

# Filter by question
python run_benchmarks.py --questions=1,3

# Run specific benchmarks
python run_benchmarks.py gemini-multimodal gemini-labels-claude
```

Available benchmark keys: `gemini-multimodal`, `gemini-labels-gemini`, `gemini-labels-gpt`, `gemini-labels-claude`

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

Full label data is in [`labels/boa-labels.json`](labels/boa-labels.json) (Boa-generated) and [`labels/gemini-labels.json`](labels/gemini-labels.json) (Gemini-generated).

## Repository structure

```
mg-vau/
├── README.md                          # This file
├── benchmark_report.html              # Full interactive HTML report
├── LICENSE
├── results/
│   └── Benchmark Results.xlsx         # Final human evaluation scores
├── evaluation/
│   └── Benchmark evaluation sheet.xlsx # Criteria definitions and scoring template
├── labels/
│   ├── boa-labels.json                # Boa-generated structured labels (13 videos)
│   └── gemini-labels.json             # Gemini-generated structured labels (13 videos)
├── questions/
│   ├── videos.md                      # Video download link and placement instructions
│   ├── q1-1/ ... q10/                 # 13 question folders, each containing:
│   │   ├── question.txt               #   The evaluation question
│   │   ├── boa.txt                    #   Boa's response
│   │   ├── gemini-multimodal.txt      #   Gemini (raw video) response
│   │   ├── gemini-labels-gemini.txt   #   Gemini (label-based) response
│   │   ├── gemini-labels-gpt.txt      #   GPT-5.4 (label-based) response
│   │   └── gemini-labels-claude.txt   #   Claude Opus 4.6 (label-based) response
└── scripts/
    ├── run_benchmarks.py              # Reproduce competitor benchmarks
    ├── generate_gemini_labels.py      # Generate Gemini labels from videos
    └── requirements.txt               # Python dependencies
```

## Citation

If you use MG-VAU in your research or work, please cite:

```
MG-VAU v0.1: Mobile Gaming Video Ads Understanding Benchmark
Reforged, April 2026
https://github.com/reforged/mg-vau
```

## License

This dataset is released under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. See [LICENSE](LICENSE) for details.

Video ads are property of their respective game publishers and are included for research and evaluation purposes.

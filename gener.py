#!/usr/bin/env python3
"""
generate_lectures.py

Generates markdown files (one per lecture) using the provided template.
Lectures are scheduled on Sundays and Tuesdays starting from 2025-09-23
(or the next allowed weekday if the start date isn't Sun/Tue).

Usage:
    # preview (no files written)
    python3 generate_lectures.py --dry-run

    # actually write files into ./lectures/
    python3 generate_lectures.py --write

    # overwrite any existing files
    python3 generate_lectures.py --write --overwrite

    # change start date or output directory:
    python3 generate_lectures.py --start 2025-09-23 --out-dir ./_lectures --write
"""
from datetime import date, timedelta, datetime
from pathlib import Path
import argparse
import re
import sys

LECTURES = [
    "Introduction",
    "Multi-Layer Networks",
    "Multi-Layer Networks & Back-Propagation",
    "Training Neural Networks Optimization",
    "Training Neural Networks Generalization",
    "Training Neural Networks Batch Normalization",
    "Training Neural Networks Practical Issues",
    "CNNs",
    "CNN Case Studies",
    "CNN Vision Applications",
    "RNN 1 - Basics of RNNs: Sequence Data and Recurrent Connections",
    "RNN 2 - LSTM & GRU",
    "Attention & Transformer 1",
    "Transformer 2",
    "Introduction to Autoencoders and VAEs",
    "Generative Adversarial Networks (GANs) : Theory and Basics",
    "Diffusion Models and Emerging Generative Techniques",
    "Self-Supervised Learning",
    "Introduction to Graphs and their Representations",
    "Basics of Graph Neural Networks (GNNs)",
    "Graph Convolutional Networks (GCNs)",
    "Graph Attention Networks (GATs) and Applcations",
    "Basics of Reinforcement Learning",
    "Deep Q-Networks (DQN) and Policy Gradient Methods",
    "Applications of Reinforcement Learning",
    "Neural Architecture Search",
    "Model Compression and Quantization Techniques",
    "Explainability and Interpretability in Deep Learning",
    "Adversarial Robustness",
]

ALLOWED_WEEKDAYS = {1, 6}  # weekday(): Monday=0 -> Tuesday=1, Sunday=6

TEMPLATE = """---
type: lecture
date: {date}
title: "{title}"

# optional
# please use /static_files/notes directory to store notes
# thumbnail: /static_files/presentations/lec{num}/{thumb}

# optional
# tldr: ""

# optional
# set it to true if you dont want this lecture to appear in the updates section
hide_from_announcments: true

# optional
links:
    # - url: /static_files/slides/S00.pdf
      # name: slides
---
<!-- Other additional contents using markdown -->
<!-- **Suggested Readings:** -->
"""

def slugify(text: str) -> str:
    """Return a compact filename-safe slug (lowercase, hyphens, no punctuation)."""
    s = text.strip()
    # remove characters that are not word/space/hyphen
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s_]+", "-", s)
    return s.strip("-").lower()

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2025-09-21",
                   help="Start date for lecture 1 in YYYY-MM-DD (default: 2025-09-23)")
    p.add_argument("--out-dir", default="lectures",
                   help="Directory to write markdown files (default: ./lectures)")
    p.add_argument("--dry-run", action="store_true", dest="dry",
                   help="Only print what would be done; do not write files")
    p.add_argument("--write", action="store_true", dest="write",
                   help="Write files (opposite of --dry-run). Prefer using --dry-run first.")
    p.add_argument("--overwrite", action="store_true",
                   help="Overwrite existing files if present")
    return p.parse_args()

def next_allowed_after(d: date) -> date:
    """Return the next date strictly after d that falls on allowed weekdays."""
    nd = d + timedelta(days=1)
    while nd.weekday() not in ALLOWED_WEEKDAYS:
        nd += timedelta(days=1)
    return nd

def ensure_start_on_allowed(d: date) -> date:
    """If start date is not allowed, advance forward until it is."""
    nd = d
    while nd.weekday() not in ALLOWED_WEEKDAYS:
        nd += timedelta(days=1)
    return nd

def main():
    args = parse_args()
    try:
        start_date = datetime.strptime(args.start, "%Y-%m-%d").date()
    except ValueError:
        print("Error: start date must be YYYY-MM-DD", file=sys.stderr)
        sys.exit(2)

    start_date = ensure_start_on_allowed(start_date)
    out_dir = Path(args.out_dir)
    if args.write:
        out_dir.mkdir(parents=True, exist_ok=True)

    current = start_date
    created = []
    for idx, title in enumerate(LECTURES, start=1):
        d = current
        num = f"{idx:02d}"
        slug = slugify(title)
        thumb = f"{slug[:60]}.png"
        filename = f"{num}-{slug}.md"
        path = out_dir / filename

        content = TEMPLATE.format(date=d.isoformat(), title=title.replace('"', '\\"'),
                                  num=num, slug=slug, thumb=thumb)

        created.append((path, d, content))

        # advance to next allowed date (strictly after current)
        current = next_allowed_after(current)

    # print / dry-run or write
    print("Planned lecture files:")
    for p, d, _ in created:
        print(f"  {d.isoformat()}  ->  {p}")

    if args.dry or (not args.write):
        print("\nDRY RUN: No files were written. Use --write to create files.")
        return

    # write files
    for p, d, content in created:
        if p.exists() and not args.overwrite:
            print(f"Skipped (exists): {p}")
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        print(f"Wrote: {p}")

if __name__ == "__main__":
    main()

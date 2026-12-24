# presentations

Public presentations for conferences.

## How to build locally

The root `Makefile` builds decks in presentation folders containing a `Makefile`,
both at the repository root and inside year folders. Speaker notes are excluded.

```bash
make        # builds HTML and PDF outputs for all presentations
make clean  # removes generated HTML and PDF files
make list   # lists the Markdown decks used by the build and deployment
```

You can still run `make` inside an individual presentation directory to work on a single deck; each folder uses the shared `presentation.mk` rules.
Both build paths use `.marprc.yml`, which enables the local SVG diagrams needed
for PDF export. Marp CLI and a supported browser must be installed.

## Open Source Summit Japan 2026

`OSSJ_2026/` contains **Beyond Pass/Fail: Kernel Testing for Developers,
Applications, AI**, with speaker notes, Mermaid diagrams and a CIP selftest
report example. Build it with `make -C OSSJ_2026`.

The Markdown comments contain the speaker notes. A separate copy and build
instructions are in `OSSJ_2026/notes/`. The report is available in Markdown and
HTML under `OSSJ_2026/examples/` and is published alongside the slides.

The [two-slide Japanese summary](OSSJ_2026_Summary_JA/) builds separately
with `make -C OSSJ_2026_Summary_JA`. PDF export needs a Japanese font
such as Noto Sans CJK JP.

## LPC 2026

`LPC_2026_MC/` contains the kci-dev presentation for the Kernel Testing &
Dependability MC, with speaker notes and Python plugin examples.
Build it with `make -C LPC_2026_MC`.
The Markdown comments contain the speaker notes. References and captured
example results are in `LPC_2026_MC/notes/`.

## 2025 archive

The published site's main page links to `2025/`, which lists the archived
presentations with HTML and PDF links.

- `2025/OSSJ_2025/`
- `2025/LPC_2025_TALK/`
- `2025/LPC_2025_MC/`

For example, run `make -C 2025/OSSJ_2025` to build the OSS Japan deck.

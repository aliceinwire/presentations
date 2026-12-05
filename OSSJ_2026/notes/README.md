# Open Source Summit Japan 2026

**Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI**

Arisu Tachibana, 7 December 2026.

The deck contains 30 main slides and 15 backup slides. The suggested timings
allow approximately 35 minutes for the talk and 5 minutes for questions.
Speaker notes and source links appear in the Marp comments and
[SPEAKER_NOTES.md](SPEAKER_NOTES.md).

## Build

With Marp CLI and a supported browser installed, run from the repository root:

```sh
make -C OSSJ_2026
```

The root `make` also discovers this deck. HTML and PDF exports use the shared
Marp configuration and the theme in `OSSJ_2026/gyaru-2026.css`.
The HTML export uses the accompanying SVG diagrams.

Editable Mermaid sources and rendered SVGs are in `OSSJ_2026/diagrams/`.
After editing a diagram, regenerate its SVG with Mermaid CLI from the
presentation directory:

```sh
for diagram in diagrams/*.mmd; do
  mmdc -i "$diagram" -o "${diagram%.mmd}.svg" \
    -c mermaid-config.json -b transparent
done
```

## Report example

The CIP selftest review is available as [Markdown](../examples/CIP_Selftest_Report.md)
and [HTML](../examples/CIP_Selftest_Report.html). Its evidence was reviewed on
1 December 2026. The report retains the selected revision, recorded statuses,
artifact links, interpretation and collection limits. A 5 December update links
the proposed legacy reporting correction while preserving the historical statuses.

Development status in the talk is dated 5 December 2026. Historical examples
retain their original dates. The presentation distinguishes released features,
merged changes and work still in progress.

The kci-dev source snapshot is `121e45044c50de414b6112bd9ead415e77ba9673`, tagged v0.1.13.
The local setup uses the published release, including the shared reports,
MCP additions and dependency compatibility update.

The b4 integration uses development snapshot `707688002335eae90f47b2c808e71dd55fc2963f`.
The proposed kernelci-core fallback uses `65a7e5b23f78b31e1818f9206dd249478ed7c612`.
Both are development work, separate from the released kci-dev package.

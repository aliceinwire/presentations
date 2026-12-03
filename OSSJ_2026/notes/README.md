# Open Source Summit Japan 2026

**Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI**

Arisu Tachibana, 7 December 2026.

The deck contains 36 main slides and 6 backup slides. The suggested timings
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
artifact links, interpretation and collection limits.

Development status in the talk is dated 3 December 2026. Historical examples
retain their original dates. The presentation distinguishes released features,
merged changes and work still in progress.

The kci-dev source snapshot is `cea26ee4e3b9450178271deb82ac13b42be66667`.
It includes the shared reports and MCP additions from #330 and #332.
The latest published release remains v0.1.12, and the local setup slide pins
the source commit to include these later changes.

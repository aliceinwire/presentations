# Open Source Summit Japan 2026

**Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI**

Arisu Tachibana, 7 December 2026.

The deck contains 50 main slides and 21 backup slides. The suggested timings
allow approximately 66 minutes for the talk, including the compiler, reporting and integration demonstrations,
and 5 minutes for questions.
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

## Opening overview and agenda

Slide 2 summarizes the investigative workflow and the CIP story. Slide 3 lists
the six main topics before the first result is examined on slide 4.

## Suite failures and false PASS results

Slides 8-10 compare CIP `build.kselftest.memfd` with mainline
`build.kselftest.vfio`. Both contain a failed build step. CIP reports PASS,
while mainline preserves FAIL. The mainline sample contains 138 PASS, 3 FAIL
and 7 SKIP records. No false PASS was identified in that sample.

The original vfio report retains exit statuses `2, 0, 0, 0`. The focused
kselftest Makefile comparison shows how native reporting saves each suite's
status while retaining the existing partial-success policy. The source links
pin both kernel revisions and the upstream reporting change. These examples
describe building selftests and do not establish runtime success.

## Connect a compatible AI client

Slide 29 introduces the shared remote MCP endpoint, `https://mcp.kernelci.org/mcp`.
AI tools that support custom remote MCP servers using Streamable HTTP can connect
through their MCP settings. The following examples use ChatGPT as one client.

## Plugin examples and review captures

The CIP memfd investigation remains the main case: reported status, compiler
evidence, report and upstream header fix. After establishing the CIP failure,
slide 7 compares six tree families and shows the same reporting problem in the
selected upstream stable and stable-rc builds. It distinguishes confirmed false
suite-build PASS records from no mismatch found in the inspected samples and an
Android sample with insufficient evidence. Full revisions, record IDs and
artifact links appear in the [tree evidence companion](../examples/Tree_Build_Status.html)
and [JSON observations](../examples/Tree_Build_Status.json).

Slides 26-32 follow one stable-review revision through b4, kci-dev, an HTML
report and a small public Python API integration. The CIP investigation resumes
on slides 35-36 and reaches two independent demonstrations on slides 37-39:
the native compiler rebuild and a replay of the original reporting evidence.

The deck presents KernelCI plugin requests and results for the stable-review
report, a linux-next summary, five ARM64 builds from the same checkout and the
CIP memfd investigation with a findings report. The
[HTML companion](../examples/KernelCI_Plugin_Examples.html) contains the full
revision, linked records, evidence and collection limits. Its edited responses
use tool results retrieved on 6 December 2026.

Keep the `diagrams/`, `images/` and `examples/` directories alongside the HTML
when presenting offline. The PDF includes the same readable example content.
HTML links open the bundled examples; PDF links use the published examples.

The 6 December b4 capture shows results for a user-linked commit. Those results
cover the whole commit and do not establish that the email series introduced
the failures. The plugin submission capture from the same day shows
**Configured**, **In review** and **Not published**. The portal's 19 December
review estimate is not a publication date.

## Report examples

Slide 19 shows a readable excerpt of a real `kci_release_review` report. The
[saved HTML](../examples/release-review/report.html) and
[selected JSON fields](../examples/release-review/report-excerpt.json) preserve
the 15 October 2026 capture, using kci-dev 0.1.11. It compares the same revision
pair and watchdog result IDs as the earlier 5 October comparison. Known-issue
lookup was disabled. Required coverage and pending jobs were not assessed.
The complete JSON is linked at its original online location; the saved excerpt
explicitly identifies omitted items. The report HTML and excerpt work offline.

Slides 20-21 make the transition from the report to a CI check explicit. The
`kci-dev results gate` command keeps the same repository, branch, origin and
two revisions. The 7 December 2026 query found the same watchdog regression
candidate and returned exit status 1 with `incomplete: false`.
The [complete shell example](../examples/gate-release-review.sh) saves the JSON
and preserves the status for CI. Release checks, downstream updates and scheduled
comparisons can use that signal to request review. Coverage and job completion
need separate checks, and later Dashboard queries may return different results.


The CIP selftest review is available as [Markdown](../examples/CIP_Selftest_Report.md)
and [HTML](../examples/CIP_Selftest_Report.html). Its evidence was reviewed on
1 December 2026. The report retains the selected revision, recorded statuses,
artifact links, interpretation and collection limits. A 5 December update links
the proposed legacy reporting correction while preserving the historical statuses.

Relevant KernelCI source changes were checked on 6 December 2026. The b4 capture,
plugin review status, query examples and generic kernelci-core proposal are also
dated 6 December. Slide 42 covers the dashboard changes merged on 4 December: commit
navigation, checkout-window scope and full values on touch. Their upstream merge
status is separate from deployment to the public dashboard.
Historical examples retain their original dates. The presentation distinguishes released features,
merged changes and work still in progress.

The runnable kci-dev examples use `121e45044c50de414b6112bd9ead415e77ba9673`, tagged v0.1.13.
Current main is `51af64a3c52487d4860176bc0bb44c66bb85560a`, which adds the
[gate guide](https://kci.dev/gate/) and refreshed documentation with
[search](https://kci.dev/search/), grouped navigation and mobile controls.
These documentation updates are distinct from the latest runtime release, v0.1.13.
The local setup uses the published release, including the shared reports,
MCP additions and dependency compatibility update.

The b4 integration uses development snapshot `707688002335eae90f47b2c808e71dd55fc2963f`.
The historical kernelci-core log replay uses `65a7e5b23f78b31e1818f9206dd249478ed7c612`.
The closing solution describes the generic collector at
`35a028a7afd020ac96150f69d00012c4f881665f`, which records suite build and installation
outcomes during new builds without supported native reporting. The proposal
checks `KSFT_BUILD_REPORT_VERSION`, not the kernel release number. A supported
native reporter already records both phases and remains authoritative, including
on branches where it has been backported. The collector preserves failures despite partial
artifacts and supports SKIP for successful empty suites. A missing-directory
message alone is insufficient. These remain development proposals, separate
from the released kci-dev package.

## Demonstrations and backup material

The main talk includes the stable-review walkthrough, Python integration,
CIP compiler reproduction, upstream header fix and historical reporting replay.
Slides 47-48 explain the generic kernelci-core proposal and connect the
investigative tools to better result production.
Slide 49 provides the QR link to the code, reports and setup instructions.

Slides 51-69 retain the technical references, command details and implementation
notes for questions. Slides 70-71 contain the optional audience-selected board
demonstration, with approximately 7 minutes for the choice, investigation,
HTML report and explanation. Including it extends the main talk to about
73 minutes before questions.

The [workshop companion](../examples/workshop/index.html) contains setup, code,
three saved board reports, a memfd build demonstration, the reporting replay
and a CI gate example that retains the report and original exit status.
The native compiler reproduction builds only two x86_64 targets with GCC 14; it
does not rerun the original ARM64 job or establish runtime success. The separate
reporting replay uses the original ARM64 artifacts and changes no dashboard data.

The QR points to the companion's GitHub Pages location. Publish this update
through the normal merge and deployment before using the QR at the conference.
The HTML bundle also carries a complete offline copy.

---
marp: true
theme: gyaru-2026
size: 16:9
title: "Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI"
author: Arisu Tachibana
description: "Open Source Summit Japan 2026. KernelCI interfaces, regression semantics, applications and MCP."
lang: en
paginate: true
footer: "Arisu Tachibana / Open Source Summit Japan 2026"
---

<!-- _class: title -->

<!-- _footer: "" -->
<!-- _paginate: false -->

# Beyond Pass/Fail

### Kernel Testing for Developers, Applications, AI

**Arisu Tachibana**

kci-dev creator and project lead\
Gentoo Kernel Project lead\
Cybertrust Japan Co., Ltd.

Open Source Summit Japan 2026\
7 December 2026

<div class="sources"><a href="https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html">Session details</a></div>

<!--
A maintainer opens a test result and sees PASS. What can they safely conclude, and what should they do next? I want to begin with a real CIP build where answering that question requires looking beyond the status field.

I created kci-dev and lead its development. I also lead the Gentoo Kernel Project and contribute to KernelCI infrastructure and CIP testing. The public Python API, comparison reports and MCP integrations make KernelCI evidence available inside the tools developers already use. Today I will follow the questions that evidence needs to answer, then return to the opening build with a report and a concrete next step.

The published session title is “Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI”. Development status is dated 5 December 2026. Recorded examples retain their original collection dates.

Sources:
Session details: https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html
Author and project roles: https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html
-->

---

<!-- _class: table -->

## Did memfd pass?

**CIP v5.10.275-cip80, ARM64, GCC 14**\
Build recorded on 27 November 2026

| Record | Reported status |
| :--- | :--- |
| Kernel build | **PASS** |
| `build.kselftest.memfd` | **PASS** |
| `build.kselftest.sparc64` | **FAIL** |

What would you tell the maintainer about `memfd`?

<div class="sources"><a href="https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af">Kernel build</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930">sparc64 record</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">memfd record</a></div>

<!--
Pause on the memfd row. Ask the audience what the PASS establishes. Someone who notices build.kselftest has already found the first limitation: this record describes building selftest artifacts. It cannot tell us whether the test ran successfully on a board.

Now keep that narrower interpretation in mind. Did the selftest itself finish building? We need the log and the installed artifacts to answer that, and they contain a surprise.

This is the CIP linux-5.10.y-cip branch at bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The parent build is maestro:6b097cc9286e1965eccb32af. The two suite records end in 391a for memfd and 3930 for sparc64. These are historical observations, re-read on 30 November.

Sources:
Kernel build: https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
-->

---

<!-- _class: table -->

## The log shows a failed selftest build

| Evidence | What it establishes |
| :--- | :--- |
| Compiler errors and a failed `memfd_test` target | `memfd_test` failed to compile |
| Scripts installed, but no `memfd_test` binary | Some artifacts survived the failure |
| `Skipping non-existent dir: sparc64` | The installer skipped that directory |

**The kernel built. The memfd PASS hides a build failure.**

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Full selftest build log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact metadata</a></div>

<!--
The log changes our answer. The memfd compiler output reports implicit function declarations and a failed memfd_test target. Installation later says the binary does not exist. The artifact manifest contains scripts and fuse_mnt, but no memfd_test.

That is a false PASS even within the build phase. Some files survived, which is weaker evidence than a successful build of the whole suite. The sparc64 row presents a different problem: its log explicitly records a skipped directory, so the FAIL label does not establish a runtime failure there either.

We can identify failed selftest compilation alongside a successful kernel image. We still cannot infer a runtime kernel regression or name an introducing commit. And memfd is not the only suite affected.

Sources:
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact metadata: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: table -->

## memfd is not alone

Same build: **62 PASS** and **5 FAIL** selftest build records

| Reported | Suites | What the log shows |
| :--- | :--- | :--- |
| PASS | `android`, `arm64`, `bpf`, `core`, `drivers.dma-buf`, `memfd`, `rseq`, `vm` | Failed `make` targets |
| FAIL | `kexec`, `powerpc`, `sparc64`, `x86` | `Skipping non-existent dir` |
| FAIL | `gpio` | No matching log line |

**8 PASS records hide failed targets. 4 of 5 FAILs are skipped directories.**

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb38fa">Selftest build records</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Full selftest build log</a></div>

<!--
memfd was not an isolated case. The selftest build node for this kernel has 67 suite records: 62 PASS and 5 FAIL. Eight of the PASS records belong to suites whose make targets failed in the log: android, arm64, bpf, core, drivers.dma-buf, memfd, rseq and vm.

Four of the five FAIL records name directories that the installer skipped because they were absent from the build output. The fifth, gpio, has no matching line in this log, so its FAIL needs separate investigation.

The log contains 1,138 implicit function declaration errors. The 67 stored suite records were checked on 6 December 2026. Before comparing results or automating a response, we have to preserve what operation each result actually describes.

Sources:
Selftest build records: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb38fa
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
-->

---

<!-- _class: table -->

## Every result needs its operation

| Phase | What success establishes |
| :--- | :--- |
| Kernel build | A kernel artifact was produced |
| Selftest build | The selected test programs built |
| Boot | The selected kernel booted in that environment |
| Test execution | A particular test reported its outcome |

Installed files alone cannot establish a successful selftest build.

<div class="sources"><a href="https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py">Suite-result implementation</a></div>

<!--
The opening question has two parts: what operation does PASS describe, and does the evidence support that status? A kernel image, a selftest binary and a test execution are different outcomes. Success in one phase does not establish success in the next.

kernelci-core can use per-suite exit statuses when the kernel supplies a usable build report. Its older fallback checks installed files. Any file under a suite can produce PASS, even when another target failed. That inspected behavior fits the CIP evidence, although we have not established the exact source revision inside the historical build container.

Keeping build.kselftest in the result path makes the phase visible. We also need the producer to preserve failures within that phase. That is the immediate repair, and the backup slides show a proposed kernelci-core change for older kernels.

Sources:
Suite-result implementation: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
-->

---

<!-- _class: takeaway -->

## What changed, and what needs attention?

**For one build:** what actually happened?

**For a candidate revision:** which comparable results changed?

**For a review:** what should the maintainer investigate or test next?

Each answer needs a path back to the evidence.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Regression service</a></div>

<!--
For the CIP build, the log tells us to investigate a selftest compilation failure. A release review asks an additional question: is a failure new, already present, or only apparent because the tested environments changed?

The tool needs to compare the intended revisions and keep enough identity to avoid mixing unrelated observations. Then it needs to show a reviewer what deserves attention, including where the evidence is incomplete.

These questions provide the structure for the applications I will show. The recorded release and patch examples use their own revisions and dates. They illustrate the same review problems, and are separate from the November memfd investigation.

Sources:
Regression service: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: diagram -->

## Give tools the same evidence

![width:1090](diagrams/shared-interface.svg)

`KernelCIClient` retrieves evidence. `RegressionReport` classifies it.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Public client</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Pure classifier</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP comparison</a></div>

<!--
A CLI command, a release report and an MCP client can start from the same public interface. That lets the work of retrieving and comparing evidence live in one place.

The architecture connects several user interfaces to a common Python layer. The CLI comparison and gate, the release-review application, and the MCP compare_checkouts tool all use the public client. KernelCIClient fetches the requested result sets and can use RegressionReport to classify them.

RegressionReport itself has no HTTP or Click dependencies. That separation makes the classification logic reusable with already collected data and allows it to be tested independently of a live service.

The public client also exposes other operations, including Maestro submission and KCIDB reporting. The diagram concentrates on comparison. It does not imply that every application has identical policy, identical collection rules, or identical coverage requirements.

To see why the comparison matters, look at a release report whose total number of failed tests went down.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Pure classifier: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
MCP comparison: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
-->

---

<!-- _class: table -->

## Fewer failures can hide a new regression

Recorded `linux-6.6.y` comparison, 5 October 2026

| Observed results | Baseline | Candidate |
| :--- | ---: | ---: |
| Builds | 55 | 50 |
| Boots | 49 | 73 |
| Tests | 5,873 | 7,380 |
| Failed tests | **1,093** | **951** |

The matched comparison still contains **1 regression candidate**.

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json">Recorded comparison and full hashes</a></div>

<!--
A lower failure count looks encouraging. Before accepting that impression, ask whether the candidate ran the same work and whether any matching test became worse.

This is a historical report, not a live count. The baseline is commit 79643295eba17affbd16ca97f3ef04c90266b28c and the candidate is a91a6aa9253c64936f0bd8273a2a3c11522ec9c3, on linux-6.6.y. The recorded candidate corresponds to the v6.6.158 report.

Failed test counts fell from 1,093 to 951. But the execution populations also changed: there were fewer builds, more boots, and more tests. Comparing only the aggregate failure total hides those changes.

The identity-based comparison retained one regression candidate. It also contained 870 persistent failures, 2,573 new entries and 1,047 missing entries. These are execution classifications across the report, and should not be read as unique defect counts. The report's assessment was REVIEW_REQUIRED.

The useful next step is to match individual observations. That is how the report finds the regression candidate hidden by the improved total.

Sources:
Recorded comparison and full hashes: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
-->

---

<!-- _class: table -->

## Compare the same work on both revisions

`base` and `head` identify the revisions.

Each execution is matched using:

| Identity dimension | Fields |
| :--- | :--- |
| Result scope | Kind and origin |
| Build environment | Platform, architecture, compiler, configuration |
| Test selection | Test path |

Result IDs remain attached as links back to the evidence.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Identity implementation</a></div>

<!--
The release totals combine different observation sets. A test with the same short name on another board or configuration is not an interchangeable observation.

Comparing only a test name would mix unrelated environments. The shared report keeps the result kind, origin, platform, architecture, compiler, configuration and path. Builds, boots and tests are processed separately. Within each kind, the remaining identity fields determine the comparison groups.

The result IDs themselves are not the stable identity across revisions. They identify individual observations and remain in the report as base_id and head_id. That gives the reader a route from a classification back to the original records.

There are limits. Unknown metadata can weaken matching, and this identity does not encode every environmental factor such as firmware or a lab device's transient state. A classification is an investigation signal with provenance, rather than proof of the physical cause.

Once matching is explicit, the report can separate a new failure from one that was already present.

Sources:
Identity implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table -->

## Separate new failures from existing ones

| Category | Typical observation |
| :--- | :--- |
| `regression` | A matching PASS becomes FAIL or ERROR |
| `fixed` | A matching FAIL or ERROR becomes PASS |
| `persistent_fail` | Failure on both revisions |
| `unstable` | History marks instability, or another status change |
| `new` | An execution exists only in the candidate |
| `missing` | An execution exists only in the baseline |

History can refine the classification. These labels do not prove cause.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Classification and precedence</a></div>

<!--
A maintainer needs different follow-up for a newly failing observation, an existing failure, and a result that is absent. These categories preserve that distinction.

These are the six categories in RegressionReport. The table gives the usual transitions, while the backup slide records the exact precedence rules. A valid history classification can affect whether a matching failure is considered a regression, and an unstable history classification takes priority for matched results.

The word unstable needs care. The implementation also uses it for status changes that do not meet the regression or fixed rules, such as SKIP changing to PASS. It is therefore broader than a statistical diagnosis of a flaky test.

Unchanged matching passes are omitted from the report's change list. Applications that need total execution counts must retain the underlying observations. Counts in the report are classified executions, not counts of unique confirmed kernel bugs.

Now return to the recorded release comparison. Its regression candidate identifies a specific watchdog test and the environment in which it changed.

Sources:
Classification and precedence: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table compact -->

## The report points to one changed test

**Watchdog timeout query: PASS to FAIL**

| Field | Recorded value |
| :--- | :--- |
| Platform | `mt8195-cherry-tomato-r2` |
| Architecture / compiler | `arm64` / `gcc-14` |
| Test path | `kernelci_watchdog_reset.wdt-reset.wdt-get-timeout` |
| Assessment | `REVIEW_REQUIRED`, exit `1` |

A candidate for investigation. Required coverage remains unassessed.

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json">Recorded candidate and result IDs</a></div>

<!--
Here is the payoff from matching the evidence. The reviewer has a concrete test to inspect even though the overall failure count improved.

The regression candidate has a concrete identity and links to both observations. The baseline test ID is maestro:6aa951a120239ade903b8b85 and the candidate test ID is maestro:6ac10d6da3f195e1aa2b706c. The full configuration is retained in the JSON, including the Chromebook and module-compression settings.

This is enough to identify what a maintainer should inspect next. It is not enough to assign causality to a patch. Logs, environmental conditions and further reproduction can change the interpretation.

The report keeps the candidate even though the overall number of failed tests fell. That is the useful behavior: direct the reviewer to a specific change in observations while preserving uncertainty about cause and overall coverage.

A useful release report carries this identity and its evidence links into the review, together with the limits of the comparison.

Sources:
Recorded candidate and result IDs: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
-->

---

## Turn comparisons into a release-review report

**`kci_release_review`** uses the public Python client.

- Keep the changed test and both source observations.
- Show whether known-issue lookups succeeded.
- Export the findings as HTML with the full JSON report.

The maintainer gets a candidate to investigate.\
Required coverage remains **not assessed**.

<div class="sources"><a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md">Application source and behavior</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py">Report implementation</a></div>

<!--
The watchdog finding should remain inspectable after we leave the terminal. This application turns the shared comparison into a report another maintainer can review.

The release-review application is a concrete example of importing kci-dev into a separate tool. It uses the public client directly and preserves the library's comparison classifications rather than calling the CLI and parsing text.

It adds presentation and workflow responsibilities: retaining observations, tracking issue lookup budgets, gathering selected details and writing HTML with the complete JSON alongside it. An empty known_issues list is meaningful only when the corresponding lookup succeeded. A failed or skipped lookup must remain visible.

The application does not trigger jobs or approve a release. Its required_coverage field is not_assessed and release_approved is false. Those explicit fields let another consumer understand the report's scope without inferring a broader guarantee from a green status.

A CI workflow can use the same categories to decide when to stop for review. That is the role of the gate.

Sources:
Application source and behavior: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md
Report implementation: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py
-->

---

<!-- _class: diagram -->

## Choose when the workflow stops for review

![width:1000](diagrams/gate-decision.svg)

**0:** selected checks clear. **1:** review needed. **2:** incomplete or error.\
The gate compares existing results against your chosen policy.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">Gate implementation</a></div>

<!--
The release example gives us a concrete policy: draw attention to regression candidates. The gate makes a chosen policy available to a calling script by comparing existing results.

It checks incompleteness first. An incomplete comparison or command error exits two. A complete report containing a selected failure category exits one. Otherwise the command exits zero.

The default category is regression. A caller can also select missing or unstable. That choice matters: a deliberately removed job can appear as missing without being a kernel defect.

Zero means the selected categories did not trigger for the collected observations. It cannot establish that every required test ran. Keep the JSON report alongside the exit code.

The gate does not schedule testing. A patch without results needs a separate submission workflow, which is the next example.

Sources:
Gate implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
-->

---

<!-- _class: code -->

## When a patch has no results yet

```bash
kci-patchwork run \
  'https://patchwork.kernel.org/series/1178390/' \
  --config ~/.config/kci-dev/kci-dev.toml \
  --instance staging \
  --checkout "$BASE_NODE" \
  --job kbuild-gcc-14-arm64-510-cip
```

Preparation saves ordered patches and a manifest.\
Adding `--submit` requests submission and watching.

<div class="sources"><a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md">Patchwork application</a> <a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md">Workflow details</a></div>

<!--
At this point the reviewer needs new evidence. kci-patchwork starts with a selected series and a base checkout, then prepares a reproducible submission request.

kci-patchwork accepts a complete series URL and resolves the ordered patch set through the Patchwork API. Preparation stores the inputs and a manifest, giving later stages a stable record of what was selected.

BASE_NODE must identify an appropriate existing checkout in the chosen instance. The selected job must also exist in that instance. Preparation validates the input structure, but cannot establish patch applicability or required test coverage.

The command on this slide prepares the run. Adding --submit starts the submission and watch workflow. The application uses kci-dev's public client for KernelCI operations. It is a standalone integration, and does not claim that the Patchwork website has embedded kci-dev or that a review comment has been posted.

The application also saves each submission attempt, so a later run can reconcile it after a network failure. The backup slides show that flow. Even a completed attempt leaves one more question: did it produce evidence comparable with the baseline?

Sources:
Patchwork application: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md
Workflow details: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md
-->

---

<!-- _class: table -->

## Completed jobs can leave missing evidence

CIP series **1178390**, recorded staging recovery on 6 October 2026

| Observation | Recorded value |
| :--- | :--- |
| Patch application, kernel build, selftest build | 3 terminal PASS records |
| Matching build observations | 2 unchanged passes |
| Baseline-only comparison entries | 3,699 missing |
| Assessment | **EVIDENCE_INCOMPLETE**, exit `2` |

The baseline included runtime work absent from the patched run.

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json">Recorded terminal evidence and provenance</a></div>

<!--
This October CIP example is a separate recorded patch run. Its successful terminal jobs let us test the assumption that a completed run gives us a complete comparison.

This capture recovered the terminal state of an existing staging run. Public API snapshots were replayed through the unmodified collector. Local run metadata was reconstructed, so the capture is not presented as the original invocation's untouched output. No new submission was made during recovery.

The patch application and two descendant build records had completed with pass. However, the baseline subtree included many runtime jobs and tests that were absent from this patched run. The comparator retained 3,699 missing entries, as well as ambiguous and incomplete baseline observations.

Those counts do not mean 3,699 required tests failed. They show that the selected observation sets did not support a complete comparison. The application consequently retained EVIDENCE_INCOMPLETE, with required coverage still not assessed. Terminal jobs and complete comparison evidence are different properties.

The lesson matches the opening build: success applies to particular work. A kernel build PASS cannot stand in for runtime tests that are absent from the patched run.

Sources:
Recorded terminal evidence and provenance: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json
-->

---

<!-- _class: diagram -->

## Keep the evidence beside the patch

**Development branch, 4 December 2026**

![width:1080 height:320](diagrams/b4-review.svg)

`c` refreshes results. `Ctrl-k` prepares an authenticated test request.\
The integration imports `KernelCIClient` from kci-dev v0.1.13.

<div class="sources"><a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 development workflow</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py">Result lookup</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py">Patch submission</a></div>

<!--
A maintainer should be able to inspect this evidence while reviewing the email revision. My b4 development branch adds result lookup and authenticated test requests through KernelCIClient. The optional extra requires kci-dev 0.1.13 or newer.

For existing results, kernelci-link saves the exact email revision with the repository, branch, full commit, origin and Dashboard endpoint. It confirms that results exist. The association remains user-supplied, so it does not prove patch equivalence.

Ctrl-k prepares the original email patches. A dialog checks a successful base checkout with a source tarball and shows the destination and filters before confirmation. The saved receipt contains patchset and tree IDs. Pressing c then refreshes the submitted tree's jobs, even without a local review branch.

Linked commits use Dashboard results. Submitted trees use Maestro jobs. These are outcome summaries, with no RegressionReport claim about introduced regressions. This remains development work at 707688002335eae90f47b2c808e71dd55fc2963f. Each application keeps its own review policy.

Sources:
b4 development workflow: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Result lookup: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py
Patch submission: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py
Existing-result links: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_links.py
Dependency: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/pyproject.toml
-->

---

<!-- _class: table -->

## MCP exposes the shared comparison

| Consumer | Entry point |
| :--- | :--- |
| CLI | `results compare` and `results gate` |
| Python application | `KernelCIClient.compare_results(...)` |
| MCP client | `compare_checkouts(...)` |

The packaged MCP tool calls the public client directly.

Discover the tools exposed by the deployed server.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Registered MCP comparison tool</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">MCP documentation</a> <a href="https://github.com/kernelci/kci-dev/pull/278">MCP contribution</a></div>

<!--
The next consumer is a conversational client. It can ask for the same comparison used by the CLI and Python applications.

MCP is another interface to the public client. In the inspected source, compare_checkouts calls KernelCIClient.compare_results and returns the report, including duplicate occurrences and the incomplete flag. The model does not need to invent its own regression classification from a screenshot or aggregate counts.

This tool is part of the packaged server's registered read-only tools. A hosted deployment or a connector may expose a different set. The deployed tool list is the operational contract, so a demonstration should discover capabilities instead of assuming every source-level tool is present everywhere.

The MCP server was contributed by Ben Copeland and builds on the Python API I introduced. Clients discover the tools exposed by the deployed server through MCP.

Now return to the opening CIP build. We can use MCP to retrieve its records and follow the linked artifacts, then produce a report that answers the original question.

Sources:
Registered MCP comparison tool: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
MCP documentation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
MCP contribution: https://github.com/kernelci/kci-dev/pull/278
-->

---

<!-- _class: report-request -->

## Return to the CIP build in ChatGPT

**Example request with KernelCI MCP connected**

“Review this CIP build. Check the selftest statuses against the logs and artifacts. Write a report with a findings table, evidence links and next steps. Separate observations from interpretation.”

Build: `maestro:6b097cc9286e1965eccb32af`

| Input | Contribution to the report |
| :--- | :--- |
| `get_build`, `get_test` | Revision, environment, statuses and artifact links |
| Linked logs and artifact manifest | Evidence behind each finding |
| ChatGPT | Explanation, findings table and report files |

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b097cc9286e1965eccb32af">CIP build record</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Selftest log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a></div>

<!--
Return to the same CIP build from the opening. This request asks for the investigation to become a report another maintainer can follow.

The build and suite records were retrieved through KernelCI MCP on 1 December. The linked selftest log and manifest explain the recorded statuses. The request shown is a reusable example, and the report files are available as Markdown and HTML alongside the slides.

MCP supplies the structured records and artifact links. ChatGPT organizes the findings and next steps. The evidence remains in the linked records and artifacts, and the report retains their historical dates.

These records cover the build phase. Answering a runtime question needs separate evidence. The next slide shows the report it produced.

Sources:
CIP build record: https://api.kernelci.org/viewer?node_id=6b097cc9286e1965eccb32af
Selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: report-example -->

## ChatGPT report: findings and next steps

**v5.10.275-cip80, ARM64, GCC 14**\
Evidence reviewed 1 December. Reporting proposal updated 5 December.

### Kernel built, memfd compilation failed

| Finding | Evidence and interpretation |
| :--- | :--- |
| `sparc64` is labelled FAIL | The installer skipped a missing directory. No runtime failure is established. |
| `memfd` is labelled PASS | Compiler errors and missing `memfd_test` show a partial selftest build. |

**Proposed correction:** preserve the memfd build failure despite installed scripts. Investigate compiler errors and rebuild.

**Scope:** build evidence only. Runtime behavior and required coverage remain unassessed.

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930">sparc64 record</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">memfd record</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Build log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a></div>

<!--
This report answers the opening question. The kernel image built, but memfd_test failed to compile despite the suite's PASS. The log and manifest support that conclusion. The sparc64 log records a skipped directory, which does not establish a runtime failure.

The report retains the historical statuses and explains them separately. The build ran on 27 November, the evidence review took place on 1 December, and the reporting proposal update dates to 5 December.

The proposal preserves attributable make failures even when scripts were installed. Deployment remains pending. The compiler errors and architecture skip handling still need follow-up, and runtime behavior remains unassessed.

Known-issue lookups returned no usable payload, so the report marks their association status unknown. It gives the maintainer a specific next step without hiding that limitation. Investigating and rebuilding is a recommendation. Submitting new work is a separate action.

Sources:
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: table -->

## Keep test requests explicit

| Tools | `readOnlyHint` | Registration needs |
| :--- | :--- | :--- |
| Dashboard queries | `True` | No Maestro submission token |
| Maestro node reads | `True` | API URL |
| Retry, checkout, patchset | `False` | Pipeline URL and token |

Annotations describe operations. They do not grant authorization.

Authenticated local actions remain available.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/pull/332">Tool annotations</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Dashboard registration</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_maestro.py">Maestro registration</a></div>

<!--
Reading a report has not submitted a new build. New evidence requires an explicit call to a configured action tool.

The tool annotations added in #332 distinguish reads from actions. Dashboard queries and Maestro node reads use readOnlyHint=True. Retry, checkout and patchset submission use False. These hints describe operations. Credentials and the service enforce authorization.

Maestro node tools register with an API URL. Action tools need a pipeline URL and token. Public Dashboard queries need no Maestro submission token. An authenticated local server and a public deployment can expose different capabilities, so discover the available tools.

The HTTP transport needs deployment-provided access control where required. For local use, the backup setup uses stdio. After any requested run, the report must still state what evidence the review requires.

Sources:
Tool annotations: https://github.com/kernelci/kci-dev/pull/332
Dashboard registration: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
Maestro registration: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_maestro.py
-->

---

<!-- _class: table -->

## Coverage needs an explicit test plan

| Question | Evidence needed |
| :--- | :--- |
| Did collection succeed? | Requests, errors and collection limits |
| Is the comparison relevant? | Exact revisions and compatible identities |
| Does history belong to this candidate? | History provenance and head validation |
| Did the required work finish? | Expected jobs, platforms and tests |

An empty change list cannot answer all four questions.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Core comparison</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Release-review adapter</a></div>

<!--
The memfd investigation and the recorded patch run reveal the same gap from different directions. We need to know which operations and environments the review requires.

There are two different sources of incompleteness: the tool may fail to retrieve evidence, or the available evidence may not cover the required work. A successful request can still return no useful executions for the question we intended to ask.

In current kci-dev, compare_results marks history request failures and certain issue-lookup failures as incomplete. It does not validate a complete required-job plan. It also requests recent tree history without checking that the returned head matches the explicitly selected candidate.

The release-review application adds a head check and records collection limitations. That is a useful application-level protection and a candidate for a shared guarantee. We should keep the implemented protections separate from the additional coverage contract we still need.

This gives a useful boundary for adoption: use the existing reports for the evidence they provide, and keep the remaining guarantees visible.

Sources:
Core comparison: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
-->

---

<!-- _class: table -->

## What you can use today

Status on **5 December 2026**

| Work | Status |
| :--- | :--- |
| Python API, shared comparison and gates | Released in v0.1.11 / v0.1.12 |
| Shared reports, six MCP tools and tool hints | Released in **v0.1.13**, 3 December |
| Compare/gate routing and MCP compatibility | Released in **v0.1.13** |
| b4 review and authenticated test requests | Development fork |
| Legacy selftest false-PASS correction | Proposed kernelci-core change |

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">v0.1.13 release</a> <a href="https://github.com/kernelci/kci-dev/pull/334">MCP dependency</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 development work</a> <a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Selftest proposal</a></div>

<!--
The workflows sit at different stages. kci-dev v0.1.13 is the published release from 3 December, at 121e45044c50de414b6112bd9ead415e77ba9673. It includes shared checkout issue reports, six added MCP tools, annotations and the compare/gate configuration fix.

The release also includes Denys Fedoryshchenko's MCP analytics logging and the dependency update for Pydantic 2.14 compatibility. The setup example pins this release.

The b4 integration and kernelci-core reporting correction remain development work in their own repositories. Installing kci-dev does not supply those separate changes or rewrite the historical CIP record. Hosted servers may also expose a different tool set.

The existing interfaces can support useful investigations today. The remaining work should come from the gaps we encountered in these examples.

Sources:
v0.1.13 release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
MCP dependency: https://github.com/kernelci/kci-dev/pull/334
b4 development work: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
-->

---

## What the next review still needs

1. **History belongs to the selected candidate.**
   Validate provenance before applying historical classifications.
2. **Required coverage is explicit.**
   Record the expected jobs, environments and completion rules.
3. **Partial failures remain visible.**
   Preserve individual build and install failures alongside artifacts.

These are concrete extensions to the existing interfaces.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Core comparison limits</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Application history protection</a> <a href="https://github.com/kernelci/kci-dev/pull/330">Issue-report work</a> <a href="https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py">Build result handling</a></div>

<!--
The examples give us specific follow-up work. The release comparison needs history belonging to the selected candidate. The release-review adapter already checks that relationship, while the common comparison needs stronger checking.

The patch run shows why we need an expected test plan. Observed results cannot establish that every required job was scheduled and completed. Coverage needs its own declared set of jobs and environments.

The opening CIP build shows why partial failure must survive result production. The proposed log fallback preserves attributable make failures. Integration, justified skip handling and failures that cannot be attributed from logs remain open work.

The shared issue reports already propagate failed lookups instead of presenting them as an empty list. Extending these guarantees helps the applications built on the same interface.

Sources:
Legacy selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Core comparison limits: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Application history protection: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Issue-report work: https://github.com/kernelci/kci-dev/pull/330
Build result handling: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
-->

---

<!-- _class: table -->

## This is community work

| Contribution | Contributors |
| :--- | :--- |
| kci-dev direction, Python API, RegressionReport | Arisu Tachibana |
| Shared issue reports and recent MCP extensions | Arisu Tachibana |
| MCP server and patchset command | Ben Copeland |
| KCIDB submission and storage commands | Denys Fedoryshchenko |
| Earlier comparison and issue/validation workflows | Gustavo Padovan, Jeny Sadadia and others |

KernelCI maintainers, lab operators and users make the evidence possible.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.8">v0.1.8 contributions</a> <a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.11">v0.1.11 contributions</a> <a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.12">v0.1.12 contributions</a> <a href="https://github.com/kernelci/kci-dev/pull/330">Shared reports</a> <a href="https://github.com/kernelci/kci-dev/pull/332">Tool annotations</a></div>

<!--
I want the ownership of this work to be clear. I created kci-dev, continue to lead it, and contributed the public Python API and shared RegressionReport service. My recent additions share checkout issue reports with the CLI and MCP, expose tree and hardware reports, and annotate tool behavior. These ship in v0.1.13. The new b4 integration and proposed kernelci-core correction extend this work into patch review and build-result reporting. Ben Copeland contributed the MCP server and patchset command. Denys Fedoryshchenko contributed external KCIDB build submission and storage support.

Earlier comparison work by Gustavo Padovan, and issue and validation workflows by Jeny Sadadia and other contributors, are part of the foundation. Lab operators and maintainers keep the underlying evidence available.

These applications help identify concrete requirements for the common project. Contributions can start with a workflow that currently needs custom glue, an example of misleading result interpretation, or a specific guarantee that would let an existing tool use KernelCI more reliably.

Sources:
v0.1.13 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
v0.1.8 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.8
v0.1.11 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
v0.1.12 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool annotations: https://github.com/kernelci/kci-dev/pull/332
-->

---

<!-- _class: table -->

## For memfd, backport the upstream header fix

| Question from the opening | Answer supported by the evidence |
| :--- | :--- |
| Did the kernel build? | Yes |
| Did `memfd_test` compile? | No, despite the suite's recorded PASS |
| Why not? | Missing `<fcntl.h>`; GCC 14 makes implicit declarations errors |
| Did the test run successfully? | These build records do not establish that |

**Backport upstream `1c49e3783f88` to 5.10-cip, then rebuild the selftests.**

Check for `memfd_test` before assessing runtime results.

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">CIP selftest log</a> <a href="https://git.kernel.org/torvalds/c/1c49e3783f88">Upstream fix</a> <a href="https://gcc.gnu.org/gcc-14/porting_to.html">GCC 14 porting notes</a> <a href="https://github.com/kernelci/kci-dev">Project and contribution guide</a></div>

<!--
Return to the PASS we started with. We can now give the maintainer a specific answer. The kernel image built, memfd_test failed to compile, and the selected records do not establish a successful runtime test.

The pinned CIP source includes linux/fcntl.h instead of fcntl.h in both memfd_test.c and fuse_test.c, so open, fcntl and fallocate are undeclared. Upstream commit 1c49e3783f88 replaces that include in both files and fixes exactly these diagnostics. It is included in v5.11-rc1. GCC 14 turns implicit function declarations into errors by default, so an unchanged rebuild with the same toolchain would hit them again. The next step is to backport the header fix to 5.10-cip and rebuild the selftests. The rebuild must establish whether any other failures remain.

The proposed reporting change preserves attributable failures for future result production. Its deployment is still pending, and the historical record keeps its original PASS value.

The wider work makes this kind of investigation usable in existing workflows. kci-dev provides shared access and comparison. Applications carry the evidence into release and patch review. MCP makes those operations available to conversational reports. Each consumer needs to retain the facts and the limits that matter to the maintainer's decision.

Invite the audience to bring one difficult result or missing piece of evidence from their own review workflow.

Sources:
CIP selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
Upstream fix: https://git.kernel.org/torvalds/c/1c49e3783f88
CIP memfd source: https://kernel.googlesource.com/pub/scm/linux/kernel/git/cip/linux-cip/+/bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71/tools/testing/selftests/memfd/memfd_test.c
CIP fuse source: https://kernel.googlesource.com/pub/scm/linux/kernel/git/cip/linux-cip/+/bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71/tools/testing/selftests/memfd/fuse_test.c
GCC 14 porting notes: https://gcc.gnu.org/gcc-14/porting_to.html
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Project and contribution guide: https://github.com/kernelci/kci-dev
-->

---

<!-- _class: closing -->

## Questions and discussion

### What evidence is missing from your next review?

[kci.dev](https://kci.dev)\
[kernelci/kci-dev](https://github.com/kernelci/kci-dev)

[kci-patchwork](https://github.com/aliceinwire/kci-patchwork)\
[kci_release_review](https://github.com/aliceinwire/kci_release_review)

**Arisu Tachibana**\
[arisu.tachibana@miraclelinux.com](mailto:arisu.tachibana@miraclelinux.com)

<!--
Ask for one concrete review question from the audience. Which result would they want to inspect, compare or request from the tool they already use? What evidence would let them take the next step?

The main talk ends here. The backup slides contain the development timeline, API examples, exact classifier behavior, command syntax and version details for the discussion.
-->

---

<!-- _class: table backup -->

## Backup: Preserve the failure at its source

**Proposed kernelci-core change for older kernels**

| Evidence for `memfd` | Legacy fallback | Proposed fallback |
| :--- | :--- | :--- |
| Scripts installed, `memfd_test` build failed | PASS | **FAIL** |

- Attribute explicit `make` failures to the affected suite.
- Preserve the failure even when other files were installed.
- Keep usable native build reports authoritative.

Development fork, 4 December. Integration and deployment remain pending.

<div class="sources"><a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Proposed reporting fix</a> <a href="https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py">Upstream report handling</a></div>

<!--
The memfd finding has a concrete response: preserve attributable build failures when kernelci-core falls back to installed-file checks.

My proposed change reads the build logs when there is no usable native report. It recognizes explicit nonzero make failures with absolute target paths under known selftest directories and attributes them to the most specific suite. Installed scripts cannot override an identified failure. Usable native reports retain precedence.

For this evidence, the proposed classification is FAIL. The development commit is 65a7e5b23f78b31e1818f9206dd249478ed7c612. Integration and deployment remain pending as of 5 December. It cannot recover every failure from a log and leaves the absent-directory skip problem separate.

kci-dev reads the status the service supplies. Its comparison service does not independently diagnose compiler logs. Correcting result production and helping a maintainer investigate are complementary parts of the work.

Sources:
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Upstream report handling: https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py
-->

---

<!-- _class: diagram backup -->

## Backup: Keep track of the submitted attempt

![width:1090](diagrams/patchwork-flow.svg)

Saved state lets a later invocation continue or reconcile the same attempt.

<div class="sources"><a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md">Submission and recovery workflow</a></div>

<!--
The identity problem continues after submission: the report must describe the selected patches and the attempt we actually sent.

Submission crosses a boundary where a network failure can leave the client uncertain whether a job was created. Repeating the request immediately can create duplicate work. The application therefore saves its attempt and supports reconciliation when submission is unknown.

After a known submission, the watcher may return while jobs are still running. A timeout is not the same as a failed kernel test. The saved run can be inspected or watched again. Comparison begins after the patched tree reaches complete terminal results.

The report retains the baseline identity, patched-tree identity and observed execution scope. Existing output directories are protected against accidental reuse. These workflow decisions belong around the API, while the API handles the KernelCI operations themselves.

Even a completed attempt leaves one more question. Did it produce evidence comparable with the baseline?

Sources:
Submission and recovery workflow: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md
-->

---

<!-- _class: table backup -->

## Backup: Each workflow keeps its review policy

| Application | Evidence it uses | What it gives the reviewer |
| :--- | :--- | :--- |
| Release review | Shared `RegressionReport` | Changes between tested revisions |
| Patchwork application | Maestro job subtrees | Comparison for a submitted patch run |
| b4 development integration | Linked results or submitted-tree jobs | Outcomes for the selected email revision |

All use `KernelCIClient`. Coverage and follow-up remain workflow decisions.

<div class="sources"><a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Release-review adapter</a> <a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py">Patchwork comparison</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py">b4 result lookup</a></div>

<!--
The shared client is already useful across these applications. Release review reuses RegressionReport. The Patchwork application compares Maestro job subtrees with its own matching and recovery policy. b4 retrieves outcomes for a linked commit or a submitted tree.

Those results answer related but distinct questions. b4's summary does not establish that a patch introduced a regression, and the Patchwork comparison has its own vocabulary. Reusing the transport does not make their decision rules interchangeable.

This distinction also matters when a conversational client uses the interface. It should receive the structured comparison where one exists, and explain the scope of the evidence it actually retrieved.

Sources:
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Patchwork comparison: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py
b4 result lookup: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py
-->

---

<!-- _class: table backup -->

## Backup: Trace each finding to its evidence

| Question about the CIP build | Evidence to inspect |
| :--- | :--- |
| Which revision and environment? | `get_build` and the selected result IDs |
| What did the service report? | `get_test` for the two suite records |
| Did `memfd_test` build? | Linked selftest log and artifact manifest |
| What remains unknown? | Missing lookup responses and absent runtime evidence |

Keep the reported status beside the supported interpretation.

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">CIP selftest log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP tools</a></div>

<!--
For this report, we are investigating one historical build. We do not need to invent a baseline comparison to explain its compiler errors.

The build and suite records establish the revision, environment, reported statuses and artifact links. Following the selftest log reveals the failed memfd_test target. The manifest confirms that other files were installed while the binary is absent. The conclusion comes from that combined evidence.

A truncated log excerpt can miss the relevant failure. Check the linked artifact and state any collection limits. The known-issue lookups for these suite records returned no usable payload, so their association status remains unknown.

The resulting report should let a reader follow the same path. It can state the failed compilation, retain the historical PASS observation and identify the next check without claiming successful runtime execution.

Sources:
MCP tools and response limits: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
Tool implementations: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
CIP selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: table backup -->

## Backup: development timeline

| When | Contribution | Effect |
| :--- | :--- | :--- |
| July | Public Python API, #277 | Applications can import kci-dev |
| September | RegressionReport, #307 | Shared classification and CI gates |
| September–October | Release review and Patchwork tools | Concrete applications of the API |
| 3 December | v0.1.13 release | Shared reports, six MCP tools and tool hints |
| 4 December | b4 integration and selftest reporting fix | Development work for review workflows |

<div class="sources"><a href="https://github.com/kernelci/kci-dev/pull/277">Python API</a> <a href="https://github.com/kernelci/kci-dev/pull/307">RegressionReport</a> <a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">v0.1.13</a> <a href="https://github.com/kernelci/kci-dev/pull/327">Configuration</a> <a href="https://github.com/kernelci/kci-dev/pull/330">Shared reports</a> <a href="https://github.com/kernelci/kci-dev/pull/332">Tool hints</a></div>

<!--
The Python API merged on 3 July. It exposes KernelCIClient and a command-compatible helper, run_command. The shared regression-report service merged on 3 September and shipped in v0.1.12 on 23 October.

The release-review and Patchwork applications make the API's value visible in complete workflows. I also worked on reliability around the interfaces, including the compare and gate configuration fix merged on 30 October. That fix now ships in v0.1.13.

On 3 December, #330 merged the shared checkout issue reports and six MCP tools. The CLI and MCP now use the same Python methods for missing and new issues. MCP also exposes the existing tree report and hardware build, boot and test methods. #332 adds explicit annotations for read-only and action tools. These additions shipped in v0.1.13 on 3 December. The release also raises the optional MCP dependency to 1.30 or newer within the 1.x series for Pydantic 2.14 compatibility.

On 4 December, I added KernelCI result lookup, authenticated patch submission and explicit result linking to my b4 development branch. A separate kernelci-core proposal preserves attributable legacy selftest build failures. Both remain development work, separate from the released kci-dev package.

Sources:
Python API: https://github.com/kernelci/kci-dev/pull/277
RegressionReport: https://github.com/kernelci/kci-dev/pull/307
v0.1.13: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
b4 development snapshot: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Legacy selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Configuration: https://github.com/kernelci/kci-dev/pull/327
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool hints: https://github.com/kernelci/kci-dev/pull/332
-->

---

<!-- _class: table backup -->

## Backup: interface reliability

| My fixes | Why they matter to callers |
| :--- | :--- |
| Job watching, #290 | Avoid waiting indefinitely |
| Validation IDs, #294 | Compare the intended result records |
| JSON output, #295 | Return one parseable result document |
| Bisection handling, #298–301 | Recover and finish predictably |
| Compare/gate settings, #327 | Use the selected configuration |

The first four groups shipped in v0.1.11. #327 ships in v0.1.13.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.11">v0.1.11 changes and authors</a> <a href="https://github.com/kernelci/kci-dev/pull/327">Configuration fix</a></div>

<!--
An integration needs dependable failure behavior as much as successful requests. A job watcher that can wait indefinitely is difficult to use in an unattended workflow. Validation that compares the wrong identifiers can produce a misleading consistency result. Multiple fragments on stdout can make otherwise useful output unusable to a JSON consumer.

These changes are part of my maintenance work around the public interface. Bisection fixes addressed completion detection, resuming state and deadlocks. The configuration fix ensures compare and gate construct the client using the selected settings and instance.

The version boundary matters. Most of these fixes shipped in v0.1.11. The configuration change now ships in v0.1.13. A deployment should pin a release or commit that actually contains the behavior its application depends on.

Sources:
v0.1.11 changes and authors: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
Configuration fix: https://github.com/kernelci/kci-dev/pull/327
-->

---

<!-- _class: code backup -->

## Backup: checkout reports in Python

```python
from kcidev import KernelCIClient

checkout = dict(
    origin="maestro", tree="cip",
    giturl="https://git.kernel.org/pub/scm/linux/kernel/git/cip/linux-cip.git",
    branch="linux-5.10.y-cip",
    commit="bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71",
)
client = KernelCIClient()
missing = client.get_missing_issues(**checkout, kind="all")
new = client.get_new_issues(**checkout)
```

Shared checkout reports return Python lists.\
Lookup failures raise `KciDevError`.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/pull/330">Shared report contribution</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">API and error behavior</a></div>

<!--
This example selects the historical CIP revision explicitly, including its tree name. It illustrates the shared issue-report methods merged in #330. It is a query example, not a new capture of that checkout's results.

get_missing_issues checks build and boot results whose status is not PASS and returns only those with a confirmed empty issue lookup. kind can select builds, boots or both. Each entry retains its original status, checkout coordinates, result ID and Dashboard link.

get_new_issues returns tracked issue versions whose first incident matches the exact repository, branch, tree and commit. The methods raise KciDevError for failed or malformed lookups, so a caller can distinguish a valid empty list from a collection failure. A failed later lookup does not return an earlier partial report as success.

The commit argument is a hash. If tree is omitted, the client resolves a unique matching tree name and rejects missing or ambiguous matches. Giving tree explicitly is useful when querying a historical checkout. These queries use the configured Dashboard API and need no Maestro submission token.

Sources:
Shared report contribution: https://github.com/kernelci/kci-dev/pull/330
API and error behavior: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
-->

---

<!-- _class: table backup -->

## Backup: repeated executions

Illustrative input: one identity, two observations per revision

| Baseline | Candidate | Report |
| :--- | :--- | :--- |
| PASS | FAIL | `regression`, occurrence 0 |
| PASS | FAIL | `regression`, occurrence 1 |

**Two observations survive the comparison.**

Occurrence indexes preserve multiplicity. They do not establish physical retry lineage.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/pull/307">Duplicate preservation</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Pairing algorithm</a></div>

<!--
If results are reduced to one dictionary entry per identity, a repeated execution can overwrite another execution. My regression-report service groups observations and retains an occurrence index, preserving both results in this illustrative example.

It sorts otherwise equivalent observations by status and result ID before pairing them. That makes the result deterministic when the API returns entries in a different order. It does not recover the actual relationship between individual retries on two revisions.

This distinction matters for interpretation. Two failed observations do not automatically mean two separate bugs. Conversely, multiple result IDs are not automatically fake duplicates. The report should preserve the observations and expose how they were paired so a maintainer can investigate.

Sources:
Duplicate preservation: https://github.com/kernelci/kci-dev/pull/307
Pairing algorithm: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table backup -->

## Backup: exact classification precedence

| Order | Condition | Category |
| ---: | :--- | :--- |
| 1 | No baseline / no candidate | `new` / `missing` |
| 2 | Matching identity marked unstable in history | `unstable` |
| 3 | Candidate fails and baseline passed or history regressed | `regression` |
| 4 | Candidate passes and baseline failed or history fixed | `fixed` |
| 5 | Both fail | `persistent_fail` |
| 6 | Other unequal statuses | `unstable` |

FAIL and ERROR count as failure. Other unchanged results are omitted.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Classifier source</a></div>

<!--
This table follows the inspected _classify implementation in order. Missing or new executions are classified before history is consulted. For matched observations, unstable history takes priority. The regression and fixed history classifications still require an appropriate candidate status.

The final unequal-status rule is why unstable should not be interpreted as a statistical flakiness diagnosis. For example, SKIP to PASS reaches this category. This behavior is an explicit current contract and can be discussed separately from any future refinement of the vocabulary.

Sources:
Classifier source: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: code backup -->

## Backup: gate command

```bash
kci-dev results gate \
  --giturl "$KERNEL_REPO" --branch "$KERNEL_BRANCH" \
  --base "$BASE_COMMIT" --head "$HEAD_COMMIT" \
  --fail-on regression,missing \
  --format json
```

- Use full hashes for revisions already represented in KernelCI.
- Keep the JSON report and the process exit code together.
- Choose `--fail-on` to match the review policy.

The example variables are inputs supplied by the calling workflow.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">Gate options</a> <a href="https://github.com/kernelci/kci-dev/pull/327">Configuration fix</a></div>

<!--
Here the workflow supplies explicit baseline and candidate hashes instead of relying on the latest two tested checkouts. Adjacent entries in a testing history are not necessarily adjacent Git commits.

The command emits a structured report and communicates the gate outcome through its process exit code. A pipeline should retain both. In a shell that stops on nonzero exits, handle the command deliberately so a review-required result does not prevent the report from being archived.

This example selects regression and missing. It illustrates the policy mechanism rather than prescribing one universal release rule. The compare and gate configuration fix in #327 ships in v0.1.13, so the selected settings and instance reach the client used for this comparison.

Sources:
Gate options: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
Configuration fix: https://github.com/kernelci/kci-dev/pull/327
-->

---

<!-- _class: table backup -->

## Backup: checkout issue tools

| MCP tool | What it returns |
| :--- | :--- |
| `list_missing_issues` | Non-PASS builds and boots with no associated issue |
| `list_new_issues` | Tracked issue versions first observed on this exact checkout |

Both call the shared `KernelCIClient` report methods.\
The CLI uses them through `results issues --missing` and `--new`.

Lookup failures return errors. Check `matched` before concluding no matches.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Shared Python methods</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP issue tools</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">CLI issue reports</a></div>

<!--
These two MCP tools reuse get_missing_issues and get_new_issues. Both require a repository URL, branch and commit hash, with optional origin, architecture and tree. Supplying tree avoids ambiguous tree resolution.

Missing issues means missing associations for non-PASS build and boot results. The report preserves the source status, including values other than FAIL. It excludes passing results and includes an entry only after the related-issue lookup confirms an empty list. kind selects builds, boots or all, with all as the default.

New issues are already tracked issue versions. Their first-incident metadata must match the selected repository, branch, tree, commit and issue version. Missing metadata does not establish newness. The shared checkout report deduplicates issue ID and version pairs. These meanings differ from RegressionReport's new and missing categories, which describe executions present on only one side of a comparison.

MCP returns a results page for missing issues and an issues page for new issues. limit defaults to 20, offset to 0, and fields can project the returned entries. Pagination happens after the complete checkout scan, so a small page does not bound upstream work. The CLI --json form returns one array, including [] for a successful empty report. Lookup failures propagate instead of yielding a misleading partial success.

Sources:
Shared Python methods: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
MCP issue tools: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
CLI issue reports: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
-->

---

<!-- _class: table backup -->

## Backup: tree and hardware tools

| MCP tool | Question it supports |
| :--- | :--- |
| `get_tree_report` | What changed across this tree's recent history? |
| `get_hardware_builds` | Which builds ran for this hardware? |
| `get_hardware_boots` | Which boot results did it produce? |
| `get_hardware_tests` | Which test results did it produce? |

Tree history defaults to 24 hours and history size 10.\
Hardware results cover the last 7 days, with status and lab filters.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP report tools</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Shared client methods</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">Query controls</a></div>

<!--
These four tools expose existing KernelCIClient methods through MCP. get_tree_report returns the Dashboard report unchanged, including checkout metadata, status summaries, build issues, possible regressions, fixed regressions and unstable tests with their histories. It uses repository URL and branch, with an optional test_path list such as ["boot", "ltp.%"].

The tree-report defaults are history_size 10, max_age_in_hours 24 and min_age_in_hours 0. History size must be from 2 to 100. The maximum age is from 1 to 720 hours, and minimum age must be nonnegative and smaller than maximum age. These inputs bound the query window but do not impose a total response-size cap. Use compare_checkouts when the question needs an exact baseline and candidate.

For hardware, discover names with list_hardware. The build, boot and test tools retrieve the last seven days from the corresponding client method. status accepts pass, fail, inconclusive or all, and lab filters by lab. Each response has its named builds, boots or tests page, total before filtering and matched after filtering. A missing lab match can report labs_present. The existing get_hardware_summary provides aggregate context.

Hardware limit defaults to 20 and ranges from 0 to 100, with offset and optional fields projection. Filtering and pagination happen after retrieval from the Dashboard. This constrains the returned page, while backend retrieval can still be large.

Sources:
MCP report tools: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
Shared client methods: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Query controls: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
-->

---

<!-- _class: table backup -->

## Backup: application responsibilities

| Shared client and report | Integrating application |
| :--- | :--- |
| Service requests and typed errors | Retry and recovery policy |
| Evidence identity and classification | Required jobs and coverage |
| Structured results and source IDs | User-facing reports |
| Configurable service endpoints | Deployment and credential choices |

The integration must preserve the limits of the evidence it receives.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Public client</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py">Release-review policy</a></div>

<!--
A reusable interface reduces duplicated implementation, but it cannot choose every policy for every consumer. A command-line user, a patch bot and a release service may use the same result data while having different requirements about acceptable coverage and timing.

The common layer should make requests, errors, identities and classifications predictable. The application should declare what work is required, how it handles incomplete evidence, and what report or action it produces.

We should move generally useful guarantees into the shared layer once their semantics are clear. Validating that historical context belongs to the selected candidate is one example. Defining every downstream project's release policy inside the client would be a different responsibility.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Release-review policy: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py
-->

---

<!-- _class: table compact backup -->

## Backup: versions used in the examples

| Component | Source snapshot |
| :--- | :--- |
| kci-dev release and current source | `v0.1.13`, `121e45044c50`, 3 December |
| b4 development branch | `707688002335`, 4 December |
| kernelci-core proposed fallback | `65a7e5b23f78`, 4 December |
| Upstream suite attribution | `8ebc606a4dfa`, 1 December |
| kci-patchwork | `1acedb7ab59a`, 6 October |
| kci_release_review | `b328d0a60e46`, 30 September |

All dates are in 2026. Recorded examples retain their original scope.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">kci-dev release</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 snapshot</a> <a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Proposed fallback</a> <a href="https://github.com/kernelci/kernelci-core/commit/8ebc606a4dfa66b62b1cb213fb880efcda467d3f">Upstream suite logic</a></div>

<!--
The latest kci-dev release and current main both point to 121e45044c50de414b6112bd9ead415e77ba9673 as of 5 December. This includes the shared reports, MCP tools, annotations, configuration routing fix and dependency update. The installation example can now use the published release.

The b4 and kernelci-core fork snapshots identify development work. The upstream kernelci-core snapshot records the closest-suite attribution change for usable native reports. Its older-kernel fallback remains based on installed files.

The release-review and Patchwork application snapshots have not changed. Their October captures remain historical examples, not new jobs or results collected for this update.

Sources:
kci-dev release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
kci-dev source: https://github.com/kernelci/kci-dev/tree/121e45044c50de414b6112bd9ead415e77ba9673
b4 snapshot: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Proposed fallback: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Upstream suite logic: https://github.com/kernelci/kernelci-core/commit/8ebc606a4dfa66b62b1cb213fb880efcda467d3f
Patchwork snapshot: https://github.com/aliceinwire/kci-patchwork/tree/1acedb7ab59a2bf8ab9934c4cf76727552c04b10
Release-review snapshot: https://github.com/aliceinwire/kci_release_review/tree/b328d0a60e46a1c7062d36b2d062d0fcac7ac442
-->

---

<!-- _class: code backup -->

## Backup: local MCP setup

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'kci-dev[mcp]==0.1.13'
kci-dev mcp
```

Register the command as a stdio server in a compatible MCP client.

The release includes shared reports, the new MCP tools and annotations.\
Its MCP extra requires **MCP 1.30+ within 1.x** for Pydantic 2.14 compatibility.

Public hosted endpoint: `https://mcp.kernelci.org/mcp`

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">v0.1.13 release</a> <a href="https://github.com/kernelci/kci-dev/pull/334">Dependency update</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">MCP setup</a></div>

<!--
Install the published 0.1.13 release with its optional MCP extra in a virtual environment. The source snapshot for this release is 121e45044c50de414b6112bd9ead415e77ba9673. Register the absolute path to .venv/bin/kci-dev with mcp as its argument when the client does not inherit the activated environment.

The MCP dependency constraint is ^1.30, meaning at least 1.30 and below 2.0. PR #334 addresses compatibility with Pydantic 2.14. This is dependency compatibility work and does not change the report semantics.

The stdio server waits for protocol traffic when started alone. The public hosted endpoint is another option, but its deployment may differ. Discover its tools before using the report examples. Local actions need a pipeline URL and token in the selected configuration.

Sources:
v0.1.13 release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
Dependency update: https://github.com/kernelci/kci-dev/pull/334
MCP setup: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
Hosted endpoint: https://kernelci.org/2026/09/
-->

---

<!-- _class: code backup -->

## Backup: b4 result links and test requests

```bash
b4 review kernelci-link "$SERIES_URL" \
  --git-url "$TESTED_REPO" --branch "$TESTED_BRANCH" \
  --commit "$TESTED_COMMIT"
b4 review tui
```

- Run in an enrolled repository after tracking the exact email revision.
- Press `c` to refresh. Press `Ctrl-k` to prepare a test request.
- Submission needs an authenticated instance and a ready base checkout.

Available in the pinned b4 development snapshot.

<div class="sources"><a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">Development setup and commands</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_links.py">Link identity</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py">Submission requirements</a></div>

<!--
Install the optional dependencies from the pinned b4 source checkout with python3 -m pip install '.[tui,kernelci]'. The variables in the example are explicit inputs. SERIES_URL identifies a tracked email revision, TESTED_REPO and TESTED_BRANCH must match the Dashboard, and TESTED_COMMIT is the full tested commit ID.

Linking verifies that results exist and saves the selected Dashboard endpoint and origin with the exact email revision. It does not move with a newer revision or branch tip. The association remains user-supplied, so the report must not claim that b4 proved patch equivalence.

For submission, configure b4.kernelci-settings and b4.kernelci-instance in local Git configuration. The TOML instance needs api, pipeline and a token authorized to submit. The dialog requires a successful checkout node with a source tarball and lets the user choose job and platform filters. Review the displayed base commit and destination before confirming.

Submission sends the original ordered email patches, without the cover letter or local review edits. The saved receipt connects subsequent c checks to the submitted tree. A connection failure after submission starts leaves an unknown outcome, so inspect that attempt before requesting another run.

Sources:
Development setup and commands: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Link identity: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_links.py
Submission requirements: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py
-->

---

<!-- _class: table backup -->

## Backup: scope of the selftest correction

| Evidence | Proposed handling |
| :--- | :--- |
| Usable native build report | Keep existing report precedence |
| Attributable absolute make target fails | Mark its most specific suite FAIL |
| Files installed after that failure | Preserve FAIL |
| Compiler text or unqualified target only | Keep the legacy fallback |
| Missing foreign-architecture directory | Skip handling remains separate |

The proposal corrects reporting. Compiler failures still need a rebuild.

<div class="sources"><a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Proposed implementation</a> <a href="https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py">Upstream native reports</a></div>

<!--
This describes the published development commit 65a7e5b23f78b31e1818f9206dd249478ed7c612.

Without a usable native report, the proposal scans build_kselftest.log and build_kselftest_stderr.log for explicit numeric make failures. It accepts absolute recipe targets within the known selftest source or output roots, normalizes paths, and chooses the most specific declared suite. It does not infer a failure from arbitrary compiler text, ignored errors or unrelated paths.

Usable native reports remain authoritative. A failed or skipped aggregate build still returns the existing suite outcomes before the log fallback runs. Missing or unreadable logs leave the historical installed-file behavior in place.

This narrows the false-PASS problem but does not establish complete success from the absence of a matching log line. It also does not change the FAIL recorded for skipped directories. Integration and deployment remain pending, and the historical records keep their recorded values.

Sources:
Proposed implementation: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Upstream native reports: https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py
-->

---

<!-- _class: references backup -->

## Backup: contribution references

- [#277: public Python API](https://github.com/kernelci/kci-dev/pull/277)
- [#307: shared RegressionReport](https://github.com/kernelci/kci-dev/pull/307)
- [#321: exact issue date ranges](https://github.com/kernelci/kci-dev/pull/321)
- [#327: compare and gate configuration](https://github.com/kernelci/kci-dev/pull/327)
- [#330: shared issue reports and six MCP tools](https://github.com/kernelci/kci-dev/pull/330)
- [#332: MCP tool annotations](https://github.com/kernelci/kci-dev/pull/332)
- [Pipeline #1630: separate patchset tarball processing](https://github.com/kernelci/kernelci-pipeline/pull/1630)
- [Dashboard #2084: kci-dev command generator](https://github.com/kernelci/dashboard/pull/2084)

Status date: 5 December 2026

<!--
These links identify recent authored contributions in the common client and surrounding integration. #321 added explicit issue date boundaries. Pipeline #1630 merged on 5 October and excluded patchset nodes from normal checkout tarball processing. Dashboard #2084 merged on 24 September and updated the kci-dev command generator.

Both #330 and #332 merged on 3 December. The former adds shared checkout issue reporting and six MCP tools. The latter adds metadata hints while preserving the existing credential conditions for local actions. They now ship in v0.1.13, along with the MCP dependency update in #334.

Sources:
v0.1.13: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
MCP compatibility: https://github.com/kernelci/kci-dev/pull/334
b4 development work: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Legacy selftest correction: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
-->

---

<!-- _class: references backup -->

## Backup: evidence and application references

- [Release-review source](https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md)
- [Patchwork integration source](https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md)
- [Recorded stable and CIP comparisons](https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json)
- [Recorded CIP patchset recovery](https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json)
- [CIP selftest build log](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz)
- [CIP selftest artifact manifest](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json)
- [LPC 2026 Testing MC report](https://lpc.events/blog/current/index.php/2026/10/20/lpc-2026-kernel-testing-mc/)

Full source links and interpretation notes accompany each slide.

<!--
The historical comparison captures preserve the original selection, collection date and report scope. The public live services may later return different information or no longer retain a record. The immutable repository links are the references for the October examples.

The November CIP case is grounded in the parent build, individual build.kselftest records and the published build artifacts. Its conclusion is limited to the observed status and artifact discrepancies. No claim of a reproduced runtime kernel regression is made.
-->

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

I created kci-dev and lead its development. I also lead the Gentoo Kernel Project and contribute to KernelCI infrastructure and CIP testing. The public Python API, comparison reports and MCP integrations make KernelCI evidence available inside the tools developers already use. Today I will follow the questions that evidence needs to answer, show that the reporting failure also appears outside CIP, then return to the opening CIP build with a report and a proposed correction in kernelci-core.

The published session title is “Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI”. Relevant upstream changes were checked on 6 December 2026. The runnable examples remain pinned to kci-dev v0.1.13; current main adds the gate guide and documentation improvements. Recent dashboard changes improve commit navigation, checkout scope and access to full paths. The cross-tree comparison, b4 capture, plugin review status, plugin query examples and generic kernelci-core proposal are dated 6 December. Historical examples retain their original collection dates.

Sources:
Session details: https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html
Author and project roles: https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html
-->

---

<!-- _class: takeaway -->

## What this talk is about

**Investigate KernelCI results and decide what to do next.**

We will connect results, logs and artifacts through kci-dev, b4, the Python API and MCP, then turn the findings into a shareable report.

CIP anchors the story, with examples from other kernel trees. We will finish with a proposed kernelci-core change for more accurate suite build results.

<!--
Give the audience the purpose of the talk before the detailed agenda. The main subject is investigating KernelCI evidence from the tools developers already use, keeping the selected revision and full result identity attached to the findings.

CIP supplies the central investigation. The other kernel-tree samples show the wider relevance, while the stable-review walkthrough demonstrates how a maintainer carries evidence between interfaces. We will return to CIP for the compiler reproduction and the separate reporting proposal.

The intended outcome is practical: know where to look beyond a status field, explain what the evidence supports, and identify the next action. The producer correction gives this investigation a concrete conclusion.
-->

---

## Main topics

1. **What PASS means:** the CIP case and other kernel trees.
2. **Comparing revisions:** regressions, gates and coverage.
3. **Maintainer workflows:** b4, kci-dev and Python API.
4. **MCP investigations:** connected clients and HTML reports.
5. **Reproducing a fix:** the memfd compiler failure and rebuild.
6. **Improving results:** the kernelci-core reporting proposal.

<!--
Use this as a quick map of the main talk. Start with what the recorded result actually describes. Then compare revisions and consider coverage before following one stable-review commit through b4, kci-dev, a report and the Python API.

The MCP examples show how a compatible client reaches the same evidence and produces a shareable report. Return to the CIP case for the compiler demonstration and the independent reporting replay, then explain the proposed generic kernelci-core collector.

The audience-selected board demonstration remains optional backup material. For now, move straight into the CIP record and ask what its PASS establishes.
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

This is the CIP linux-5.10.y-cip branch at bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The parent build is maestro:6b097cc9286e1965eccb32af. The two suite records end in 391a for memfd and 3930 for sparc64. These are historical observations, checked again on 6 December 2026.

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

The log contains 1,138 implicit function declaration errors. The 67 stored suite records were checked on 6 December 2026. The next slide asks whether the same false suite-build PASS appears in other kernel trees. Before comparing results or automating a response, we have to preserve what operation each result actually describes.

Sources:
Selftest build records: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb38fa
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
-->

---

<!-- _class: tree-comparison -->

## Which trees showed a false PASS?

**Individual selftest build records**, checked 6 December 2026

| Tree and selected revision | False suite-build PASS | Sample |
| :--- | :--- | :--- |
| Stable `v5.10.276` | **Present: 8 suites** | 1 build, 67 records |
| CIP `v5.10.275-cip80` | **Present: 8 suites** | 1 build, 67 records |
| Stable-rc `linux-6.6.y` | **Present: 3 suites** | 1 build, 97 records |
| Linux-next `next-20261204` | **Not found in sample** | 3 builds, 450 records |
| Mainline `d14d00a5fea1` | **Not found in sample** | 1 build, 148 records |
| Android `android13-5.10` | **Not assessed** | No suite build records |

<p class="sample-scope">“Not found” means no false PASS was identified. Failed suites can still be present.<br>These findings apply only to the selected builds.</p>

<div class="sources"><a class="companion-local" href="examples/Tree_Build_Status.html">Tree comparison and evidence</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/Tree_Build_Status.html">Tree comparison and evidence</a> Checked 6 December 2026</div>

<!--
CIP is our detailed investigation. Now ask whether this reporting failure is confined to CIP. The inspected upstream stable and stable-rc builds show that it is not. These independent tree samples broaden the relevance of the CIP case without claiming that every kernel tree or build is affected.

Define the problem before reading the table: an individual selftest suite reports PASS even though its original build evidence records a failed target. A parent archive being produced while a child correctly reports FAIL is a different situation and is not counted here.

Stable uses v5.10.276 at 07cb8213d114e4f92a680fdc0c8466a7f4cb23e7. CIP uses v5.10.275-cip80 at bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. Each ARM64 GCC 14 sample contains eight affected suites among 67 records.

The stable-rc row uses the same b0c1855e4ea966753189f251d526cdd52d3372f9 linux-6.6.y commit as the b4 workflow overview later in the main talk. Its ARM64 GCC 14 build maestro:6b12a0241849c4b872a19784 has 97 suite records. hid, mm and net report PASS despite explicit make failures. These suite-build records are separate from the runtime watchdog result selected in the b4 walkthrough.

Linux-next is next-20261204 at 29beb21c21ada7207692b2d69fc58dcd15dab6e9. The three samples are ARM64 GCC 14, ARM GCC 14 and x86_64 Clang 21, totalling 450 records. Mainline is d14d00a5fea1ee2540be6a2238314b7ba1e41f86, ARM64 GCC 14, with 148 records: 138 PASS, 3 FAIL and 7 SKIP. kexec, prctl and vfio failed and each reports FAIL. These samples provide version-1 native build reports. Their suite statuses agree with the recorded build/install exit statuses and installed-file evidence. This limited observation does not exclude a problem in another build, configuration, revision or reporting path.

Make the distinction explicit: no false PASS means no failed suite was incorrectly labelled PASS in the inspected records. It does not mean every suite built successfully. Next, compare CIP memfd with mainline vfio and show the reporting code that preserves individual failures.

Android common android13-5.10 at 1e78a68a8f974ec6f1723e225894feac15741a07 is not assessed. The inspected ARM64 GCC 14 build maestro:6b0e15a6286e1965eceb7e48 exposes baseline job children but no selftest build child or per-suite build records. Even though its configuration name contains kselftest, that is insufficient evidence to put No in this row.

The comparison concerns recorded selftest builds. It does not establish runtime success, newly introduced regressions or overall tree health. Full source coordinates and record IDs are in the linked companion.

Sources:
Tree comparison and evidence: examples/Tree_Build_Status.html
Machine-readable observations: examples/Tree_Build_Status.json
Kernel selftest build-report semantics: https://docs.kernel.org/dev-tools/kselftest.html#recording-suite-build-results
-->

---


<!-- _class: table suite-comparison -->

## Mainline failures remained visible

| Suite build | What the evidence shows | Reported result |
| :--- | :--- | :--- |
| CIP<br>`build.kselftest.memfd` | Compilation failed.<br>Some scripts remained. | **PASS**<br>Incorrect |
| Mainline<br>`build.kselftest.vfio` | A build step returned `2`.<br>The report preserved it. | **FAIL**<br>Correct |

Mainline sample: **138 PASS, 3 FAIL, 7 SKIP**

**Three suites failed. All three were reported as FAIL.**

<p class="comparison-scope">Selected ARM64 / GCC 14 builds. These records describe building selftests.</p>

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">CIP memfd record</a><a href="https://api.kernelci.org/viewer?node_id=6b14e50a1849c4b872b45c58">Mainline vfio record</a><a class="companion-local" href="examples/Tree_Build_Status.html">Sample evidence</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/Tree_Build_Status.html">Sample evidence</a></div>

<!--
Both examples contain a failed selftest build step. CIP memfd reports PASS despite compiler errors and missing binaries. Mainline vfio reports FAIL because its native report includes a nonzero build status.

The CIP revision is bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71, build maestro:6b097cc9286e1965eccb32af, suite record maestro:6b0982bc286e1965eccb391a. Mainline is d14d00a5fea1ee2540be6a2238314b7ba1e41f86, build maestro:6b14cfcb1849c4b872b3a60c, suite record maestro:6b14e50a1849c4b872b45c58. Both builds use ARM64 and GCC 14. These illustrate reporting behavior, without being a controlled comparison of the same suite or revision.

Mainline's 148 suite records contain 138 PASS, 3 FAIL and 7 SKIP. kexec, prctl and vfio failed and each reports FAIL. No false PASS was identified in these inspected records. This does not mean every suite passed, and it does not certify other mainline builds. These are selftest build results, without establishing runtime execution or success.

The installed-file fallback in the inspected kernelci-core source fits the CIP evidence, but the exact producer revision deployed inside that historical build container remains unestablished. Keep that attribution qualified.

Sources:
Recorded suite results and counts: examples/Tree_Build_Status.json
CIP memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Mainline vfio record: https://api.kernelci.org/viewer?node_id=6b14e50a1849c4b872b45c58
Mainline report: https://files.kernelci.org/kbuild-gcc-14-arm64-6b14cfcb1849c4b872b3a60c/build_kselftest_report.tsv
Inspected producer: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
-->


---


<!-- _class: workshop vfio-evidence -->

## vfio keeps its first build failure

<div class="identity">Mainline <code>d14d00a5fea1</code>, ARM64 / GCC 14<br><code>build.kselftest.vfio</code> / <code>maestro:6b14e50a1849c4b872b45c58</code></div>

<div class="evidence-columns">
<div>
<h3>Recorded exit statuses</h3>
<pre><code>all      vfio    2
all      vfio    0
install  vfio    0
install  vfio    0</code></pre>
</div>
<div>
<h3>Why FAIL is correct</h3>
<p>The first <code>all</code> step failed with exit <code>2</code>.</p>
<p>The later steps returned <code>0</code>.</p>
<p><strong>The earlier failure still counts.</strong></p>
</div>
</div>

KernelCI reports **FAIL** because at least one recorded step failed.

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-6b14cfcb1849c4b872b3a60c/build_kselftest_report.tsv">Original build report</a><a href="https://api.kernelci.org/viewer?node_id=6b14e50a1849c4b872b45c58">vfio result</a><a href="https://docs.kernel.org/dev-tools/kselftest.html#recording-suite-build-results">Report semantics</a></div>

<!--
These are the four vfio records from the original mainline build report, in recorded order. Columns are phase, suite and exit status. Tabs are expanded for readability. The first all step returns 2. The repeated all step and both install records return 0. The suite result remains FAIL.

Installation depends on all, so the build phase can appear again during installation. Runlist generation also contributes install records. Read every record for the suite: a later successful step cannot erase an earlier failure. The report alone does not identify the underlying compiler or environment cause, or establish a runtime kernel regression.

This is what correctly represented failures means in the mainline sample. The report preserves evidence even when later steps succeed. Next, show the top-level kselftest Makefile change that makes these records available.

Sources:
Original report, vfio rows: https://files.kernelci.org/kbuild-gcc-14-arm64-6b14cfcb1849c4b872b3a60c/build_kselftest_report.tsv
Mainline vfio result: https://api.kernelci.org/viewer?node_id=6b14e50a1849c4b872b45c58
Native report rules: https://docs.kernel.org/dev-tools/kselftest.html#recording-suite-build-results
-->


---


<!-- _class: workshop reporting-code -->

## Recording alone cannot guarantee PASS

`tools/testing/selftests/Makefile`\
CIP `bd8b111` compared with mainline `d14d00a`

```diff
- [ $$? -eq 0 ] && ret=0;
+ status=$$?;
+ $(call ksft_record_build_status,all,$$TARGET);
+ [ $$status -eq 0 ] && ret=0;
```

<p class="small-note">Relevant status-handling excerpt. The surrounding loop is omitted.</p>

**Unchanged policy:** one successful target can make the overall build succeed.

**KernelCI must require:** successful build and install records, with no failures.

**Missing or unusable report:** installed files alone cannot justify PASS.

<div class="sources"><a href="https://gitlab.com/cip-project/cip-kernel/linux-cip/-/blob/bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71/tools/testing/selftests/Makefile">CIP Makefile</a><a href="https://github.com/torvalds/linux/blob/d14d00a5fea1ee2540be6a2238314b7ba1e41f86/tools/testing/selftests/Makefile">Mainline Makefile</a><a href="https://github.com/torvalds/linux/commit/39261b797f40e5ac29d1bb85a676f74cbfd55e9e">Upstream reporting change</a><a href="https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py">KernelCI report reader</a></div>

<!--
The excerpt isolates status handling after a recursive suite make. It is a focused comparison, not a complete patch to apply. The old CIP loop uses the recursive make's status to update aggregate success. Mainline saves that status and records it before updating the aggregate. Installation has corresponding reporting, including runlist generation. Mainline declares KSFT_BUILD_REPORT_VERSION as 1 and includes build_report.mk. The sampled CIP Makefile has neither declaration nor recorder.

Upstream commit 39261b797f40e5ac29d1bb85a676f74cbfd55e9e adds this optional reporting through KSFT_BUILD_REPORT. The helper writes phase, suite and exit status. The sampled mainline KernelCI build enabled it.

Both inspected Makefiles intentionally permit overall success when at least one target succeeds, preserving coverage from other suites. Both also support FORCE_TARGETS=1, which aborts at the first failure. Reporting retains that policy while exposing individual failures to the result producer.

Recording alone cannot guarantee a justified suite PASS. In the kernelci-core revision cited here, a usable report preserves every recorded nonzero status, as the previous vfio example shows. However, the native reader combines build and install statuses without requiring both phases. It can accept a successful install record and an installed script as PASS even when the build record is missing. It also ignores malformed rows. An empty or unusable native report returns to the installed-file fallback. These are limits of the inspected reader, not evidence of another false PASS in the sampled mainline build.

The requirement on this slide is a needed safeguard: require valid build and install records, retain any earlier failure, and check the corresponding installed artifacts before assigning PASS. Missing or unusable evidence must not become success merely because files exist. This includes the native report path. The proposed legacy collector requires both phases, but its native reader still has the completeness gap described here.

The memfd header correction later in the talk fixes compilation. The reporting change preserves evidence, which KernelCI must use correctly when assigning the suite result. Installed scripts alone cannot prove a complete build. kci-dev and MCP expose the records for investigation; they do not manufacture missing statuses.

CIP could backport native reporting, subject to integration on that branch. The separate kernelci-core proposal collects build and install exits when supported native reporting is absent. It selects by capability, not tree name or kernel age. Neither route rewrites historical records or establishes runtime success.

Sources:
CIP Makefile: https://gitlab.com/cip-project/cip-kernel/linux-cip/-/blob/bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71/tools/testing/selftests/Makefile
Mainline Makefile: https://github.com/torvalds/linux/blob/d14d00a5fea1ee2540be6a2238314b7ba1e41f86/tools/testing/selftests/Makefile
Native recorder: https://github.com/torvalds/linux/blob/d14d00a5fea1ee2540be6a2238314b7ba1e41f86/tools/testing/selftests/build_report.mk
Upstream change: https://github.com/torvalds/linux/commit/39261b797f40e5ac29d1bb85a676f74cbfd55e9e
Aggregate policy and report semantics: https://docs.kernel.org/dev-tools/kselftest.html#requiring-all-targets-to-build-successfully
Native report parsing and suite classification: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
Native and legacy report validation in the proposal: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py
Proposed collector: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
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

kernelci-core can use per-suite exit statuses when the kernel supplies a usable build report. Its older fallback checks installed files. Any file under a suite can produce PASS, even when another target failed. That inspected behavior fits the CIP and upstream stable evidence, although we have not established the exact source revision inside the historical build container.

Keeping build.kselftest in the result path makes the phase visible. We also need the producer to preserve failures within that phase. Later in the main talk, we replay the original CIP artifacts through a proposed kernelci-core correction for builds without usable native reports. The conclusion explains the newer proposal to collect build and installation statuses for every legacy suite; the backups retain the reporting details.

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
A kci-dev command, a release report and an MCP client can start from the same public interface. That lets the work of retrieving and comparing evidence live in one place.

The architecture connects several user interfaces to a common Python layer. The kci-dev comparison and gate commands, the release-review application, and the MCP compare_checkouts tool all use the public client. KernelCIClient fetches the requested result sets and can use RegressionReport to classify them.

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

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json">Recorded comparison and full hashes</a></div>

<!--
A lower failure count looks encouraging. Before accepting that impression, ask whether the candidate ran the same work and whether any matching test became worse.

This is a historical report, not a live count. The baseline is commit 79643295eba17affbd16ca97f3ef04c90266b28c and the candidate is a91a6aa9253c64936f0bd8273a2a3c11522ec9c3, on linux-6.6.y. The recorded candidate corresponds to the v6.6.158 report.

Failed test counts fell from 1,093 to 951. But the execution populations also changed: there were fewer builds, more boots, and more tests. Comparing only the aggregate failure total hides those changes.

The identity-based comparison retained one regression candidate. It also contained 870 persistent failures, 2,573 new entries and 1,047 missing entries. These are execution classifications across the report, and should not be read as unique defect counts. The report's assessment was REVIEW_REQUIRED.

The useful next step is to match individual observations. That is how the report finds the regression candidate hidden by the improved total.

Sources:
Recorded comparison and full hashes: https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
-->

---

<!-- _class: table -->

## Match comparable results to find regressions

Fewer failures can simply mean fewer results.

Illustrative comparisons of a baseline and a candidate:

| Baseline (`base`) | Candidate (`head`) | Interpretation |
| :--- | :--- | :--- |
| PASS | FAIL | Regression candidate |
| FAIL | FAIL | Failure already present |
| FAIL | No comparable result | Cannot claim a fix |

Match **test path, kind and origin**, plus the **build environment**.

Environment: platform, architecture, compiler and configuration.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Identity implementation</a></div>

<!--
The previous slide showed a lower failure count that still contained a regression candidate. Totals alone cannot tell us whether the candidate improved: fewer failed results may reflect fewer observations. Matching lets us ask whether a comparable result changed between the baseline and candidate revisions.

The three rows are illustrative comparisons. A matching PASS followed by FAIL identifies a regression candidate to investigate. FAIL on both revisions means a failure was already present, without proving that both failures have the same cause. A baseline FAIL with no comparable candidate result does not establish a fix. Missing results can reflect unfinished jobs, changed coverage or unavailable records; they do not by themselves prove that a test never ran.

These examples introduce the comparison. History can refine its classification, as the next slide explains. The result labels remain investigation signals, without establishing that the new revision caused the failure.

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

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json">Recorded candidate and result IDs</a></div>

<!--
Here is the payoff from matching the evidence. The reviewer has a concrete test to inspect even though the overall failure count improved.

The regression candidate has a concrete identity and links to both observations. The baseline test ID is maestro:6aa951a120239ade903b8b85 and the candidate test ID is maestro:6ac10d6da3f195e1aa2b706c. The full configuration is retained in the JSON, including the Chromebook and module-compression settings.

This is enough to identify what a maintainer should inspect next. It is not enough to assign causality to a patch. Logs, environmental conditions and further reproduction can change the interpretation.

The report keeps the candidate even though the overall number of failed tests fell. That is the useful behavior: direct the reviewer to a specific change in observations while preserving uncertainty about cause and overall coverage.

A useful release report carries this identity and its evidence links into the review, together with the limits of the comparison.

Sources:
Recorded candidate and result IDs: https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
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

The release-review application is a concrete example of importing kci-dev into a separate tool. It uses the public client directly and preserves the library's comparison classifications rather than invoking kci-dev commands and parsing text.

It adds presentation and workflow responsibilities: retaining observations, tracking issue lookup budgets, gathering selected details and writing HTML with the complete JSON alongside it. An empty known_issues list is meaningful only when the corresponding lookup succeeded. A failed or skipped lookup must remain visible.

The application does not trigger jobs or approve a release. Its required_coverage field is not_assessed and release_approved is false. Those explicit fields let another consumer understand the report's scope without inferring a broader guarantee from a green status.

Show the concrete report excerpt next. It keeps the same revision pair and watchdog result IDs visible. Then move to the gate: a CI workflow can use the same categories to decide when to stop for review.

Sources:
Application source and behavior: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md
Report implementation: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py
-->

---

<!-- _class: release-review-example -->

## Release-review report: one regression candidate

<div class="release-review-panel">
<p class="release-review-label">kci_release_review · linux-6.6.y · 15 October 2026 · excerpt</p>
<div class="release-review-status"><strong>REVIEW REQUIRED</strong><br>Required coverage: not assessed. No release approval.</div>
<p class="release-review-path"><code>kernelci_watchdog_reset.wdt-reset.wdt-get-timeout</code></p>
<table><thead><tr><th>Base revision and result</th><th>Head revision and result</th></tr></thead><tbody><tr><td><code>79643295eba17affbd16ca97f3ef04c90266b28c</code><br><strong>PASS</strong><br><a href="https://dashboard.kernelci.org/test/maestro%3A6aa951a120239ade903b8b85"><code>maestro:6aa951a120239ade903b8b85</code></a></td><td><code>a91a6aa9253c64936f0bd8273a2a3c11522ec9c3</code><br><strong>FAIL</strong><br><a href="https://dashboard.kernelci.org/test/maestro%3A6ac10d6da3f195e1aa2b706c"><code>maestro:6ac10d6da3f195e1aa2b706c</code></a></td></tr></tbody></table>
<p class="release-review-limit">Known-issue lookup was <strong>disabled</strong> in this capture.</p>
</div>

Next: make a CI check flag regression candidates from this comparison.

<div class="sources"><a class="companion-local" href="examples/release-review/report.html">Open the saved HTML report</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/release-review/report.html">Open the saved HTML report</a><a class="companion-local" href="examples/release-review/report-excerpt.json">Saved JSON excerpt</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/release-review/report-excerpt.json">Saved JSON excerpt</a><a href="https://aliceinwire.github.io/kci_release_review/release-kernel-linux-6-6-y-v6-6-158/report.json">Full published JSON</a></div>

<!--
This is a concrete excerpt of kci_release_review's published linux-6.6.y report, collected on 15 October 2026 at 08:31:24 UTC with kci-dev 0.1.11. It compares exactly the same revisions and preserves the same watchdog source IDs as the 5 October comparison shown earlier. It is a separately dated published capture, not a new test run. The runnable setup elsewhere in the talk remains pinned to v0.1.13.

Start with REVIEW_REQUIRED and its limits. Required coverage and pending jobs have not been assessed, and release_approved is false. Then follow the two full commit hashes to the recorded PASS and FAIL observations. The test is kernelci_watchdog_reset.wdt-reset.wdt-get-timeout on mt8195-cherry-tomato-r2, ARM64 GCC 14. The excerpt preserves the full path; the full report also carries the configuration and occurrence number.

The report has one regression candidate, but this is not the complete change set: its totals also contain one fixed result, 870 persistent failures, 2,573 new executions and 1,047 missing executions. The HTML limits displayed rows per category. The complete published JSON retains 4,492 comparison entries, while the bundled JSON excerpt contains only the selected fields and this candidate and explicitly records that scope.

Known-issue lookup was disabled in this capture, with zero requests. Its empty known_issues list must not be interpreted as no known issue. The report also says supplemental details and logs were not expanded for 951 failing result IDs. This example demonstrates a report that carries the evidence and its limits, not a completed root-cause analysis or approval to release.

Open the saved HTML for the report's full presentation and source links. It is a copy of the published output with only the relative report.json link resolved to its original online location. The HTML and selected JSON excerpt are bundled for offline use; the complete JSON link requires a connection. The slide reformats the selected fields for readability. The saved excerpt records source URLs and hashes.

The report gives a maintainer a concrete regression candidate to investigate. Continue with: We have identified a regression candidate. Now we want our CI workflow to flag this kind of change automatically and stop for review. That is where kci-dev results gate comes in. The report and the gate are separate consumers of kci-dev comparison data; the gate queries the Dashboard and does not read this HTML report. The next slide makes the connection explicit by keeping the same baseline and candidate revisions in the command.

Sources:
Published HTML report: https://aliceinwire.github.io/kci_release_review/release-kernel-linux-6-6-y-v6-6-158/report.html
Published full JSON: https://aliceinwire.github.io/kci_release_review/release-kernel-linux-6-6-y-v6-6-158/report.json
Saved selected fields: examples/release-review/report-excerpt.json
Report renderer: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/html_report.py
-->

---

<!-- _class: workshop code -->

## Flag the same revisions with kci-dev gate

Use the **same baseline and candidate** as the release-review report.

```bash
gate_status=0
kci-dev results gate \
  --giturl https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git \
  --branch linux-6.6.y --origin maestro \
  --base 79643295eba17affbd16ca97f3ef04c90266b28c \
  --head a91a6aa9253c64936f0bd8273a2a3c11522ec9c3 \
  --fail-on regression --format json \
  > gate-report.json || gate_status=$?
```

Observed: **1 regression candidate** · `incomplete: false` · **exit 1**.

<p class="small-note">Dashboard query, 7 December 2026 (JST). The CI job can use this status to request review.</p>

<div class="sources"><a class="companion-local" href="examples/gate-release-review.sh">Complete shell example</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/gate-release-review.sh">Complete shell example</a><a href="https://kci.dev/gate/">kci-dev gate guide</a></div>

<!--
The previous slide gives a maintainer the evidence. This command asks kci-dev to compare the same baseline and candidate and apply one explicit policy: flag regression candidates. Read the two hashes back to the report so the audience can follow the same investigation into a CI job.

This is an actual Dashboard query made on 7 December 2026 at 03:51 JST with kci-dev 0.1.13, separately from the report's historical 15 October capture. It returned exit status 1, incomplete false and counts of regression 1, fixed 1, unstable 0, persistent_fail 870, new 2573 and missing 1047. The single regression kept the same watchdog PASS result maestro:6aa951a120239ade903b8b85 and FAIL result maestro:6ac10d6da3f195e1aa2b706c. This query did not run any new tests. Later queries may differ as results or tree history change.

The --fail-on regression policy means those 870 persistent failures do not by themselves trigger this gate. Other categories remain in gate-report.json for review. The chosen category is a workflow policy, not proof of a root cause. A report marked incomplete takes precedence over the selected category and exits two.

The command writes the complete comparison as JSON. Capturing the nonzero status with || gate_status=$? retains it even inside a shell using set -e. The complete linked example explains the outcome and exits with that same status; a CI artifact-upload step should retain gate-report.json even when the step fails. The next slide explains where that check is useful.

The gate queries comparison data through kci-dev's public client. It does not consume the saved HTML or the application's REVIEW_REQUIRED assessment, and does not automatically fetch known issues. Required coverage and job completion remain separate checks. The public Dashboard query does not require a KernelCI token.

Sources:
Complete shell example: examples/gate-release-review.sh
Gate guide: https://kci.dev/gate/
Pinned gate implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
Original report selection and observations: examples/release-review/report-excerpt.json
-->

---

<!-- _class: diagram -->

## Use kci-dev gate in your CI workflow

![width:1000](diagrams/gate-decision.svg)

**Use in:** release checks, downstream updates, scheduled comparisons.\
Retain the JSON; check required coverage and job completion separately.

<div class="sources"><a href="https://kci.dev/gate/">New gate guide</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">Gate implementation</a></div>

<!--
The previous command turns the same revision comparison into a policy signal. A CI job can return that exit status, retain the JSON as an artifact and stop automatic promotion when review is needed. The gate supplies the status; the surrounding workflow decides what happens next.

Three useful applications are release-candidate checks before maintainer review, downstream kernel updates against the currently used baseline, and scheduled comparisons after expected results arrive. In each case, the chosen policy can flag new regression candidates even when the total number of failures has decreased. The example selects regression only, so existing persistent failures do not by themselves trigger it. This is not an automatic release approval.

Use examples/gate-release-review.sh for the complete shell example, including exit "$gate_status". Configure the CI artifact-upload step to run even when the gate step fails. An exit status of two needs investigation of missing data or command errors rather than being presented as a confirmed regression.

It checks incompleteness first. An incomplete comparison or command error exits two. A complete report containing a selected failure category exits one. Otherwise the command exits zero.

The default category is regression. Supplying --fail-on replaces that default, so include regression explicitly if it remains part of the policy. A caller can also select missing or unstable. A deliberately removed job can appear as missing without being a kernel defect. Missing is a comparison category; it does not itself mark collection incomplete.

Zero means the selected categories did not trigger for a report not marked incomplete. Empty but successful responses can also produce zero. It cannot establish that every required test ran. Keep the JSON report alongside the exit code. The gate neither submits jobs nor polls for completion. A later run may be needed after jobs finish.

The gate guide merged on 6 December documents these existing behaviors; this is not a new gate implementation or release. Use --format json, not --json. Supply both baseline and candidate hashes, or omit both to select the newest two Dashboard checkouts. Those need not be adjacent Git commits. The recent tree history is not automatically pinned to an explicitly selected older head. Known issues are not fetched or exempted by the gate.

The gate does not schedule testing. A patch without results needs a separate submission workflow, which is the next example.

Sources:
Gate guide: https://kci.dev/gate/
Pinned gate guide: https://github.com/kernelci/kci-dev/blob/51af64a3c52487d4860176bc0bb44c66bb85560a/docs/gate.md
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

<div class="sources"><a href="https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json">Recorded terminal evidence and provenance</a></div>

<!--
This October CIP example is a separate recorded patch run. Its successful terminal jobs let us test the assumption that a completed run gives us a complete comparison.

This capture recovered the terminal state of an existing staging run. Public API snapshots were replayed through the unmodified collector. Local run metadata was reconstructed, so the capture is not presented as the original invocation's untouched output. No new submission was made during recovery.

The patch application and two descendant build records had completed with pass. However, the baseline subtree included many runtime jobs and tests that were absent from this patched run. The comparator retained 3,699 missing entries, as well as ambiguous and incomplete baseline observations.

Those counts do not mean 3,699 required tests failed. They show that the selected observation sets did not support a complete comparison. The application consequently retained EVIDENCE_INCOMPLETE, with required coverage still not assessed. Terminal jobs and complete comparison evidence are different properties.

The lesson matches the opening build: success applies to particular work. A kernel build PASS cannot stand in for runtime tests that are absent from the patched run.

Sources:
Recorded terminal evidence and provenance: https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json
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

## b4 reports the linked commit's results

**6.6.164-rc1 review, captured 6 December 2026**

<div class="b4-capture"><img src="images/b4-kernelci-results-2026-12-06.png" alt="b4 CI results showing 5,096 passes, 345 failures and 251 other results, with an explicit linked-commit scope warning"></div>

Compare with a baseline before attributing failures to the series.

<div class="sources"><a href="https://raw.githubusercontent.com/aliceinwire/presentations/a8999eae0c9ddc168a485a1e7f9961880189f60b/OSSJ_2026/images/b4-kernelci-results-2026-12-06.png">Full b4 capture, 6 December</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py">Development implementation</a></div>

<!--
This capture shows the integration in use while reviewing the 6.6.164-rc1 email series. The reviewer explicitly linked the email revision to commit b0c1855e4ea966753189f251d526cdd52d3372f9 on linux-6.6.y in the linux-stable-rc repository, with origin maestro.

The summary contains 5,096 passes, 345 failures and 251 other results. Builds account for 46 passes and 3 failures. Boots account for 75 passes and no failures. Tests account for 4,975 passes, 342 failures and 251 skips. These are recorded result counts, not distinct bugs or newly introduced regressions.

Point to the scope warning inside the interface. The results cover the entire linked commit, and failures may predate the series. The association is user-supplied. Additional jobs may still be running, so this snapshot does not establish completed coverage.

This is a 6 December capture of the development integration. The slide frames the result block for legibility, and the full original screenshot is linked below. Next, show how the same pinned revision can move from b4 to kci-dev and a shareable report. This is a separate stable-review example; later we return to the CIP investigation in the conversational client.

Sources:
Full b4 capture, 6 December 2026: https://raw.githubusercontent.com/aliceinwire/presentations/a8999eae0c9ddc168a485a1e7f9961880189f60b/OSSJ_2026/images/b4-kernelci-results-2026-12-06.png
Development implementation: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py
Recorded result scope: repository https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable-rc.git, branch linux-6.6.y, commit b0c1855e4ea966753189f251d526cdd52d3372f9, origin maestro
-->

---

<!-- _class: workshop -->

## One stable revision, three interfaces

<div class="identity">stable-rc / <code>linux-6.6.y</code> / origin <code>maestro</code><br>Commit <code>b0c1855e4ea966753189f251d526cdd52d3372f9</code><br>Selected result <code>maestro:6b12a6581849c4b872a1cc88</code></div>

<div class="workshop-grid">
<div class="workshop-card"><h3>1. Review in b4</h3><p><strong>6.6.164-rc1 review</strong><br>User links the email revision to the tested commit.</p><p>5,096 passed<br>345 failed<br>251 other</p></div>
<div class="workshop-card"><h3>2. Use kci-dev</h3><p>Keep the checkout fixed. Select one watchdog failure on the Tomato Chromebook.</p><p>The full path and result ID identify the evidence.</p></div>
<div class="workshop-card"><h3>3. Share a report</h3><p>Ask the KernelCI plugin about that same result.</p><p>Carry its context, evidence and limits into HTML.</p></div>
</div>

The counts cover the whole commit. They do not attribute failures to the series.

<div class="sources"><a href="https://lore.kernel.org/all/20261204100702.047403948@linuxfoundation.org/">Review email</a><a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 development snapshot</a></div>

<!--
Keep this checkout pinned while moving between b4 review, kci-dev and the report. This stable-review example shows how to carry evidence between tools; the main investigation remains the CIP memfd build. The next slide inspects this revision with kci-dev. After the MCP connection and publication context, turn the same result into a report and show a small Python integration.

Start from the 6.6.164-rc1 review email, message ID 20261204100702.047403948@linuxfoundation.org. The exact repository is https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable-rc.git, branch linux-6.6.y, origin maestro, commit b0c1855e4ea966753189f251d526cdd52d3372f9. The b4 capture already shown in the main talk displays this user-supplied association. It does not independently establish that the commit contains exactly those emailed patches.

The 6 December plugin and Python API summary reproduce the capture's counts: builds 46 PASS and 3 FAIL; boots 75 PASS; tests 4,975 PASS, 342 FAIL and 251 SKIP. Summed across categories, that is 5,096 passed, 345 failed and 251 other. These are observations across the commit, not newly introduced regressions.

For this walkthrough, select maestro:6b12a6581849c4b872a1cc88, the watchdog result on mt8195-cherry-tomato-r2. The identity strip keeps this selected result visible throughout the walkthrough. b4 itself shows aggregate counts and the commit link; the selected per-test ID is our investigation choice, not a field displayed by that b4 summary.

The b4 setup and exact kernelci-link command are in the companion page. The integration is the development snapshot 707688002335eae90f47b2c808e71dd55fc2963f, not a claim about an upstream b4 release.

Sources:
Review email: https://lore.kernel.org/all/20261204100702.047403948@linuxfoundation.org/
b4 implementation and setup: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Saved findings: examples/workshop/same-commit-report.html
-->

---

<!-- _class: workshop -->

## Inspect the same revision with kci-dev

<div class="identity">stable-rc / <code>linux-6.6.y</code> / origin <code>maestro</code><br>Commit <code>b0c1855e4ea966753189f251d526cdd52d3372f9</code><br>Selected result <code>maestro:6b12a6581849c4b872a1cc88</code></div>

```sh
COMMIT=b0c1855e4ea966753189f251d526cdd52d3372f9
REPO=https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable-rc.git
kci-dev results summary --origin maestro --giturl "$REPO" \
  --branch linux-6.6.y --commit "$COMMIT" --json
kci-dev results test --id maestro:6b12a6581849c4b872a1cc88 --json
```

| Builds | Boots | Tests |
|---|---|---|
| 46 pass / 3 fail | 75 pass | 4,975 pass / 342 fail / 251 inconclusive |

Selected path: `kernelci_watchdog_reset.wdt-reset.wdt-get-timeout`

<div class="sources"><a href="https://dashboard.kernelci.org/test/maestro%3A6b12a6581849c4b872a1cc88">Selected result</a><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">kci-dev 0.1.13</a></div>

<!--
Continue directly from the stable-review overview. Allow two minutes to inspect the summary and the selected result. Keep the revision fixed for the report and Python example that follow.

Run the summary command first and show the three categories. Do not switch to --latest: that would replace the revision under discussion. `kci-dev results summary` normalizes the raw 251 SKIP results into its inconclusive category. The Python API and plugin retain the raw SKIP count. Compare scope and category mapping, not formatting or identical status labels. The table here uses the categories shown by `kci-dev results summary`.

Then open the selected test with results test --id. Its full path is kernelci_watchdog_reset.wdt-reset.wdt-get-timeout, status FAIL, build maestro:6b129fd91849c4b872a16c22. It ran on mt8195-cherry-tomato-r2 with ARM64 GCC 14 in lava-collabora, on the exact same commit. The record reports lava-test-interactive timed out after 300 seconds.

This is a runtime test record, unlike the build.kselftest.memfd artifact-build record at the beginning of the talk. Keep the distinction explicit. A runtime record with FAIL still does not establish a kernel root cause or a regression caused by this review series.

The saved JSON and linked report preserve the complete repository URL, branch, origin, commit, build ID and result ID. If live counts have changed, explain that results can arrive after a capture and identify the new collection time.

Sources:
Selected result: https://dashboard.kernelci.org/test/maestro%3A6b12a6581849c4b872a1cc88
Public client: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
-->

---

<!-- _class: table -->

## MCP exposes the shared comparison

| Consumer | Entry point |
| :--- | :--- |
| kci-dev | `results compare` and `results gate` |
| Python application | `KernelCIClient.compare_results(...)` |
| MCP client | `compare_checkouts(...)` |

The packaged MCP tool calls the public client directly.

Discover the tools exposed by the deployed server.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Registered MCP comparison tool</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">MCP documentation</a> <a href="https://github.com/kernelci/kci-dev/pull/278">MCP contribution</a></div>

<!--
The next consumer is a conversational client. It can ask for the same comparison used by kci-dev and Python applications.

MCP is another interface to the public client. In the inspected source, compare_checkouts calls KernelCIClient.compare_results and returns the report, including duplicate occurrences and the incomplete flag. The model does not need to invent its own regression classification from a screenshot or aggregate counts.

This tool is part of the packaged server's registered read-only tools. A hosted deployment or a connector may expose a different set. The deployed tool list is the operational contract, so a demonstration should discover capabilities instead of assuming every source-level tool is present everywhere.

The MCP server was contributed by Ben Copeland and builds on the Python API I introduced. Clients discover the tools exposed by the deployed server through MCP.

The next slides distinguish the plugin's publication status from its working connection. First finish the stable-review walkthrough with a report and a small Python integration. Then use actual tool responses for a linux-next summary and selected ARM64 builds, before returning to the opening CIP build and its findings report.

Sources:
Registered MCP comparison tool: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
MCP documentation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
MCP contribution: https://github.com/kernelci/kci-dev/pull/278
-->

---

<!-- _class: mcp-connection -->

## Connect your AI tool to KernelCI

Use any AI tool that supports **remote MCP servers**.

<p class="mcp-url"><a href="https://mcp.kernelci.org/mcp">https://mcp.kernelci.org/mcp</a></p>

1. Add this URL in your tool's MCP settings.
2. Connect and enable the available KernelCI tools.
3. Ask about kernel results and inspect the linked evidence.

**ChatGPT is one example client.**

<p class="mcp-detail">Transport: Streamable HTTP. Setup and available features depend on the client.</p>

<div class="sources"><a href="https://modelcontextprotocol.io/docs/learn/architecture">MCP architecture</a><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">kci-dev MCP documentation</a></div>

<!--
Explain the portability before showing the ChatGPT examples. MCP gives compatible AI applications a common way to discover and call the KernelCI server's tools. The application must support custom remote MCP servers using Streamable HTTP and a protocol version supported by the server. This applies to an AI application's integration capabilities, not to a language model on its own.

Point to https://mcp.kernelci.org/mcp. Attendees can add that address in their client's MCP server or connector settings, connect, and inspect the tools the server advertises. Configuration screens and tool enablement differ between clients, so the slide gives the common connection steps rather than a product-specific menu path.

ChatGPT is the client used for the following demonstrations. Another compatible client can query the same KernelCI evidence through this endpoint. Its presentation, report-generation features and handling of tool responses can differ. Discover the deployed tools instead of assuming that every function in the packaged server is exposed by every connection.

Sources:
Hosted MCP endpoint: https://mcp.kernelci.org/mcp
MCP client-server architecture and Streamable HTTP: https://modelcontextprotocol.io/docs/learn/architecture
kci-dev MCP transport: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
-->

---

<!-- _class: report-request -->

## The KernelCI plugin is in review

**Submission status, 6 December 2026**

![width:1152](images/kernelci-plugin-review-2026-12-06.png)

| Item | Portal status |
| :--- | :--- |
| MCP configuration | **Configured** |
| Review | **In review** |
| Publication | **Not published** |

Estimated review completion: **19 December 2026**

<div class="sources"><a href="https://raw.githubusercontent.com/aliceinwire/presentations/a8999eae0c9ddc168a485a1e7f9961880189f60b/OSSJ_2026/images/kernelci-plugin-review-2026-12-06.png">Plugin submission status, 6 December</a> <a href="https://mcp.kernelci.org/mcp">Hosted MCP endpoint</a></div>

<!--
The submission portal shows the KernelCI plugin configured and in review on 6 December. Publication is still marked Not published. The working MCP connection and the directory publication process are separate states.

The portal estimates review completion on 19 December 2026. That is a review estimate, not an approval or publication commitment. The next examples use responses from an existing connection, collected on 6 December. They do not imply that the plugin is already publicly listed.

Sources:
Plugin submission status, 6 December 2026: https://raw.githubusercontent.com/aliceinwire/presentations/a8999eae0c9ddc168a485a1e7f9961880189f60b/OSSJ_2026/images/kernelci-plugin-review-2026-12-06.png
Hosted MCP endpoint: https://mcp.kernelci.org/mcp
-->

---

<!-- _class: workshop -->

## Turn the same result into a report

<div class="identity">Commit <code>b0c1855e4ea966753189f251d526cdd52d3372f9</code><br>Result <code>maestro:6b12a6581849c4b872a1cc88</code><br>Build <code>maestro:6b129fd91849c4b872a16c22</code></div>

<div class="chat-request"><p class="chat-label">CHATGPT REQUEST · KERNELCI PLUGIN</p><p>Inspect this result and its log. Create an HTML findings report with the revision, environment, evidence links and limits.</p></div>
<div class="chat-response"><p class="chat-label">SAVED OBSERVATION · 6 DECEMBER 2026</p><p><strong>FAIL · Tomato Chromebook · watchdog timeout</strong></p><p>The record says the interactive test timed out after 300 seconds. The full fetched console log has no matching timeout line.</p><p><strong>Next:</strong> inspect the LAVA job and compare a matching baseline. The cause is not established.</p></div>

<p><a class="companion-local" href="examples/workshop/same-commit-report.html">Open the HTML findings report</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/same-commit-report.html">Open the HTML findings report</a></p>

<div class="sources"><a href="https://lava.collabora.dev/scheduler/job/23644226">LAVA job</a><a href="https://files.kernelci.org/watchdog-reset-arm64-mediatek-6b12a4921849c4b872a1b783/log.txt.gz">Console log</a></div>

<!--
Switch to ChatGPT with the KernelCI plugin selected. Use get_test on the pinned result ID, then get_log on that same ID. The plugin response is the evidence; ChatGPT can turn it into an HTML document with source links. The companion report is a saved rendering of the actual plugin response, not a recording of a verbatim conversation.

The record's misc.error_msg is lava-test-interactive timed out after 300 seconds. The complete 250,705-byte console log was fetched with max_bytes=300000, tail=true; truncated, scan_limited and deadline_exceeded are false. It contains boot output but no matching wdt-get-timeout or timeout diagnostic. Do not fabricate a timeout log line. The report distinguishes a record field from corroborating console output and links the LAVA job for follow-up.

Open the HTML report. Point to the full commit, result and build IDs, then the observed failure and collection limits. A maintainer can share this file without losing the identity of the evidence. It does not establish whether the watchdog, harness, board state or kernel caused the timeout, and it does not identify an introducing change.

The report generator is also provided as a Python example. It validates the selected result's coordinates, escapes external text for HTML, and retains the bounds and checksum of the fetched log window. Saved reports are explicitly dated; a live run should carry its own collection time.

Sources:
Result: https://dashboard.kernelci.org/test/maestro%3A6b12a6581849c4b872a1cc88
LAVA job: https://lava.collabora.dev/scheduler/job/23644226
Console log: https://files.kernelci.org/watchdog-reset-arm64-mediatek-6b12a4921849c4b872a1b783/log.txt.gz

Next show how a developer can retrieve this same revision through the public Python API and build an integration around the evidence.
-->

---

<!-- _class: workshop -->

## Build your own KernelCI integration

```python
from kcidev import KernelCIClient

client = KernelCIClient()
data = client.get_summary("maestro", REPO, "linux-6.6.y", COMMIT)
for kind in ("builds", "boots", "tests"):
    counts = data["summary"][kind]["status"]
    print(kind, {k: v for k, v in counts.items() if v})
```

Actual output, 6 December 2026:

```text
builds {'PASS': 46, 'FAIL': 3}
boots {'PASS': 75}
tests {'PASS': 4975, 'FAIL': 342, 'SKIP': 251}
```

<p class="small-note"><code>REPO</code> is the stable-rc URL. <code>COMMIT</code> is <code>b0c1855e4ea966753189f251d526cdd52d3372f9</code>.<br>The downloadable example includes both constants and the HTML renderer.</p>

<div class="sources"><a class="companion-local" href="examples/workshop/index.html#setup">Example code and setup</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/#setup">Example code and setup</a><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">kci-dev 0.1.13</a></div>

<!--
Allow two minutes for this integration example. The same stable-review revision and summary now appear in b4, kci-dev, the plugin report and the public Python API. The QR near the end links the complete code and setup.

Show how little code is needed to read the same summary. REPO is https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable-rc.git and COMMIT is b0c1855e4ea966753189f251d526cdd52d3372f9. The complete summary.py defines those constants and prints the selected branch and full commit before the category lines. It explicitly selects the production dashboard URL. The slide uses the default client endpoint to keep the snippet short; the constructor accepts dashboard_api when an application needs an explicit instance.

The displayed output is from an actual run of kci-dev 0.1.13 on 6 December, not illustrative numbers. Only zero-valued status categories are omitted by the print loop. Builds, boots and tests remain separate. Their counts agree with the plugin capture and b4 summary for the same commit.

The companion also includes review_commit.py, which calls get_summary, get_test and get_log, validates coordinates and renders an HTML report with escaped evidence and collection limits. It accepts --from-json to render a dated saved response offline. Live log retrieval requires DNS and HTTPS access to the artifact host; the saved plugin responses provide an explicit fallback without pretending an unsuccessful fetch was a successful investigation.

Sources:
Public API: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Runnable example: examples/workshop/summary.py
Captured stdout: examples/workshop/summary-output.txt
-->

---

<!-- _class: plugin-example -->

## Ask for a linux-next summary

<div class="chat-request"><p class="chat-label">YOU · EXAMPLE REQUEST</p><p>Summarize linux-next <strong>next-20261204</strong>: builds, boots and tests.</p></div>

<div class="chat-response"><p class="chat-label">CHATGPT WITH KERNELCI</p>
<p class="chat-context"><strong>next-20261204</strong> · <code>29beb21c21ad</code> · origin: maestro</p>
<table class="summary-results" aria-label="Reported linux-next results">
<thead><tr><th scope="col">Results</th><th scope="col">PASS</th><th scope="col">FAIL</th><th scope="col">SKIP</th><th scope="col">Total</th></tr></thead>
<tbody><tr><th scope="row">Builds</th><td>70</td><td>3</td><td>0</td><td>73</td></tr>
<tr><th scope="row">Boots</th><td>193</td><td>18</td><td>0</td><td>211</td></tr>
<tr><th scope="row">Tests</th><td>39,702</td><td>1,716</td><td>5,444</td><td>46,862</td></tr></tbody>
</table>
<p class="chat-takeaway">A snapshot of reported results. Identifying regressions needs a comparison.</p>
</div>

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b12fdcf1849c4b872a51219">Checkout record</a><a class="companion-local" href="examples/KernelCI_Plugin_Examples.html#summary">Open HTML example</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/KernelCI_Plugin_Examples.html#summary">Open HTML example</a> Formatted from KernelCI responses · retrieved 6 December 2026</div>

<!--
Start with an everyday question. The request is a reusable example; the displayed answer is formatted from actual KernelCI plugin responses collected on 6 December, rather than a screenshot of a conversation.

list_trees returned next-20261204 as the latest linux-next master checkout in the three-day query window. Pin that returned revision before querying get_summary. The selected repository is https://git.kernel.org/pub/scm/linux/kernel/git/next/linux-next.git, branch master, commit 29beb21c21ada7207692b2d69fc58dcd15dab6e9, origin maestro. Its checkout began on 4 December at 17:52:15 UTC.

The summary separates builds, boots and tests. It reports 70 passing and 3 failing builds; 193 passing and 18 failing boots; and 39,702 passing, 1,716 failing and 5,444 skipped tests. All other returned status counts are zero. These are reported counts at collection time. They do not prove completed coverage or identify newly introduced regressions.

The example demonstrates list_trees and get_summary on the connected plugin. It does not assume that every tool in the packaged MCP server is exposed by this connection. Now narrow the same checkout to ARM64 builds without losing the revision or the result scope.

Sources:
Checkout record: https://api.kernelci.org/viewer?node_id=6b12fdcf1849c4b872a51219
HTML examples: examples/KernelCI_Plugin_Examples.html#summary
-->

---

<!-- _class: plugin-example plugin-builds -->

## Narrow the question to ARM64 builds

<div class="chat-request"><p class="chat-label">YOU · EXAMPLE REQUEST</p><p>Show me five ARM64 builds from that same checkout, with links.</p></div>

<div class="chat-response"><p class="chat-label">CHATGPT WITH KERNELCI</p>
<p class="chat-context"><strong>5 of 23 matching builds</strong> · next-20261204 · ARM64</p>
<table class="arm64-results" aria-label="Five returned ARM64 build records">
<thead><tr><th scope="col">Configuration</th><th scope="col">Compiler</th><th scope="col">Status</th></tr></thead>
<tbody><tr><td><a href="https://dashboard.kernelci.org/build/maestro:6b13014d1849c4b872a51e0c"><code>defconfig+<wbr>allnoconfig+<wbr>lab-setup</code></a></td><td>gcc-14</td><td><span class="status-pass">PASS</span></td></tr>
<tr><td><a href="https://dashboard.kernelci.org/build/maestro:6b1301511849c4b872a51ea0"><code>defconfig+<wbr>arm64-chromebook+<wbr>CONFIG_ARM64_16K_PAGES=y</code></a></td><td>gcc-14</td><td><span class="status-pass">PASS</span></td></tr>
<tr><td><a href="https://dashboard.kernelci.org/build/maestro:6b1301561849c4b872a52888"><code>defconfig+<wbr>arm64-chromebook+<wbr>CONFIG_ARM64_64K_PAGES=y</code></a></td><td>gcc-14</td><td><span class="status-pass">PASS</span></td></tr>
<tr><td><a href="https://dashboard.kernelci.org/build/maestro:6b1301311849c4b872a51d94"><code>defconfig+<wbr>lab-setup+<wbr>kselftest</code></a></td><td>gcc-15</td><td><span class="status-pass">PASS</span></td></tr>
<tr><td><a href="https://dashboard.kernelci.org/build/maestro:6b13015e1849c4b872a53c9b"><code>defconfig+<wbr>arm64-chromebook+<wbr>CONFIG_RANDOMIZE_BASE=y</code></a></td><td>gcc-14</td><td><span class="status-pass">PASS</span></td></tr></tbody>
</table>
<p class="chat-takeaway">These five report PASS. The full ARM64 set has <strong>22 PASS and 1 FAIL</strong>.</p>
</div>

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b12fdcf1849c4b872a51219">Same checkout</a><a class="companion-local" href="examples/KernelCI_Plugin_Examples.html#arm64">Open HTML example</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/KernelCI_Plugin_Examples.html#arm64">Open HTML example</a> Configuration names link to records · retrieved 6 December 2026</div>

<!--
The follow-up keeps the same repository, branch, commit and origin. list_builds uses arch=arm64, limit=5 and offset=0, requesting the ID, architecture, configuration, compiler, status and start time. Each configuration in the table links to the corresponding build record.

All five returned rows happen to report PASS. The response says that 23 records match, and the full architecture summary reports 22 PASS and 1 FAIL. Do not describe this five-row page as proof that all ARM64 builds passed. The request did not filter for passing results.

This is the same lesson as the opening status label: keep enough context to understand what the answer covers. The HTML companion preserves the full revision, build IDs and start times. Next return to memfd and follow the result into the log.

Sources:
Checkout record: https://api.kernelci.org/viewer?node_id=6b12fdcf1849c4b872a51219
Selected commit: 29beb21c21ada7207692b2d69fc58dcd15dab6e9
defconfig+allnoconfig+lab-setup: https://dashboard.kernelci.org/build/maestro:6b13014d1849c4b872a51e0c
defconfig+arm64-chromebook+CONFIG_ARM64_16K_PAGES=y: https://dashboard.kernelci.org/build/maestro:6b1301511849c4b872a51ea0
defconfig+arm64-chromebook+CONFIG_ARM64_64K_PAGES=y: https://dashboard.kernelci.org/build/maestro:6b1301561849c4b872a52888
defconfig+lab-setup+kselftest: https://dashboard.kernelci.org/build/maestro:6b1301311849c4b872a51d94
defconfig+arm64-chromebook+CONFIG_RANDOMIZE_BASE=y: https://dashboard.kernelci.org/build/maestro:6b13015e1849c4b872a53c9b
HTML examples: examples/KernelCI_Plugin_Examples.html#arm64
-->

---

<!-- _class: plugin-example plugin-evidence -->

## Return to the CIP build in ChatGPT

<div class="chat-request"><p class="chat-label">YOU · EXAMPLE REQUEST</p><p>Did <code>build.kselftest.memfd</code> pass? Check the log and artifacts, then write a findings report.</p></div>

<div class="chat-response"><p class="chat-label">CHATGPT WITH KERNELCI</p>
<p class="chat-context">Stored status: <strong>PASS</strong> · CIP v5.10.275-cip80 · ARM64 · GCC 14</p>
<p class="result-path"><code>kbuild-gcc-14-arm64-510-cip-kselftest.<wbr>build.kselftest.memfd</code></p>
<pre class="evidence-log"><code>memfd_test.c:64:14: error: implicit declaration of function ‘open’
make[1]: *** [../lib.mk:151: /tmp/kci/kernel_build/kselftest/memfd/memfd_test] Error 1</code></pre>
<p class="chat-takeaway"><strong>memfd_test failed to compile.</strong> The manifest lists scripts, but no memfd_test binary. This is build evidence; it does not show a successful runtime test.</p>
</div>

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">memfd record</a><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Selftest log</a><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a><a class="companion-local" href="examples/KernelCI_Plugin_Examples.html#cip">Open HTML example</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/KernelCI_Plugin_Examples.html#cip">Open HTML example</a> Re-read 6 December 2026</div>

<!--
Return to the same CIP build from the opening. This example asks for the investigation to become a report another maintainer can follow. The displayed exchange is formatted from retrieved evidence, with a reusable request above it.

On 6 December, get_build and get_test re-read the build and memfd records. get_log resolved the linked build_kselftest.log.gz through output_files even though the test's log_url and log_excerpt were null. A missing direct log field did not mean there was no log.

get_log returned the first 1,048,576 bytes of a 3,597,329-byte decompressed log and explicitly marked the response truncated. That returned head contains the memfd compiler errors and failed target. The first displayed diagnostic omits its trailing suggestion and warning category. The second line is the failed make target. The full linked log and artifact manifest were also inspected separately; the manifest lists four memfd files, but no memfd_test binary.

This is compilation evidence for linux-5.10.y-cip at bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71, recorded on 27 November. The historical stored status remains PASS. None of these observations establishes successful runtime execution. The next slide shows how to carry those findings into a report.

Sources:
CIP build record: https://api.kernelci.org/viewer?node_id=6b097cc9286e1965eccb32af
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
HTML examples: examples/KernelCI_Plugin_Examples.html#cip
-->

---

<!-- _class: report-example plugin-report -->

## ChatGPT report: findings and next steps

<div class="chat-response">
<p class="chat-label">CHATGPT WITH KERNELCI · FINDINGS REPORT</p>
<h3>Kernel built, memfd compilation failed</h3>
<table aria-label="CIP selftest findings">
<thead><tr><th>Finding</th><th>Evidence and interpretation</th></tr></thead>
<tbody>
<tr><td><code>sparc64</code>: FAIL</td><td>The installer skipped a missing directory. No runtime failure is established.</td></tr>
<tr><td><code>memfd</code>: PASS</td><td>Compiler errors and missing <code>memfd_test</code> show a partial selftest build.</td></tr>
</tbody></table>
<p><strong>Next steps:</strong> preserve the build failure in reporting, backport the memfd header fix, then rebuild and check the binaries.</p>
<p class="chat-takeaway"><strong>Scope:</strong> build evidence. Runtime behavior and required coverage remain unassessed.</p>
</div>

<p class="report-link"><a class="companion-local" href="examples/KernelCI_Plugin_Examples.html#cip">Open the HTML findings report</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/KernelCI_Plugin_Examples.html#cip">Open the HTML findings report</a> · Includes records, log excerpts and follow-up links</p>

<div class="sources"><a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930">sparc64 record</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">memfd record</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Build log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a></div>

<!--
This report answers the opening question. The kernel image built, but memfd_test failed to compile despite the suite's PASS. The log and manifest support that conclusion. The sparc64 log records a skipped directory, which does not establish a runtime failure.

The report retains the historical statuses and explains them separately. The build ran on 27 November. The original CIP report was reviewed on 1 December and its reporting proposal updated on 5 December. The HTML plugin companion adds the 6 December memfd re-read and the upstream header fix, while preserving the earlier report as a dated artifact.

The proposal preserves attributable make failures even when scripts were installed. Deployment remains pending. The upstream memfd header fix is identified later in the talk; backporting it and rebuilding are next steps. Architecture skip handling remains separate, and runtime behavior remains unassessed.

The original known-issue lookups returned no usable payload. The new example does not resolve that association. It gives the maintainer a specific next step without hiding that limitation. Investigating and rebuilding is a recommendation. Submitting new work is a separate action.

Sources:
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

Now complete the CIP investigation with two independent checks: reproduce and fix the compiler failure, then replay the original artifacts through the proposed reporting correction. Keep the native rebuild separate from the historical ARM64 evidence.
-->

---

<!-- _class: workshop -->

## Reproduce the CIP memfd compiler failure

CIP `linux-5.10.y-cip` at
`bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71`

```text
memfd_test.c:64:14: error: implicit declaration of function 'open'
memfd_test.c:90:13: error: implicit declaration of function 'fcntl'
memfd_test.c:415:13: error: implicit declaration of function 'fallocate'
```

| Native GCC 14 build | Before the fix |
|---|---|
| `make` exit status | **2** |
| `memfd_test` | No binary |
| `fuse_test` | No binary |

<p class="small-note">Reproduced on 6 December: GCC 14.2.0, x86_64. The original CI job was ARM64. This check compiles the two targets; it does not execute them.</p>

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Original ARM64 log</a><a class="companion-local" href="examples/workshop/memfd-fix.html">Build evidence and reproduction</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/memfd-fix.html">Build evidence and reproduction</a></div>

<!--
CIP demonstration, slides 37-39: approximately 6 minutes. Follow the findings report with the reproduced compiler failure, the upstream header change and a separate replay of the original reporting evidence.

The reproduction exports the exact CIP commit bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71, including its selftest Makefile and headers. It builds the memfd_test and fuse_test targets through that Makefile using gcc-14, without adding a warning-suppression flag. Before the fix, make returns 2 and neither target produces a binary. The quoted compiler messages are shortened by removing the suggestion and warning-option suffix; the complete logs are in the companion.

The compiler is gcc-14 (Debian 14.2.0-19) 14.2.0, target x86_64-linux-gnu. This reproduces the missing-declaration compiler problem on a native architecture. It is not a rerun of the original ARM64 KernelCI job and does not reproduce the entire selftest packaging environment. No runtime selftest was executed.

Use the saved before.log for a quick demonstration, or run reproduce_memfd.py with the pre-fetched CIP source and a fresh output directory. The script exports the source into that directory and does not change the supplied checkout. It records both exit codes and binary presence. The source download and dependency installation belong in preparation, not the stage demonstration.

Sources:
CIP source revision: https://git.kernel.org/pub/scm/linux/kernel/git/cip/linux-cip.git/commit/?id=bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71
Original ARM64 compiler log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Reproduction: examples/workshop/reproduce_memfd.py
-->

---

<!-- _class: workshop -->

## The upstream header fix builds both targets

Michael Ellerman, **selftests/memfd: Fix implicit declaration warnings**
`1c49e3783f8899555190a49024ac86d3d76633cd`

```diff
-#include <linux/fcntl.h>
+#include <fcntl.h>
```

Apply in `memfd_test.c` and `fuse_test.c`, then rebuild.

| Same source and compiler | Before | After |
|---|---|---|
| `make` exit status | 2 | **0** |
| `memfd_test` / `fuse_test` | Both absent | **Both present** |

<p class="small-note">Verified native x86_64 compilation. Runtime behavior and the original ARM64 job remain unverified.</p>

<div class="sources"><a href="https://github.com/torvalds/linux/commit/1c49e3783f8899555190a49024ac86d3d76633cd">Upstream fix</a><a class="companion-local" href="examples/workshop/memfd-fix.html">Before and after evidence</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/memfd-fix.html">Before and after evidence</a></div>

<!--
This answers exactly which upstream fix is meant: commit 1c49e3783f8899555190a49024ac86d3d76633cd, selftests/memfd: Fix implicit declaration warnings, authored by Michael Ellerman and signed off by Shuah Khan. The patch is from 2020. Attribute it to its author; this demonstration backports existing changes.

Both files replace linux/fcntl.h with the userspace fcntl.h. The latter supplies the required userspace function declarations. The CIP fuse_test.c has an extra adjacent linux/types.h include, so the original patch does not apply unchanged with git apply. The reproduction script applies the same two one-line substitutions to a fresh export and preserves the surrounding CIP code.

Using the same Makefile, GCC 14.2.0 and separate clean output directories, the after-fix build returns 0 and creates both ELF binaries. This verifies the missing-header compilation fix for these two native targets. It does not claim that the full memfd suite ran, the original ARM64 job passed, the kernel image was rebuilt, or a runtime kernel defect was fixed.

The companion contains the runnable reproduction, before and after compiler logs, source and fix hashes, compiler target, exit statuses and binary-presence observations.

Sources:
Upstream fix: https://github.com/torvalds/linux/commit/1c49e3783f8899555190a49024ac86d3d76633cd
Build observations: examples/workshop/memfd-build.json
-->

---

<!-- _class: workshop -->

## Preserve the original failures in reporting

Replay the **unchanged ARM64 log, artifact manifest and 67-suite list**.

| Same historical inputs | Previous fallback | Log fallback replay |
|---|---|---|
| `build.kselftest.memfd` | PASS | **FAIL** |
| Seven other affected suites | PASS | **FAIL** |
| Remaining 59 suite outcomes | Unchanged | Unchanged |

The compiler fix builds new binaries.
The reporting fix preserves evidence that the **original build failed**.

<p class="small-note">Actual local replay of kernelci-core <code>0e739e82</code> → <code>65a7e5b2</code>.<br>The historical dashboard record remains PASS. No results were submitted.</p>

<div class="sources"><a href="https://github.com/aliceinwire/kernelci-core/commit/65a7e5b23f78b31e1818f9206dd249478ed7c612">Proposed reporting correction</a><a class="companion-local" href="examples/workshop/reporting-replay.json">Replay output</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/reporting-replay.json">Replay output</a></div>

<!--
Keep this separate from the new compiler build. The input here is the original ARM64 job's evidence, unchanged: kselftest_targets.txt, kselftest_metadata.json and the complete decompressed build_kselftest.log.gz. No logs from our successful native rebuild are substituted into this replay.

The script loads the real KBuild implementation from parent 0e739e82026f2198b1d5570bf788208fd6062f45 and proposal 65a7e5b23f78b31e1818f9206dd249478ed7c612. It calls _kselftest_suite_results with the same aggregate pass input, representing the existing selftest tarball, and the original /tmp/kci path context. It invokes no submission or upload method. Both revisions receive identical artifact bytes, whose SHA-256 hashes are saved with the result.

The replay changes exactly eight suites from pass to fail: android, arm64, bpf, core, drivers.dma-buf, memfd, rseq and vm. The other 59 outcomes are unchanged. This earlier fallback is generic: it maps attributable failed make targets to the expected suite list, without special-casing memfd. It recognizes those failures even when scripts or another binary were installed in the suite directory. Native reports remain authoritative when available.

The 6 December collector adds per-suite build and installation status records for future builds. This historical replay remains pinned to the earlier 4 December log fallback; it cannot reconstruct missing exit statuses or establish the new collector's SKIP decision.

This is an observed local replay of a published proposal, not a claim that the change is merged or deployed. The stored memfd dashboard record maestro:6b0982bc286e1965eccb391a retains its historical PASS. A correct report can preserve that recorded label and still explain why the evidence contradicts it.

Sources:
Proposed reporting correction: https://github.com/aliceinwire/kernelci-core/commit/65a7e5b23f78b31e1818f9206dd249478ed7c612
Replay program: examples/workshop/replay_reporting.py
Full replay observations: examples/workshop/reporting-replay.json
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
The native rebuild and reporting replay were local demonstrations. Neither submitted a new KernelCI job. Requesting a new remote run requires an explicit call to a configured action tool.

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

<!-- _class: table workshop -->

## Keep the selected checkout in view

Recent dashboard improvements support the same investigation.

| Review action | Upstream change, merged 4 December |
| :--- | :--- |
| Select an older commit | Navigation graph follows the selection |
| Inspect a board over a time window | Unpinned trees include checkouts across that window |
| Read a shortened value on touch | Open full test paths, hashes and repository URLs |

**Pin the revision when you want a commit-specific answer.**

<p class="small-note">Window totals and a named commit's status describe different scopes.<br>These display changes do not correct the historical suite-build PASS.</p>

<div class="sources"><a href="https://github.com/kernelci/dashboard/pull/2250">Selected-commit graph</a> <a href="https://github.com/kernelci/dashboard/pull/2259">Checkout-window details</a> <a href="https://github.com/kernelci/dashboard/pull/2266">Full values on touch</a></div>

<!--
The dashboard also needs to preserve the context we have been carrying through b4, kci-dev and MCP. Three changes merged upstream on 4 December help with that. These are source-level changes; no production deployment claim is needed for this slide.

First, selecting a commit outside the visible graph window now moves the navigation graph to it. Selecting an already visible commit preserves the window. A queried commit without rows returns zero counts rather than a history-not-found error. Zero observations must still not be interpreted as successful testing.

Second, hardware details now includes the checkouts in the selected time window for unpinned trees, instead of restricting each tree to its latest checkout. Selecting a commit hash constrains that tree to that revision; other unpinned trees keep their window scope. In this hardware-details selector, head means the window. The status beside each tree name still describes the named commit, while summary totals and result lists can cover multiple checkouts. State the scope before comparing those values. These dashboard UI semantics should not be assumed to redefine every MCP hardware-report query.

Third, touch users can reveal shortened full paths, hashes, timestamps and repository URLs through an adjacent details button. Fine-pointer users retain hover tooltips. This connects directly to the opening memfd example: a full build.kselftest path tells us the operation being reported. Making it readable helps interpretation, but it does not fix an incorrectly produced PASS. The producer correction remains the kernelci-core proposal discussed at the end.

Sources:
Selected-commit navigation: https://github.com/kernelci/dashboard/pull/2250
Checkout-window details: https://github.com/kernelci/dashboard/pull/2259
Touch details: https://github.com/kernelci/dashboard/pull/2266
-->

---

<!-- _class: table compact -->

## What you can use today

Status checked **6 December 2026**. Latest kci-dev release: **v0.1.13**.

| Work | Status |
| :--- | :--- |
| Python API, shared comparison and gates | Released in v0.1.11 / v0.1.12 |
| Shared reports, six MCP tools and tool hints | Released in **v0.1.13**, 3 December |
| Compare/gate routing and MCP compatibility | Released in **v0.1.13** |
| Gate guide, documentation search and navigation | Merged **6 December** |
| b4 review and authenticated test requests | Development fork |
| KernelCI plugin directory submission | **In review**, not published |
| Generic legacy suite results: FAIL / PASS / SKIP | Proposed kernelci-core change |

<div class="sources"><a href="https://kci.dev/gate/">Gate guide</a> <a href="https://kci.dev/search/">Documentation search</a> <a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">v0.1.13 release</a> <a href="https://github.com/kernelci/kci-dev/pull/334">MCP dependency</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 development work</a> <a href="https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py">Selftest proposal</a></div>

<!--
The workflows sit at different stages. kci-dev v0.1.13 is the published release from 3 December, at 121e45044c50de414b6112bd9ead415e77ba9673. It includes shared checkout issue reports, six added MCP tools, annotations and the compare/gate configuration fix.

The release also includes Denys Fedoryshchenko's MCP analytics logging and the dependency update for Pydantic 2.14 compatibility. The setup example pins this release.

Current kci-dev main is 51af64a3c52487d4860176bc0bb44c66bb85560a. Since v0.1.13, it adds the dedicated gate guide and a documentation refresh with grouped navigation, search, mobile navigation and code-copy controls. The documentation deployment completed on 6 December. These are documentation and website changes, not a newer runtime release. Public Dashboard reads need no token; Maestro submissions are a separate configured workflow.

The b4 integration and kernelci-core reporting correction remain development work in their own repositories. The 6 December core proposal records build and install exit statuses for every legacy suite and supports a justified SKIP for successful empty suites. Installing kci-dev does not supply those separate changes or rewrite the historical CIP record. Hosted servers may also expose a different tool set.

The 6 December submission capture adds the KernelCI plugin's directory status: configured, in review and not published. The b4 capture from the same day demonstrates reported results in the development integration without claiming an upstream b4 release.

The existing interfaces can support useful investigations today. The remaining work should come from the gaps we encountered in these examples.

Sources:
Gate documentation: https://github.com/kernelci/kci-dev/pull/336
Documentation website: https://github.com/kernelci/kci-dev/pull/337
v0.1.13 release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
MCP dependency: https://github.com/kernelci/kci-dev/pull/334
b4 development work: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py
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

The opening CIP build shows why partial failure must survive result production. The 6 December proposal records both build and install exit statuses for legacy suites. This preserves partial failures and supports SKIP when both steps succeed and the manifest confirms no files. It retains the earlier log fallback for historical artifacts without reports. Review, integration, deployment and fresh builds remain the next steps.

The shared issue reports already propagate failed lookups instead of presenting them as an empty list. Extending these guarantees helps the applications built on the same interface.

Sources:
Legacy selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py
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
I want the ownership of this work to be clear. I created kci-dev, continue to lead it, and contributed the public Python API and shared RegressionReport service. My recent additions expose checkout issue reports through kci-dev commands and MCP, expose tree and hardware reports, and annotate tool behavior. These ship in v0.1.13. The new b4 integration and proposed kernelci-core correction extend this work into patch review and build-result reporting. Ben Copeland contributed the MCP server and patchset command. Denys Fedoryshchenko contributed external KCIDB build submission and storage support.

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

## What the CIP investigation established

| Evidence | Outcome |
| :--- | :--- |
| Original CIP build | Kernel built; memfd compilation failed |
| Upstream header change | Both targets build with native x86_64 GCC 14 |
| Reporting replay | Eight suite PASS results become FAIL locally |
| Runtime and original ARM64 rebuild | Still unverified |

**Next: improve the result producer, rebuild on ARM64, then assess runtime.**

<div class="sources"><a href="https://git.kernel.org/torvalds/c/1c49e3783f88">Upstream header fix</a><a class="companion-local" href="examples/workshop/memfd-fix.html">Compiler evidence</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/memfd-fix.html">Compiler evidence</a><a class="companion-local" href="examples/workshop/reporting-replay.json">Reporting replay</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/reporting-replay.json">Reporting replay</a></div>

<!--
Return to the CIP PASS that opened the talk. We now have a complete account of the observed build problem, a reproduced compiler correction, and a separate reporting replay. The cross-tree comparison showed that false suite-build PASS records also occur in the inspected upstream stable and stable-rc builds.

The pinned CIP source is bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The original kernel image built, but memfd_test and fuse_test failed to compile. Replacing linux/fcntl.h with fcntl.h in both source files applies Michael Ellerman's upstream change 1c49e3783f8899555190a49024ac86d3d76633cd. With native x86_64 GCC 14.2.0, the two targets then build successfully. This does not establish an ARM64 rebuild or runtime success.

The reporting correction addresses a different problem. Replaying the unchanged original ARM64 artifacts through the proposed generic fallback changes eight local suite classifications from PASS to FAIL and leaves the other 59 unchanged. No dashboard record was changed and no new test run was submitted. The following slide explains the newer generic status collector proposed on 6 December. Integration and deployment remain pending.

The maintainer's next step is to rebuild in the original ARM64 environment, inspect the produced binaries and then assess runtime results. A successful compiler demonstration does not remove the need for those checks. This is where the investigative tools lead to a concrete infrastructure change: record what each suite actually did, so future consumers can receive a status supported by build evidence.

Sources:
Original CIP selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Upstream header fix: https://github.com/torvalds/linux/commit/1c49e3783f8899555190a49024ac86d3d76633cd
Compiler observations: examples/workshop/memfd-build.json
Reporting replay: examples/workshop/reporting-replay.json
Cross-tree evidence: examples/Tree_Build_Status.html
-->

---

<!-- _class: workshop table -->

## Record each suite's build and install result

**Native reports** preserve failures, as in mainline `vfio`.\
**Proposed collector:** supply them when native reporting is unsupported.

| Collected evidence for a suite | Build result |
| :--- | :--- |
| Build or install failed, even with partial artifacts | **FAIL** |
| Both steps succeeded; files installed | **PASS** |
| Both steps succeeded; confirmed empty output | **SKIP** |
| Required status or artifact evidence is missing | **FAIL** |

`sparc64` on ARM64 can be **SKIP** when both steps succeed and install nothing.
The missing-directory message alone is insufficient.

<p class="small-note">Reporter support selects the path, not kernel age. Generic across suites and trees.<br>Development proposal, 6 December 2026. Integration and deployment pending.</p>

<div class="sources"><a href="https://docs.kernel.org/dev-tools/kselftest.html#recording-suite-build-results">Native report format</a> <a href="https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py">Suite status collector</a><a href="https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py">Result classification</a></div>

<!--
The proposed solution belongs in kernelci-core, where the build result is produced. kci-dev commands, the Python API and MCP help a maintainer investigate; they should not each have to reconstruct an individual suite's build outcome from a status and arbitrary log text.

This is the 6 December proposal at 35a028a7afd020ac96150f69d00012c4f881665f. The selection is based on reporting capability, not the kernel release number. Before building, it probes KSFT_BUILD_REPORT_VERSION in the selftests Makefile. If that value is the supported version, 1, the kernel already records each suite's all and install exit statuses, so no wrapper is installed. A supported native reporter keeps precedence. Otherwise, a small wrapper records exit statuses around the top-level selftests Makefile's direct recursive suite build and install calls. It records all suites, without a memfd name check or a CIP branch check. Nested makes and feature probes retain their normal behavior. An older branch with the native reporter backported uses the native path; a tree without the supported reporter uses the collector regardless of its age. The mainline and linux-next samples shown earlier have version-1 reports. The CIP case illustrates the gap when that support is absent.

A native report being supported does not guarantee that every suite passed. Its purpose is to preserve individual failures. In the earlier mainline example, vfio retains FAIL because its first all record is nonzero, even though later records are zero. Report availability, valid records and installed artifacts still need to be assessed. The historical log fallback remains a separate path for artifacts without usable reports; the collector does not recover missing phase statuses from an old log.

The legacy collector requires both build and installation records. Any recorded failure means FAIL, even if a script or another binary made it into the archive. All recorded steps succeeding with files means PASS for the suite build. All steps succeeding with a manifest confirming no files means SKIP. An empty, incomplete or malformed collector report, or missing artifact evidence, cannot establish PASS or SKIP. These rows describe per-suite classification after an archive was produced; existing aggregate fail and skip handling remains separate.

This also explains the sparc64 case. A foreign-architecture suite can successfully perform no work and install nothing. That is a justified SKIP when both successful steps and the empty output are observed. A missing directory or the words Skipping non-existent dir alone cannot prove that: an earlier build or installation failure can produce the same message. No suite-name allowlist is needed for the collector's decision.

The historical CIP artifacts lack these newly collected exit statuses. The earlier eight-suite log replay stays separate and does not turn the original sparc64 dashboard record into SKIP. The new collector needs a fresh build. The proposal is on the development branch; it is not presented as merged or deployed. A build PASS still says nothing about runtime execution.

Sources:
Native report format: https://docs.kernel.org/dev-tools/kselftest.html#recording-suite-build-results
Generic proposal: https://github.com/aliceinwire/kernelci-core/commit/35a028a7afd020ac96150f69d00012c4f881665f
Collector: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
Classification and report precedence: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py
-->

---

<!-- _class: takeaway -->

## Turn an investigation into better results

1. **Investigate in the tools you already use.**
   b4, kci-dev, Python API and MCP keep the evidence within reach.
2. **Explain what the evidence establishes.**
   Preserve the revision, full result path, logs and limits in a report.
3. **Correct the result at its source.**
   The kernelci-core proposal records suite outcomes for future builds.

**Once integrated, the corrected results can reach every client.**

<!--
The main subject is the investigative workflow. The same underlying evidence can be reached from email review, a terminal, a Python application or an MCP client. A shareable report makes the reasoning and its limits reviewable by another maintainer.

The CIP case gives that workflow an outcome. We found a mismatch between a suite's recorded PASS and its compiler evidence, reproduced the separate header fix, and developed a generic producer correction. The inspected stable and stable-rc examples show why the reporting problem matters beyond CIP.

The proposal captures per-suite build and install outcomes so partial artifacts cannot hide a recorded failure and a successful empty suite can be distinguished from a failure. After review, integration and deployment, newly produced results can be consumed by the dashboard, kci-dev commands, Python API and MCP tools. This is the benefit of correcting result production once, rather than encoding an ad hoc interpretation in every report.

The correction remains proposed. It does not rewrite historical dashboard records or prove runtime success, and it needs fresh legacy builds to exercise the collector. The next steps are to integrate the reporting change, rebuild the original ARM64 case and inspect runtime evidence. The tools make that work accessible, traceable and shareable.
-->

---

<!-- _class: workshop -->

## Take the examples with you

<div class="workshop-qr"><img src="diagrams/workshop-qr.svg" alt="QR code linking to the OSS Japan 2026 workshop companion"><div><h3>Code, reports and setup</h3><ul><li>Follow the same review commit</li><li>Inspect all three board reports</li><li>Reproduce the memfd build fix</li><li>Replay the reporting correction</li><li>Build your own Python integration</li><li>Keep gate evidence in your CI workflow</li></ul></div></div>

<p><a class="companion-local" href="examples/workshop/index.html">Open the companion material</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/">Open the companion material</a></p>

<p class="small-note">aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/</p>

<!--
Pause here so attendees can scan the QR before questions. Return to this slide during the discussion if someone needs the examples. The QR code points to https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/ and the companion page links all runnable code, reports, source evidence and setup instructions. The printed URL provides an alternative for attendees who cannot scan.

The page is bundled with the HTML slides for offline presentation. The QR and PDF link point to the GitHub Pages location, which becomes available after the presentation update is merged and the normal Pages deployment completes. Before the conference, confirm that the published page opens and download the HTML bundle as a fallback. The page distinguishes released kci-dev 0.1.13, the b4 development snapshot and the proposed kernelci-core reporting change. It also includes a gate example that retains the JSON and exit status, links to the new gate guide and documentation search, and explains the dashboard changes relevant to selecting evidence.

The main talk includes the CIP compiler and reporting demonstrations, the complete stable-review walkthrough, the small Python integration and this companion link. Allow approximately 66 minutes before questions. The optional audience-selected board demonstration on backup slides 70-71 adds approximately 7 minutes; the other backups support technical questions.

Sources:
Companion material: https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/
Example sources: https://github.com/aliceinwire/presentations/tree/main/OSSJ_2026/examples/workshop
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
Ask for one concrete review question from the audience. Which result would they want to inspect, compare or request from the tool they already use? What evidence would let them take the next step? How could a result producer preserve that evidence for the next reviewer?

The main talk ends here. The backup slides contain the development timeline, API examples, exact classifier behavior, command syntax and version details for the discussion.
-->

---

<!-- _class: table backup -->

## Backup: Replaying historical logs

**Earlier log fallback, used by the historical CIP replay**

| Evidence for `memfd` | Legacy fallback | Proposed fallback |
| :--- | :--- | :--- |
| Scripts installed, `memfd_test` build failed | PASS | **FAIL** |

- Attribute explicit `make` failures to the affected suite.
- Preserve the failure even when other files were installed.
- Keep usable native build reports authoritative.

Historical artifacts have no collector report. The replay stays pinned to 4 December.

<div class="sources"><a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Proposed reporting fix</a> <a href="https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py">Upstream report handling</a></div>

<!--
The memfd finding has a concrete response: preserve attributable build failures when kernelci-core falls back to installed-file checks.

My proposed change reads the build logs when there is no usable native report. It recognizes explicit nonzero make failures with absolute target paths under known selftest directories and attributes them to the most specific suite. Installed scripts cannot override an identified failure. Usable native reports retain precedence.

For this evidence, the local classification is FAIL. The replay is pinned to 65a7e5b23f78b31e1818f9206dd249478ed7c612. This fallback cannot recover every failure or missing exit status from a historical log. The newer 6 December collector addresses future legacy builds, including successful empty suites, and requires both build and install outcomes. It does not retrospectively establish SKIP from a missing-directory message.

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

On 3 December, #330 merged the shared checkout issue reports and six MCP tools. The kci-dev commands and MCP tools now use the same Python methods for missing and new issues. MCP also exposes the existing tree report and hardware build, boot and test methods. #332 adds explicit annotations for read-only and action tools. These additions shipped in v0.1.13 on 3 December. The release also raises the optional MCP dependency to 1.30 or newer within the 1.x series for Pydantic 2.14 compatibility.

On 4 December, I added KernelCI result lookup, authenticated patch submission and explicit result linking to my b4 development branch. A separate kernelci-core proposal preserves attributable legacy selftest build failures. On 6 December, the core proposal was extended with generic per-suite build and installation status collection, including successful empty suites. Both integrations remain development work, separate from the released kci-dev package.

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

## Backup: keep the gate report and exit code

```bash
gate_status=0
kci-dev results gate \
  --giturl "$KERNEL_REPO" --branch "$KERNEL_BRANCH" \
  --base "$BASE_COMMIT" --head "$HEAD_COMMIT" \
  --fail-on regression,missing \
  --format json > gate-report.json || gate_status=$?
# Archive gate-report.json in your CI before exiting.
exit "$gate_status"
```

- Set explicit full hashes and choose the failure categories.
- `0` does not prove that all required jobs ran or finished.

<div class="sources"><a href="https://kci.dev/gate/">Gate guide and CI example</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">Released implementation</a></div>

<!--
The calling workflow supplies KERNEL_REPO, KERNEL_BRANCH, BASE_COMMIT and HEAD_COMMIT. Use full baseline and candidate hashes already represented in KernelCI. Supplying only one revision is invalid. Without both, the gate chooses the newest two Dashboard checkouts, which need not be adjacent Git commits.

This example selects regression and missing. An explicit --fail-on replaces the default regression category. It is a policy choice, not a universal release rule. In particular, selecting new rejects newly observed passing executions as well as failing ones. The gate does not fetch known issues or exempt known failures.

The || assignment deliberately captures a nonzero status even when the shell uses set -e. Replace the archive comment with your CI's artifact retention step, retaining the report on every outcome. Then exit with the original status: zero for no selected category in a complete report, one for a policy violation, two for incomplete comparison or command failure. Incomplete takes precedence over violations. A command failure can leave an empty output file; retain stderr too and check the status before interpreting the file as JSON.

Use --format json; the gate has no --json, --arch or --filter option. Recent tree history is not pinned to an explicitly selected older head. Inspect the report before applying historical classifications. An empty successful collection can return zero, and missing does not itself mean the report is incomplete. Check required jobs and coverage separately. The gate reads existing results; it does not submit or wait for jobs. Rerun deliberately when additional evidence arrives.

The dedicated guide merged on 6 December explains behavior already present in v0.1.13. Keep the release pin in the setup example.

Sources:
Gate guide: https://kci.dev/gate/
Pinned guide: https://github.com/kernelci/kci-dev/blob/51af64a3c52487d4860176bc0bb44c66bb85560a/docs/gate.md
Released implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
-->

---

<!-- _class: table backup -->

## Backup: checkout issue tools

| MCP tool | What it returns |
| :--- | :--- |
| `list_missing_issues` | Non-PASS builds and boots with no associated issue |
| `list_new_issues` | Tracked issue versions first observed on this exact checkout |

Both call the shared `KernelCIClient` report methods.\
kci-dev exposes them through `results issues --missing` and `--new`.

Lookup failures return errors. Check `matched` before concluding no matches.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Shared Python methods</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP issue tools</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">kci-dev issue reports</a></div>

<!--
These two MCP tools reuse get_missing_issues and get_new_issues. Both require a repository URL, branch and commit hash, with optional origin, architecture and tree. Supplying tree avoids ambiguous tree resolution.

Missing issues means missing associations for non-PASS build and boot results. The report preserves the source status, including values other than FAIL. It excludes passing results and includes an entry only after the related-issue lookup confirms an empty list. kind selects builds, boots or all, with all as the default.

New issues are already tracked issue versions. Their first-incident metadata must match the selected repository, branch, tree, commit and issue version. Missing metadata does not establish newness. The shared checkout report deduplicates issue ID and version pairs. These meanings differ from RegressionReport's new and missing categories, which describe executions present on only one side of a comparison.

MCP returns a results page for missing issues and an issues page for new issues. limit defaults to 20, offset to 0, and fields can project the returned entries. Pagination happens after the complete checkout scan, so a small page does not bound upstream work. The kci-dev `results issues --json` form returns one array, including [] for a successful empty report. Lookup failures propagate instead of yielding a misleading partial success.

Sources:
Shared Python methods: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
MCP issue tools: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
kci-dev issue reports: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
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
A reusable interface reduces duplicated implementation, but it cannot choose every policy for every consumer. A developer using kci-dev, a patch bot and a release service may use the same result data while having different requirements about acceptable coverage and timing.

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
| kci-dev released example code | `v0.1.13`, `121e45044c50`, 3 December |
| kci-dev main: gate guide and website | `51af64a3c524`, 6 December |
| b4 development branch | `707688002335`, 4 December |
| Historical log replay / generic collector | `65a7e5b23f78`, 4 Dec / `35a028a7afd0`, 6 Dec |
| Upstream suite attribution | `8ebc606a4dfa`, 1 December |
| Dashboard navigation and details | #2250 / #2259 / #2266, merged 4 December |
| kci-patchwork | `1acedb7ab59a`, 6 October |
| kci_release_review | `b328d0a60e46`, 30 September |

All dates are in 2026. Recorded examples retain their original scope.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/releases/tag/v0.1.13">kci-dev release</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 snapshot</a> <a href="https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py">Proposed fallback</a> <a href="https://github.com/kernelci/kernelci-core/commit/8ebc606a4dfa66b62b1cb213fb880efcda467d3f">Upstream suite logic</a></div>

<!--
Checked on 6 December: the latest kci-dev release remains v0.1.13 at 121e45044c50de414b6112bd9ead415e77ba9673. This includes the shared reports, MCP tools, annotations, configuration routing fix and dependency update. The installation and runnable examples remain pinned to that release. Current main is 51af64a3c52487d4860176bc0bb44c66bb85560a, with five later commits covering the gate guide, website, documentation checks and repository configuration. No runtime code changed in that range.

The dashboard changes shown in the talk were merged on 4 December: selected-commit navigation at 364200b41f4d78547ada8b46c0efe2985cf86822, checkout-window details at 075a67523787915b34558a9ae05d675b3848cf75, and touch details at e6f3b4130ccc250377d23b18a8a5d027206fe9bc. This records upstream source status, not confirmation of a production deployment.

The b4 and kernelci-core fork snapshots identify development work. The historical reporting replay stays at 65a7e5b23f78b31e1818f9206dd249478ed7c612; the closing solution describes the newer collector at 35a028a7afd020ac96150f69d00012c4f881665f. The collector requires a new build and does not supply missing exit statuses for the old CIP artifacts. The upstream kernelci-core snapshot records the closest-suite attribution change for usable native reports. Its fallback without a usable native report remains based on installed files.

The release-review and Patchwork application snapshots have not changed. Their October captures remain historical examples, not new jobs or results collected for this update.

Sources:
kci-dev release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
kci-dev released source: https://github.com/kernelci/kci-dev/tree/121e45044c50de414b6112bd9ead415e77ba9673
kci-dev current main: https://github.com/kernelci/kci-dev/tree/51af64a3c52487d4860176bc0bb44c66bb85560a
Dashboard navigation: https://github.com/kernelci/dashboard/pull/2250
Dashboard checkout window: https://github.com/kernelci/dashboard/pull/2259
Dashboard touch details: https://github.com/kernelci/dashboard/pull/2266
b4 snapshot: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Proposed fallback: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Generic collector: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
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

<!-- _class: workshop table backup -->

## Backup: which evidence selects the result?

| Reporting path | Evidence used |
| :--- | :--- |
| Usable native report | Kernel-reported suite statuses keep precedence |
| Legacy collector report | Require both build and install outcomes |
| Collector is empty or incomplete | FAIL; do not infer PASS or SKIP |
| Historical artifacts without either report | Attributable log failures override installed files |

**SKIP needs successful steps and confirmed empty output.**
Missing directories alone cannot distinguish a failure from a skipped suite.

<p class="small-note">The 6 December collector applies to new builds. Historical replay uses the earlier log fallback.</p>

<div class="sources"><a href="https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py">Report selection and classification</a><a href="https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py">Legacy suite collector</a></div>

<!--
This describes the proposed implementation at 35a028a7afd020ac96150f69d00012c4f881665f. A usable version-1 native report remains first in the classification order. The wrapper is enabled when KSFT_BUILD_REPORT_VERSION does not identify the supported native format, currently version 1. This is a capability check, not a release-number check; backported native support takes the native path too. It records the direct suite all and install calls and prevents inherited make -i from hiding their failures while retaining recursive make and jobserver behavior.

The collected report is separate from the native report and historical logs. A missing collector file permits the historical log fallback. A present but empty, incomplete, malformed or unreadable collector report does not fall back to artifact presence as proof of success. Missing or malformed artifact metadata also cannot establish a successful empty suite. Collected records require both phases, and any nonzero result takes precedence over installed files.

The historical fallback is deliberately narrower. It attributes explicit numeric make failures with absolute recipe targets under known selftest roots to the most specific declared suite. It does not reconstruct all build and install outcomes from arbitrary compiler text or a Skipping non-existent dir line. The pinned CIP replay can demonstrate eight corrected FAIL classifications, but it cannot establish a new collector-based SKIP for historical sparc64.

The expected-suite list and existing aggregate behavior remain prerequisites. If no suite list can be determined, the caller falls back to one aggregate node. An aggregate fail or skip returns before per-suite report selection. The proposal records build outcomes; it neither changes runtime results nor rewrites historical dashboard data.

Sources:
Report selection: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kbuild.py
Legacy suite collector: https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
Historical replay: examples/workshop/reporting-replay.json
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
- [Recorded stable and CIP comparisons](https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json)
- [Recorded CIP patchset recovery](https://github.com/aliceinwire/presentations/blob/a8999eae0c9ddc168a485a1e7f9961880189f60b/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json)
- [CIP selftest build log](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz)
- [CIP selftest artifact manifest](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json)
- [LPC 2026 Testing MC report](https://lpc.events/blog/current/index.php/2026/10/20/lpc-2026-kernel-testing-mc/)

Full source links and interpretation notes accompany each slide.

<!--
The historical comparison captures preserve the original selection, collection date and report scope. The public live services may later return different information or no longer retain a record. The immutable repository links are the references for the October examples.

The November CIP case is grounded in the parent build, individual build.kselftest records and the published build artifacts. Its conclusion is limited to the observed status and artifact discrepancies. No claim of a reproduced runtime kernel regression is made.
-->

---

<!-- _class: backup workshop -->

## Backup: choose the board

Same review commit: `b0c1855e4ea966753189f251d526cdd52d3372f9`

<div class="workshop-grid">
<div class="workshop-card"><h3>Raspberry Pi 3 B+</h3><p><code>bcm2837-rpi-3-b-plus</code></p><p>ptrace attach<br><strong>Test timeout</strong></p><p><code>maestro:6b1360291849c4b872aaa58e</code></p></div>
<div class="workshop-card"><h3>Tomato Chromebook</h3><p><code>mt8195-cherry-tomato-r2</code></p><p>Watchdog<br><strong>Interactive timeout</strong></p><p><code>maestro:6b12a6581849c4b872a1cc88</code></p></div>
<div class="workshop-card"><h3>i.MX6 SabreLite</h3><p><code>imx6q-sabrelite</code></p><p>squashfs01<br><strong>Cannot parse .config</strong></p><p><code>maestro:6b12aa7b1849c4b872a21e93</code></p></div>
</div>

Choose one. Query its results, open the evidence, then build the report.

<p class="small-note">Prepared examples captured 6 December 2026. Allow 7 minutes for the choice, investigation, report and explanation.</p>

<div class="sources"><a class="companion-local" href="examples/workshop/index.html#boards">Board choices and saved reports</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/#boards">Board choices and saved reports</a></div>

<!--
Optional audience module, slides 70-71: approximately 7 minutes. Allocate one minute to choose a board, two to inspect its result and log, two to create and open the report, and two to explain what is known and what remains uncertain. Leave time for a question instead of rushing the generated answer.

All three prepared records are from the same origin, stable-rc repository, linux-6.6.y branch and b0c1855e4ea966753189f251d526cdd52d3372f9 commit. Raspberry Pi uses lava-broonie; the other two use lava-collabora. Query list_tests for this exact commit with status fail, the relevant lab and limit 100. Retain id, path, status and environment_misc. Select the chosen board's platform from the returned results and inspect get_test before opening its log. Check matched and paginate if more than the page limit was returned. The saved queries matched seven failures across lava-broonie and 55 across lava-collabora; those are lab totals, not board totals.

If someone chooses another board, list_hardware can discover current platform names. Explain that its inventory covers the last seven days and that a new selection may require a different commit. Record that scope before making comparisons. Do not combine a rolling hardware count with a pinned commit count.

The saved reports are fallbacks if a record expires, the service is slow or the room connection fails. Identify them explicitly as 6 December captures. The live plugin needs to be available in the presenting account; the supplied portal capture showed review in progress, not public publication. The companion includes the request and exact example IDs.

Sources:
Raspberry Pi result: https://dashboard.kernelci.org/test/maestro%3A6b1360291849c4b872aaa58e
Tomato result: https://dashboard.kernelci.org/test/maestro%3A6b12a6581849c4b872a1cc88
SabreLite result: https://dashboard.kernelci.org/test/maestro%3A6b12aa7b1849c4b872a21e93
-->

---

<!-- _class: backup workshop -->

## Backup: turn the chosen failure into findings

<div class="chat-request"><p class="chat-label">LIVE REQUEST · KERNELCI PLUGIN</p><p>For the chosen board and pinned commit, inspect a failing result and its log. Create an HTML report with the full IDs, evidence links, observations, limits and next investigation step.</p></div>

<div class="chat-response"><p class="chat-label">SAVED EXAMPLE · i.MX6 SABRELITE</p><p><code>ltp.squashfs01</code> is recorded as <strong>FAIL</strong>.</p><pre>tst_kconfig.c:73: TINFO: Couldn't locate kernel config!
tst_kconfig.c:289: TBROK: Cannot parse kernel .config
Summary: passed 0, failed 0, broken 1</pre><p><strong>Next:</strong> check how the job exposes the kernel configuration before attributing this to a squashfs defect.</p></div>

<p><a class="companion-local" href="examples/workshop/sabrelite-report.html">Open the saved HTML report</a><a class="companion-web" href="https://aliceinwire.github.io/presentations/OSSJ_2026/examples/workshop/sabrelite-report.html">Open the saved HTML report</a></p>

<div class="sources"><a href="https://dashboard.kernelci.org/test/maestro%3A6b12aa7b1849c4b872a21e93">SabreLite record</a><a href="https://files.kernelci.org/ltp-filesystems-6b12a45e1849c4b872a1b4df/log.txt.gz">Original log</a></div>

<!--
Use the chosen board, not necessarily SabreLite. This slide illustrates why the explanation matters after the report appears. The KernelCI plugin returns result and log data; ChatGPT formats the downloadable HTML. Ask for exact IDs and source links, then check that they match the selected record before presenting the answer.

For SabreLite, the raw log contains Couldn't locate kernel config! and TBROK: Cannot parse kernel .config within the squashfs01 testcase. Its summary reports zero passed, zero failed, one broken; the LAVA result is fail. The slide compresses those summary lines into one line for readability. The actual excerpt and source URL are in the report. This supports investigating test setup and configuration availability; it does not prove a squashfs runtime defect. The fetched tail was 131,072 of 201,287 bytes, so the report marks the log truncated.

For Raspberry Pi, the full 60,299-byte log contains attach: Test terminated by timeout followed by FAIL global.attach. It is complete within the requested limit. Explain that timeout is the observed outcome, not a root-cause diagnosis. For Tomato, the test record reports the 300-second interactive timeout, while its complete fetched console log has no matching diagnostic. Do not blend these three different evidence situations.

The finished HTML should retain the full commit and result ID, build ID, path, architecture, compiler, board, lab, collection date, byte limits and original links. Keep observed facts separate from proposed next steps. Open it on screen and spend the final two minutes explaining why this evidence supports a focused investigation but not a newly introduced regression claim.

Sources:
SabreLite record: https://dashboard.kernelci.org/test/maestro%3A6b12aa7b1849c4b872a21e93
SabreLite log: https://files.kernelci.org/ltp-filesystems-6b12a45e1849c4b872a1b4df/log.txt.gz
Saved findings: examples/workshop/sabrelite-report.html
-->

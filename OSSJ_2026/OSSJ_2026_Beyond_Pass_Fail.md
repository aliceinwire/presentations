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
Cybertrust Japan Co., Ltd.

Open Source Summit Japan 2026\
7 December 2026

<div class="sources"><a href="https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html">Session details</a></div>

<!--
KernelCI produces evidence about kernels. The useful outcome for a developer is a decision: which change needs investigation, whether a patch comparison is meaningful, and whether the available results cover the question we asked.

I created kci-dev to make KernelCI accessible in a developer's workflow. This year I have been extending that work into a reusable Python interface and shared result interpretation. I will show how those pieces support command-line users, applications, and agents, using recorded examples from stable and CIP kernels.

The published session title is “Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI”. The conference slot is 40 minutes. This deck is paced for approximately 35 minutes plus questions. Development status is dated 5 December 2026. Historical examples retain their collection dates.

Sources:
Session details: https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html
-->

---

## The work behind this talk

- I created **kci-dev** in 2024 and lead its development.
- I lead the **Gentoo Kernel Project** and created GKernelCI.
- I contribute to **KernelCI infrastructure** and **CIP testing**.

My focus: make kernel test evidence usable in everyday development.

<div class="sources"><a href="https://kernelci.org/2026/09/">Project history</a> <a href="https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html">Author and project roles</a></div>

<!--
My perspective comes from maintaining kernels and the tools around their testing. Gentoo and CIP make the practical questions very concrete: which revision was tested, which configurations matter, and what a maintainer should do next.

kci-dev started as my own project in 2024 and became an official KernelCI project. I continue to lead it. The public Python interface and the regression-report service are contributions I will explain today. The surrounding system is a community effort, and I will distinguish my contributions from the interfaces and features contributed by other developers.

My recent work also includes Gentoo packaging and explaining KernelCI developments through Cybertrust articles. These help users reach the tooling and understand its results.

Sources:
Project history: https://kernelci.org/2026/09/
Author and project roles: https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html
-->

---

## The decision we want to support

## What changed for this kernel?

1. Compare the intended revisions under comparable conditions.
2. Keep failures, missing results and uncertainty visible.
3. Give existing tools the same evidence and interpretation.

**A maintainer still owns the patch or release decision.**

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Regression service</a></div>

<!--
Think of a maintainer preparing a stable update or reviewing a patch series. A red result can be a new kernel problem, an existing problem, a failed test build, or a problem in the testing infrastructure. A green result can cover only part of the intended work.

The central question is what changed for this kernel under comparable conditions. I will first show why a status label needs context. Then we will look at the shared library, its applications and a new b4 integration. Finally, we will see how MCP exposes the same operations to an agent. The goal is to give each consumer enough evidence to reach a consistent, appropriately limited conclusion.

Sources:
Regression service: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table -->

## My recent work on the shared interface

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

<!-- _class: table -->

## A recent CIP result needs context

**v5.10.275-cip80, ARM64, GCC 14**\
Build recorded on 27 November 2026

| Record | Reported status |
| :--- | :--- |
| Kernel build | **PASS** |
| `build.kselftest.sparc64` | **FAIL** |
| `build.kselftest.memfd` | **PASS** |

**These are build records. The memfd PASS conflicts with its compiler errors.**

<div class="sources"><a href="https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af">Kernel build</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930">sparc64 record</a> <a href="https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a">memfd record</a></div>

<!--
This example comes from the CIP linux-5.10.y-cip branch at commit bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The dashboard identifies the overall kernel build as PASS. Two associated per-suite build records show FAIL for sparc64 and PASS for memfd.

The full paths contain build.kselftest and identify records about producing selftest artifacts. A PASS label here cannot establish successful runtime execution. In this specific case, the next slide shows that memfd compilation failed too: the recorded PASS is a reporting error. Keeping the phase in the name makes the scope visible, but the producer must also classify that phase correctly.

The records were re-read on 30 November. The parent build is maestro:6b097cc9286e1965eccb32af. The sparc64 record ends in 3930 and the memfd record ends in 391a. The next slide compares those labels with the published build log and artifact manifest.

Sources:
Kernel build: https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
-->

---

<!-- _class: table -->

## The log and artifacts change the interpretation

| Suite | Published evidence | Supported conclusion |
| :--- | :--- | :--- |
| `sparc64` | `Skipping non-existent dir: sparc64` | The install step skipped this directory |
| `memfd` | Compiler errors, missing `memfd_test` | Some selftest compilation failed |
| `memfd` | Scripts and other files still installed | Artifact presence is only partial evidence |

The kernel image built successfully. The complete selftest suite did not.

<div class="sources"><a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Full selftest build log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact metadata</a></div>

<!--
The log contains an explicit skip message for sparc64. That is not evidence of a failed runtime sparc64 test. The memfd compiler output reports implicit function declarations and a failed memfd_test target. Installation later reports that memfd_test does not exist.

The artifact metadata contains memfd scripts and fuse_mnt, but no memfd_test. The core suite similarly contains unshare_test while close_range_test failed to build. This explains why simply asking whether a suite installed any file is too weak to establish complete build success.

The evidence supports a successful kernel build alongside partial selftest build failures and skipped directories. It does not establish a runtime kernel regression or identify an introducing kernel commit. The available records and logs must remain distinct in the report.

Sources:
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact metadata: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: table -->

## Preserving failed selftest builds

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
The historical memfd result is a false PASS at the build phase. Its scripts were installed even though make reported failure for memfd_test. The legacy installed-file check loses that distinction.

The proposed kernelci-core change reads the build logs only when there is no usable native build report. It recognizes explicit nonzero make recipe failures with absolute target paths under the known selftest source or output directory. It assigns each failure to the most specific declared suite, so a nested suite does not incorrectly fail its parent.

For this memfd evidence, the proposed classification is FAIL. The successful kernel image remains a separate PASS. The patch does not change the historical Dashboard record or establish runtime execution. The compiler errors still need investigation and a rebuild.

This is commit 65a7e5b23f78b31e1818f9206dd249478ed7c612 on my development fork. It is not in upstream main as of 5 December 2026. The fallback cannot identify every failed step from a log, and it does not address the separate absent-directory skip classification. Structured native reports remain the stronger evidence where available.

Sources:
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
Upstream report handling: https://github.com/kernelci/kernelci-core/blob/8ebc606a4dfa66b62b1cb213fb880efcda467d3f/kernelci/kbuild.py
-->

---

<!-- _class: table -->

## The phase belongs in the result

| Phase | What success establishes |
| :--- | :--- |
| Kernel build | A kernel artifact was produced |
| Selftest build | The selected test programs built |
| Boot | The selected kernel booted in that environment |
| Test execution | A particular test reported its outcome |

Use per-suite build and install outcomes. Installed files alone cannot establish success.

<div class="sources"><a href="https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py">Suite-result implementation</a></div>

<!--
These phases answer different questions. Building a test program is a prerequisite for running it, but a successful kernel image does not imply every selftest built. A successful boot also does not imply a particular test executed.

Current kernelci-core can use per-suite build-report exit statuses where the kernel supplies a usable report. Without that report, the fallback checks installed-file presence. In that fallback, any file under a suite can produce PASS, while no files can produce FAIL. This inspected implementation is consistent with the CIP pattern. The exact source revision inside the historical build container was not independently established here.

The proposed legacy-log correction preserves attributable failures without changing native report precedence. Justified skip handling remains a separate question: a missing file alone cannot distinguish an inapplicable suite from a build or installation failure.

Sources:
Suite-result implementation: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
-->

---

<!-- _class: diagram -->

## One interface for several consumers

![width:1090](diagrams/shared-interface.svg)

`KernelCIClient` retrieves evidence. `RegressionReport` classifies it.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Public client</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py">Pure classifier</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">MCP comparison</a></div>

<!--
The architecture connects several user interfaces to a common Python layer. The CLI comparison and gate, the release-review application, and the MCP compare_checkouts tool all use the public client. KernelCIClient fetches the requested result sets and can use RegressionReport to classify them.

RegressionReport itself has no HTTP or Click dependencies. That separation makes the classification logic reusable with already collected data and allows it to be tested independently of a live service.

The public client also exposes other operations, including Maestro submission and KCIDB reporting. The diagram concentrates on comparison. It does not imply that every application has identical policy, identical collection rules, or identical coverage requirements.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Pure classifier: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
MCP comparison: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
-->

---

<!-- _class: code -->

## A Python API that applications can use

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

<!-- _class: table -->

## Comparison depends on result identity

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
Comparing only a test name would mix unrelated environments. The shared report keeps the result kind, origin, platform, architecture, compiler, configuration and path. Builds, boots and tests are processed separately. Within each kind, the remaining identity fields determine the comparison groups.

The result IDs themselves are not the stable identity across revisions. They identify individual observations and remain in the report as base_id and head_id. That gives the reader a route from a classification back to the original records.

There are limits. Unknown metadata can weaken matching, and this identity does not encode every environmental factor such as firmware or a lab device's transient state. A classification is an investigation signal with provenance, rather than proof of the physical cause.

Sources:
Identity implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table -->

## The shared classification vocabulary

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
These are the six categories in RegressionReport. The table gives the usual transitions, while the backup slide records the exact precedence rules. A valid history classification can affect whether a matching failure is considered a regression, and an unstable history classification takes priority for matched results.

The word unstable needs care. The implementation also uses it for status changes that do not meet the regression or fixed rules, such as SKIP changing to PASS. It is therefore broader than a statistical diagnosis of a flaky test.

Unchanged matching passes are omitted from the report's change list. Applications that need total execution counts must retain the underlying observations. Counts in the report are classified executions, not counts of unique confirmed kernel bugs.

Sources:
Classification and precedence: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/libs/regression.py
-->

---

<!-- _class: table -->

## Repeated executions stay visible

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

<!-- _class: diagram -->

## The gate has three outcomes

![width:1000](diagrams/gate-decision.svg)

**0:** selected checks clear. **1:** review needed. **2:** incomplete or error.\
The gate compares existing results against your chosen policy.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py">Gate implementation</a></div>

<!--
Think of the gate as a checklist for a comparison. It reads existing baseline and candidate results, then checks the categories the caller chose. It does not schedule tests.

The gate handles incomplete evidence before evaluating the selected failure categories. An incomplete comparison or command error exits with code two. A complete report containing a selected category exits with code one. Otherwise the command exits zero.

The default failure category is regression. A caller may also choose missing or unstable, but that is a policy decision. For example, a job deliberately removed from the test plan can appear as missing without being a kernel defect.

Zero has a limited meaning: none of the selected categories triggered the policy for the observations collected. It cannot establish that every required test ran, because the current report has no independent declaration of the required test set.

Sources:
Gate implementation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/subcommands/results/__init__.py
-->

---

<!-- _class: code -->

## A gate with explicit inputs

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

<!-- _class: table -->

## Completeness and coverage are separate

| Question | Evidence needed |
| :--- | :--- |
| Did collection succeed? | Requests, errors and collection limits |
| Is the comparison relevant? | Exact revisions and compatible identities |
| Does history belong to this candidate? | History provenance and head validation |
| Did the required work finish? | Expected jobs, platforms and tests |

An empty change list cannot answer all four questions.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Core comparison</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Release-review adapter</a></div>

<!--
There are two different sources of incompleteness: the tool may fail to retrieve evidence, or the available evidence may not cover the required work. A successful request can still return no useful executions for the question we intended to ask.

In current kci-dev, compare_results marks history request failures and certain issue-lookup failures as incomplete. It does not validate a complete required-job plan. It also requests recent tree history without checking that the returned head matches the explicitly selected candidate.

The release-review application adds a head check and records collection limitations. That is a useful application-level protection and a candidate for a shared guarantee. We should keep the implemented protections separate from the additional coverage contract we still need.

Sources:
Core comparison: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
-->

---

## Application: release review

**`kci_release_review`** uses the public Python client.

- Select two tested revisions.
- Retain the shared comparison and the original observations.
- Attach known-issue lookup status and selected evidence.
- Produce portable HTML and full JSON reports.

Read-only operation. Required coverage remains **not assessed**.

<div class="sources"><a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md">Application source and behavior</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py">Report implementation</a></div>

<!--
The release-review application is a concrete example of importing kci-dev into a separate tool. It uses the public client directly and preserves the library's comparison classifications rather than calling the CLI and parsing text.

It adds presentation and workflow responsibilities: retaining observations, tracking issue lookup budgets, gathering selected details and writing HTML with the complete JSON alongside it. An empty known_issues list is meaningful only when the corresponding lookup succeeded. A failed or skipped lookup must remain visible.

The application does not trigger jobs or approve a release. Its required_coverage field is not_assessed and release_approved is false. Those explicit fields let another consumer understand the report's scope without inferring a broader guarantee from a green status.

Sources:
Application source and behavior: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md
Report implementation: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py
-->

---

<!-- _class: table -->

## Fewer failures can still include a regression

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
This is a historical report, not a live count. The baseline is commit 79643295eba17affbd16ca97f3ef04c90266b28c and the candidate is a91a6aa9253c64936f0bd8273a2a3c11522ec9c3, on linux-6.6.y. The recorded candidate corresponds to the v6.6.158 report.

Failed test counts fell from 1,093 to 951. But the execution populations also changed: there were fewer builds, more boots, and more tests. Comparing only the aggregate failure total hides those changes.

The identity-based comparison retained one regression candidate. It also contained 870 persistent failures, 2,573 new entries and 1,047 missing entries. These are execution classifications across the report, and should not be read as unique defect counts. The report's assessment was REVIEW_REQUIRED.

Sources:
Recorded comparison and full hashes: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
-->

---

<!-- _class: table compact -->

## The candidate stays linked to its evidence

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
The regression candidate has a concrete identity and links to both observations. The baseline test ID is maestro:6aa951a120239ade903b8b85 and the candidate test ID is maestro:6ac10d6da3f195e1aa2b706c. The full configuration is retained in the JSON, including the Chromebook and module-compression settings.

This is enough to identify what a maintainer should inspect next. It is not enough to assign causality to a patch. Logs, environmental conditions and further reproduction can change the interpretation.

The report keeps the candidate even though the overall number of failed tests fell. That is the useful behavior: direct the reviewer to a specific change in observations while preserving uncertainty about cause and overall coverage.

Sources:
Recorded candidate and result IDs: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
-->

---

<!-- _class: code -->

## Application: a Patchwork series URL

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
kci-patchwork accepts a complete series URL and resolves the ordered patch set through the Patchwork API. Preparation stores the inputs and a manifest, giving later stages a stable record of what was selected.

BASE_NODE must identify an appropriate existing checkout in the chosen instance. The selected job must also exist in that instance. Preparation validates the input structure, but cannot establish patch applicability or required test coverage.

The command on this slide prepares the run. Adding --submit starts the submission and watch workflow. The application uses kci-dev's public client for KernelCI operations. It is a standalone integration, and does not claim that the Patchwork website has embedded kci-dev or that a review comment has been posted.

Sources:
Patchwork application: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md
Workflow details: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md
-->

---

<!-- _class: diagram -->

## Submission has a recovery path

![width:1090](diagrams/patchwork-flow.svg)

Saved state lets a later invocation continue or reconcile the same attempt.

<div class="sources"><a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md">Submission and recovery workflow</a></div>

<!--
Submission crosses a boundary where a network failure can leave the client uncertain whether a job was created. Repeating the request immediately can create duplicate work. The application therefore saves its attempt and supports reconciliation when submission is unknown.

After a known submission, the watcher may return while jobs are still running. A timeout is not the same as a failed kernel test. The saved run can be inspected or watched again. Comparison begins after the patched tree reaches complete terminal results.

The report retains the baseline identity, patched-tree identity and observed execution scope. Existing output directories are protected against accidental reuse. These workflow decisions belong around the API, while the API handles the KernelCI operations themselves.

Sources:
Submission and recovery workflow: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md
-->

---

<!-- _class: table -->

## A completed run can leave an incomplete comparison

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
This capture recovered the terminal state of an existing staging run. Public API snapshots were replayed through the unmodified collector. Local run metadata was reconstructed, so the capture is not presented as the original invocation's untouched output. No new submission was made during recovery.

The patch application and two descendant build records had completed with pass. However, the baseline subtree included many runtime jobs and tests that were absent from this patched run. The comparator retained 3,699 missing entries, as well as ambiguous and incomplete baseline observations.

Those counts do not mean 3,699 required tests failed. They show that the selected observation sets did not support a complete comparison. The application consequently retained EVIDENCE_INCOMPLETE, with required coverage still not assessed. Terminal jobs and complete comparison evidence are different properties.

Sources:
Recorded terminal evidence and provenance: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json
-->

---

<!-- _class: table -->

## Shared API, different application responsibilities

| | Release review | Patchwork application |
| :--- | :--- | :--- |
| Input | Two tested revisions | Series and baseline checkout |
| KernelCI operations | Read results and evidence | Submit, watch and inspect |
| Comparison | Shared `RegressionReport` | Job-subtree comparison |
| Output | HTML and complete JSON | Saved run state and reports |

Both reuse `KernelCIClient`. Their comparison policies are not identical.

<div class="sources"><a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Release-review adapter</a> <a href="https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py">Patchwork comparison</a></div>

<!--
This distinction prevents an overclaim about code reuse. Both applications use KernelCIClient for KernelCI access. Release review uses the shared regression classifier and adds reporting and collection safeguards. The Patchwork application has a separate comparison implementation for Maestro job subtrees, baseline matching and workflow-specific states.

The integration benefit already exists: neither application needs to rebuild the whole connection to KernelCI. However, their status vocabularies and comparison units are not yet interchangeable.

That gives us concrete work to evaluate. We can identify which guarantees belong in the common client and which remain specific to a patch workflow or release workflow. Sharing the transport is one step. Sharing every decision contract requires explicit agreement and further implementation.

Sources:
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Patchwork comparison: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py
-->

---

<!-- _class: diagram -->

## Application: KernelCI in b4 review

**Development branch, 4 December 2026**

![width:1080 height:320](diagrams/b4-review.svg)

`c` refreshes results. `Ctrl-k` prepares an authenticated test request.\
The integration imports `KernelCIClient` from kci-dev v0.1.13.

<div class="sources"><a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst">b4 development workflow</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py">Result lookup</a> <a href="https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py">Patch submission</a></div>

<!--
This is work on my b4 development branch at 707688002335eae90f47b2c808e71dd55fc2963f, not a claim about an upstream b4 release. The optional kernelci extra depends on kci-dev 0.1.13 or newer. The integration imports the public Python client directly.

An email revision is not itself a tested Git commit. If it already has results, b4 review kernelci-link records an explicit association with the repository, branch, full commit, origin and Dashboard endpoint. It verifies that results exist before saving the link. The association comes from the user and does not prove that the tested commit contains exactly those patches.

If tests are needed, Ctrl-k prepares the original patches for the selected email revision. The dialog checks a successful base checkout with a source tarball and shows the destination and filters before confirmation. KernelCIClient.trigger_patchset performs the authenticated submission. A local receipt keeps the patchset and tree IDs so c can refresh the submitted tree without requiring a local review branch.

The two paths retrieve different evidence: Dashboard results for a linked commit, or Maestro jobs for a submitted tree. b4 summarizes the reported outcomes and leaves missing or pending evidence visible. This workflow does not use RegressionReport to claim that the series introduced a regression. Pull-request email lookup is also available through b4 pr --check-kernelci.

Sources:
b4 development workflow: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Result lookup: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci.py
Patch submission: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_submit.py
Existing-result links: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/src/b4/kernelci_links.py
Dependency: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/pyproject.toml
-->

---

<!-- _class: table -->

## Reliability makes the interface usable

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

<!-- _class: table -->

## MCP exposes the same comparison operation

| Consumer | Entry point |
| :--- | :--- |
| CLI | `results compare` and `results gate` |
| Python application | `KernelCIClient.compare_results(...)` |
| MCP client | `compare_checkouts(...)` |

The packaged MCP tool calls the public client directly.

Discover the tools exposed by the deployed server.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Registered MCP comparison tool</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">MCP documentation</a> <a href="https://github.com/kernelci/kci-dev/pull/278">MCP contribution</a></div>

<!--
MCP is another interface to the public client. In the inspected source, compare_checkouts calls KernelCIClient.compare_results and returns the report, including duplicate occurrences and the incomplete flag. The model does not need to invent its own regression classification from a screenshot or aggregate counts.

This tool is part of the packaged server's registered read-only tools. A hosted deployment or a connector may expose a different set. The deployed tool list is the operational contract, so a demonstration should discover capabilities instead of assuming every source-level tool is present everywhere.

The MCP server was contributed by Ben Copeland and builds on the Python API I introduced. Clients discover the tools exposed by the deployed server through MCP.

Sources:
Registered MCP comparison tool: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
MCP documentation: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
MCP contribution: https://github.com/kernelci/kci-dev/pull/278
-->

---

<!-- _class: table -->

## Checkout issue reports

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

<!-- _class: table -->

## Tree history and hardware results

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

<!-- _class: table -->

## An evidence-led MCP investigation

“Compare these revisions, show the new failures, and explain which conclusions the evidence supports.”

| Step | Tool or evidence |
| :--- | :--- |
| Select the revisions | `list_trees`, `list_commits` |
| Compare the checkouts | `compare_checkouts` |
| Find issue context | `list_missing_issues`, `list_new_issues` |
| Explain a candidate | `get_build`, `get_test`, linked logs and artifacts |

Discover which tools the deployed server exposes before the demonstration.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md">MCP tools and response limits</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Tool implementations</a></div>

<!--
This is a suggested demonstration request, not a transcript of a live run. The first step establishes the exact repository, branch, origin and commits. compare_checkouts provides the shared classification when the deployed server exposes it.

The issue-report tools add context for the selected checkout. list_missing_issues finds build and boot results without a tracked issue association. list_new_issues finds tracked issue versions first observed there. Neither replaces the baseline-to-candidate comparison. get_tree_report can add a recent-history view, while the hardware tools support investigation of a particular board or machine.

The agent can then inspect individual result IDs and follow log or artifact links. Logs are bounded and may be truncated. The relevant compiler error may be outside the returned excerpt or in a different artifact, as the CIP selftest example illustrates.

The final explanation should preserve the selected revisions, result identity, evidence links and limitations. A hosted deployment or connector may expose fewer tools than the current source. Any locally inferred classification should be identified separately from the server's report.

Sources:
MCP tools and response limits: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/docs/mcp.md
Tool implementations: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
-->

---

<!-- _class: report-request -->

## Report requests in ChatGPT

**Example request with KernelCI MCP connected**

“Review this CIP build. Check the selftest statuses against the logs and artifacts. Write a report with a findings table, evidence links and next steps. Separate observations from interpretation.”

Build: `maestro:6b097cc9286e1965eccb32af`

| Input | Contribution to the report |
| :--- | :--- |
| `get_build`, `get_test` | Revision, environment, statuses and artifact links |
| Linked logs and artifact manifest | Evidence behind each finding |
| ChatGPT | Explanation, findings table and report files |

<div class="sources"><a href="https://kernelci-api.westus3.cloudapp.azure.com/viewer?node_id=6b097cc9286e1965eccb32af">CIP build record</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz">Selftest log</a> <a href="https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json">Artifact manifest</a></div>

<!--
This example turns the earlier CIP investigation into a report that a maintainer can review. The build and two suite records were retrieved through the KernelCI MCP connection on 1 December 2026. The linked selftest log and artifact manifest were then inspected to explain the recorded statuses.

The request shown is a reusable example. It specifies the result under review and the information the report must preserve. The selected records describe the build phase. A report about runtime behavior would require separate runtime evidence.

KernelCI MCP supplies the structured records and artifact links. ChatGPT organizes those observations into prose and tables and can produce a report file. The linked artifacts still provide the basis for the conclusions. The full report is available as Markdown and HTML alongside the slides.

Sources:
CIP build record: https://kernelci-api.westus3.cloudapp.azure.com/viewer?node_id=6b097cc9286e1965eccb32af
Selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: report-example -->

## ChatGPT report: CIP selftest build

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
This is an excerpt from the report created in ChatGPT using the MCP records and their linked artifacts. The selected build ran on 27 November. The records and artifacts were checked again on 1 December. The report preserves that distinction instead of suggesting that the old build ran again.

The sparc64 record says FAIL, but the selftest log explicitly says that its directory was skipped because it did not exist. The memfd record says PASS, while the log records compiler errors and a failed memfd_test target. Installation later cannot find that binary. The manifest lists other memfd files but omits memfd_test.

The report therefore keeps the published statuses as observations and states the interpretation separately. The 5 December update links the proposed legacy fallback fix at 65a7e5b23f78b31e1818f9206dd249478ed7c612. It preserves the memfd build failure despite installed scripts. The proposal remains separate from the published historical status. Architecture skip handling and the underlying compiler errors still need follow-up. It does not establish a runtime kernel regression, identify an introducing commit or approve a release.

Known-issue lookups for the two suite records returned no usable response payload in this session. The full report marks their issue-association status as unknown rather than claiming that there are no known issues. This is an example of carrying a collection limitation into the report.

Sources:
Proposed reporting fix: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json
-->

---

<!-- _class: table -->

## Evidence and actions have different boundaries

| Tools | `readOnlyHint` | Registration needs |
| :--- | :--- | :--- |
| Dashboard queries | `True` | No Maestro submission token |
| Maestro node reads | `True` | API URL |
| Retry, checkout, patchset | `False` | Pipeline URL and token |

Annotations describe operations. They do not grant authorization.

Authenticated local actions remain available.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/pull/332">Tool annotations</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py">Dashboard registration</a> <a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_maestro.py">Maestro registration</a></div>

<!--
PR #332 merged on 3 December and adds explicit ToolAnnotations. Dashboard queries and Maestro get_node/list_nodes use readOnlyHint=True. retry_job, trigger_checkout and trigger_patchset use readOnlyHint=False. Both groups use destructiveHint=False and openWorldHint=True.

These are metadata hints. They neither supply credentials nor enforce authorization. openWorldHint describes interaction with external systems. Client policy can use the metadata when deciding how to present or approve an operation.

The registration conditions remain intact. Maestro node tools register when api_url is configured. The action tools register when pipeline_url and token are configured. The annotation change does not remove authenticated local actions. Public Dashboard queries use the selected Dashboard endpoint without a Maestro submission token.

The public read-only deployment and a locally authenticated server can therefore expose different capabilities. Discover the actual tool set. For a local setup, stdio is the simplest transport. The built-in HTTP transport has no authentication layer of its own, so deployment must provide any access control it requires.

Sources:
Tool annotations: https://github.com/kernelci/kci-dev/pull/332
Dashboard registration: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
Maestro registration: https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_maestro.py
-->

---

<!-- _class: table -->

## Where the common interface ends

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

<!-- _class: table -->

## Current status of the recent work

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
The latest published kci-dev release is v0.1.13, released on 3 December. Its tag points to 121e45044c50de414b6112bd9ead415e77ba9673, the source snapshot used in this update. The public Python API and shared comparison service retain their earlier release history.

Version 0.1.13 includes the compare/gate configuration fix, shared checkout issue reports, six additional MCP tools and explicit tool annotations. It also includes structured MCP analytics logging, contributed by Denys Fedoryshchenko. The optional MCP dependency now requires at least 1.30 within the 1.x series for Pydantic 2.14 compatibility.

The b4 integration is present on my development branch at 707688002335eae90f47b2c808e71dd55fc2963f. The legacy selftest correction is present on my kernelci-core fork at 65a7e5b23f78b31e1818f9206dd249478ed7c612. These are separate development changes, not features supplied by installing the kci-dev release.

Required coverage remains additional interface work. Installing v0.1.13 does not correct the historical CIP build record. Hosted MCP servers can also run different code, so discover their exposed tools before the demonstration.

Sources:
v0.1.13 release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
MCP dependency: https://github.com/kernelci/kci-dev/pull/334
b4 development work: https://github.com/aliceinwire/b4/blob/707688002335eae90f47b2c808e71dd55fc2963f/docs/maintainer/review.rst
Selftest proposal: https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py
-->

---

## The next useful guarantees

1. **History belongs to the selected candidate.**
   Validate provenance before applying historical classifications.
2. **Required coverage is explicit.**
   Record the expected jobs, environments and completion rules.
3. **Partial failures remain visible.**
   Preserve individual build and install failures alongside artifacts.

These are concrete extensions to the existing interfaces.

<div class="sources"><a href="https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py">Core comparison limits</a> <a href="https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py">Application history protection</a> <a href="https://github.com/kernelci/kci-dev/pull/330">Issue-report work</a> <a href="https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py">Build result handling</a></div>

<!--
The next work should address guarantees that multiple applications need. First, historical classification must be scoped to the candidate under review. The release-review adapter already guards that relationship, while the common compare_results implementation still needs stronger checking.

Second, coverage needs an explicit expected set. The report currently describes observations, so it cannot establish that an unobserved required job was scheduled or completed. A test plan should connect the intended jobs and environments to completion evidence.

Third, partial failure must survive every transformation. The selftest example shows why artifact presence is not enough. The merged issue-report work now propagates unsuccessful lookups instead of treating them as an empty list of problems. The proposed kernelci-core fallback now preserves explicit, attributable make failures even when scripts were installed. Integration, justified skip handling and failures that cannot be attributed from logs remain follow-up work. These guarantees improve every user interface that builds on the same layer.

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

The applications discussed at LPC help identify concrete requirements for the common project. Contributions can start with a workflow that currently needs custom glue, an example of misleading result interpretation, or a specific guarantee that would let an existing tool use KernelCI more reliably.

Sources:
v0.1.13 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.13
v0.1.8 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.8
v0.1.11 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
v0.1.12 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool annotations: https://github.com/kernelci/kci-dev/pull/332
-->

---

<!-- _class: takeaway -->

## Useful decisions need traceable evidence

**Keep the phase and identity.**\
A status belongs to a particular operation and environment.

**Reuse the interpretation.**\
CLI, applications and MCP can share the same comparison service.

**State what remains unknown.**\
Missing evidence and unassessed coverage belong in the result.

<div class="sources"><a href="https://github.com/kernelci/kci-dev">Project and contribution guide</a></div>

<!--
The recurring lesson is that a result becomes useful when its scope is clear. The phase tells us whether we built a kernel, compiled a test or executed it. The identity tells us whether two observations are comparable. Source IDs and artifacts let the reviewer inspect the evidence.

The Python API and shared report make that information available to existing applications and to MCP clients. The release-review and Patchwork tools show what can already be built. The b4 development integration brings result lookup and test requests into patch review. Their different policies expose the contracts we still need to define.

The question to take back to your own workflow is: what evidence would let your maintainer make the next decision, and which part of that evidence is currently missing? That is a concrete place to contribute.

Sources:
Project and contribution guide: https://github.com/kernelci/kci-dev
-->

---

<!-- _class: closing -->

## Questions and discussion

### Where would you use this interface?

[kci.dev](https://kci.dev)\
[kernelci/kci-dev](https://github.com/kernelci/kci-dev)

[kci-patchwork](https://github.com/aliceinwire/kci-patchwork)\
[kci_release_review](https://github.com/aliceinwire/kci_release_review)

**Arisu Tachibana**\
[arisu.tachibana@miraclelinux.com](mailto:arisu.tachibana@miraclelinux.com)

<!--
I would like to hear where this interface fits in the tools you already use. A useful discussion can start with a concrete patch review, stable update, lab-maintenance question or service integration.

What result identity and coverage would your workflow need? Which incomplete conditions should stop automation, and which should remain visible for human review? These answers can guide the shared interface and the applications built around it.

The main talk ends here. The remaining slides are backup material for questions about exact classification behavior, version boundaries and the recorded examples.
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

This narrows the false-PASS problem but does not establish complete success from the absence of a matching log line. It also does not correct the foreign-architecture false-FAIL case. Integration and deployment remain pending, and the historical records keep their recorded values.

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

# OSS Japan 2026 speaker notes

Main talk: approximately 35 minutes, followed by questions. Slides 37–42 are backup material.

## 1. Beyond Pass/Fail

Timing: 0:00–0:40

KernelCI produces evidence about kernels. The useful outcome for a developer is a decision: which change needs investigation, whether a patch comparison is meaningful, and whether the available results cover the question we asked.

I created kci-dev to make KernelCI accessible in a developer's workflow. This year I have been extending that work into a reusable Python interface and shared result interpretation. I will show how those pieces support command-line users, applications, and agents, using recorded examples from stable and CIP kernels.

The published session title is “Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI”. The conference slot is 40 minutes. This deck is paced for approximately 35 minutes plus questions. Development status is dated 3 December 2026. Historical examples retain their collection dates.

Sources:
Session details: https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html

## 2. The work behind this talk

Timing: 0:40–1:20

My perspective comes from maintaining kernels and the tools around their testing. Gentoo and CIP make the practical questions very concrete: which revision was tested, which configurations matter, and what a maintainer should do next.

kci-dev started as my own project in 2024 and became an official KernelCI project. I continue to lead it. The public Python interface and the regression-report service are contributions I will explain today. The surrounding system is a community effort, and I will distinguish my contributions from the interfaces and features contributed by other developers.

My recent work also includes Gentoo packaging and explaining KernelCI developments through Cybertrust articles. These help users reach the tooling and understand its results.

Sources:
Project history: https://kernelci.org/2026/09/
Author and project roles: https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html

## 3. The decision we want to support

Timing: 1:20–2:00

Think of a maintainer preparing a stable update or reviewing a patch series. A red result can be a new kernel problem, an existing problem, a failed test build, or a problem in the testing infrastructure. A green result can cover only part of the intended work.

The central question is what changed for this kernel under comparable conditions. I will first show why a status label needs context. Then we will look at the shared library and two applications that use it. Finally, we will see how MCP exposes the same operations to an agent. The goal is to give each consumer enough evidence to reach a consistent, appropriately limited conclusion.

Sources:
Regression service: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py

## 4. My recent work on the shared interface

Timing: 2:00–3:00

The Python API merged on 3 July. It exposes KernelCIClient and a command-compatible helper, run_command. The shared regression-report service merged on 3 September and shipped in v0.1.12 on 23 October.

The release-review and Patchwork applications make the API's value visible in complete workflows. I also worked on reliability around the interfaces, including the compare and gate configuration fix merged on 30 October. That fix is on main after v0.1.12.

On 3 December, #330 merged the shared checkout issue reports and six MCP tools. The CLI and MCP now use the same Python methods for missing and new issues. MCP also exposes the existing tree report and hardware build, boot and test methods. #332 adds explicit annotations for read-only and action tools. These additions are on main after v0.1.12.

Sources:
Python API: https://github.com/kernelci/kci-dev/pull/277
RegressionReport: https://github.com/kernelci/kci-dev/pull/307
v0.1.12: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Configuration: https://github.com/kernelci/kci-dev/pull/327
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool hints: https://github.com/kernelci/kci-dev/pull/332

## 5. A recent CIP result needs context

Timing: 3:00–4:10

This example comes from the CIP linux-5.10.y-cip branch at commit bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The dashboard identifies the overall kernel build as PASS. Two associated per-suite build records show FAIL for sparc64 and PASS for memfd.

The full paths matter. They contain build.kselftest, so these are records about producing selftest artifacts. They do not establish that those tests ran on a board. If a user interface shortens the path to the leaf name, that distinction can disappear.

The records were re-read on 30 November. The parent build is maestro:6b097cc9286e1965eccb32af. The sparc64 record ends in 3930 and the memfd record ends in 391a. The next slide compares those labels with the published build log and artifact manifest.

Sources:
Kernel build: https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a

## 6. The log and artifacts change the interpretation

Timing: 4:10–5:30

The log contains an explicit skip message for sparc64. That is not evidence of a failed runtime sparc64 test. The memfd compiler output reports implicit function declarations and a failed memfd_test target. Installation later reports that memfd_test does not exist.

The artifact metadata contains memfd scripts and fuse_mnt, but no memfd_test. The core suite similarly contains unshare_test while close_range_test failed to build. This explains why simply asking whether a suite installed any file is too weak to establish complete build success.

The evidence supports a successful kernel build alongside partial selftest build failures and skipped directories. It does not establish a runtime kernel regression or identify an introducing kernel commit. The available records and logs must remain distinct in the report.

Sources:
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact metadata: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 7. The phase belongs in the result

Timing: 5:30–6:30

These phases answer different questions. Building a test program is a prerequisite for running it, but a successful kernel image does not imply every selftest built. A successful boot also does not imply a particular test executed.

Current kernelci-core can use per-suite build-report exit statuses where the kernel supplies a usable report. Without that report, the fallback checks installed-file presence. In that fallback, any file under a suite can produce PASS, while no files can produce FAIL. This inspected implementation is consistent with the CIP pattern. The exact source revision inside the historical build container was not independently established here.

The corrective direction is to preserve phase outcomes and justified skip reasons. A missing file by itself is insufficient to decide whether a suite was inapplicable, failed to build, or failed to install.

Sources:
Suite-result implementation: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 8. One interface for several consumers

Timing: 6:30–7:30

The architecture connects several user interfaces to a common Python layer. The CLI comparison and gate, the release-review application, and the MCP compare_checkouts tool all use the public client. KernelCIClient fetches the requested result sets and can use RegressionReport to classify them.

RegressionReport itself has no HTTP or Click dependencies. That separation makes the classification logic reusable with already collected data and allows it to be tested independently of a live service.

The public client also exposes other operations, including Maestro submission and KCIDB reporting. The diagram concentrates on comparison. It does not imply that every application has identical policy, identical collection rules, or identical coverage requirements.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
Pure classifier: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py
MCP comparison: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py

## 9. A Python API that applications can use

Timing: 7:30–8:30

This example selects the historical CIP revision explicitly, including its tree name. It illustrates the shared issue-report methods merged in #330. It is a query example, not a new capture of that checkout's results.

get_missing_issues checks build and boot results whose status is not PASS and returns only those with a confirmed empty issue lookup. kind can select builds, boots or both. Each entry retains its original status, checkout coordinates, result ID and Dashboard link.

get_new_issues returns tracked issue versions whose first incident matches the exact repository, branch, tree and commit. The methods raise KciDevError for failed or malformed lookups, so a caller can distinguish a valid empty list from a collection failure. A failed later lookup does not return an earlier partial report as success.

The commit argument is a hash. If tree is omitted, the client resolves a unique matching tree name and rejects missing or ambiguous matches. Giving tree explicitly is useful when querying a historical checkout. These queries use the configured Dashboard API and need no Maestro submission token.

Sources:
Shared report contribution: https://github.com/kernelci/kci-dev/pull/330
API and error behavior: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py

## 10. Comparison depends on result identity

Timing: 8:30–9:30

Comparing only a test name would mix unrelated environments. The shared report keeps the result kind, origin, platform, architecture, compiler, configuration and path. Builds, boots and tests are processed separately. Within each kind, the remaining identity fields determine the comparison groups.

The result IDs themselves are not the stable identity across revisions. They identify individual observations and remain in the report as base_id and head_id. That gives the reader a route from a classification back to the original records.

There are limits. Unknown metadata can weaken matching, and this identity does not encode every environmental factor such as firmware or a lab device's transient state. A classification is an investigation signal with provenance, rather than proof of the physical cause.

Sources:
Identity implementation: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py

## 11. The shared classification vocabulary

Timing: 9:30–10:45

These are the six categories in RegressionReport. The table gives the usual transitions, while the backup slide records the exact precedence rules. A valid history classification can affect whether a matching failure is considered a regression, and an unstable history classification takes priority for matched results.

The word unstable needs care. The implementation also uses it for status changes that do not meet the regression or fixed rules, such as SKIP changing to PASS. It is therefore broader than a statistical diagnosis of a flaky test.

Unchanged matching passes are omitted from the report's change list. Applications that need total execution counts must retain the underlying observations. Counts in the report are classified executions, not counts of unique confirmed kernel bugs.

Sources:
Classification and precedence: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py

## 12. Repeated executions stay visible

Timing: 10:45–11:35

If results are reduced to one dictionary entry per identity, a repeated execution can overwrite another execution. My regression-report service groups observations and retains an occurrence index, preserving both results in this illustrative example.

It sorts otherwise equivalent observations by status and result ID before pairing them. That makes the result deterministic when the API returns entries in a different order. It does not recover the actual relationship between individual retries on two revisions.

This distinction matters for interpretation. Two failed observations do not automatically mean two separate bugs. Conversely, multiple result IDs are not automatically fake duplicates. The report should preserve the observations and expose how they were paired so a maintainer can investigate.

Sources:
Duplicate preservation: https://github.com/kernelci/kci-dev/pull/307
Pairing algorithm: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py

## 13. The gate has three outcomes

Timing: 11:35–12:35

The gate handles incomplete evidence before evaluating the selected failure categories. An incomplete comparison or command error exits with code two. A complete report containing a selected category exits with code one. Otherwise the command exits zero.

The default failure category is regression. A caller may also choose missing or unstable, but that is a policy decision. For example, a job deliberately removed from the test plan can appear as missing without being a kernel defect.

Zero has a limited meaning: none of the selected categories triggered the policy for the observations collected. It cannot establish that every required test ran, because the current report has no independent declaration of the required test set.

Sources:
Gate implementation: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/subcommands/results/__init__.py

## 14. A gate with explicit inputs

Timing: 12:35–13:35

Here the workflow supplies explicit baseline and candidate hashes instead of relying on the latest two tested checkouts. Adjacent entries in a testing history are not necessarily adjacent Git commits.

The command emits a structured report and communicates the gate outcome through its process exit code. A pipeline should retain both. In a shell that stops on nonzero exits, handle the command deliberately so a review-required result does not prevent the report from being archived.

This example selects regression and missing. It illustrates the policy mechanism rather than prescribing one universal release rule. The compare and gate configuration fix in #327 is on main after v0.1.12, so deployments using explicit settings or instances should select a revision containing it.

Sources:
Gate options: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/subcommands/results/__init__.py
Configuration fix: https://github.com/kernelci/kci-dev/pull/327

## 15. Completeness and coverage are separate

Timing: 13:35–14:45

There are two different sources of incompleteness: the tool may fail to retrieve evidence, or the available evidence may not cover the required work. A successful request can still return no useful executions for the question we intended to ask.

In current kci-dev, compare_results marks history request failures and certain issue-lookup failures as incomplete. It does not validate a complete required-job plan. It also requests recent tree history without checking that the returned head matches the explicitly selected candidate.

The release-review application adds a head check and records collection limitations. That is a useful application-level protection and a candidate for a shared guarantee. We should keep the implemented protections separate from the additional coverage contract we still need.

Sources:
Core comparison: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py

## 16. Application: release review

Timing: 14:45–15:45

The release-review application is a concrete example of importing kci-dev into a separate tool. It uses the public client directly and preserves the library's comparison classifications rather than calling the CLI and parsing text.

It adds presentation and workflow responsibilities: retaining observations, tracking issue lookup budgets, gathering selected details and writing HTML with the complete JSON alongside it. An empty known_issues list is meaningful only when the corresponding lookup succeeded. A failed or skipped lookup must remain visible.

The application does not trigger jobs or approve a release. Its required_coverage field is not_assessed and release_approved is false. Those explicit fields let another consumer understand the report's scope without inferring a broader guarantee from a green status.

Sources:
Application source and behavior: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md
Report implementation: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py

## 17. Fewer failures can still include a regression

Timing: 15:45–17:00

This is a historical report, not a live count. The baseline is commit 79643295eba17affbd16ca97f3ef04c90266b28c and the candidate is a91a6aa9253c64936f0bd8273a2a3c11522ec9c3, on linux-6.6.y. The recorded candidate corresponds to the v6.6.158 report.

Failed test counts fell from 1,093 to 951. But the execution populations also changed: there were fewer builds, more boots, and more tests. Comparing only the aggregate failure total hides those changes.

The identity-based comparison retained one regression candidate. It also contained 870 persistent failures, 2,573 new entries and 1,047 missing entries. These are execution classifications across the report, and should not be read as unique defect counts. The report's assessment was REVIEW_REQUIRED.

Sources:
Recorded comparison and full hashes: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json

## 18. The candidate stays linked to its evidence

Timing: 17:00–17:50

The regression candidate has a concrete identity and links to both observations. The baseline test ID is maestro:6aa951a120239ade903b8b85 and the candidate test ID is maestro:6ac10d6da3f195e1aa2b706c. The full configuration is retained in the JSON, including the Chromebook and module-compression settings.

This is enough to identify what a maintainer should inspect next. It is not enough to assign causality to a patch. Logs, environmental conditions and further reproduction can change the interpretation.

The report keeps the candidate even though the overall number of failed tests fell. That is the useful behavior: direct the reviewer to a specific change in observations while preserving uncertainty about cause and overall coverage.

Sources:
Recorded candidate and result IDs: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json

## 19. Application: a Patchwork series URL

Timing: 17:50–19:00

kci-patchwork accepts a complete series URL and resolves the ordered patch set through the Patchwork API. Preparation stores the inputs and a manifest, giving later stages a stable record of what was selected.

BASE_NODE must identify an appropriate existing checkout in the chosen instance. The selected job must also exist in that instance. Preparation validates the input structure, but cannot establish patch applicability or required test coverage.

The command on this slide prepares the run. Adding --submit starts the submission and watch workflow. The application uses kci-dev's public client for KernelCI operations. It is a standalone integration, and does not claim that the Patchwork website has embedded kci-dev or that a review comment has been posted.

Sources:
Patchwork application: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md
Workflow details: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md

## 20. Submission has a recovery path

Timing: 19:00–19:50

Submission crosses a boundary where a network failure can leave the client uncertain whether a job was created. Repeating the request immediately can create duplicate work. The application therefore saves its attempt and supports reconciliation when submission is unknown.

After a known submission, the watcher may return while jobs are still running. A timeout is not the same as a failed kernel test. The saved run can be inspected or watched again. Comparison begins after the patched tree reaches complete terminal results.

The report retains the baseline identity, patched-tree identity and observed execution scope. Existing output directories are protected against accidental reuse. These workflow decisions belong around the API, while the API handles the KernelCI operations themselves.

Sources:
Submission and recovery workflow: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md

## 21. A completed run can leave an incomplete comparison

Timing: 19:50–21:05

This capture recovered the terminal state of an existing staging run. Public API snapshots were replayed through the unmodified collector. Local run metadata was reconstructed, so the capture is not presented as the original invocation's untouched output. No new submission was made during recovery.

The patch application and two descendant build records had completed with pass. However, the baseline subtree included many runtime jobs and tests that were absent from this patched run. The comparator retained 3,699 missing entries, as well as ambiguous and incomplete baseline observations.

Those counts do not mean 3,699 required tests failed. They show that the selected observation sets did not support a complete comparison. The application consequently retained EVIDENCE_INCOMPLETE, with required coverage still not assessed. Terminal jobs and complete comparison evidence are different properties.

Sources:
Recorded terminal evidence and provenance: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json

## 22. Shared API, different application responsibilities

Timing: 21:05–21:55

This distinction prevents an overclaim about code reuse. Both applications use KernelCIClient for KernelCI access. Release review uses the shared regression classifier and adds reporting and collection safeguards. The Patchwork application has a separate comparison implementation for Maestro job subtrees, baseline matching and workflow-specific states.

The integration benefit already exists: neither application needs to rebuild the whole connection to KernelCI. However, their status vocabularies and comparison units are not yet interchangeable.

That gives us concrete work to evaluate. We can identify which guarantees belong in the common client and which remain specific to a patch workflow or release workflow. Sharing the transport is one step. Sharing every decision contract requires explicit agreement and further implementation.

Sources:
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Patchwork comparison: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py

## 23. Reliability makes the interface usable

Timing: 21:55–22:50

An integration needs dependable failure behavior as much as successful requests. A job watcher that can wait indefinitely is difficult to use in an unattended workflow. Validation that compares the wrong identifiers can produce a misleading consistency result. Multiple fragments on stdout can make otherwise useful output unusable to a JSON consumer.

These changes are part of my maintenance work around the public interface. Bisection fixes addressed completion detection, resuming state and deadlocks. The configuration fix ensures compare and gate construct the client using the selected settings and instance.

The version boundary matters. Most of these fixes shipped in v0.1.11. The configuration change merged after v0.1.12. A deployment should pin a release or commit that actually contains the behavior its application depends on.

Sources:
v0.1.11 changes and authors: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
Configuration fix: https://github.com/kernelci/kci-dev/pull/327

## 24. MCP exposes the same comparison operation

Timing: 22:50–23:50

MCP is another interface to the public client. In the inspected source, compare_checkouts calls KernelCIClient.compare_results and returns the report, including duplicate occurrences and the incomplete flag. The model does not need to invent its own regression classification from a screenshot or aggregate counts.

This tool is part of the packaged server's registered read-only tools. A hosted deployment or a connector may expose a different set. The deployed tool list is the operational contract, so a demonstration should discover capabilities instead of assuming every source-level tool is present everywhere.

The MCP server was contributed by Ben Copeland and builds on the Python API I introduced. Clients discover the tools exposed by the deployed server through MCP.

Sources:
Registered MCP comparison tool: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py
MCP documentation: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/docs/mcp.md
MCP contribution: https://github.com/kernelci/kci-dev/pull/278

## 25. Checkout issue reports

Timing: 23:50–24:40

These two MCP tools reuse get_missing_issues and get_new_issues. Both require a repository URL, branch and commit hash, with optional origin, architecture and tree. Supplying tree avoids ambiguous tree resolution.

Missing issues means missing associations for non-PASS build and boot results. The report preserves the source status, including values other than FAIL. It excludes passing results and includes an entry only after the related-issue lookup confirms an empty list. kind selects builds, boots or all, with all as the default.

New issues are already tracked issue versions. Their first-incident metadata must match the selected repository, branch, tree, commit and issue version. Missing metadata does not establish newness. The shared checkout report deduplicates issue ID and version pairs. These meanings differ from RegressionReport's new and missing categories, which describe executions present on only one side of a comparison.

MCP returns a results page for missing issues and an issues page for new issues. limit defaults to 20, offset to 0, and fields can project the returned entries. Pagination happens after the complete checkout scan, so a small page does not bound upstream work. The CLI --json form returns one array, including [] for a successful empty report. Lookup failures propagate instead of yielding a misleading partial success.

Sources:
Shared Python methods: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
MCP issue tools: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py
CLI issue reports: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/subcommands/results/__init__.py

## 26. Tree history and hardware results

Timing: 24:40–25:30

These four tools expose existing KernelCIClient methods through MCP. get_tree_report returns the Dashboard report unchanged, including checkout metadata, status summaries, build issues, possible regressions, fixed regressions and unstable tests with their histories. It uses repository URL and branch, with an optional test_path list such as ["boot", "ltp.%"].

The tree-report defaults are history_size 10, max_age_in_hours 24 and min_age_in_hours 0. History size must be from 2 to 100. The maximum age is from 1 to 720 hours, and minimum age must be nonnegative and smaller than maximum age. These inputs bound the query window but do not impose a total response-size cap. Use compare_checkouts when the question needs an exact baseline and candidate.

For hardware, discover names with list_hardware. The build, boot and test tools retrieve the last seven days from the corresponding client method. status accepts pass, fail, inconclusive or all, and lab filters by lab. Each response has its named builds, boots or tests page, total before filtering and matched after filtering. A missing lab match can report labs_present. The existing get_hardware_summary provides aggregate context.

Hardware limit defaults to 20 and ranges from 0 to 100, with offset and optional fields projection. Filtering and pagination happen after retrieval from the Dashboard. This constrains the returned page, while backend retrieval can still be large.

Sources:
MCP report tools: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py
Shared client methods: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
Query controls: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/docs/mcp.md

## 27. An evidence-led MCP investigation

Timing: 25:30–26:20

This is a suggested demonstration request, not a transcript of a live run. The first step establishes the exact repository, branch, origin and commits. compare_checkouts provides the shared classification when the deployed server exposes it.

The issue-report tools add context for the selected checkout. list_missing_issues finds build and boot results without a tracked issue association. list_new_issues finds tracked issue versions first observed there. Neither replaces the baseline-to-candidate comparison. get_tree_report can add a recent-history view, while the hardware tools support investigation of a particular board or machine.

The agent can then inspect individual result IDs and follow log or artifact links. Logs are bounded and may be truncated. The relevant compiler error may be outside the returned excerpt or in a different artifact, as the CIP selftest example illustrates.

The final explanation should preserve the selected revisions, result identity, evidence links and limitations. A hosted deployment or connector may expose fewer tools than the current source. Any locally inferred classification should be identified separately from the server's report.

Sources:
MCP tools and response limits: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/docs/mcp.md
Tool implementations: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py

## 28. Report requests in ChatGPT

Timing: 26:20–26:50

This example turns the earlier CIP investigation into a report that a maintainer can review. The build and two suite records were retrieved through the KernelCI MCP connection on 1 December 2026. The linked selftest log and artifact manifest were then inspected to explain the recorded statuses.

The request shown is a reusable example. It specifies the result under review and the information the report must preserve. The selected records describe the build phase. A report about runtime behavior would require separate runtime evidence.

KernelCI MCP supplies the structured records and artifact links. ChatGPT organizes those observations into prose and tables and can produce a report file. The linked artifacts still provide the basis for the conclusions. The full report is available as Markdown and HTML alongside the slides.

Sources:
CIP build record: https://kernelci-api.westus3.cloudapp.azure.com/viewer?node_id=6b097cc9286e1965eccb32af
Selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 29. ChatGPT report: CIP selftest build

Timing: 26:50–27:35

This is an excerpt from the report created in ChatGPT using the MCP records and their linked artifacts. The selected build ran on 27 November. The records and artifacts were checked again on 1 December. The report preserves that distinction instead of suggesting that the old build ran again.

The sparc64 record says FAIL, but the selftest log explicitly says that its directory was skipped because it did not exist. The memfd record says PASS, while the log records compiler errors and a failed memfd_test target. Installation later cannot find that binary. The manifest lists other memfd files but omits memfd_test.

The report therefore keeps the published statuses as observations and states the interpretation separately. It recommends preserving skip reasons and individual build failures, followed by a rebuild of the affected selftests. It does not establish a runtime kernel regression, identify an introducing commit or approve a release.

Known-issue lookups for the two suite records returned no usable response payload in this session. The full report marks their issue-association status as unknown rather than claiming that there are no known issues. This is an example of carrying a collection limitation into the report.

Sources:
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a
Build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 30. Evidence and actions have different boundaries

Timing: 27:35–28:35

PR #332 merged on 3 December and adds explicit ToolAnnotations. Dashboard queries and Maestro get_node/list_nodes use readOnlyHint=True. retry_job, trigger_checkout and trigger_patchset use readOnlyHint=False. Both groups use destructiveHint=False and openWorldHint=True.

These are metadata hints. They neither supply credentials nor enforce authorization. openWorldHint describes interaction with external systems. Client policy can use the metadata when deciding how to present or approve an operation.

The registration conditions remain intact. Maestro node tools register when api_url is configured. The action tools register when pipeline_url and token are configured. The annotation change does not remove authenticated local actions. Public Dashboard queries use the selected Dashboard endpoint without a Maestro submission token.

The public read-only deployment and a locally authenticated server can therefore expose different capabilities. Discover the actual tool set. For a local setup, stdio is the simplest transport. The built-in HTTP transport has no authentication layer of its own, so deployment must provide any access control it requires.

Sources:
Tool annotations: https://github.com/kernelci/kci-dev/pull/332
Dashboard registration: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_dashboard.py
Maestro registration: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/mcp/tools_maestro.py

## 31. Where the common interface ends

Timing: 28:35–29:35

A reusable interface reduces duplicated implementation, but it cannot choose every policy for every consumer. A command-line user, a patch bot and a release service may use the same result data while having different requirements about acceptable coverage and timing.

The common layer should make requests, errors, identities and classifications predictable. The application should declare what work is required, how it handles incomplete evidence, and what report or action it produces.

We should move generally useful guarantees into the shared layer once their semantics are clear. Validating that historical context belongs to the selected candidate is one example. Defining every downstream project's release policy inside the client would be a different responsibility.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
Release-review policy: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py

## 32. Current status of the recent work

Timing: 29:35–30:45

The latest release remains v0.1.12, published on 23 October. The Python API shipped in v0.1.11, and the shared comparison report and gates shipped in v0.1.12. The selected-settings fix is newer than that release.

PR #330 merged on 3 December. It shares checkout issue reporting between the CLI, Python API and MCP, fixes JSON and lookup failure handling, and adds six MCP tools. PR #332 merged the same day and adds read-only and action annotations. The source snapshot for this talk is cea26ee4e3b9450178271deb82ac13b42be66667.

These merged additions require a source revision containing them. The current main branch still reports package version 0.1.12, so the commit ID distinguishes it from the published release. The deployed server's tool list must also be checked before relying on a particular capability.

Required-coverage policy remains further interface work. The historical selftest example concerns a separate kernelci-core reporting path and does not become a corrected result merely because kci-dev's issue-report code changed.

Sources:
Latest release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Configuration fix: https://github.com/kernelci/kci-dev/pull/327
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool annotations: https://github.com/kernelci/kci-dev/pull/332

## 33. The next useful guarantees

Timing: 30:45–32:05

The next work should address guarantees that multiple applications need. First, historical classification must be scoped to the candidate under review. The release-review adapter already guards that relationship, while the common compare_results implementation still needs stronger checking.

Second, coverage needs an explicit expected set. The report currently describes observations, so it cannot establish that an unobserved required job was scheduled or completed. A test plan should connect the intended jobs and environments to completion evidence.

Third, partial failure must survive every transformation. The selftest example shows why artifact presence is not enough. The merged issue-report work now propagates unsuccessful lookups instead of treating them as an empty list of problems. The remaining build-evidence work must preserve each failed step even when other artifacts exist. These guarantees improve every user interface that builds on the same layer.

Sources:
Core comparison limits: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/api.py
Application history protection: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Issue-report work: https://github.com/kernelci/kci-dev/pull/330
Build result handling: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 34. This is community work

Timing: 32:05–33:10

I want the ownership of this work to be clear. I created kci-dev, continue to lead it, and contributed the public Python API and shared RegressionReport service. My recent additions share checkout issue reports with the CLI and MCP, expose tree and hardware reports, and annotate tool behavior. Ben Copeland contributed the MCP server and patchset command. Denys Fedoryshchenko contributed external KCIDB build submission and storage support.

Earlier comparison work by Gustavo Padovan, and issue and validation workflows by Jeny Sadadia and other contributors, are part of the foundation. Lab operators and maintainers keep the underlying evidence available.

The applications discussed at LPC help identify concrete requirements for the common project. Contributions can start with a workflow that currently needs custom glue, an example of misleading result interpretation, or a specific guarantee that would let an existing tool use KernelCI more reliably.

Sources:
v0.1.8 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.8
v0.1.11 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
v0.1.12 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Shared reports: https://github.com/kernelci/kci-dev/pull/330
Tool annotations: https://github.com/kernelci/kci-dev/pull/332

## 35. Useful decisions need traceable evidence

Timing: 33:10–34:25

The recurring lesson is that a result becomes useful when its scope is clear. The phase tells us whether we built a kernel, compiled a test or executed it. The identity tells us whether two observations are comparable. Source IDs and artifacts let the reviewer inspect the evidence.

The Python API and shared report make that information available to existing applications and to MCP clients. The release-review and Patchwork tools show what can already be built, while their differences expose the contracts we still need to define.

The question to take back to your own workflow is: what evidence would let your maintainer make the next decision, and which part of that evidence is currently missing? That is a concrete place to contribute.

Sources:
Project and contribution guide: https://github.com/kernelci/kci-dev

## 36. Questions and discussion

Timing: 34:25–35:00, then questions

I would like to hear where this interface fits in the tools you already use. A useful discussion can start with a concrete patch review, stable update, lab-maintenance question or service integration.

What result identity and coverage would your workflow need? Which incomplete conditions should stop automation, and which should remain visible for human review? These answers can guide the shared interface and the applications built around it.

The main talk ends here. The remaining slides are backup material for questions about exact classification behavior, version boundaries and the recorded examples.

## 37. Backup: exact classification precedence

This table follows the inspected _classify implementation in order. Missing or new executions are classified before history is consulted. For matched observations, unstable history takes priority. The regression and fixed history classifications still require an appropriate candidate status.

The final unequal-status rule is why unstable should not be interpreted as a statistical flakiness diagnosis. For example, SKIP to PASS reaches this category. This behavior is an explicit current contract and can be discussed separately from any future refinement of the vocabulary.

Sources:
Classifier source: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/kcidev/libs/regression.py

## 38. Backup: versions used in the examples

These identifiers make the version distinctions reproducible. The latest release on 3 December is v0.1.12. The current main snapshot contains subsequent changes, including #327, MCP analytics from #328, the shared reports and six MCP tools from #330, and annotations from #332. The analytics work in #328 is a community contribution.

The application repositories have their own pinned dependencies. The current kci-dev main branch still has package version 0.1.12. A version string therefore cannot distinguish this snapshot from the release. Pin the source revision when the integration needs post-release behavior. Recorded October reports are historical captures, rather than results refreshed for this talk.

Sources:
Release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Current kci-dev: https://github.com/kernelci/kci-dev/tree/cea26ee4e3b9450178271deb82ac13b42be66667
Patchwork snapshot: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10
Release-review snapshot: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442
Core snapshot: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 39. Backup: local MCP setup

This installation pins the exact source revision inspected for the talk, including the shared issue reports, six added MCP tools and annotations. It uses a virtual environment and installs the optional MCP dependencies. It can run in a normal Python environment on Gentoo. Register the absolute path to .venv/bin/kci-dev with mcp as its argument when the client does not inherit the activated environment.

The stdio server waits for protocol traffic when started alone. The published v0.1.12 package does not include the later changes even though the inspected main branch retains the same package version. Pinning the commit makes the example reproducible.

The public hosted endpoint is an alternative documented by KernelCI. Its deployment can differ from this local source revision. Inspect the advertised tools before using the new report examples. Local actions remain available when the selected configuration has a pipeline URL and token.

Sources:
MCP documentation: https://github.com/kernelci/kci-dev/blob/cea26ee4e3b9450178271deb82ac13b42be66667/docs/mcp.md
Source snapshot: https://github.com/kernelci/kci-dev/tree/cea26ee4e3b9450178271deb82ac13b42be66667
Hosted endpoint description: https://kernelci.org/2026/09/

## 40. Backup: scope of the selftest correction

The draft discussed here distinguishes selected architecture-specific suites, such as sparc64, powerpc and x86, from a general missing-artifact rule. It preserves native architecture aliases and does not treat kexec as an architecture-specific suite.

A genuine failure recorded by a usable per-suite build report takes precedence. Missing report entries remain failures. The draft also preserves the failure when the overall selftest build produced no tarball.

This is ongoing work, not a submitted or merged upstream fix. It addresses one false-failure pattern in legacy fallback reporting. The memfd example still needs reliable evidence of the individual build and install steps, since the presence of other suite files cannot establish that all targets succeeded.

Sources:
Current implementation and report precedence: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
Observed artifacts: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 41. Backup: contribution references

These links identify recent authored contributions in the common client and surrounding integration. #321 added explicit issue date boundaries. Pipeline #1630 merged on 5 October and excluded patchset nodes from normal checkout tarball processing. Dashboard #2084 merged on 24 September and updated the kci-dev command generator.

Both #330 and #332 merged on 3 December. The former adds shared checkout issue reporting and six MCP tools. The latter adds metadata hints while preserving the existing credential conditions for local actions. They are newer than the v0.1.12 release.

## 42. Backup: evidence and application references

The historical comparison captures preserve the original selection, collection date and report scope. The public live services may later return different information or no longer retain a record. The immutable repository links are the references for the October examples.

The November CIP case is grounded in the parent build, individual build.kselftest records and the published build artifacts. Its conclusion is limited to the observed status and artifact discrepancies. No claim of a reproduced runtime kernel regression is made.

# OSS Japan 2026 speaker notes

Main talk: approximately 35 minutes, followed by questions. Slides 35–40 are backup material.

## 1. Beyond Pass/Fail

Timing: 0:00–0:40

KernelCI produces evidence about kernels. The useful outcome for a developer is a decision: which change needs investigation, whether a patch comparison is meaningful, and whether the available results cover the question we asked.

I created kci-dev to make KernelCI accessible in a developer's workflow. This year I have been extending that work into a reusable Python interface and shared result interpretation. I will show how those pieces support command-line users, applications, and agents, using recorded examples from stable and CIP kernels.

The published session title is “Beyond Pass/Fail: Kernel Testing for Developers, Applications, AI”. The conference slot is 40 minutes. This deck is paced for approximately 35 minutes plus questions. Development status is dated 30 November 2026. Historical examples retain their collection dates.

Sources:
Session details: https://www.cybertrust.co.jp/info/2026/1118-open-source-summit-japan.html

## 2. The work behind this talk

Timing: 0:40–1:30

My perspective comes from maintaining kernels and the tools around their testing. Gentoo and CIP make the practical questions very concrete: which revision was tested, which configurations matter, and what a maintainer should do next.

kci-dev started as my own project in 2024 and became an official KernelCI project. I continue to lead it. The public Python interface and the regression-report service are contributions I will explain today. The surrounding system is a community effort, and I will distinguish my contributions from the interfaces and features contributed by other developers.

My recent work also includes Gentoo packaging and explaining KernelCI developments through Cybertrust articles. These help users reach the tooling and understand its results.

Sources:
Project history: https://kernelci.org/2026/09/
Author and project roles: https://www.cybertrust.co.jp/blog/linux-learning/kernelci-2025-q4-updates.html

## 3. The decision we want to support

Timing: 1:30–2:20

Think of a maintainer preparing a stable update or reviewing a patch series. A red result can be a new kernel problem, an existing problem, a failed test build, or a problem in the testing infrastructure. A green result can cover only part of the intended work.

The central question is what changed for this kernel under comparable conditions. I will first show why a status label needs context. Then we will look at the shared library and two applications that use it. Finally, we will see how MCP exposes the same operations to an agent. The goal is to give each consumer enough evidence to reach a consistent, appropriately limited conclusion.

Sources:
Regression service: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py

## 4. My recent work on the shared interface

Timing: 2:20–3:30

The Python API merged on 3 July. It exposes KernelCIClient and a command-compatible helper, run_command. The shared regression-report service merged on 3 September and shipped in v0.1.12 on 23 October.

The release-review and Patchwork applications make the API's value visible in complete workflows. I also worked on reliability around the interfaces, including the compare and gate configuration fix merged on 30 October. That fix is on main after v0.1.12, so it should not be described as part of the release.

The most recent public pull request shown here is #330, opened on 25 November. It remains open as of 30 November. Its proposed behavior is to report missing issue associations correctly and preserve meaningful JSON and error behavior.

Sources:
Python API: https://github.com/kernelci/kci-dev/pull/277
RegressionReport: https://github.com/kernelci/kci-dev/pull/307
v0.1.12: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Configuration: https://github.com/kernelci/kci-dev/pull/327
Open issue-report fix: https://github.com/kernelci/kci-dev/pull/330

## 5. A recent CIP result needs context

Timing: 3:30–4:40

This example comes from the CIP linux-5.10.y-cip branch at commit bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71. The dashboard identifies the overall kernel build as PASS. Two associated per-suite build records show FAIL for sparc64 and PASS for memfd.

The full paths matter. They contain build.kselftest, so these are records about producing selftest artifacts. They do not establish that those tests ran on a board. If a user interface shortens the path to the leaf name, that distinction can disappear.

The records were re-read on 30 November. The parent build is maestro:6b097cc9286e1965eccb32af. The sparc64 record ends in 3930 and the memfd record ends in 391a. The next slide compares those labels with the published build log and artifact manifest.

Sources:
Kernel build: https://dashboard.kernelci.org/build/maestro:6b097cc9286e1965eccb32af
sparc64 record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930
memfd record: https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a

## 6. The log and artifacts change the interpretation

Timing: 4:40–6:00

The log contains an explicit skip message for sparc64. That is not evidence of a failed runtime sparc64 test. The memfd compiler output reports implicit function declarations and a failed memfd_test target. Installation later reports that memfd_test does not exist.

The artifact metadata contains memfd scripts and fuse_mnt, but no memfd_test. The core suite similarly contains unshare_test while close_range_test failed to build. This explains why simply asking whether a suite installed any file is too weak to establish complete build success.

The evidence supports a successful kernel build alongside partial selftest build failures and skipped directories. It does not establish a runtime kernel regression or identify an introducing kernel commit. The available records and logs must remain distinct in the report.

Sources:
Full selftest build log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact metadata: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 7. The phase belongs in the result

Timing: 6:00–7:00

These phases answer different questions. Building a test program is a prerequisite for running it, but a successful kernel image does not imply every selftest built. A successful boot also does not imply a particular test executed.

Current kernelci-core can use per-suite build-report exit statuses where the kernel supplies a usable report. Without that report, the fallback checks installed-file presence. In that fallback, any file under a suite can produce PASS, while no files can produce FAIL. This inspected implementation is consistent with the CIP pattern. The exact source revision inside the historical build container was not independently established here.

The corrective direction is to preserve phase outcomes and justified skip reasons. A missing file by itself is insufficient to decide whether a suite was inapplicable, failed to build, or failed to install.

Sources:
Suite-result implementation: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 8. One interface for several consumers

Timing: 7:00–8:10

The architecture connects several user interfaces to a common Python layer. The CLI comparison and gate, the release-review application, and the MCP compare_checkouts tool all use the public client. KernelCIClient fetches the requested result sets and can use RegressionReport to classify them.

RegressionReport itself has no HTTP or Click dependencies. That separation makes the classification logic reusable with already collected data and allows it to be tested independently of a live service.

The public client also exposes other operations, including Maestro submission and KCIDB reporting. The diagram concentrates on comparison. It does not imply that every application has identical policy, identical collection rules, or identical coverage requirements.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/api.py
Pure classifier: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py
MCP comparison: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/mcp/tools_dashboard.py

## 9. A Python API that applications can use

Timing: 8:10–9:20

This is a concrete read-only query for the CIP revision we just examined. An application imports KernelCIClient, selects a repository, branch, origin and exact commit, and receives Python data.

The application does not need to parse a human-readable terminal table. Recoverable client failures use KciDevError, so the application can distinguish an unsuccessful request from a valid empty response and decide how to present or retry it.

For integrations that need existing command behavior, run_command remains available. New integrations should use the public client methods where possible. A query that succeeds today can fail later because the service is unavailable or the data is no longer retained, so useful reports preserve the inputs and collection time.

Sources:
Library contribution: https://github.com/kernelci/kci-dev/pull/277
API and error behavior: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/api.py

## 10. Comparison depends on result identity

Timing: 9:20–10:20

Comparing only a test name would mix unrelated environments. The shared report keeps the result kind, origin, platform, architecture, compiler, configuration and path. Builds, boots and tests are processed separately. Within each kind, the remaining identity fields determine the comparison groups.

The result IDs themselves are not the stable identity across revisions. They identify individual observations and remain in the report as base_id and head_id. That gives the reader a route from a classification back to the original records.

There are limits. Unknown metadata can weaken matching, and this identity does not encode every environmental factor such as firmware or a lab device's transient state. A classification is an investigation signal with provenance, rather than proof of the physical cause.

Sources:
Identity implementation: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py

## 11. The shared classification vocabulary

Timing: 10:20–11:35

These are the six categories in RegressionReport. The table gives the usual transitions, while the backup slide records the exact precedence rules. A valid history classification can affect whether a matching failure is considered a regression, and an unstable history classification takes priority for matched results.

The word unstable needs care. The implementation also uses it for status changes that do not meet the regression or fixed rules, such as SKIP changing to PASS. It is therefore broader than a statistical diagnosis of a flaky test.

Unchanged matching passes are omitted from the report's change list. Applications that need total execution counts must retain the underlying observations. Counts in the report are classified executions, not counts of unique confirmed kernel bugs.

Sources:
Classification and precedence: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py

## 12. Repeated executions stay visible

Timing: 11:35–12:35

If results are reduced to one dictionary entry per identity, a repeated execution can overwrite another execution. My regression-report service groups observations and retains an occurrence index, preserving both results in this illustrative example.

It sorts otherwise equivalent observations by status and result ID before pairing them. That makes the result deterministic when the API returns entries in a different order. It does not recover the actual relationship between individual retries on two revisions.

This distinction matters for interpretation. Two failed observations do not automatically mean two separate bugs. Conversely, multiple result IDs are not automatically fake duplicates. The report should preserve the observations and expose how they were paired so a maintainer can investigate.

Sources:
Duplicate preservation: https://github.com/kernelci/kci-dev/pull/307
Pairing algorithm: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py

## 13. The gate has three outcomes

Timing: 12:35–13:35

The gate handles incomplete evidence before evaluating the selected failure categories. An incomplete comparison or command error exits with code two. A complete report containing a selected category exits with code one. Otherwise the command exits zero.

The default failure category is regression. A caller may also choose missing or unstable, but that is a policy decision. For example, a job deliberately removed from the test plan can appear as missing without being a kernel defect.

Zero has a limited meaning: none of the selected categories triggered the policy for the observations collected. It cannot establish that every required test ran, because the current report has no independent declaration of the required test set.

Sources:
Gate implementation: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/subcommands/results/__init__.py

## 14. A gate with explicit inputs

Timing: 13:35–14:35

Here the workflow supplies explicit baseline and candidate hashes instead of relying on the latest two tested checkouts. Adjacent entries in a testing history are not necessarily adjacent Git commits.

The command emits a structured report and communicates the gate outcome through its process exit code. A pipeline should retain both. In a shell that stops on nonzero exits, handle the command deliberately so a review-required result does not prevent the report from being archived.

This example selects regression and missing. It illustrates the policy mechanism rather than prescribing one universal release rule. The compare and gate configuration fix in #327 is on main after v0.1.12, so deployments using explicit settings or instances should select a revision containing it.

Sources:
Gate options: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/subcommands/results/__init__.py
Configuration fix: https://github.com/kernelci/kci-dev/pull/327

## 15. Completeness and coverage are separate

Timing: 14:35–15:45

There are two different sources of incompleteness: the tool may fail to retrieve evidence, or the available evidence may not cover the required work. A successful request can still return no useful executions for the question we intended to ask.

In current kci-dev, compare_results marks history request failures and certain issue-lookup failures as incomplete. It does not validate a complete required-job plan. It also requests recent tree history without checking that the returned head matches the explicitly selected candidate.

The release-review application adds a head check and records collection limitations. That is a useful application-level protection and a candidate for a shared guarantee. We should keep the implemented protections separate from the additional coverage contract we still need.

Sources:
Core comparison: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/api.py
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py

## 16. Application: release review

Timing: 15:45–16:45

The release-review application is a concrete example of importing kci-dev into a separate tool. It uses the public client directly and preserves the library's comparison classifications rather than calling the CLI and parsing text.

It adds presentation and workflow responsibilities: retaining observations, tracking issue lookup budgets, gathering selected details and writing HTML with the complete JSON alongside it. An empty known_issues list is meaningful only when the corresponding lookup succeeded. A failed or skipped lookup must remain visible.

The application does not trigger jobs or approve a release. Its required_coverage field is not_assessed and release_approved is false. Those explicit fields let another consumer understand the report's scope without inferring a broader guarantee from a green status.

Sources:
Application source and behavior: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/README.md
Report implementation: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py

## 17. Fewer failures can still include a regression

Timing: 16:45–18:00

This is a historical report, not a live count. The baseline is commit 79643295eba17affbd16ca97f3ef04c90266b28c and the candidate is a91a6aa9253c64936f0bd8273a2a3c11522ec9c3, on linux-6.6.y. The recorded candidate corresponds to the v6.6.158 report.

Failed test counts fell from 1,093 to 951. But the execution populations also changed: there were fewer builds, more boots, and more tests. Comparing only the aggregate failure total hides those changes.

The identity-based comparison retained one regression candidate. It also contained 870 persistent failures, 2,573 new entries and 1,047 missing entries. These are execution classifications across the report, and should not be read as unique defect counts. The report's assessment was REVIEW_REQUIRED.

Sources:
Recorded comparison and full hashes: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json

## 18. The candidate stays linked to its evidence

Timing: 18:00–19:00

The regression candidate has a concrete identity and links to both observations. The baseline test ID is maestro:6aa951a120239ade903b8b85 and the candidate test ID is maestro:6ac10d6da3f195e1aa2b706c. The full configuration is retained in the JSON, including the Chromebook and module-compression settings.

This is enough to identify what a maintainer should inspect next. It is not enough to assign causality to a patch. Logs, environmental conditions and further reproduction can change the interpretation.

The report keeps the candidate even though the overall number of failed tests fell. That is the useful behavior: direct the reviewer to a specific change in observations while preserving uncertainty about cause and overall coverage.

Sources:
Recorded candidate and result IDs: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json

## 19. Application: a Patchwork series URL

Timing: 19:00–20:10

kci-patchwork accepts a complete series URL and resolves the ordered patch set through the Patchwork API. Preparation stores the inputs and a manifest, giving later stages a stable record of what was selected.

BASE_NODE must identify an appropriate existing checkout in the chosen instance. The selected job must also exist in that instance. Preparation validates the input structure, but cannot establish patch applicability or required test coverage.

The command on this slide prepares the run. Adding --submit starts the submission and watch workflow. The application uses kci-dev's public client for KernelCI operations. It is a standalone integration, and does not claim that the Patchwork website has embedded kci-dev or that a review comment has been posted.

Sources:
Patchwork application: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/README.md
Workflow details: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md

## 20. Submission has a recovery path

Timing: 20:10–21:10

Submission crosses a boundary where a network failure can leave the client uncertain whether a job was created. Repeating the request immediately can create duplicate work. The application therefore saves its attempt and supports reconciliation when submission is unknown.

After a known submission, the watcher may return while jobs are still running. A timeout is not the same as a failed kernel test. The saved run can be inspected or watched again. Comparison begins after the patched tree reaches complete terminal results.

The report retains the baseline identity, patched-tree identity and observed execution scope. Existing output directories are protected against accidental reuse. These workflow decisions belong around the API, while the API handles the KernelCI operations themselves.

Sources:
Submission and recovery workflow: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/docs/workflow.md

## 21. A completed run can leave an incomplete comparison

Timing: 21:10–22:25

This capture recovered the terminal state of an existing staging run. Public API snapshots were replayed through the unmodified collector. Local run metadata was reconstructed, so the capture is not presented as the original invocation's untouched output. No new submission was made during recovery.

The patch application and two descendant build records had completed with pass. However, the baseline subtree included many runtime jobs and tests that were absent from this patched run. The comparator retained 3,699 missing entries, as well as ambiguous and incomplete baseline observations.

Those counts do not mean 3,699 required tests failed. They show that the selected observation sets did not support a complete comparison. The application consequently retained EVIDENCE_INCOMPLETE, with required coverage still not assessed. Terminal jobs and complete comparison evidence are different properties.

Sources:
Recorded terminal evidence and provenance: https://github.com/aliceinwire/presentations/blob/a49dc433f068a7d25b7274bffae1aa0f4ec1a0ba/LPC_2026_MC/notes/evidence/patchwork-series-1178390-completed.json

## 22. Shared API, different application responsibilities

Timing: 22:25–23:25

This distinction prevents an overclaim about code reuse. Both applications use KernelCIClient for KernelCI access. Release review uses the shared regression classifier and adds reporting and collection safeguards. The Patchwork application has a separate comparison implementation for Maestro job subtrees, baseline matching and workflow-specific states.

The integration benefit already exists: neither application needs to rebuild the whole connection to KernelCI. However, their status vocabularies and comparison units are not yet interchangeable.

That gives us concrete work to evaluate. We can identify which guarantees belong in the common client and which remain specific to a patch workflow or release workflow. Sharing the transport is one step. Sharing every decision contract requires explicit agreement and further implementation.

Sources:
Release-review adapter: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Patchwork comparison: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10/kci_patchwork/comparison.py

## 23. Reliability makes the interface usable

Timing: 23:25–24:30

An integration needs dependable failure behavior as much as successful requests. A job watcher that can wait indefinitely is difficult to use in an unattended workflow. Validation that compares the wrong identifiers can produce a misleading consistency result. Multiple fragments on stdout can make otherwise useful output unusable to a JSON consumer.

These changes are part of my maintenance work around the public interface. Bisection fixes addressed completion detection, resuming state and deadlocks. The configuration fix ensures compare and gate construct the client using the selected settings and instance.

The version boundary matters. Most of these fixes shipped in v0.1.11. The configuration change merged after v0.1.12. A deployment should pin a release or commit that actually contains the behavior its application depends on.

Sources:
v0.1.11 changes and authors: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
Configuration fix: https://github.com/kernelci/kci-dev/pull/327

## 24. MCP exposes the same comparison operation

Timing: 24:30–25:30

MCP is another interface to the public client. In the inspected source, compare_checkouts calls KernelCIClient.compare_results and returns the report, including duplicate occurrences and the incomplete flag. The model does not need to invent its own regression classification from a screenshot or aggregate counts.

This tool is part of the packaged server's registered read-only tools. A hosted deployment or a connector may expose a different set. The deployed tool list is the operational contract, so a demonstration should discover capabilities instead of assuming every source-level tool is present everywhere.

The MCP server was contributed by Ben Copeland and builds on the Python API I introduced. Clients discover the tools exposed by the deployed server through MCP.

Sources:
Registered MCP comparison tool: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/mcp/tools_dashboard.py
MCP documentation: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/docs/mcp.md
MCP contribution: https://github.com/kernelci/kci-dev/pull/278

## 25. An evidence-led MCP investigation

Timing: 25:30–26:20

This is a suggested demonstration request, not a transcript of a live run. The first step establishes the exact repository, branch, origin and commits. The comparison tool then provides the shared classification when the deployed server exposes it.

The agent can inspect individual result IDs, retrieve known issues and follow the log or artifact links. Logs are bounded and may be truncated. The relevant compiler error may be outside the returned excerpt or in a different artifact, as the CIP selftest example illustrates.

The final explanation should preserve the selected revisions, result identity, evidence links and limitations. If a comparison tool is absent, raw query tools can still support investigation, but the agent should identify any locally inferred classification rather than presenting it as the server's report.

Sources:
MCP tools and response limits: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/docs/mcp.md
Tool implementations: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/mcp/tools_dashboard.py

## 26. Report requests in ChatGPT

Timing: 26:20–26:50

This example turns the earlier CIP investigation into a report that a maintainer can review. The build and two suite records were retrieved through the KernelCI MCP connection on 1 December 2026. The linked selftest log and artifact manifest were then inspected to explain the recorded statuses.

The request shown is a reusable example. It specifies the result under review and the information the report must preserve. The selected records describe the build phase. A report about runtime behavior would require separate runtime evidence.

KernelCI MCP supplies the structured records and artifact links. ChatGPT organizes those observations into prose and tables and can produce a report file. The linked artifacts still provide the basis for the conclusions. The full report is available as Markdown and HTML alongside the slides.

Sources:
CIP build record: https://kernelci-api.westus3.cloudapp.azure.com/viewer?node_id=6b097cc9286e1965eccb32af
Selftest log: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz
Artifact manifest: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 27. ChatGPT report: CIP selftest build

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

## 28. Evidence and actions have different boundaries

Timing: 27:35–28:35

Read-only Dashboard tools are available without a submission token. Maestro node access depends on the configured API, and job-triggering operations require the pipeline endpoint and token. The hosted public endpoint described by KernelCI exposes read-only queries.

The server marks read-only tools and state-changing tools differently. These annotations are useful information for a client, but they are not an authorization mechanism by themselves. The client and deployment decide which actions are available and when approval is needed.

For a local setup, stdio is the simplest transport. The built-in HTTP transport has no authentication layer of its own, so network exposure needs an explicit deployment decision. This separation lets a report remain inspectable before someone decides to retry, submit a patchset, or contact a maintainer.

Sources:
MCP configuration: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/docs/mcp.md
Action registration: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/mcp/tools_maestro.py

## 29. Where the common interface ends

Timing: 28:35–29:35

A reusable interface reduces duplicated implementation, but it cannot choose every policy for every consumer. A command-line user, a patch bot and a release service may use the same result data while having different requirements about acceptable coverage and timing.

The common layer should make requests, errors, identities and classifications predictable. The application should declare what work is required, how it handles incomplete evidence, and what report or action it produces.

We should move generally useful guarantees into the shared layer once their semantics are clear. Validating that historical context belongs to the selected candidate is one example. Defining every downstream project's release policy inside the client would be a different responsibility.

Sources:
Public client: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/api.py
Release-review policy: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/report.py

## 30. Current status of the recent work

Timing: 29:35–30:45

These statuses deliberately separate released behavior, newer main-branch work and work still under development. The API shipped in v0.1.11. The shared report and gates shipped in v0.1.12. The settings and instance fix is newer than that release.

PR #330 is still open. Its changes address missing-issue reports, valid JSON output and unsuccessful lookup handling. It should not be presented as deployed behavior or as an MCP integration already merged upstream.

The legacy selftest skip proposal is draft work. Its scope is narrow: recognize selected foreign-architecture suites when a usable build report is absent, while retaining explicit build failures. It does not resolve the partial-artifact false-pass case demonstrated by memfd. Required-coverage policy is also a future interface concern, rather than an existing release guarantee.

Sources:
Release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Merged configuration fix: https://github.com/kernelci/kci-dev/pull/327
Open issue-report fix: https://github.com/kernelci/kci-dev/pull/330
Current legacy fallback: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 31. The next useful guarantees

Timing: 30:45–32:05

The next work should address guarantees that multiple applications need. First, historical classification must be scoped to the candidate under review. The release-review adapter already guards that relationship, while the common compare_results implementation still needs stronger checking.

Second, coverage needs an explicit expected set. The report currently describes observations, so it cannot establish that an unobserved required job was scheduled or completed. A test plan should connect the intended jobs and environments to completion evidence.

Third, partial failure must survive every transformation. The selftest example shows why artifact presence is not enough. The issue-report work shows why an unsuccessful lookup cannot become an empty list of problems. These guarantees improve every user interface that builds on the same layer.

Sources:
Core comparison limits: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/api.py
Application history protection: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442/kci_release_review/client.py
Issue-report work: https://github.com/kernelci/kci-dev/pull/330
Build result handling: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 32. This is community work

Timing: 32:05–33:10

I want the ownership of this work to be clear. I created kci-dev, continue to lead it, and contributed the public Python API and shared RegressionReport service. Ben Copeland contributed the MCP server and patchset command. Denys Fedoryshchenko contributed external KCIDB build submission and storage support.

Earlier comparison work by Gustavo Padovan, and issue and validation workflows by Jeny Sadadia and other contributors, are part of the foundation. Lab operators and maintainers keep the underlying evidence available.

The applications discussed at LPC help identify concrete requirements for the common project. Contributions can start with a workflow that currently needs custom glue, an example of misleading result interpretation, or a specific guarantee that would let an existing tool use KernelCI more reliably.

Sources:
v0.1.8 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.8
v0.1.11 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.11
v0.1.12 contributions: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12

## 33. Useful decisions need traceable evidence

Timing: 33:10–34:25

The recurring lesson is that a result becomes useful when its scope is clear. The phase tells us whether we built a kernel, compiled a test or executed it. The identity tells us whether two observations are comparable. Source IDs and artifacts let the reviewer inspect the evidence.

The Python API and shared report make that information available to existing applications and to MCP clients. The release-review and Patchwork tools show what can already be built, while their differences expose the contracts we still need to define.

The question to take back to your own workflow is: what evidence would let your maintainer make the next decision, and which part of that evidence is currently missing? That is a concrete place to contribute.

Sources:
Project and contribution guide: https://github.com/kernelci/kci-dev

## 34. Questions and discussion

Timing: 34:25–35:00, then questions

I would like to hear where this interface fits in the tools you already use. A useful discussion can start with a concrete patch review, stable update, lab-maintenance question or service integration.

What result identity and coverage would your workflow need? Which incomplete conditions should stop automation, and which should remain visible for human review? These answers can guide the shared interface and the applications built around it.

The main talk ends here. The remaining slides are backup material for questions about exact classification behavior, version boundaries and the recorded examples.

## 35. Backup: exact classification precedence

Backup slide

This table follows the inspected _classify implementation in order. Missing or new executions are classified before history is consulted. For matched observations, unstable history takes priority. The regression and fixed history classifications still require an appropriate candidate status.

The final unequal-status rule is why unstable should not be interpreted as a statistical flakiness diagnosis. For example, SKIP to PASS reaches this category. This behavior is an explicit current contract and can be discussed separately from any future refinement of the vocabulary.

Sources:
Classifier source: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/kcidev/libs/regression.py

## 36. Backup: versions used in the examples

Backup slide

These identifiers make the version distinctions reproducible. The latest release found on 30 November was v0.1.12. The current main snapshot contains subsequent changes, including #327 and MCP analytics from #328. The latter is community work and is not attributed to me.

The application repositories have their own pinned dependencies. A package version string alone may not distinguish a development commit from the release it preceded, so the application manifests pin source revisions. Recorded October reports are historical captures, rather than results refreshed for this talk.

Sources:
Release: https://github.com/kernelci/kci-dev/releases/tag/v0.1.12
Current kci-dev: https://github.com/kernelci/kci-dev/tree/5ce34218c564dca5fdf9c4be901a881ab77b130e
Patchwork snapshot: https://github.com/aliceinwire/kci-patchwork/blob/1acedb7ab59a2bf8ab9934c4cf76727552c04b10
Release-review snapshot: https://github.com/aliceinwire/kci_release_review/blob/b328d0a60e46a1c7062d36b2d062d0fcac7ac442
Core snapshot: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py

## 37. Backup: local MCP setup

Backup slide

This installation example chooses the published release explicitly and does not assume a distribution package already includes every optional dependency. It can run in a normal Python environment on Gentoo. The stdio server is intended to be launched by an MCP client, so running it alone will wait for protocol traffic.

For workflows that require changes merged after v0.1.12, install an explicitly selected source revision instead of assuming the release contains them. The public hosted endpoint is an alternative documented by KernelCI. Its advertised tool set should be checked before attempting a particular demonstration.

Sources:
MCP documentation: https://github.com/kernelci/kci-dev/blob/5ce34218c564dca5fdf9c4be901a881ab77b130e/docs/mcp.md
Hosted endpoint description: https://kernelci.org/2026/09/

## 38. Backup: scope of the selftest correction

Backup slide

The draft discussed here distinguishes selected architecture-specific suites, such as sparc64, powerpc and x86, from a general missing-artifact rule. It preserves native architecture aliases and does not treat kexec as an architecture-specific suite.

A genuine failure recorded by a usable per-suite build report takes precedence. Missing report entries remain failures. The draft also preserves the failure when the overall selftest build produced no tarball.

This is ongoing work, not a submitted or merged upstream fix. It addresses one false-failure pattern in legacy fallback reporting. The memfd example still needs reliable evidence of the individual build and install steps, since the presence of other suite files cannot establish that all targets succeeded.

Sources:
Current implementation and report precedence: https://github.com/kernelci/kernelci-core/blob/a258b3636e1526a27e7d8ed93b6745eb0c38549f/kernelci/kbuild.py
Observed artifacts: https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json

## 39. Backup: contribution references

Backup slide

These links identify recent authored contributions in the common client and surrounding integration. #321 added explicit issue date boundaries. Pipeline #1630 merged on 5 October and excluded patchset nodes from normal checkout tarball processing. Dashboard #2084 merged on 24 September and updated the kci-dev command generator.

The open status of #330 is intentional. The presence of a pull request or a local draft should not be confused with a released feature.

## 40. Backup: evidence and application references

Backup slide

The historical comparison captures preserve the original selection, collection date and report scope. The public live services may later return different information or no longer retain a record. The immutable repository links are the references for the October examples.

The November CIP case is grounded in the parent build, individual build.kselftest records and the published build artifacts. Its conclusion is limited to the observed status and artifact discrepancies. No claim of a reproduced runtime kernel regression is made.

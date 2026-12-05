# CIP selftest build review

Evidence reviewed on **1 December 2026**. Build recorded on **27 November 2026**. Reporting proposal updated on **5 December 2026**.

## Assessment

The kernel build passed, while some selftest programs failed to compile. The selected suite statuses do not reliably describe the build evidence. These records do not establish a runtime kernel regression.

## Selected build

| Field | Value |
| :--- | :--- |
| Kernel | `v5.10.275-cip80`, `linux-5.10.y-cip` |
| Environment | ARM64, GCC 14, CIP merged configuration |
| Revision | `bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71` |
| Build ID | `maestro:6b097cc9286e1965eccb32af` |

The [build record](https://kernelci-api.westus3.cloudapp.azure.com/viewer?node_id=6b097cc9286e1965eccb32af) reports PASS and links a kernel image. Both selected suite paths contain `build.kselftest`, identifying compilation records.

## Findings

| Published observation | Supporting evidence | Interpretation |
| :--- | :--- | :--- |
| [`sparc64`: FAIL](https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb3930) | The [selftest log](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/build_kselftest.log.gz), line 46,052, says `Skipping non-existent dir: sparc64`. | The installer skipped an absent directory. This message does not establish a failed runtime test. |
| [`memfd`: PASS](https://api.kernelci.org/viewer?node_id=6b0982bc286e1965eccb391a) | The same log records compiler errors and a failed `memfd_test` target at lines 192-215. Installation cannot find the binary at line 45,964. | Some selftest compilation failed despite the suite's PASS label. |
| Other `memfd` files are present | The [artifact manifest](https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/kselftest_metadata.json) contains `config`, `fuse_mnt`, `run_fuse_test.sh` and `run_hugetlbfs_test.sh`, but no `memfd_test`. | Some installed files do not establish that the entire suite built successfully. |

## Proposed reporting correction

The [kernelci-core proposal](https://github.com/aliceinwire/kernelci-core/blob/65a7e5b23f78b31e1818f9206dd249478ed7c612/kernelci/kbuild.py) preserves explicit suite build failures when older kernels do not supply a usable native build report. It attributes failed absolute make targets to the most specific selftest suite and keeps the failure visible even when scripts or other files were installed.

For the selected `memfd` evidence, this rule yields **FAIL**. Usable native build reports retain precedence. The proposal is on a development fork and is not in upstream main as of 5 December. The historical record above remains PASS.

The correction addresses result reporting. The compiler errors still require investigation and a rebuild. Foreign-architecture skip handling remains separate, and failures without attributable log targets can still escape the fallback.

## Follow-up checks

1. Integrate the proposed failure-preserving fallback and address justified skip reasons separately.
2. Investigate the `memfd` compiler errors, rebuild the affected selftests, and check that the expected binaries are present before assessing runtime results.

## Scope and limitations

This review covers one kernel build and two suite records. It does not assess required coverage or compare revisions. It cannot identify an introducing commit or approve a release.

Known-issue lookups returned no usable payload for either selected suite. Their issue-association status remains **unknown**.

## Evidence collection

KernelCI MCP supplied the build and suite records through `get_build` and `get_test`. The linked log and artifact manifest supplied the compilation and installation evidence. Record IDs retain the `maestro:` origin. Line numbers refer to the decompressed log retrieved on 1 December 2026.

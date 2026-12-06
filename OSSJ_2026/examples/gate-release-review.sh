#!/bin/sh
# Compare the linux-6.6.y revisions from the release-review example.
set -eu

gate_status=0
kci-dev results gate \
  --giturl https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git \
  --branch linux-6.6.y --origin maestro \
  --base 79643295eba17affbd16ca97f3ef04c90266b28c \
  --head a91a6aa9253c64936f0bd8273a2a3c11522ec9c3 \
  --fail-on regression --format json \
  > gate-report.json || gate_status=$?

case "$gate_status" in
  0) printf '%s\n' 'Selected policy clear; check coverage and job completion.' ;;
  1) printf '%s\n' 'Review regression candidates in gate-report.json.' >&2 ;;
  2) printf '%s\n' 'Comparison incomplete or invalid; inspect the report and stderr.' >&2 ;;
  *) printf 'Gate command failed with status %s.\n' "$gate_status" >&2 ;;
esac
exit "$gate_status"

#!/usr/bin/env python3
"""Print the three result categories for the pinned stable review."""
from kcidev import KernelCIClient

REPOSITORY = "https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable-rc.git"
BRANCH = "linux-6.6.y"
COMMIT = "b0c1855e4ea966753189f251d526cdd52d3372f9"
ORIGIN = "maestro"
TEST_ID = "maestro:6b12a6581849c4b872a1cc88"


def main():
    client = KernelCIClient(dashboard_api="https://dashboard.kernelci.org/api")
    data = client.get_summary(ORIGIN, REPOSITORY, BRANCH, COMMIT)
    print(f"{BRANCH} @ {COMMIT}")
    for kind in ("builds", "boots", "tests"):
        counts = data["summary"][kind]["status"]
        print(kind, {k: v for k, v in counts.items() if v})


if __name__ == "__main__":
    main()

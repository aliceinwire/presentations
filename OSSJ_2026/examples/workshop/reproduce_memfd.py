#!/usr/bin/env python3
"""Rebuild two memfd binaries before and after the upstream header correction.

Uses a fresh export of the pinned source. Does not run the binaries or alter
the supplied Git checkout. Requires GCC 14, make, Git and libc development headers.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile

CIP_COMMIT = "bd8b111cdf1d9897bf4d826b7305a9c16bfe5f71"
UPSTREAM_FIX = "1c49e3783f8899555190a49024ac86d3d76633cd"
TARGETS = ("memfd_test", "fuse_test")


def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="CIP Git checkout containing the pinned commit")
    parser.add_argument("--output", type=Path, default=Path("memfd-rebuild"))
    parser.add_argument("--cc", default="gcc-14")
    args = parser.parse_args()
    compiler = run([args.cc, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    version = run([args.cc, "-dumpfullversion"], capture_output=True, text=True).stdout.strip()
    if version.split(".")[0] != "14":
        parser.error("Use GCC 14 to reproduce this compiler failure")
    target = run([args.cc, "-dumpmachine"], capture_output=True, text=True).stdout.strip()
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    source = root / "source"
    source.mkdir()
    archive = root / "source.tar"
    with archive.open("wb") as out:
        run(["git", "-C", str(args.source), "archive", CIP_COMMIT,
             "tools/testing/selftests", "include"], stdout=out)
    with tarfile.open(archive) as tar:
        tar.extractall(source, filter="data")
    archive.unlink()
    suite = source / "tools/testing/selftests/memfd"
    result = {"source_commit": CIP_COMMIT, "upstream_fix": UPSTREAM_FIX,
              "compiler": compiler, "compiler_target": target,
              "scope": "Compilation and binary creation only; no test execution or full kernel rebuild.",
              "fix": "Michael Ellerman: selftests/memfd: Fix implicit declaration warnings",
              "backport": "The two include substitutions are applied directly because CIP has extra surrounding header context."}
    for phase in ("before", "after"):
        output = root / phase
        output.mkdir()
        if phase == "after":
            for name in TARGETS:
                path = suite / (name + ".c")
                text = path.read_text()
                if text.count("#include <linux/fcntl.h>") != 1:
                    raise RuntimeError(f"Unexpected source context: {name}")
                path.write_text(text.replace("#include <linux/fcntl.h>", "#include <fcntl.h>"))
        command = ["make", "-k", "-C", str(suite), f"CC={args.cc}", f"OUTPUT={output}",
                   *(str(output / name) for name in TARGETS)]
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, env={**os.environ, "LC_ALL": "C"})
        log = proc.stdout.replace(str(root), "<workdir>")
        (root / f"{phase}.log").write_text(log)
        binaries = {name: (output / name).is_file() for name in TARGETS}
        result[phase] = {"make_exit": proc.returncode, "binaries": binaries,
                         "log_sha256": hashlib.sha256(log.encode()).hexdigest()}
        print(f"{phase}: make exit={proc.returncode}; " + "; ".join(f"{k}={'present' if v else 'absent'}" for k,v in binaries.items()))
    (root / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    if result["before"]["make_exit"] == 0 or any(result["before"]["binaries"].values()):
        raise SystemExit("The expected before-fix failure was not reproduced")
    if result["after"]["make_exit"] != 0 or not all(result["after"]["binaries"].values()):
        raise SystemExit("The after-fix build did not produce both binaries")


if __name__ == "__main__":
    main()

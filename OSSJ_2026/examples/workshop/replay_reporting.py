#!/usr/bin/env python3
"""Replay the historical selftest artifacts through two real kbuild revisions.

Read-only with respect to KernelCI. The stored dashboard result is unchanged.
Install kernelci-core dependencies first; see the companion setup instructions.
"""
import argparse
import contextlib
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen

PROPOSAL = "65a7e5b23f78b31e1818f9206dd249478ed7c612"
PARENT = "0e739e82026f2198b1d5570bf788208fd6062f45"
BASE = "https://files.kernelci.org/kbuild-gcc-14-arm64-510-cip-6b097cc9286e1965eccb32af/"
INPUTS = ("kselftest_targets.txt", "kselftest_metadata.json", "build_kselftest.log.gz")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True, type=Path, help="kernelci-core Git checkout containing the proposal and its parent")
    parser.add_argument("--output", type=Path, default=Path("reporting-replay.json"))
    parser.add_argument("--artifacts", type=Path, help="Existing downloaded inputs; otherwise download the pinned artifacts")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        artifacts = root / "artifacts"
        artifacts.mkdir()
        hashes = {}
        for name in INPUTS:
            if args.artifacts:
                content = (args.artifacts / name).read_bytes()
            else:
                with urlopen(BASE + name, timeout=45) as response:
                    content = response.read()
            hashes[name] = hashlib.sha256(content).hexdigest()
            output_name = name.removesuffix(".gz")
            if name.endswith(".gz"):
                content = gzip.decompress(content)
            (artifacts / output_name).write_bytes(content)
        results = {}
        for label, revision in (("before", PARENT), ("after", PROPOSAL)):
            source = subprocess.run(["git", "-C", str(args.core), "show", f"{revision}:kernelci/kbuild.py"],
                                    check=True, capture_output=True).stdout
            module_file = root / f"kbuild_{label}.py"
            module_file.write_bytes(source)
            spec = importlib.util.spec_from_file_location(f"kbuild_{label}", module_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            build = object.__new__(module.KBuild)
            build._af_dir = str(artifacts)
            # Preserve the paths present in the historical log. No files are
            # created at these roots and no submit/upload method is called.
            build._workspace = "/tmp/kci"
            build._srcdir = "/tmp/kci/linux"
            with contextlib.redirect_stdout(io.StringIO()):
                results[label] = dict(build._kselftest_suite_results("pass"))
        changed = {name: {"before": status, "after": results["after"][name]}
                   for name, status in results["before"].items() if results["after"][name] != status}
        output = {"parent": PARENT, "proposal": PROPOSAL, "artifact_base": BASE,
                  "input_sha256": hashes, "aggregate_input": "pass (tarball exists)",
                  "dashboard_record": "maestro:6b0982bc286e1965eccb391a",
                  "dashboard_record_changed": False, "changed_suites": changed,
                  "suite_results": results}
        args.output.write_text(json.dumps(output, indent=2) + "\n")
        for name, statuses in changed.items():
            print(f'{name}: {statuses["before"].upper()} -> {statuses["after"].upper()}')
        print("Historical dashboard record: unchanged")
        if changed.get("build.kselftest.memfd") != {"before": "pass", "after": "fail"}:
            raise SystemExit("The expected memfd reporting correction was not observed")


if __name__ == "__main__":
    main()

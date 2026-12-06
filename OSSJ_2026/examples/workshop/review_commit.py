#!/usr/bin/env python3
"""Create a read-only, revision-pinned KernelCI HTML findings report."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote, urlencode, urlparse

from kcidev import KciDevError, KernelCIClient
from summary import BRANCH, COMMIT, ORIGIN, REPOSITORY, TEST_ID

CSS = """
:root{color-scheme:light;font-family:system-ui,sans-serif;color:#301020;background:#fff6fb}
*{box-sizing:border-box}body{max-width:1120px;margin:auto;padding:36px 24px 64px}
a{color:#920047;text-underline-offset:3px}h1{font-size:clamp(32px,5vw,54px);line-height:1.06;margin:14px 0}
h2{font-size:26px;color:#920047}p{line-height:1.6}.eyebrow{font-size:13px;letter-spacing:.12em;font-weight:750;text-transform:uppercase;color:#920047}
.scope,section{background:white;border:1px solid #e8c7d8;border-radius:16px;padding:24px;margin:24px 0}
.scope{border-left:6px solid #bb286e}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{padding:20px;background:#f8e1ed;border-radius:12px}
.card b{display:block;font-size:32px;margin:8px 0}.muted{color:#725365;font-size:14px}.fail{color:#a20d47;font-weight:750}
code,pre{font-family:ui-monospace,monospace}code{overflow-wrap:anywhere}pre{background:#2a1423;color:#fff4fa;padding:20px;border-radius:10px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.5;font-size:14px}
dl{display:grid;grid-template-columns:130px 1fr;gap:10px}dt{font-weight:650}dd{margin:0;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #ead2df}
.links{display:flex;gap:18px;flex-wrap:wrap}.callout{border-left:4px solid #bb286e;padding:10px 20px;background:#fff3f9}
@media(max-width:650px){.cards{grid-template-columns:1fr}dl{grid-template-columns:1fr;gap:4px}dd{margin-bottom:12px}}
@media print{body{padding:0}section,.scope{break-inside:avoid}a{color:inherit}}
"""


def safe_link(url, label):
    if urlparse(str(url)).scheme not in ("https", "http"):
        return escape(str(label))
    return f'<a href="{escape(str(url), quote=True)}">{escape(str(label))}</a>'


def validate(data):
    selection = {"origin": ORIGIN, "repository": REPOSITORY, "branch": BRANCH, "commit": COMMIT}
    if data.get("selection") != selection:
        raise ValueError("Summary selection differs from the pinned review")
    if data["summary"]["common"].get("tree_url") != REPOSITORY:
        raise ValueError("Summary repository differs from the pinned review")
    expected = {"origin": ORIGIN, "git_repository_url": REPOSITORY,
                "git_repository_branch": BRANCH, "git_commit_hash": COMMIT}
    test = data["test"]
    for key, value in expected.items():
        if test.get(key) != value:
            raise ValueError(f"Result is outside the pinned review: {key}")
    if data["log"].get("test_id") != test["id"]:
        raise ValueError("Log and result IDs differ")
    for kind in ("builds", "boots", "tests"):
        counts = data["summary"]["summary"][kind]["status"]
        if not counts or any(type(v) is not int or v < 0 for v in counts.values()):
            raise ValueError(f"Invalid {kind} counts")


def compact_log(log):
    """Retain selected lines, and separately describe the fetched window."""
    text = log.get("text", "")
    pattern = r"TBROK:|TFAIL:|not ok|FAIL  |terminated by timeout|timed out|wdt-get-timeout"
    hits = [line for line in text.splitlines() if re.search(pattern, line)]
    return {**{k: v for k, v in log.items() if k != "text"},
            "window_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "selected_lines": hits[-12:],
            "excerpt_note": "Selected lines from the fetched window; this is not the complete log."}


def write_report(data, output):
    validate(data)
    test, log = data["test"], data["log"]
    summary = data["summary"]["summary"]
    record_url = "https://dashboard.kernelci.org/test/" + quote(test["id"], safe="")
    query = urlencode({"origin": ORIGIN, "git_url": REPOSITORY, "git_branch": BRANCH})
    summary_url = f"https://dashboard.kernelci.org/api/tree/{COMMIT}/summary?{query}"
    pairs = [("Origin", ORIGIN), ("Repository", REPOSITORY), ("Branch", BRANCH),
             ("Commit", COMMIT), ("Result ID", test["id"]), ("Build ID", test["build_id"]),
             ("Full path", test["path"]),
             ("Board", test.get("environment_misc", {}).get("platform", "unreported")),
             ("Environment", f'{test.get("architecture")} / {test.get("compiler")} / {test.get("misc", {}).get("lab")}')]
    scope = "".join(f"<dt>{escape(k)}</dt><dd><code>{escape(str(v))}</code></dd>" for k,v in pairs)
    cards = "".join(f'<div class="card">{kind.title()}<b>{summary[kind]["status"].get("FAIL",0):,} FAIL</b>'
                    + escape(", ".join(f"{n:,} {s}" for s,n in summary[kind]["status"].items() if n and s != "FAIL"))
                    + "</div>" for kind in ("builds", "boots", "tests"))
    observation = test.get("misc", {}).get("error_msg") or "See the selected diagnostic lines below."
    excerpt = "\n".join(log["selected_lines"]) or "No matching diagnostic in the fetched log window."
    limits = (f'Fetched {log.get("returned_bytes")} of {log.get("total_bytes")} bytes; '
              f'tail={log.get("tail")}; truncated={log.get("truncated")}; '
              f'scan_limited={log.get("scan_limited")}; deadline_exceeded={log.get("deadline_exceeded")}.')
    links = " ".join([safe_link(record_url, "Dashboard record"),
                     safe_link(log.get("log_url", ""), "Original log"),
                     safe_link(summary_url, "Commit summary")])
    body = f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KernelCI findings: {escape(test['environment_misc']['platform'])}</title><style>{CSS}</style>
<p class="eyebrow">Open Source Summit Japan 2026 · KernelCI findings</p>
<h1>One revision. Inspectable evidence.</h1>
<p>Collected {escape(data['collected_at'])} via {escape(data['collection_method'])}. This saved report is a snapshot.</p>
<div class="scope"><dl>{scope}</dl><div class="links">{links}</div></div>
<h2>Commit-wide results</h2><div class="cards">{cards}</div>
<p class="muted">Counts cover the entire commit across reported environments. They do not attribute failures to the email series. Additional results may arrive.</p>
<section><p class="eyebrow">Selected result</p><h2 class="fail">{escape(test['status'])}: {escape(test['path'])}</h2>
<p>{escape(observation)}</p><pre>{escape(excerpt)}</pre><p class="muted">{escape(log['excerpt_note'])}</p></section>
<section><h2>What this establishes</h2><p>The selected record reports a failure on this revision and environment. The linked log and record provide the evidence above. A root cause or newly introduced regression is not established by this snapshot.</p>
<p class="callout">Next: inspect the job and its environment, then compare a matching result on a baseline revision. A setup failure, a timeout and a kernel defect require different follow-up.</p>
<h2>Collection limits</h2><p>{escape(limits)}</p><p class="muted">SHA-256 of the fetched log window: <code>{escape(log['window_sha256'])}</code></p>
<p>This report makes no changes to KernelCI and submits no test jobs.</p></section>
<p><a href="index.html">Companion material and setup</a> · <a href="{escape(output.with_suffix('.json').name)}">Saved evidence JSON</a></p>
</html>'''
    output.write_text(body, encoding="utf-8")
    output.with_suffix(".json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def collect(test_id):
    client = KernelCIClient(dashboard_api="https://dashboard.kernelci.org/api")
    summary = client.get_summary(ORIGIN, REPOSITORY, BRANCH, COMMIT)
    test = client.get_test(test_id)
    log = client.get_log(test_id, max_bytes=300000, tail=True)
    return {"collected_at": datetime.now(timezone.utc).isoformat(),
            "collection_method": "kci-dev 0.1.13 Python API",
            "selection": {"origin": ORIGIN, "repository": REPOSITORY, "branch": BRANCH, "commit": COMMIT},
            "summary": summary, "test": test, "log": compact_log(log)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-id", default=TEST_ID)
    parser.add_argument("--output", type=Path, default=Path("same-commit-report.html"))
    parser.add_argument("--from-json", type=Path, help="Render a saved snapshot without querying the service")
    args = parser.parse_args()
    try:
        data = json.loads(args.from_json.read_text()) if args.from_json else collect(args.test_id)
    except KciDevError as exc:
        parser.exit(1, f"Unable to collect evidence: {exc}\nUse --from-json for an explicitly saved snapshot.\n")
    write_report(data, args.output)
    print(f'{data["test"]["id"]} {data["test"]["status"]}')
    print(f"HTML: {args.output}\nJSON: {args.output.with_suffix('.json')}")


if __name__ == "__main__":
    main()

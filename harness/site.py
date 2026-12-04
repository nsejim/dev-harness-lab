"""Static Pages site: the /vv scores page (expected · got · gap per case).

Stdlib only. publish.yml lays the Lovable UI over / (step 9); this landing page
is what / shows when the UI build fails, so /vv is still published.
"""

import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path

STYLE = """
:root{color-scheme:light dark;--bg:#fff;--ink:#111;--mute:#555;--line:#d9d9d9;
--ok:#0a7d4f;--okbg:#e4f5ec;--bad:#b3261e;--badbg:#fbe9e7}
@media(prefers-color-scheme:dark){:root{--bg:#0f1412;--ink:#eef2ef;--mute:#a3ada7;
--line:#2c3631;--ok:#5fd39b;--okbg:#123326;--bad:#ff8a80;--badbg:#3a1a17}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 20px 48px}
h1{font-size:28px;line-height:1.2;margin:0 0 4px}
.sub{color:var(--mute);margin:0 0 24px}
.verdict{display:inline-block;font-weight:700;padding:4px 12px;border-radius:999px}
.verdict.ok,.pill.ok{background:var(--okbg);color:var(--ok)}
.verdict.bad,.pill.bad{background:var(--badbg);color:var(--bad)}
.stats{display:flex;flex-wrap:wrap;gap:12px 32px;margin:16px 0 28px}
.stats div{min-width:140px}
.stats b{display:block;font-size:24px}
.stats span{color:var(--mute);font-size:14px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th{text-align:left;font-weight:600;border-bottom:2px solid var(--ink);padding:8px 12px 8px 0;white-space:nowrap}
td{border-bottom:1px solid var(--line);padding:10px 12px 10px 0;vertical-align:top}
td.num{font-variant-numeric:tabular-nums}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:14px}
.pill{display:inline-block;font-weight:600;font-size:13px;padding:1px 8px;border-radius:999px}
.gap{color:var(--bad)}
.none{color:var(--mute)}
footer{color:var(--mute);font-size:14px;margin-top:28px}
a{color:inherit}
"""


def _page(title: str, body: str) -> str:
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>{escape(title)}</title><style>{STYLE}</style></head>"
        f"<body><main>{body}</main></body></html>\n"
    )


def _pill(result: str) -> str:
    cls = "ok" if result == "pass" else "bad"
    return f'<span class="pill {cls}">{escape(result)}</span>'


def _gap(text: str) -> str:
    if text == "—":
        return '<span class="none">—</span>'
    return f'<span class="gap">{escape(text)}</span>'


def _inputs(inp: dict) -> str:
    return " · ".join(f"{escape(k.replace('monthly_', '').replace('_', ' '))} {escape(str(v))}"
                      for k, v in inp.items())


def _contract(checks) -> str:
    if not checks:
        return ""
    items = "".join(
        f"<li>{_pill('pass' if c['ok'] else 'FAIL')} {escape(c['check'])}"
        + (f" <span class=\"gap\">{escape(c['detail'])}</span>" if c['detail'] and not c['ok'] else "")
        + "</li>" for c in checks)
    return f'<h2 style="font-size:18px;margin:28px 0 8px">API contract</h2><ul style="list-style:none;padding:0;margin:0;line-height:2">{items}</ul>'


def render_vv(scores: dict, sha: str, repo: str, run_id: str, built_at: str) -> str:
    ok = scores["ok"]
    verdict = ('<span class="verdict ok">green</span>' if ok
               else '<span class="verdict bad">red</span>')
    rows = []
    for r in scores["rows"]:
        rows.append(
            "<tr>"
            f"<td><code>{escape(r['case'])}</code><br><small class=\"none\">{_inputs(r.get('input', {}))}</small></td>"
            f"<td class=\"num\">{escape(r['expected'])}</td>"
            f"<td class=\"num\">{escape(r['got'])}</td>"
            f"<td>{_gap(r['engine_gap'])}</td>"
            f"<td>{_pill(r['engine'])}</td>"
            f"<td>{_pill(r['agent'])}</td>"
            f"<td>{_gap(r['agent_gap'])}</td>"
            f"<td>{_pill(r.get('api', 'n/a'))}</td>"
            f"<td>{_gap(r.get('api_gap', '—'))}</td>"
            "</tr>"
        )
    commit = escape(sha[:7]) if sha else "local"
    if sha and repo:
        commit = f'<a href="https://github.com/{escape(repo)}/commit/{escape(sha)}"><code>{commit}</code></a>'
    run = ""
    if run_id and repo:
        run = f' · <a href="https://github.com/{escape(repo)}/actions/runs/{escape(run_id)}">run</a>'
    body = f"""
<h1>Scores on <code>main</code> {verdict}</h1>
<p class="sub">Every merge to <code>main</code> re-scores the reference cases with <code>bin/vv run</code> and republishes this page.</p>
<div class="stats">
  <div><b>{escape(scores['engine'])}</b><span>engine cases passing</span></div>
  <div><b>{escape(scores['agent'].split(' ')[0])}</b><span>agent <code>explainer</code> ({escape(scores['agent'].split('(')[-1].rstrip(')'))})</span></div>
  <div><b>{escape(scores.get('api', 'n/a'))}</b><span>API contract checks (<a href="../openapi.json">openapi.json</a>)</span></div>
</div>
<div class="scroll"><table>
<thead><tr><th>Case</th><th>Expected</th><th>Got</th><th>Gap</th><th>Engine</th><th>Agent</th><th>Agent gap</th><th>API</th><th>API gap</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table></div>
{_contract(scores.get('contract', []))}
<footer>Commit {commit}{run} · built <time datetime="{escape(built_at)}" id="built">{escape(built_at)}</time> ·
<a href="scores.json">scores.json</a> · toy content: invented rule and cases, for training only.</footer>
"""
    return _page("vv · dev-harness-lab", body)


def render_home() -> str:
    body = """
<h1>dev-harness-lab</h1>
<p class="sub">A training lab: any AI tool proposes a change, the same checks run, green merges and is published here.</p>
<p><a href="vv/">Scores on main (/vv)</a> · <a href="openapi.json">Engine API contract (openapi.json)</a></p>
<p class="none">The UI is not in this build: its build failed, see the publish run.</p>
"""
    return _page("dev-harness-lab", body)


def build(scores: dict, out: Path, sha: str = "", repo: str = "", run_id: str = "") -> Path:
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    site = out / "site"
    (site / "vv").mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(render_home())
    (site / "vv" / "index.html").write_text(render_vv(scores, sha, repo, run_id, built_at))
    stamped = dict(scores, commit=sha, built_at=built_at)
    (site / "vv" / "scores.json").write_text(json.dumps(stamped, indent=2) + "\n")
    spec = Path(__file__).resolve().parent.parent / "engine" / "openapi.json"
    (site / "openapi.json").write_text(spec.read_text())
    return site

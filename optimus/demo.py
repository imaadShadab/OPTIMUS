"""Load the bundled synthetic scenarios and render a self-contained report."""

from dataclasses import dataclass
from html import escape
import json
from pathlib import Path

from .verification import Status, Verification, verify_readback

_EXCHANGES = Path(__file__).resolve().parents[1] / "examples" / "exchanges.json"


@dataclass(frozen=True)
class DemoExchange:
    id: str
    controller: str
    pilot: str
    expected_status: Status
    result: Verification


def run_demo() -> list[DemoExchange]:
    """Replay the authored fixtures in their documented order."""
    fixtures = json.loads(_EXCHANGES.read_text(encoding="utf-8"))
    return [
        DemoExchange(**case, result=verify_readback(case["controller"], case["pilot"]))
        for case in fixtures
    ]


def _render_exchange(exchange: DemoExchange) -> str:
    result = exchange.result
    rows = "".join(
        f"<tr><th scope='row'>{escape(check.field)}</th>"
        f"<td>{escape(check.expected or '—')}</td>"
        f"<td>{escape(check.received or '—')}</td>"
        f"<td>{escape(check.outcome)}</td></tr>"
        for check in result.checks
    )
    detail = ""
    if rows:
        detail = (
            "<table><thead><tr><th scope='col'>Field</th>"
            "<th scope='col'>Expected</th><th scope='col'>Received</th>"
            "<th scope='col'>Check</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>"
        )
    if result.issues:
        messages = "".join(
            f"<li>{escape(issue.side)} · {escape(issue.reason.replace('_', ' '))} "
            f"<q>{escape(issue.clause)}</q></li>"
            for issue in result.issues
        )
        detail += f"<ul>{messages}</ul>"
    return f"""
<article>
  <h2>{escape(exchange.id.replace('-', ' ').capitalize())}</h2>
  <p class="status {escape(result.status)}">{escape(result.status.capitalize())}</p>
  <dl>
    <dt>Controller</dt><dd>{escape(exchange.controller)}</dd>
    <dt>Pilot</dt><dd>{escape(exchange.pilot)}</dd>
  </dl>
  {detail}
  <p class="expected">Fixture expectation · {escape(exchange.expected_status)}</p>
</article>"""


def render_report(exchanges: list[DemoExchange]) -> str:
    """Return an offline HTML view of the synthetic exchanges and field checks."""
    cards = "".join(_render_exchange(exchange) for exchange in exchanges)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OPTIMUS · Synthetic readback demonstration</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: #f3f6f8; color: #183047; font: 1rem/1.55 system-ui, sans-serif; }}
    main {{ width: min(76rem, 100% - 2rem); margin: 2.75rem auto 4rem; }}
    header {{ border-bottom: 1px solid #bdcbd5; padding: 0 0 1rem; margin-bottom: 1.5rem; }}
    h1 {{ font-size: clamp(1.8rem, 5vw, 3rem); line-height: 1.15; margin: 0; }}
    header p {{ color: #41586b; margin: .5rem 0 0; }}
    section {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 26rem), 1fr)); gap: 1rem; }}
    article {{ min-width: 0; padding: 1rem; background: white; border: 1px solid #dae3e9; border-radius: .5rem; }}
    h2 {{ font-size: 1.15rem; margin: 0 0 .5rem; }}
    .status {{ display: inline-block; border-radius: .25rem; margin: 0; padding: .125rem .5rem; font-weight: 650; }}
    .verified {{ color: #0e5942; background: #ddf3e9; }}
    .discrepancy {{ color: #8d2631; background: #fbe7e9; }}
    .incomplete {{ color: #6e450b; background: #fff0d4; }}
    .unsupported {{ color: #354959; background: #e9edf2; }}
    dt {{ font-weight: 650; }}
    dd {{ margin: 0 0 .4rem; }}
    table {{ border-collapse: collapse; font-size: .875rem; width: 100%; overflow-wrap: anywhere; }}
    th, td {{ padding: .35rem .5rem .35rem 0; text-align: left; border-bottom: 1px solid #dde5eb; }}
    .expected {{ color: #41586b; font-size: .875rem; }}
  </style>
</head>
<body>
<main>
  <header>
    <h1>OPTIMUS · Synthetic readback demonstration</h1>
    <p>Offline research prototype. For academic demonstration only.</p>
  </header>
  <section aria-label="Synthetic exchanges">{cards}</section>
</main>
</body>
</html>
"""

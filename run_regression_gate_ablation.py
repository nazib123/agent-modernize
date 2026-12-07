"""Ablation: non-regressing repair mechanisms across LegacyModernize-8.

Arms:
  - AM-NoFB            (feedback off; one validation pass)
  - AM-NaiveFB         (unconstrained iterative feedback; regenerates tests each round)
  - AM-MonotonicGate   (accept candidate iff pass-set strictly grows; pinned suite)
  - AM-NodeScopedGate  (monotonic gate + BSG node-scoped AST repair)

Outputs: JSON results + a booktabs LaTeX table of BER, regression count
(previously-passing tests broken across iterations), and accepted repair rate.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import src.config as config
from src.pipeline import run_scenario

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

MODES = ["nofb", "naive", "monotonic_gate", "node_scoped_gate"]
MODE_LABELS = {
    "nofb": "AM-NoFB",
    "naive": "AM-NaiveFB",
    "monotonic_gate": "AM-MonotonicGate",
    "node_scoped_gate": "AM-NodeScopedGate",
}


def _set_mode(mode: str) -> None:
    config.REGRESSION_AWARE_FEEDBACK = False
    if mode == "nofb":
        config.FEEDBACK_MODE = "naive"
        config.MAX_FEEDBACK_ITERATIONS = 1
    else:
        config.FEEDBACK_MODE = mode
        config.MAX_FEEDBACK_ITERATIONS = 3


def _regression_count(passing_history: list[list[str]]) -> int:
    """Tests that passed at iteration i then failed at iteration i+1, summed."""
    return sum(len(set(prev) - set(nxt)) for prev, nxt in zip(passing_history, passing_history[1:]))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", default=config.BENCHMARK_DIR)
    ap.add_argument("--out", default="results/gate_ablation.json")
    ap.add_argument("--scenarios", default="", help="comma list, e.g. S1,S6 (default: all)")
    ap.add_argument("--model", default=None)
    args = ap.parse_args()

    only = {s.strip() for s in args.scenarios.split(",") if s.strip()}
    scenarios = [
        d for d in sorted(Path(args.benchmark).iterdir())
        if (d / "gold_standard.json").is_file() and (not only or d.name.split("_")[0] in only)
    ]

    rows: dict[str, dict[str, dict]] = {}
    for scen in scenarios:
        sid = scen.name.split("_")[0]
        rows[sid] = {}
        for mode in MODES:
            _set_mode(mode)
            logger.info("=== %s / %s ===", sid, mode)
            state = run_scenario(scen, model_name=args.model)
            report = state.get("equiv_report")
            stats = state.get("gate_stats", {})
            rows[sid][mode] = {
                "ber": report.behavioral_equivalence_rate if report else 0.0,
                "passed": report.passed_tests if report else 0,
                "total": report.total_tests if report else 0,
                "regression_count": _regression_count(state.get("passing_history", [])),
                "accepted_repairs": stats.get("accepted_repairs", 0),
                "rejected_repairs": stats.get("rejected_repairs", 0),
                "iterations": state.get("iteration", 0),
            }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(rows, indent=2))
    logger.info("Wrote %s", out_path)

    # --- LaTeX table ---
    header = " & ".join(["Scen."] + [MODE_LABELS[m] for m in MODES])
    lines = ["\\begin{tabular}{l" + "c" * len(MODES) + "}", "\\toprule",
             header + " \\\\", "\\midrule"]
    for sid, cells in rows.items():
        lines.append(" & ".join([sid] + [f"{cells[m]['ber']:.1f}" for m in MODES]) + " \\\\")
    avg = {m: sum(c[m]["ber"] for c in rows.values()) / max(1, len(rows)) for m in MODES}
    lines += ["\\midrule",
              " & ".join(["Avg"] + [f"{avg[m]:.1f}" for m in MODES]) + " \\\\",
              " & ".join(["Regr."] + [f"{sum(c[m]['regression_count'] for c in rows.values())}"
                                    for m in MODES]) + " \\\\",
              "\\bottomrule", "\\end{tabular}"]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

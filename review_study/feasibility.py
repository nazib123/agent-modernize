"""Phase-0 feasibility checks for the review study.

Run as ``python -m review_study.feasibility`` to import available cases and
print a Markdown readiness table. Nothing here trusts model self-report:
spans must match real file bytes, evidence must cite an independent oracle.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .dataset import (
    GroundTruthRegression,
    GroundTruthRule,
    ModernizationCase,
    SourceSpan,
    normalize_lines,
    sha256_text,
    type_strict_equal,
)

# evidence_ref must cite something independent of model self-assessment.
_EVIDENCE_ALLOW = [
    re.compile(r"test[_::]", re.I),
    re.compile(r"pytest", re.I),
    re.compile(r"oracle[:_]", re.I),
    re.compile(r"\b[0-9a-f]{7,40}\b"),  # commit-like hash
    re.compile(r"\S+\.(cbl|cob|py|sql|json|log|txt|md)\b", re.I),
    re.compile(r"https?://", re.I),
]
_EVIDENCE_DENY = re.compile(r"self[- ]?(report|confidence|assess)|model said|llm said|verbalized", re.I)


def _is_independent_evidence(ref: str) -> bool:
    if not ref or not ref.strip() or _EVIDENCE_DENY.search(ref):
        return False
    return any(p.search(ref) for p in _EVIDENCE_ALLOW)


def compute_cohens_kappa(cases: list[ModernizationCase]) -> dict[str, float]:
    """Cohen's kappa and raw agreement over labels both annotators provided."""
    keys: list[str] = []
    for case in cases:
        keys += [k for k in case.annotator_1_labels if k in case.annotator_2_labels]
    n = len(keys)
    if n == 0:
        return {"kappa": float("nan"), "percent_agreement": float("nan"), "n_items": 0}
    a1 = a2 = agree = 0
    for case in cases:
        for k in case.annotator_1_labels:
            if k in case.annotator_2_labels:
                v1, v2 = case.annotator_1_labels[k], case.annotator_2_labels[k]
                a1 += v1
                a2 += v2
                agree += v1 == v2
    p_o = agree / n
    p_e = (a1 / n) * (a2 / n) + (1 - a1 / n) * (1 - a2 / n)
    kappa = (p_o - p_e) / (1 - p_e) if p_e < 1 else (1.0 if p_o == 1.0 else float("nan"))
    return {"kappa": round(kappa, 4), "percent_agreement": round(p_o, 4), "n_items": n}


def _check_spans(case: ModernizationCase) -> tuple[int, int]:
    ok = bad = 0
    files = {**case.legacy_files, **case.modern_files}
    for rule in case.gold_rules:
        for span in rule.legacy_spans:
            content = files.get(span.file_path)
            good, _ = span.verify(content) if content is not None else (False, "missing file")
            ok, bad = ok + good, bad + (not good)
    for reg in case.true_regressions:
        for span in (reg.legacy_span, reg.modern_span):
            content = files.get(span.file_path)
            good, _ = span.verify(content) if content is not None else (False, "missing file")
            ok, bad = ok + good, bad + (not good)
    return ok, bad


def validate_phase0_readiness(cases: list[ModernizationCase]) -> str:
    """Markdown readiness table: files, spans, evidence, annotators."""
    lines = [
        "| case_id | files_ok | spans_verified | evidence_independent | two_annotators |",
        "|---|---|---|---|---|",
    ]
    for case in cases:
        files_ok = bool(case.legacy_files) and bool(case.modern_files) and all(
            c.strip() for c in list(case.legacy_files.values()) + list(case.modern_files.values())
        )
        ok, bad = _check_spans(case)
        span_txt = f"{ok} ok / {bad} bad" if (ok + bad) else "no spans"
        ev_bad = [r.regression_id for r in case.true_regressions if not _is_independent_evidence(r.evidence_ref)]
        ev_txt = f"{len(case.true_regressions) - len(ev_bad)}/{len(case.true_regressions)}" if case.true_regressions else "no regressions"
        ann = bool(case.annotator_1_labels) and bool(case.annotator_2_labels)
        lines.append(f"| {case.case_id} | {'yes' if files_ok else 'NO'} | {span_txt} | {ev_txt} | {'yes' if ann else 'NO'} |")
    return "\n".join(lines)


# ---------------------------------------------------------------- importers

_SPAN_RE = re.compile(r"(\d+)\s*-\s*(\d+)")


def _parse_source_lines(value: str) -> list[tuple[int, int]]:
    return [(int(a), int(b)) for a, b in _SPAN_RE.findall(value or "")]


def _span(file_path: str, start: int, end: int, contents: str) -> SourceSpan:
    lines = contents.splitlines()
    excerpt = "\n".join(lines[start - 1 : end]) if 0 < start <= end <= len(lines) else ""
    return SourceSpan(
        file_path=file_path, start_line=start, end_line=end,
        snippet_hash=sha256_text(normalize_lines(excerpt)), verbatim_excerpt=excerpt,
    )


def import_legacy_modernize_case(
    scenario_dir: Path, modern_path: Path, equiv_report: Path | None = None,
) -> ModernizationCase:
    """Build a case from a LegacyModernize-8 scenario + a real generated service."""
    scenario_dir = Path(scenario_dir)
    gold = json.loads((scenario_dir / "gold_standard.json").read_text(encoding="utf-8", errors="replace"))
    legacy_files = {p.name: p.read_text(encoding="utf-8", errors="replace") for p in scenario_dir.glob("*.cbl")}
    legacy_files.update({p.name: p.read_text(encoding="utf-8", errors="replace") for p in scenario_dir.glob("*.sql")})
    modern_path = Path(modern_path)
    modern_files = {modern_path.name: modern_path.read_text(encoding="utf-8", errors="replace")}

    # Two gold-standard schemas exist in the benchmark:
    #   S1/S2:  "rules" = flat list, each rule has category + source_lines
    #   S3-S8:  "business_rules" = {"explicit": [...], "implicit": [...]}, no source_lines
    raw_rules: list[tuple[dict, str]] = []  # (rule_dict, category)
    if isinstance(gold.get("rules"), list):
        raw_rules = [(r, r.get("category", "explicit")) for r in gold["rules"]]
    elif isinstance(gold.get("business_rules"), dict):
        for cat in ("explicit", "implicit"):
            raw_rules += [(r, cat) for r in gold["business_rules"].get(cat, [])]

    rules = []
    for r, cat in raw_rules:
        spans = []
        for fname, contents in legacy_files.items():
            spans = [_span(fname, a, b, contents) for a, b in _parse_source_lines(r.get("source_lines", ""))]
            if spans:
                break
        rules.append(GroundTruthRule(
            rule_id=r["id"], category=cat if cat in ("explicit", "implicit") else "explicit",
            description=r["description"], legacy_spans=spans, oracle_test_id=f"oracle_{r['id']}",
        ))

    regressions = []
    if equiv_report and Path(equiv_report).is_file():
        rep = json.loads(Path(equiv_report).read_text(encoding="utf-8", errors="replace"))
        rule_by_id = {r.rule_id: r for r in rules}
        first_mod = next(iter(modern_files))
        mod_lines = modern_files[first_mod].splitlines()
        for t in rep.get("results", []):
            if t.get("status") != "fail":
                continue
            rule = next((rule_by_id[b] for b in t.get("business_rule_ids", []) if b in rule_by_id), None)
            leg = rule.legacy_spans[0] if rule and rule.legacy_spans else _span(
                next(iter(legacy_files)), 1, 1, next(iter(legacy_files.values())))
            mod = _span(first_mod, 1, min(1, len(mod_lines)), modern_files[first_mod])
            regressions.append(GroundTruthRegression(
                regression_id=t["test_id"], rule_id=rule.rule_id if rule else "",
                regression_type="dropped_rule", description=t.get("description", t["test_id"]),
                legacy_span=leg, modern_span=mod, provenance="real_llm_drift",
                evidence_ref=str(equiv_report) + "::" + t["test_id"],
            ))

    return ModernizationCase(
        case_id=f"{gold['scenario_id']}:{modern_path.parent.name}", domain=gold.get("domain", ""),
        legacy_language="cobol" if any(f.endswith(".cbl") for f in legacy_files) else "plsql",
        legacy_files=legacy_files, modern_files=modern_files,
        gold_rules=rules, true_regressions=regressions,
    )


def load_legacy_modernize_cases(benchmark_root: Path, results_root: Path, method: str) -> list[ModernizationCase]:
    cases = []
    for scen in sorted(Path(benchmark_root).iterdir()):
        sid = scen.name.split("_")[0]
        modern = Path(results_root) / f"{sid}_{method}" / f"{sid}_modern_service.py"
        report = Path(results_root) / f"{sid}_{method}_fair" / f"{sid}_{method}_fair_equiv_report.json"
        if (scen / "gold_standard.json").is_file() and modern.is_file():
            cases.append(import_legacy_modernize_case(scen, modern, report if report.is_file() else None))
    return cases


def import_drift_jsonl(path: Path) -> list[ModernizationCase]:
    """Import Py2->Py3 semantic-drift JSONL (arXiv:2605.21537 format family).

    Tolerates common field names; applies the type-strict oracle when expected
    and actual outputs are present.
    """
    cases = []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines()):
        if not line.strip():
            continue
        rec = json.loads(line)
        legacy = rec.get("legacy") or rec.get("source") or rec.get("py2") or ""
        modern = rec.get("candidate") or rec.get("modern") or rec.get("py3") or ""
        cid = str(rec.get("snippet_id") or rec.get("id") or f"jsonl_{i}")
        verdict = rec.get("verdict") or rec.get("label") or rec.get("drift")
        expected, actual = rec.get("expected_output"), rec.get("actual_output")
        drifted = None
        if expected is not None and actual is not None:
            drifted = not type_strict_equal(actual, expected)
        elif verdict is not None:
            drifted = str(verdict).lower() in {"drift", "inequivalent", "fail", "true", "1"}
        l_span = SourceSpan(file_path="legacy.py", start_line=1,
                            end_line=max(1, len(str(legacy).splitlines())),
                            snippet_hash=sha256_text(normalize_lines(str(legacy))), verbatim_excerpt=str(legacy))
        m_span = SourceSpan(file_path="modern.py", start_line=1,
                            end_line=max(1, len(str(modern).splitlines())),
                            snippet_hash=sha256_text(normalize_lines(str(modern))), verbatim_excerpt=str(modern))
        regressions = []
        if drifted:
            regressions.append(GroundTruthRegression(
                regression_id=f"reg_{cid}", rule_id="", regression_type="numeric_or_type_drift",
                description=f"JSONL drift record {cid}", legacy_span=l_span, modern_span=m_span,
                provenance="real_llm_drift", evidence_ref=f"{path}::line{i}"))
        cases.append(ModernizationCase(
            case_id=cid, domain="python2_migration", legacy_language="python2",
            legacy_files={"legacy.py": str(legacy)}, modern_files={"modern.py": str(modern)},
            true_regressions=regressions))
    return cases


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    cases = load_legacy_modernize_cases(root / "benchmark", root / "results", "am_ra")
    if not cases:
        cases = load_legacy_modernize_cases(root / "benchmark", root / "results", "fb-llm")
    print(f"imported {len(cases)} LegacyModernize-8 cases\n")
    print(validate_phase0_readiness(cases))
    k = compute_cohens_kappa(cases)
    print(f"\ncohen_kappa={k['kappa']} percent_agreement={k['percent_agreement']} n_items={k['n_items']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Monotonic Regression Gate + BSG Node-Scoped AST Repair.

Two non-regressing repair mechanisms for the Agent 3/4 feedback loop:

- ``MonotonicRegressionGate``: accept repair iteration C_{t+1} only when
  ``Pass(C_{t+1})`` is a strict superset of the best-seen pass set -- a repair
  that breaks a previously passing test is rejected and rolled back.
- ``BSGNodeScopedRepair``: map failing tests to BSG nodes to functions via
  Python ``ast``, regenerate ONLY the target ``FunctionDef``, and splice it
  back while verifying sibling functions stay byte-identical.
"""

from __future__ import annotations

import ast
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger(__name__)


def _passing_ids(report: Any) -> set[str]:
    return {r.test_id for r in report.results if r.passed}


@dataclass
class GateDecision:
    accepted: bool
    code: str
    passing_ids: set[str]
    broken: set[str] = field(default_factory=set)
    constraint: str = ""


class MonotonicRegressionGate:
    """Tracks (best_code, best_passing_ids); rejects non-monotonic repairs.

    Accept a candidate iff ``best_passing_ids <= passing_ids`` AND
    ``len(passing_ids) > len(best_passing_ids)``. On rejection, returns the
    best code for rollback plus a hard non-regression constraint for the
    next repair prompt.
    """

    def __init__(self) -> None:
        self.best_code: str | None = None
        self.best_tests: str | None = None
        self.best_report: Any = None
        self.best_passing_ids: set[str] = set()
        self.best_iteration: int = 0
        self.accepted_repairs: int = 0
        self.rejected_repairs: int = 0

    def step(self, code: str, tests: str | None, report: Any, iteration: int) -> GateDecision:
        passing = _passing_ids(report)
        if self.best_code is None:
            # First evaluated program becomes the baseline best.
            self._accept(code, tests, report, passing, iteration)
            return GateDecision(True, code, passing)
        if self.best_passing_ids < passing:
            self._accept(code, tests, report, passing, iteration)
            self.accepted_repairs += 1
            return GateDecision(True, code, passing)

        broken = self.best_passing_ids - passing
        self.rejected_repairs += 1
        constraint = (
            "NON-REGRESSION CONSTRAINT: the last candidate broke tests that were "
            f"already passing ({', '.join(sorted(broken)) or 'none'}); it was rejected. "
            f"You MUST keep these tests passing: {', '.join(sorted(self.best_passing_ids)) or 'none'}."
        )
        logger.info(
            "MonotonicGate: rejected iteration %d candidate (%d pass, broke %s); "
            "rolled back to iteration %d (%d pass)",
            iteration, len(passing), sorted(broken), self.best_iteration,
            len(self.best_passing_ids),
        )
        return GateDecision(False, self.best_code, passing, broken, constraint)

    def _accept(self, code: str, tests: str | None, report: Any,
                passing: set[str], iteration: int) -> None:
        self.best_code = code
        self.best_tests = tests
        self.best_report = report
        self.best_passing_ids = passing
        self.best_iteration = iteration

    @property
    def candidates_seen(self) -> int:
        return self.accepted_repairs + self.rejected_repairs

    @property
    def accepted_rate(self) -> float:
        return self.accepted_repairs / self.candidates_seen if self.candidates_seen else 0.0


_NAME_RE = re.compile(r"[^0-9a-zA-Z]+")


def _snake(name: str) -> str:
    return _NAME_RE.sub("_", name).strip("_").lower()


class BSGNodeScopedRepair:
    """Regenerate only the FunctionDef that implements a failing BSG node.

    ``regenerate_fn(fn_name, fn_source, failures) -> new_fn_source | None``
    is the pluggable Agent-3 call -- kept injectable so the mechanism is
    testable without an LLM.
    """

    def __init__(self, regenerate_fn: Callable[[str, str, list[str]], str | None]) -> None:
        self.regenerate_fn = regenerate_fn

    @staticmethod
    def map_node_to_function(bsg: Any, node_id: str, business_rule_ids: list[str],
                             code: str) -> str | None:
        """Find the function implementing a BSG node: explicit ``# bsg:<id>``
        annotation first, then snake-cased node name, then shared rule ids."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return None
        funcs = {n.name: n for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        src_lines = code.splitlines()

        # 1) Explicit annotation: a comment "# bsg:N3" on/near the def line.
        for n in funcs.values():
            seg = src_lines[max(0, n.lineno - 3):n.end_lineno]
            if any(f"bsg:{node_id}" in line for line in seg):
                return n.name

        node = bsg.get_node(node_id) if bsg is not None and node_id else None
        candidates = [_snake(node.name)] if node is not None else []
        if node is not None:
            candidates += [_snake(getattr(node, k)) for k in ("id",)
                           if getattr(node, k, None)]
        # 2) Name match: def validate_order <- node.name "Validate Order".
        for cand in candidates:
            if cand and cand in funcs:
                return cand
            for fname in funcs:
                if cand and (fname == cand or fname.endswith("_" + cand) or cand.endswith("_" + fname)):
                    return fname
        # 3) Shared rule ids: another node carrying the same business rules.
        if bsg is not None and business_rule_ids:
            wanted = set(business_rule_ids)
            for other in getattr(bsg, "nodes", []):
                if wanted & set(getattr(other, "business_rule_ids", [])):
                    cand = _snake(other.name)
                    if cand in funcs:
                        return cand
        return None

    def repair(self, code: str, node_ids: list[str], bsg: Any,
               failures: list[str]) -> str | None:
        """Splice regenerated bodies for the mapped functions; siblings must
        remain byte-identical. Returns new code, or None when unscoped."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return None
        funcs = {n.name: n for n in ast.walk(tree)
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

        targets: dict[str, str] = {}  # fn_name -> node_id
        for nid in node_ids:
            fname = self.map_node_to_function(bsg, nid, [], code)
            if fname and fname not in targets:
                targets[fname] = nid
        if not targets:
            return None

        lines = code.splitlines(keepends=True)
        edits: list[tuple[int, int, str]] = []
        for fname, nid in targets.items():
            node = funcs[fname]
            old_src = "".join(lines[node.lineno - 1:node.end_lineno])
            new_src = self.regenerate_fn(fname, old_src, failures)
            if not new_src:
                return None
            if not new_src.endswith("\n"):
                new_src += "\n"
            edits.append((node.lineno - 1, node.end_lineno, new_src))

        out = list(lines)
        for start, end, new_src in sorted(edits, reverse=True):
            out[start:end] = [new_src]
        new_code = "".join(out)

        # AST digest: every untouched top-level function must be identical.
        try:
            new_tree = ast.parse(new_code)
        except SyntaxError:
            return None
        old_map = {n.name: ast.dump(n) for n in tree.body
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        new_map = {n.name: ast.dump(n) for n in new_tree.body
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for fname, digest in old_map.items():
            if fname not in targets and new_map.get(fname) != digest:
                logger.warning("NodeScopedRepair: sibling %s changed -- refusing splice", fname)
                return None
        return new_code

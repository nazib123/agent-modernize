"""Mock smoke tests for MonotonicRegressionGate and BSGNodeScopedRepair."""

from __future__ import annotations

import sys
import types
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.repair_gates import BSGNodeScopedRepair, MonotonicRegressionGate
from src.models.equivalence_report import BehavioralEquivalenceReport, TestResult, TestStatus


def report(*pairs: tuple[str, bool]) -> BehavioralEquivalenceReport:
    return BehavioralEquivalenceReport(
        scenario_id="X",
        results=[TestResult(t, "", TestStatus.PASS if p else TestStatus.FAIL, "") for t, p in pairs],
    )


def test_gate_first_accept_baseline():
    g = MonotonicRegressionGate()
    d = g.step("code_v0", None, report(("t1", True), ("t2", False)), 1)
    assert d.accepted and g.best_passing_ids == {"t1"}


def test_gate_accepts_strictly_growing():
    g = MonotonicRegressionGate()
    g.step("v0", None, report(("t1", True), ("t2", False)), 1)
    d = g.step("v1", None, report(("t1", True), ("t2", True)), 2)
    assert d.accepted and g.best_code == "v1" and g.accepted_repairs == 1


def test_gate_rejects_regression_and_rolls_back():
    g = MonotonicRegressionGate()
    g.step("v0", None, report(("t1", True), ("t2", True), ("t3", False)), 1)
    d = g.step("v1", None, report(("t1", True), ("t2", False), ("t3", True)), 2)
    assert not d.accepted
    assert d.code == "v0"                      # rollback target
    assert d.broken == {"t2"}                  # newly broken test
    assert "t1" in d.constraint and "t2" in d.constraint
    assert g.rejected_repairs == 1


def test_gate_rejects_lateral_move():
    g = MonotonicRegressionGate()
    g.step("v0", None, report(("t1", True), ("t2", False)), 1)
    # same pass-set size, different member: no strict growth -> reject
    d = g.step("v1", None, report(("t1", False), ("t2", True)), 2)
    assert not d.accepted and d.broken == {"t1"}


@dataclass
class FakeNode:
    id: str
    name: str
    business_rule_ids: list[str] = field(default_factory=list)


@dataclass
class FakeBSG:
    nodes: list[FakeNode]

    def get_node(self, node_id):
        return next((n for n in self.nodes if n.id == node_id), None)


CODE = '''from fastapi import FastAPI

app = FastAPI()


def validate_order(req):
    # bsg:N1
    return {"ok": True}


def bill_order(req):
    total = req.amount * 2
    return {"total": total}
'''


def test_scoped_repair_splices_only_target():
    bsg = FakeBSG([FakeNode("N1", "Validate Order", ["BR-001"]),
                   FakeNode("N2", "Bill Order", ["BR-002"])])
    seen = []

    def regen(fn_name, fn_source, failures):
        seen.append(fn_name)
        return "def validate_order(req):\n    # bsg:N1\n    return {\"ok\": req.amount > 0}\n"

    out = BSGNodeScopedRepair(regen).repair(CODE, ["N1"], bsg, ["t1 fails"])
    assert out is not None
    assert seen == ["validate_order"]
    assert 'return {"ok": req.amount > 0}' in out
    assert "total = req.amount * 2" in out          # sibling untouched
    assert "from fastapi import FastAPI" in out


def test_scoped_repair_falls_back_when_unmapped():
    bsg = FakeBSG([FakeNode("N9", "No Such Operation", ["BR-099"])])
    out = BSGNodeScopedRepair(lambda *a: "def x():\n    pass\n").repair(CODE, ["N9"], bsg, ["f"])
    assert out is None


def test_scoped_repair_name_matching_without_annotation():
    code = "def bill_order(req):\n    return 1\n"
    bsg = FakeBSG([FakeNode("N2", "Bill Order", ["BR-002"])])
    out = BSGNodeScopedRepair(lambda n, s, f: "def bill_order(req):\n    return 2\n").repair(
        code, ["N2"], bsg, ["f"])
    assert out is not None and "return 2" in out

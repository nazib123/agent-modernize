"""Dataset schema for the code-linked review study (Pydantic v2).

Every claim about a regression or a rule is anchored to a ``SourceSpan`` whose
``verbatim_excerpt`` must match the real bytes in the referenced file -- this is
what lets the feasibility checker reject hallucinated line numbers.
"""

from __future__ import annotations

import hashlib
from typing import Literal

from pydantic import BaseModel, Field


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalize_lines(text: str) -> str:
    """Normalize for span comparison: strip trailing whitespace per line."""
    return "\n".join(line.rstrip() for line in text.splitlines())


def type_strict_equal(a: object, b: object) -> bool:
    """Type-strict equality oracle (arXiv:2605.21537): same type AND same value,
    recursively through containers. Catches int->float drift that ``==`` misses."""
    if type(a) is not type(b):
        return False
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(type_strict_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(type_strict_equal(a[k], b[k]) for k in a)
    return a == b


class SourceSpan(BaseModel):
    file_path: str
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    snippet_hash: str
    verbatim_excerpt: str

    def extract_from(self, file_contents: str) -> str | None:
        """Return the normalized excerpt this span claims, or None if out of bounds."""
        lines = file_contents.splitlines()
        if self.start_line < 1 or self.end_line > len(lines) or self.start_line > self.end_line:
            return None
        return normalize_lines("\n".join(lines[self.start_line - 1 : self.end_line]))

    def verify(self, file_contents: str) -> tuple[bool, str]:
        """Check this span against real file bytes. Rejects hallucinated spans."""
        actual = self.extract_from(file_contents)
        if actual is None:
            return False, "line bounds outside file or inverted"
        claimed = normalize_lines(self.verbatim_excerpt)
        if actual != claimed:
            return False, "verbatim_excerpt does not match file lines"
        if self.snippet_hash and self.snippet_hash != sha256_text(claimed):
            return False, "snippet_hash mismatch"
        return True, "verified"


class GroundTruthRule(BaseModel):
    rule_id: str
    category: Literal["explicit", "implicit"]
    description: str
    legacy_spans: list[SourceSpan] = Field(default_factory=list)
    oracle_test_id: str


class GroundTruthRegression(BaseModel):
    regression_id: str
    rule_id: str
    regression_type: Literal[
        "dropped_rule",
        "inverted_condition",
        "numeric_or_type_drift",
        "boundary_shift",
        "state_corruption",
        "exception_swallowed",
    ]
    description: str
    legacy_span: SourceSpan
    modern_span: SourceSpan
    provenance: Literal["real_incident", "real_llm_drift", "seeded_mutation"]
    evidence_ref: str


class ModernizationCase(BaseModel):
    case_id: str
    domain: str
    legacy_language: str
    legacy_files: dict[str, str]
    modern_files: dict[str, str]
    gold_rules: list[GroundTruthRule] = Field(default_factory=list)
    true_regressions: list[GroundTruthRegression] = Field(default_factory=list)
    annotator_1_labels: dict[str, bool] = Field(default_factory=dict)
    annotator_2_labels: dict[str, bool] = Field(default_factory=dict)

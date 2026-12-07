# Unified Research Plan, Literature Verification & Implementation Prompts

**Authors:** Sheikh Nazib Ahmed, Marnim Galib (UT Arlington)
**Predecessor Paper:** *AgentModernize: Preserving Business Logic in Legacy Modernization with Multi-Agent LLMs and Behavioral Specification Graphs* (`arXiv:2605.17535v2`)
**Key Motivating Baselines:**
- *Articulate but Wrong: Self-Review Failures in LLM-Based Code Modernization* (`arXiv:2605.21537`, May 2026)
- *Reversa: A Reverse Documentation Engineering Framework for Converting Legacy Software into Operational Specifications for AI Agents* (`arXiv:2605.18684`, May 2026)
- *IRONPROOF: COBOL-to-Python Transpilation with SMT-Based Equivalence Checking* (`arXiv:2610.11073`, Oct 2026)
- *FEAgent: Functionally Equivalent or Not? Graph-Grounded Differential Surrogate Execution for Code Equivalence* (`arXiv:2610.04371`, Oct 2026)

---

## Part 1: Is This Research Concept Truly Unique? (Verified Across arXiv, IEEE & ACM)

### 1.1 Honest Novelty Verdict
**YES — as a controlled empirical study and calibration/repair methodology, this concept is genuinely unoccupied across arXiv, IEEE Xplore, and the ACM Digital Library.**
However, **how you frame the contribution is decisive**:

- **DO NOT claim** *"we are the first framework to attach code traceability links and confidence labels to extracted legacy specifications."*
  - **Why:** `Reversa` (`arXiv:2605.18684`, posted May 18, 2026) already proposed a multi-agent COBOL-to-Go documentation pipeline with file traceability, internal confidence tags (`confirmed = 1.0`, `inferred = 0.5`), and human-validation gaps.
- **DO claim (100% Unoccupied & Verified):**
  1. **First Controlled Empirical Evaluation of Code-Linked & Uncertainty-Guided Legacy Modernization Review (2×2 Factorial):** `Reversa` explicitly admits in Section 7 that its `97.1%` confidence index was **self-reported by the pipeline with zero independent audit and zero control-group comparison**, and `Articulate but Wrong` (`arXiv:2605.21537`) explicitly notes in Section 8 that **tool-augmented / human-guided review beyond single-model self-review remains an open question**. Nobody has isolated whether **verified legacy line pointers** vs. **calibrated uncertainty flags** actually reduce silent behavioral regressions during review.
  2. **First Ground-Truth Calibration Study of Business-Rule & Behavioral-Preservation Confidence in Legacy Modernization:** Prior calibration work (`PACMSE/FSE 2025`, `doi:10.1145/3729400`) only calibrated natural-language code-summary text similarity, never behavioral preservation or implicit business-rule extraction in legacy modernization.
  3. **First Monotonic Regression-Gated + BSG Node-Scoped AST Repair for Multi-Agent Legacy Modernization (Side Paper):** Existing translation loops (`SEDCoT` `doi:10.1145/3832259`, C-to-Rust `arXiv:2512.02567`, `LegacyTranslate` `arXiv:2603.14054`) use unconstrained iterative repair without proving non-regression across coupled business rules.

---

### 1.2 Literature Verification Matrix (What Exists vs. Your Exact Gap)

| Paper (Venue / Identifier) | What Already Exists | What Is Missing (Your Verified Novelty Gap) |
|---|---|---|
| **Reversa** — Oliveira de Macedo & Costa (`arXiv:2605.18684`, May 2026) | Multi-agent COBOL-to-Go spec recovery with code traceability, confidence index (`97.1%`), and explicit gaps. | **No independent ground truth, no calibration (ECE/Brier), no control group, no human study.** Relies on uncalibrated LLM self-classification. |
| **Articulate but Wrong** — Reddy, Lolla, Sanku (`arXiv:2605.21537`, May 2026) | 11 LLMs on 60 legacy Python-2 snippets (`1,980` runs); proves single-model self-review misses **31.7%** of its own semantic drift. | **No human review study, no source-pointer or calibrated-flag intervention.** Stops at showing plain self-review fails. |
| **IRONPROOF** (`arXiv:2610.11073`, Oct 2026) | Z3 SMT formal equivalence checking for COBOL-to-Python transpilation. | **0% end-to-end coverage on real enterprise COBOL apps** (`AWS CardDemo` and `IBM GenApp`), proving formal verification alone cannot replace human/hybrid audit. |
| **FEAgent** (`arXiv:2610.04371`, Oct 2026) | Program-graph + blinded LLM surrogate execution outputting `EQUIVALENT`, `INEQUIVALENT`, or `UNCLEAR` with an evidence ledger. | Automated classifier on EquiBench/SWE-bench only. **No legacy business-rule extraction, no probability calibration, and no human reviewer 2×2 ablation.** |
| **Multisage** (`arXiv:2606.11863`, June 2026) | Cross-semantic consistency filtering of generated summaries/tests during HumanEval-X translation. | Internal prompt filtering only. **No human review evaluation, no legacy implicit rules, no calibration metrics.** |
| **Calibration on Code Summarization** (`PACMSE / FSE 2025`, `doi:10.1145/3729400`) | Calibrates LLM confidence to predict whether a summary resembles a human summary. | Measures **text similarity of documentation**, not **behavioral equivalence or silent regressions** in modernized code. |
| **Better Together?** (`ACM IUI 2022`, `doi:10.1145/3490099.3511157`) & **Designing for Trust** (`ACM FAccT 2024`, `doi:10.1145/3630106.3658984`) | Human studies of Java-to-Python translation (`N=32`) and trust indicators in general AI code completion (`N=17+12`). | Never tested **business-rule source pointers vs. calibrated uncertainty flags** for catching **silent legacy behavioral regressions**. |
| **SANER 2026** (`doi:10.1109/saner67736.2026.00104`), **K-COBAgent** (`ASE 2026`, `doi:10.1145/3832783.3834560`), **SEDCoT** (`FSE 2026`, `doi:10.1145/3832259`) | Automated COBOL slicing/rule extraction, cross-run memory, and symbolic-execution + delta-debugging translation. | Purely automated translation/extraction. **Zero human review study, zero confidence calibration, and no BSG node-scoped monotonic repair gate.** |

---

## Part 2: The Complete Research Plan

### 2.1 Overarching Thesis (for Journals & EB2-NIW)
> Raw AI code translation is rapidly commoditizing, **behavioral verification and human auditability are not**. Formal SMT provers fail to model full enterprise COBOL workflows (`arXiv:2610.11073`), single-model LLM self-review silently approves 31.7% of semantic drift (`arXiv:2605.21537`), uncalibrated pipeline confidence creates false certainty (`arXiv:2605.18684`), and unconstrained feedback loops cause cascading regressions (`arXiv:2605.17535v2`). Safe modernization of critical U.S. legacy infrastructure requires **(1) code-linked, empirically calibrated uncertainty review for human auditors** and **(2) monotonic, node-scoped repair gates for automated feedback**.

---

### 2.2 Primary Paper (Journal Target: *Empirical Software Engineering [EMSE]* or *IEEE TSE*)

**Title:**
*Code-Linked and Uncertainty-Guided Review for Detecting Behavioral Regressions in LLM-Based Legacy Modernization: An Empirical Study*

**Core Research Question:**
Can verified legacy-to-modern source pointers and calibrated uncertainty flags help reviewers detect silent behavioral regressions in LLM-modernized legacy systems more effectively than plain diff review?

**Research Questions:**
- **RQ1 (Missed Rules & Silent Regressions):** What fraction of explicit/implicit gold-standard business rules and silent behavioral regressions are missed by automated extraction and by unassisted review (`Control`) vs. LLM self-review (`2605.21537`)?
- **RQ2 (3-Way Confidence Calibration):** Against independent ground truth, how well calibrated (ECE, Brier score, AUROC) are:
  1. *Uncalibrated Verbalized Confidence* (as used in `AgentModernize` v1 and `Reversa` `2605.18684`),
  2. *Multi-Sample Semantic Consistency*, and
  3. *Hybrid BSG-AST Structural Uncertainty* (combining consistency + static AST contract/boundary verification)?
- **RQ3 (2×2 Factorial Review Ablation):** What are the main and interaction effects of **(a) verified legacy-to-modern code pointers** and **(b) calibrated uncertainty/risk flags** on human reviewer bug-detection recall, false-alarm rate, and review time?
- **RQ4 (Automation Bias & Failure Taxonomy):** When reviewers still miss a regression or raise a false alarm, when does confidence flagging induce **over-trust (automation complacency)** on unflagged code vs. productive attention routing?

**4-Arm (2×2 Factorial) Experimental Design:**

| Experimental Arm | Legacy Code + Modern Diff | Verified Legacy↔Modern Source Pointers | Calibrated Uncertainty & Behavior-Change Flags |
|---|:---:|:---:|:---:|
| **A1 (`Control`)** | Yes | No | No |
| **A2 (`Pointers Only`)** | Yes | Yes | No |
| **A3 (`Flags Only`)** | Yes | No | Yes |
| **A4 (`Full: Pointers + Flags`)** | Yes | Yes | Yes |

*(If participant count only powers 3 arms, run `A1 vs. A2 vs. A4` and state explicitly that the design tests the marginal effect of calibrated flags when pointers are present.)*

**Four Hard Metrics (Strictly Against Independent Ground Truth — Never Model Self-Confidence):**
1. **Missed-Rule / Invariant Recall Rate:** `1 - (verified surfaced rules / gold-standard rules)`, split by explicit vs. implicit rules.
2. **Silent-Regression Rate:** Fraction of true behavioral divergences approved as behavior-preserving.
3. **Calibration Quality:** Expected Calibration Error (`ECE`), Maximum Calibration Error (`MCE`), Brier Score, and AUROC for predicting actual rule/endpoint failure.
4. **Reviewer Effectiveness:** Regression detection recall, false-alarm (false-positive) rate, F1, and review time per task.

**Two-Tier Dataset Strategy (Eliminates Data-Scarcity Risk):**
- **Tier 1 (Phase 0 Feasibility Check):** Real incident-linked migration modules (open-source migrations with documented semantic regression commits/issues and executable tests).
- **Tier 2 (Guaranteed Real-Code + Real-Drift Corpus):** Real open-source enterprise COBOL (`AWS CardDemo`) + the open 60-snippet legacy corpus (`zenodo.org/records/20300861` from `arXiv:2605.21537`) + `LegacyModernize-8`, paired with **real LLM modernization outputs exhibiting verified behavioral drift**, independently labeled by $\ge 2$ annotators with **Cohen's $\kappa$** reported.

---

### 2.3 Secondary Fast Paper (Conference Target: *IEEE ICSME*, *IEEE SANER*, or *ACM/IEEE ASE Industry*)

**Title:**
*Preventing Cascading Regressions in Multi-Agent Legacy Modernization via Monotonic Regression Gates and BSG Node-Scoped Repair*

**Core Mechanism:**
1. **Monotonic Regression Gate:** Accept repair iteration $C_{t+1}$ iff $Pass(C_{t+1}) \supseteq Pass(C_{best})$ and $|Pass(C_{t+1})| > |Pass(C_{best})|$; otherwise roll back to $C_{best}$ and feed the newly broken rule contract as a hard negative constraint.
2. **BSG Node-Scoped AST Repair:** Map failing tests via BSG node IDs to their specific target functions and replace only the affected Python AST `FunctionDef`/`AsyncFunctionDef` node, leaving unrelated rules byte-identical.

---

## Part 3: Week-by-Week Execution Sequence

- **Week 1:** Run Phase 0 feasibility check (1-page candidate table) + fix the 5 minor errata in `arXiv:2605.17535v2` (Prompt 5) + file UT Arlington IRB protocol for the human review sessions. *(RQ1, RQ2, and the entire Secondary Paper require zero human subjects and start immediately.)*
- **Week 2:** Run Prompts 1 & 2 in your `AgentModernize` codebase to build the ground-truth loader, AST-verified source pointers, and 3-way calibrated uncertainty engine.
- **Week 3:** Run Prompt 3 (automated RQ1 & RQ2 experiments: silent-regression vs. `2605.21537` self-review + 3-way calibration against `Reversa`-style verbalized confidence) and Prompt 4 (regression-gated repair ablation for the fast conference paper).
- **Week 4–5:** Run counterbalanced Latin-square human review sessions across `A1–A4` (after IRB clearance) using the generated self-contained HTML review packets.
- **Week 6:** Archive the benchmark + anonymized reviewer logs on Zenodo (DOI) and submit both manuscripts.

---

## Part 4: Copy-Paste Implementation Prompts

Run these prompts sequentially inside your `AgentModernize` repository.

---

### Prompt 1: Phase 0 Dataset Schema, Inter-Rater Agreement ($\kappa$), & Feasibility Validator
```text
We are building the empirical study follow-up to AgentModernize (arXiv:2605.17535v2):
"Code-Linked and Uncertainty-Guided Review for Detecting Behavioral Regressions in LLM-Based Legacy Modernization: An Empirical Study".

Task 1 (Dataset Schema & Ground Truth Loader):
Create `review_study/dataset.py` using Python 3.11 and Pydantic v2 models:
- `SourceSpan(file_path: str, start_line: int, end_line: int, snippet_hash: str, verbatim_excerpt: str)`
- `GroundTruthRule(rule_id: str, category: Literal["explicit", "implicit"], description: str, legacy_spans: list[SourceSpan], oracle_test_id: str)`
- `GroundTruthRegression(regression_id: str, rule_id: str, regression_type: Literal["dropped_rule", "inverted_condition", "numeric_or_type_drift", "boundary_shift", "state_corruption", "exception_swallowed"], description: str, legacy_span: SourceSpan, modern_span: SourceSpan, provenance: Literal["real_incident", "real_llm_drift", "seeded_mutation"], evidence_ref: str)`
- `ModernizationCase(case_id: str, domain: str, legacy_language: str, legacy_files: dict[str, str], modern_files: dict[str, str], gold_rules: list[GroundTruthRule], true_regressions: list[GroundTruthRegression], annotator_1_labels: dict[str, bool], annotator_2_labels: dict[str, bool])`

Task 2 (Inter-Rater Agreement & Phase 0 Feasibility Checker):
In `review_study/feasibility.py`, implement:
1. `compute_cohens_kappa(cases: list[ModernizationCase]) -> dict[str, float]` computing Cohen's kappa and raw percent agreement across `annotator_1_labels` and `annotator_2_labels`.
2. `validate_phase0_readiness(cases: list[ModernizationCase]) -> str` verifying for each case:
   - Legacy and modern source files exist and are non-empty,
   - Every `SourceSpan` matches exact line bounds and `verbatim_excerpt` in the target file (rejecting hallucinated spans),
   - `evidence_ref` cites an independent test failure, commit, or oracle output (never model self-confidence),
   - At least two independent annotator label maps are present.
   Return a clean Markdown readiness table.
3. Implement importers for (a) existing `LegacyModernize-8` scenarios + real LLM outputs and (b) JSONL drift logs compatible with the open Py2->Py3 semantic-drift format (arXiv:2605.21537) using type-strict oracle checks (`type(a) is type(b) and a == b`).

Include a runnable self-check via `python -m review_study.feasibility`.
```

---

### Prompt 2: Verified Source Pointers, 3-Way Calibrated Uncertainty Engine & 4-Arm Review Packet Builder
```text
Now implement the core experimental intervention in `review_study/code_linked_review.py` to differentiate our empirical study from uncalibrated frameworks like Reversa (arXiv:2605.18684) and single-model self-review (arXiv:2605.21537).

1. Feature A — Verified Legacy-to-Modern Code Pointers (`enable_code_pointers: bool`):
   - For every BSG business rule and operation node, extract and verify `legacy_spans` (exact file, `start_line`, `end_line`, verified by exact normalized line-substring matching against `legacy_files` so hallucinated line numbers are flagged/re-anchored) and `modern_spans` (exact function/branch line spans extracted via Python `ast` from `modern_files`).

2. Feature B — Three-Method Uncertainty & Behavioral-Risk Engine (`enable_uncertainty_flags: bool`):
   Compute and log THREE distinct confidence/uncertainty estimators per BSG rule and modern endpoint so we can benchmark calibration in RQ2:
   - `conf_verbalized`: Raw single-pass LLM self-reported confidence (mapping Reversa-style `confirmed=1.0, inferred=0.5, gap=0.0` and `high=0.9, medium=0.6, low=0.3`), serving as the uncalibrated baseline.
   - `conf_consistency`: Multi-sample semantic consistency across `k=3` stochastic extractions/checks (`temperature=0.3`), measuring agreement on trigger conditions and output effects.
   - `conf_hybrid_calibrated`: Weighted combination of `conf_consistency` + deterministic BSG-to-AST structural contract verification (checking whether every numeric/string boundary constant, guard polarity, and exception/error edge in the BSG node has a corresponding AST comparison/raise in the mapped modern function) + Platt/temperature scaling support on a held-out split.
   - Assign `flag_level: Literal["HIGH_RISK_DRIFT", "UNCERTAIN_NEEDS_AUDIT", "STRUCTURALLY_ALIGNED"]` whenever AST boundary/branch checks fail or `1 - conf_hybrid_calibrated` exceeds a configurable threshold.

3. 2x2 Factorial Review Packet Renderer (`ReviewPacketBuilder`):
   Given `(case: ModernizationCase, bsg, arm: Literal["A1_CONTROL", "A2_POINTERS", "A3_FLAGS", "A4_FULL"])`, render a deterministic, self-contained HTML review interface (with built-in timer and per-line/per-rule defect submission export to JSON):
   - `A1_CONTROL`: Side-by-side legacy code and modernized code diff only.
   - `A2_POINTERS`: Diff + BSG rules with interactive legacy<->modern line-span highlights (all confidence scores and risk flags strictly hidden).
   - `A3_FLAGS`: Diff + BSG rules with calibrated uncertainty scores and `HIGH_RISK_DRIFT` / `UNCERTAIN_NEEDS_AUDIT` badges (all line numbers and source pointers strictly hidden).
   - `A4_FULL`: Diff + both verified legacy<->modern line pointers and calibrated uncertainty/risk flags.
```

---

### Prompt 3: Four Hard Metrics, 3-Way Calibration Benchmark & Statistical Analysis Suite (RQ1–RQ4)
```text
Create `review_study/metrics.py` to compute all four evaluation metrics strictly against independent ground truth (`gold_rules` and `true_regressions`), never against model self-assessment:

1. `compute_missed_rule_metrics(extracted_bsg, gold_rules) -> dict`:
   - Explicit rule recall, implicit rule recall, overall missed-rule rate, and precision.

2. `compute_silent_regression_metrics(decisions, true_regressions) -> dict`:
   - Overall silent-regression rate (true regressions approved as safe), stratified by `regression_type` and `flag_level`.
   - Include two automated baselines:
     (a) `LLM_SelfReview_Baseline` (replicating arXiv:2605.21537, asking the producing model whether its modernized code preserves observable behavior), and
     (b) `Selective_Abstention_Baseline` (inspired by FEAgent, arXiv:2610.04371, returning `EQUIVALENT`, `INEQUIVALENT`, or `UNCLEAR`).

3. `evaluate_three_way_calibration(records) -> dict`:
   - Compare `conf_verbalized` (Reversa / Paper-1 baseline) vs. `conf_consistency` vs. `conf_hybrid_calibrated` against ground-truth behavioral correctness.
   - Compute Expected Calibration Error (`ECE`), Maximum Calibration Error (`MCE`), Brier Score, AUROC, and reliability-diagram bin tables, plus a paired bootstrap significance test on ECE/Brier improvements.

4. `analyze_factorial_reviewer_study(sessions: list[ReviewerSession]) -> dict`:
   - Compute regression detection recall, false-alarm rate, precision, F1, review duration (seconds), and **automation-complacency rate** (miss rate on unflagged true regressions in `A3`/`A4` vs. `A1`).
   - Fit a 2x2 factorial model (`pointers`, `flags`, `pointers * flags` interaction, controlling for case and reviewer random/fixed effects) and implement `latin_square_schedule(reviewers, cases)` + `power_analysis_sample_size(effect_size_f, alpha=0.05, power=0.80)`.

5. Export publication-ready LaTeX tables (EMSE / IEEE TSE booktabs style) and reliability diagram CSV/plots.
```

---

### Prompt 4: Monotonic Regression Gate & BSG Node-Scoped AST Repair (Fast Second Paper)
```text
In AgentModernize (arXiv:2605.17535v2), unconstrained iterative feedback improved S6 (0% -> 53.3%) but caused cascading regressions on S2 (75.8% -> 12.1%, fixing 2 rules while breaking 7) and degraded GPT-4o / GPT-5.3-codex below single-prompt baselines.

Implement two non-regressing repair mechanisms in the Agent 3 / Agent 4 orchestrator:

1. `MonotonicRegressionGate`:
   - Track `(best_code, best_passing_ids, best_ber)` starting at iteration `t = 0`.
   - At iteration `t + 1`, run validator tests and accept `candidate_code` ONLY if `passing_ids(candidate_code) >= best_passing_ids` (zero regressions on previously passing tests) AND `len(passing_ids(candidate_code)) > len(best_passing_ids)`.
   - If any previously passing test `tau in best_passing_ids` fails in `candidate_code`, reject the candidate, roll back to `best_code`, and append a hard non-regression constraint containing `tau` and the offending diff to the next repair prompt.

2. `BSGNodeScopedRepair`:
   - Map each failing test via its BSG node ID `v_i` to the specific generated Python function/endpoint implementing `v_i`.
   - Parse `best_code` with Python `ast.parse`, ask Agent 3 to regenerate ONLY the target `FunctionDef` / `AsyncFunctionDef` (and any new helper it explicitly declares), splice only that AST node back into `best_code`, and verify via AST digest that all sibling endpoint functions remain untouched.

3. Create `run_regression_gate_ablation.py` comparing four conditions across `LegacyModernize-8` (and multi-model configs):
   - `AM-NoFB`
   - `AM-NaiveFB` (Paper 1 baseline)
   - `AM-MonotonicGate`
   - `AM-NodeScopedGate` (Monotonic Gate + BSG AST Node-Scoped Repair)
   Report BER (%), Regression Count (previously passing tests broken across iterations), and Accepted Repair Rate in a LaTeX table.
```

---

### Prompt 5: Fix the 5 Errata in `arXiv:2605.17535v2` Before Journal Submission
```text
Audit and fix these five exact consistency issues in the AgentModernize LaTeX manuscript (arXiv:2605.17535v2):

1. Table VIII vs. Abstract count mismatch: Abstract states AgentModernize with feedback is "non-zero on 5/8 scenarios" (S1=50.0, S2=12.1, S4=25.0, S6=53.3, S7=43.6), but Table VIII lists "Non-zero 4/8" under GPT-4o-mini. Update Table VIII to `5/8` and double-check all column means.
2. Section VIII Conclusion typo: Conclusion says "BSG-guided generation (23.9%)" while the Abstract, Introduction, and tables report `23.8%` (AM-NoFB) and `23.0%` (AM with feedback). Replace `23.9%` with the exact table value.
3. Section VI-B heading: Change "Why the Feedback Loop Is Decisive" to "When the Feedback Loop Helps—and When It Regresses" so the title accurately reflects `23.0%` vs. `23.8%`.
4. LaTeXML math rendering drop in Sections VI-D and VII: Fix math macros around `$N=8$`, `$\sigma = 0$`, and `$\sigma$` where the arXiv HTML build rendered blank symbols ("Of 32 scenario-method cells, 20 yield ;").
5. RQ6b alignment: Either list RQ6b in Section IV-A's Research Questions or fold Section V-H into Section V-G as a subsection under RQ6.
```

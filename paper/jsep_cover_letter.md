Dear Editors-in-Chief (Prof. Massimiliano Di Penta, Prof. Darren Dalcher, Prof. Xin Peng, and Prof. David Raffo),

We submit our manuscript titled "AgentModernize: Preserving Business Logic in Legacy Modernization with Multi-Agent LLMs and Behavioral Specification Graphs" for consideration as a Research Article in the *Journal of Software: Evolution and Process*.

Legacy software modernization remains a high-risk software evolution activity because implicit business rules, edge-case guards, and cross-module constraints are routinely dropped during translation. In this paper, we present AgentModernize, a multi-agent LLM modernization framework structured around Behavioral Specification Graphs (BSGs), and report an honest empirical evaluation across six configurations on LegacyModernize-8 (eight synthetic COBOL scenarios spanning telecommunications and banking).

Our empirical findings highlight three results relevant to the software maintenance and evolution community:
1. Under conservative one-to-one semantic matching audited against the COBOL source, BSG extraction recovers 77.6% of gold-standard rules at 77.6% precision (84.4% explicit, 66.7% implicit), showing that rule recovery is comparatively strong while free-form code generation remains the primary bottleneck (mean Behavioral Equivalence Rate at most 12.4% across all six configurations).
2. A no-BSG iterative feedback baseline (FB-LLM) achieves a slightly higher nominal mean BER (12.4%) than AgentModernize (10.2%), and a regression-aware selector based on regenerated Validator tests (AM-RA, 3.3%) degraded performance by discarding a working repair on S6.
3. Static and runtime inspection of all 48 generated services traces all-zero scenarios (S3, S7) and feedback regressions (S5) to concrete interface, encoding, and patch-prompt defects, motivating pinned independent oracles and deterministic BSG-to-code compilation as concrete next steps.

In accordance with Wiley's preprint policy, we disclose that an earlier version of this work was posted on arXiv (arXiv:2605.17535). For transparency, the posted v2 preprint reports different absolute results (AM 23.0% mean BER; 92.3%/90.2% rule recovery) produced by the earlier v1 prototype and a manual matching pass. This submission reports a regenerated run under the released v2 pipeline and evaluator (AM 10.2%, FB-LLM 12.4%; 77.6%/77.6% macro-averaged rule recovery under one-to-one semantic matching), and documents the v1-to-v2 prompt, architecture, and matching-protocol changes in Sections 4-6. This submission also adds the FB-LLM and AM-RA ablations, a full 48-file root-cause audit, and a semantic BSG extraction audit. The manuscript has not been published previously and is not under consideration elsewhere. All code, benchmark scenarios, evaluation scripts, and audit artifacts are publicly available at https://github.com/nazib123/agent-modernize (submission tag: v2-jsep-submission).

Thank you for your time and consideration.

Sincerely,

Sheikh Nazib Ahmed (Corresponding Author, sxa5256@mavs.uta.edu)
Marnim Galib (marnim.galib@uta.edu)
Chandra Vamsi Krishna Alla (cka0054@mavs.uta.edu)
University of Texas at Arlington, Arlington, TX, USA

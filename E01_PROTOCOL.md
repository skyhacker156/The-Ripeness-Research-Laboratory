# SL-RP-002-E01 | Cross-sectional score sensitivity

Status: descriptive rapid experiment, completed on the already-viewed discovery archive. No execution authority. Separate from P01 and EAR. The choice of LINK and slots 10/11 is retrospective. No predictor or threshold is introduced. No prospective validation claimed.

Question: does a change in a cross-sectional score reflect a change in the target's own measurements, a change in the reference distribution, or changing population membership? Unit: adjacent canonically rankable completed observations with cutoff spacing 45–75 s, no flagged current/previous discontinuity, and at least two common members. For new report schemas with committed slots, require membership in that list. Original discovery evidence lacks this field; manifest verification is conditional evidence only. Do not use I7 transition bookkeeping. Source records must be manifest-listed, source-labelled and population-linked. No outcomes loaded.

Use all valid evaluated members (EXCLUDED/RANKED), not just shortlist or hypothetical trade candidates. Reconstruct radar-0.1 weighted z scores from the rounded reported features. For rs_universe use r15: subtracting a common median before standardizing has no effect on z-scores. Canonical zero-variance convention yields zero, including counterfactual values; interpret with care. Require per-component reconstruction error <=0.002 score units, a diagnostic approximation limit, not a trading gate. If invalid, refuse; do not silently fit weights or repair the source.

For vector x and reference distribution D let F(x,D) be the weighted z-score. On shared cohort C at endpoints 0,1 use the symmetric two-path decomposition:

Own = [F(x1,C0)-F(x0,C0)+F(x1,C1)-F(x0,C1)]/2.

Reference = [F(x0,C1)-F(x0,C0)+F(x1,C1)-F(x1,C0)]/2.

Membership contrast = [F(x1,D1)-F(x1,C1)]-[F(x0,D0)-F(x0,C0)].

Sum equals the reconstructed full-population change. Report residual versus original stored score. Reference distribution includes the target itself; neither attribution is causal, and the membership contrast is conditional on the chosen common cohort, not a pure effect of entrants. Full-population two-path split also retained. No imputation of unobserved instruments. No claim about market behavior in gaps. Rounding, coverage selection, and correlated instruments/slots limit interpretation. Record all qualifying pairs and skipped observations. Inputs and script version tracked; hashes establish consistency, not origin authenticity.

Typical operating time: seconds for offline replay; no new data or ongoing task. For a fresh 10-minute read-only session, analyze after acquisition and before reading outcomes if studying future prospective hypotheses; the E01 result itself is still descriptive. Keep raw archives and full per-member outputs outside public repository. This diagnostic does not alter the existing snapshot score or Ripeness formula. A later prospective comparison must be separately specified.

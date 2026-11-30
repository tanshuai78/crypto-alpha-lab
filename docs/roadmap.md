# Crypto Alpha Lab Research Roadmap & Decision Log

**Created:** 2026-05-23
**Latest State Audit:** 2026-10-07 (Evidence Date: 2026-10-07T09:13:36Z)
**Latest Research Update:** 2026-11-30 (Perpetual Funding Conditional Price Diagnostic archived at Commit `5592489` with `stop_fixed_candidate`; Perpetual OI & Downside Path Risk readiness check completed with `evidence_gap` and **paused** by user decision; documentation update only, not a new VPS runtime audit or execution/commit authorization)
**Primary State File:** [docs/project-status/current-project-state_CN.md](project-status/current-project-state_CN.md)
**Document Index:** [docs/project-status/current-document-index_CN.md](project-status/current-document-index_CN.md)

---

## 1. Mission and Risk Boundary

`crypto-alpha-lab` is a personal alpha verification laboratory and safe execution base designed for research under a **5,000 – 50,000 USDT** capital scale assumption.

### Hard Safety Invariants

* **Observation First**: All unverified strategy candidates are treated as hypotheses. The system operates strictly in observation and shadow verification mode.
* **Live Trading Disabled**: `RISK_LIVE_TRADING_ENABLED = False` in [configs/base.py](../configs/base.py) and [src/risk/limits.py](../src/risk/limits.py).
* **Zero Trade Signals / Zero Execution Feasibility Claims**: All observation modules enforce `trade_signal_allowed = False`, `paper_trading_allowed = False`, `live_trading_allowed = False`, `execution_engine_allowed = False`, and `execution_feasibility_claim_allowed = False`.
* **Execution Layer Preservation**: The 355-line atomic dual-leg execution engine ([src/execution/order_executor.py](../src/execution/order_executor.py)) is migrated verbatim and frozen. It handles 7 distinct failure recovery paths (maker timeout, net edge check, hedge exception, dust fill rollback, abort on partial fill, duplicate intent rejection, force deleveraging lock).

### Alpha Research Methodology v1

Project-wide alpha research follows `.agent/rules/L2_Alpha_Research_Methodology.md`. The methodological change does **not** relax L0 safety or evidence quality. It changes the research question from “does every event win?” to “does a preregistered rule show positive cost-adjusted expectancy across independent opportunities with survivable tail risk?”

Core implications:

* Win rate alone is not an Alpha pass/fail criterion; payoff distribution, MAE/MFE, tail loss, costs and capacity matter.
* Calendar duration is not sample size; strategy conclusions must use the declared independent event/episode unit and clustered splits where needed.
* Losing observations are allowed; unbounded ruin paths, negative cost-adjusted expectancy, hindsight tuning, invalid PIT evidence, or economically negligible capacity are not.
* `phenomenon_supported`, `alpha_candidate`, `alpha_validated`, `evidence_insufficient`, and `falsified` are distinct research states.
* Historical `falsified/stopped/superseded` tracks are not automatically reopened. Reconsideration requires a separate methodology audit showing the old kill materially depended on an invalid/incomplete criterion; routes killed by non-positive cost-adjusted edge or invalid evidence remain closed absent genuinely new evidence.


---

## 2. Current Position

**Research update (2026-11-30 — Perpetual OI & Downside Path Risk Readiness Check Paused):** Completed local read-only readiness check per [Brief Plan](plans/2026-11-30-perpetual-oi-downside-risk-readiness-brief-plan_CN.md) (SHA-256 `5d114e46e28c904d64f0df46eb48f13c5dbdb4d36d2f6e53f8ad5e00fe61c696`, zero network calls, zero market records read, `~0.103h` wall clock). Confirmed the question (whether mature USDT-M perpetual OI quantity changes add incremental downside-path `MAE` separation beyond price/vol/volume) does not duplicate Stage 1.4B-Lite / 1.4E / Launch OI, but found `0` local mature-perpetual OI archives (`data/external_signal_shadow/derivatives_stress/` absent), unverified real-time OI PIT availability, and no unexposed historical blind validation window (`2025-11-01..2026-11-23` cross-exposed; `< 2025-11-01` `exposure_unknown`). Technical routing was `evidence_gap`; after weighing the prospective sample-reservation waiting cost (collector build + 30–90+ calendar days), the user decided to **`pause`** this direction (not scientific falsification) and explore other research directions after `L2 §14.1` screening. See [2026-11-30 OI readiness review and pause](reviews/2026-11-30-perpetual-oi-downside-risk-readiness-review-and-pause_CN.md). `RISK_LIVE_TRADING_ENABLED = False`.

**Research update (2026-11-30 — Perpetual Funding Diagnostic Closed):** The 2026-11-28–11-29 Perpetual Funding Data Readiness Preflight (`bounded_diagnostic_only`) and Perpetual Funding Conditional Price-Information Exploratory Diagnostic (6 fixed ordinary USDT-M perpetuals `BTCUSDT / ETHUSDT / SOLUSDT / XRPUSDT / DOGEUSDT / ADAUSDT`, UTC `[2025-11-01, 2026-11-01)`, `2,190 / 2,190` full coverage; Tasks 1–4 independently audited `complete`, 0 open P0/P1/P2; archived at Commit `5592489`) are **closed with `stop_fixed_candidate`** (`no_robust_negative_conditional_association_observed`, `not_supported_in_fixed_candidate`, `alpha_research_status = evidence_insufficient`, `execution_feasibility = not_evaluated`). Main TWFE `beta_F = +2.4995 bps` had the opposite sign to the pre-registered negative hypothesis, weekly-cluster bootstrap 95% CI `[-4.6568, +9.0091] bps` spanned zero (`V = 10,000`, 0 degenerate), and half-period estimates were unstable (`-0.0413 / +6.7052 bps`). See the [2026-11-30 retrospective and closure](reviews/2026-11-30-perpetual-funding-conditional-price-diagnostic-retrospective-and-closure_CN.md). Do not flip direction into a long-high-funding momentum rule or expand/retune on this exposed window; this does not claim universal falsification of funding. `RISK_LIVE_TRADING_ENABLED = False`.

**Research update (2026-11-27):** The 2026-11-23–11-26 Stage 1.3 fixed-universe 15m spot volume-price diagnostic series (single-indicator mean return, volume-strength conditional increment, and cross-asset volume breadth & Block-9 attribution; archived at Commit `9df7507`) is **stopped for further development** (`evidence_insufficient`, `stop_due_to_evidence / pause_for_new_evidence`). See the [2026-11-27 retrospective and closure](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md). The fixed H1 S1 candidate remains stopped (`no_increment_observed`; [H1 retrospective](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md)), broader H1 remains `evidence_insufficient`, and D2 remains paused. No new research track is selected or authorized yet; any new direction must pass `L2 §14.1` lightweight screening first. Current updates take precedence over older next-step suggestions below; historical contracts are unchanged.

Engineering and process/PID snapshots below retain their original evidence dates; this update does not verify current VPS state.

*(Updated as of 2026-10-30 based on Stage 1.5J-C launch-time path feasibility diagnostic completion and unconditioned launch momentum falsification, Stage 1.5J-B verified archive streaming reduction remediation completion, fresh production receipt 20261014T044500Z generation, and Rule 17 v2 profile receipt closure, Stage 1.5J-A replacement receipt v2 closure, Stage 1.5H N=3 product-regime stratified liquidity friction diagnostic completion, Stage 1.5G N=3 regime-stratified admission, Stage 1.3 R10 readmission preflight, and Stage 1.5 live server observation)*

* **Stage 1.5J-C Launch-Time Path Feasibility Diagnostic State (Completed / Falsified)**:
  * Approved Design `docs/designs/2026-10-23-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-design_CN.md` (SHA-256 `32d5130806489c0848748060835a7c0fb8f1715a3f9fb6b479c2f02cff5d4e45`), Plan R1 `docs/plans/2026-10-24-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-implementation-plan-r1_CN.md` (SHA-256 `827d1bbcabdd02f1d9d566752f1185e2e7aef49bb2a236660c8fc6a621d0ebe3`), and core implementation in commit `71a44ff` with 37 automated tests passing.
  * Protocol: 60s observation window after first trade + 3s execution latency + 15m endpoint, testing target (+200 bps) vs risk (-100 bps) under realistic round-trip friction (50/80/150 bps).
  * Evaluated 71 selected children (18 Pre-Market Crypto, 53 Standard Crypto; 50 complete) across J-A 280 replayed archives:
    * Pre-Market Long: target=0, risk=15, neither=3; Short: target=0, risk=16, neither=2.
    * Standard Long: target=2, risk=39, neither=9; Short: target=0, risk=37, neither=13.
  * Over 80%–90% of events first touch the -100 bps risk barrier within 15m; only ~4% touch the +200 bps target barrier. Unconditioned launch-anchor path momentum is statistically non-viable / falsified across independent opportunities.
  * Research status: `completed`; hypothesis of simple launch-anchor path momentum is `falsified`; unconditioned launch trading track is formally closed. 12 false governance flags; `RISK_LIVE_TRADING_ENABLED=False`; zero Alpha/trading/execution authority.

* **Stage 1.5J-B Historical aggTrades Launch-Anchor Price-Response Exploratory State**:
  * Approved Remediation Design Delta `docs/designs/2026-10-13-external-signal-shadow-lab-stage1-5j-b-verified-archive-streaming-reduction-remediation-design-delta_CN.md` (SHA-256 `7e305093027de1d7c9f3d3221aaa237def317c4033e4bed3e837697fe94c0a9d`), Remediation Plan `docs/plans/2026-10-13-external-signal-shadow-lab-stage1-5j-b-verified-archive-streaming-reduction-remediation-implementation-plan_CN.md` (SHA-256 `1ee36be9faea1d8e8bf0cdde5519cc9ccedcd6fb31464b94e6602e4ac28188fd`), and Production Receipt Generation Plan R1 `docs/plans/2026-10-14-external-signal-shadow-lab-stage1-5j-b-verified-archive-reduction-production-receipt-generation-plan-r1_CN.md` (SHA-256 `64e14726202b53727a7627139578369cb6af54f08d5a785d4df006009eb25a2d`).
  * Remediated streaming ZIP reduction logic (INV-JB-RR-01 ~ 05): enforced J-A package record verification, ascending date search across UTC midnight boundaries for anchors, and single-package streaming with 65,536-byte hard read limit (`_ChunkBoundedReader`).
  * Executed user-authorized production run (`stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z`), fully replaying all 280 admitted ZIP archives from Stage 1.5J-A replacement root. Generated sealed production receipt: `data/external_signal_shadow/stage1_5j_b/historical_aggtrades_launch_response/stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z/`.
  * Passed domain strict loader positive full replay (RC=0, 281 child rows, 843 child horizon rows, 393 parent horizon rows), independent Rule 17 v2 schema verifier (RC=0), scoped Ruff (RC=0), anti-shortcut scanner (clean), and 4 isolated negative mutation probes in `/tmp`.
  * Emitted canonical Rule 17 v2 closure evidence `.git/plan-execution/governance_stage1_5j_b_receipt_profile_v2/64e14726202b53727a7627139578369cb6af54f08d5a785d4df006009eb25a2d/evidence/receipt_closure_evidence.json` with 29 flat keys and verified sidecar (SHA-256 `8d535303d61b3860eaa69018eff3f76645f91b3e27af1af89e1e956b948f8b6d`). Previous legacy roots (`20261013T000000Z`, `20261013T040000Z`, `20261014T033000Z`) remain frozen as immutable diagnostic evidence. Official verdict: `RECEIPT_CLOSURE_AUDITED`.
  * Empirical quantitative findings: 278 / 281 children successfully found launch anchor; 3 exceeded 60s first-trade delay (`1000SATSUSDT`, `BLURUSDT`, `RONINUSDT`); 1 inherited J-A archive gap (`AIAUSDT`). Horizon returns across independent parents show consistently negative median (-40.7 bps at 5m, -81.9 bps at 1h, -85.3 bps at 4h) with extreme right-tail outlier dependency (+22004 bps / +220% top-1 event contributed 24.8% of 5m variance). Unconditioned buy-all-launches expectancy is negative after realistic transaction fees and opening slippage (50-80 bps). 12 false governance flags enforced; `RISK_LIVE_TRADING_ENABLED=False`; zero Alpha/signal/replay/paper/live/execution authority. Committed as `981780f`.
* **Stage 1.5J-A Historical Archive Coverage Inventory Replacement State**:
  * Remediated nonpersisted nullability conformance (R1 plan `docs/plans/2026-10-10-external-signal-shadow-lab-stage1-5j-a-archive-nonpersisted-nullability-conformance-remediation-implementation-plan-r1_CN.md`, SHA-256 `b578ab6b82ffcf36ff3f9bcefd3cb4989bf1be9cf64ae70d09fddfcbb2f76a82`), generating replacement production root `data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/`.
  * Implemented Governance Rule 17 `stage1_5j_a_receipt_v2` profile (`docs/designs/2026-10-11-governance-stage1-5j-a-replacement-receipt-profile-v2-design-delta_CN.md`, SHA-256 `1d3155c8a38e53f851aaa0f51c8c2ec6ef6aaaf811e4330d8b1c0a491796a86b`). Passed Receipt Closure Audit (`RECEIPT_CLOSURE_AUDITED_POSITIVE`). Committed as `d15ca4e`.
  * Verified facts across 365-day universe (`2025-10-01T00:00:00Z` to `2026-10-01T00:00:00Z`): 335 denominator articles, 131 target parents, 125 resolved parents, 281 in-scope USDT children (280 child coverage complete, 1 gap - AIAUSDT); 120 parent coverage complete, 11 parent coverage gaps (6 detail unresolved, 4 no in-scope USDT child, 1 archive gap). Research status strictly `coverage_inventory_evidence_gap`, 13 false flags; zero Alpha/signal/replay/paper/live/execution authority.

* **Stage 1.3 R10 Historical Signal Readmission Preflight State**:
  * Implemented offline preflight reader (`src/research/external_signal_shadow/stage1_3_r10_readmission.py`) and CLI entrypoint (`scripts/review_external_signal_shadow_stage1_3_r10_readmission.py`).
  * Enforces pure read-only structural validation, AST import boundary (forbidden execution/replay imports), Git-anchored manifest admission, point-in-time event causality, and atomic collision exclusion via `fcntl.flock`.
  * Passed 69 automated tests and Completion Audit with `COMPLETE` (0 open findings).
  * Consumer fail-closed gate active (`STOP=stage1_3_r10_readmission_future_consumer_binding_missing`); zero live/paper/execution permission.
* **Stage 1.5G N=3 Regime-Stratified Event-Family Admission State**:
  * Implemented N=3 regime-stratified admission module (`src/research/external_signal_shadow/stage1_5g_n3_regime_stratified_admission.py`) and CLI entrypoint (`scripts/external_signal_shadow/run_stage1_5g_n3_regime_stratified_admission.py`).
  * Enforces pure read-only structural validation, AST import boundary, Git HEAD/base SHA authority verification, regime-stratified clustering across 3 product regimes (`crypto_standard_perpetual`, `pre_ipo_equity_perpetual`, `tradfi_equity_or_etf_perpetual_batch`), atomic flocked directory publication, and 13 false governance flags.
  * Passed 52 automated tests and independent Completion Audit with `COMPLETE` (0 open findings). Committed as `9484dd3`.
  * Production admission receipt generated: `data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/` (`receipt_published`, 3 parent events, 9 formal child symbols).
  * Downstream consumer gate active fail-closed (`STOP=stage1_5g_n3_future_consumer_not_authorized`); zero live/paper/execution permission.
* **Stage 1.5H N=3 Product-Regime Stratified Liquidity Friction Diagnostic State**:
  * Implemented N=3 product-regime stratified liquidity friction diagnostic module (`src/research/external_signal_shadow/stage1_5h_n3_regime_stratified_liquidity_friction_diagnostic.py`) and CLI entrypoint (`scripts/external_signal_shadow/run_stage1_5h_n3_regime_stratified_liquidity_friction_diagnostic.py`).
  * Enforces zero-argument canonical production locator, immutable user authorization binding, frozen upstream imports origin validation, strict manifest schema, ancestor symlink traversal rejection up to root across writer/loader/classifier, flock directory collision exclusion, and 13 false authority flags.
  * Evaluates L2 liquidity friction across the 3 admitted parent events and 9 child symbols, strictly maintaining product regime segregation. Prohibits cross-regime pooling, uniform cost floors, execution claims, or Alpha interpretations.
  * Passed 39 automated tests and independent Completion Audit with `COMPLETE` (0 open findings). Committed as `ab5043d`.
  * Generated production diagnostic receipt: `data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/` (`receipt_published`).
  * Empirical findings show severe regime stratification: `crypto_standard_perpetual` (CTUSDT: sum marginal P95 slippage 17.99 bps), `pre_ipo_equity_perpetual` (MOONSHOTUSDT: 31.58 bps), `tradfi_equity_or_etf_perpetual_batch` (7 symbols: median sum marginal P95 slippage 80.02 bps, up to 87.43 bps).
  * Research classification strictly `evidence_insufficient`, `stage1_5g_gate3_complete = false`; downstream consumer gate active fail-closed; zero live/paper/execution/alpha authority.
* **Stage 1.5G Cross-Root Admission & 1.5H V3 Friction Diagnostic (Historical N=2, Superseded)**:
  * 2026-09-30 Stage 1.5G cross-root admission (`stage1_5g_cross_root_admission_20260930T104859Z`) and 2026-10-01 Stage 1.5H V3 diagnostic (`stage1_5h_v3_cross_root_friction_20261001T120000Z`) admitted and diagnosed 2 parent events / 8 child symbols; both are superseded by N=3 regime-stratified implementations.
* **Active Server Processes**:
  * **Stage 1.5D Live Collector**: PID 4431 running `run_stage1_5d_live_event_source_smoke_collector.py` under root `data/external_signal_shadow/stage1_5d/live_event_source_continuous_20261029T152122Z` (tmux session `stage1_5d_continuous_20261029T152122Z`).
  * **Stage 1.5F Live Depth Observer**: PID 4470 running `run_stage1_5f_live_depth_observer.py` under root `data/external_signal_shadow/stage1_5f/live_depth_observer_20261029T152122Z` (tmux session `stage1_5f_live_depth_20261029T152122Z`).
* **Active Verification State**:
  * Stage 1.5D: BAPI detail parser + 202 retry scheduler running continuously; zero detail retry starvation.
  * Stage 1.5F: Watermark Schema V2 active; 2643 heartbeats recorded; 76 pre-bootstrap historical anchors terminal ignored.
* **Stage 1.6F Historical Research State**:
  * **Stage 1.6F-W2 Evidence Expansion**: `w2_candidate_run_20260925_001`; 180 physical source objects; 41 contracts / 27 parents; 31 contracts / 21 parents window-defined.
  * **Stage 1.6F-W2-0 Terminal Basis Diagnostic**: `w2_0_exploratory_20260926T071500Z`; 29 contracts / 19 parents exploratory_described; outcome_seen/exploratory_only 19-parent subset does not support usual natural terminal convergence in [-24h, 0h]; 3/19 negative; 16/19 positive.
---

## 3. Research Track Matrix

> **Status Enumeration Allowed**: `active`, `blocked`, `observation_only`, `completed`, `falsified`, `stopped`, `superseded`, `planned`.

| Track | Status | Latest Evidence | Decision | Next Gate | Kill Criteria |
|---|---|---|---|---|---|
| **Original Carry / MR** | `stopped` | `docs/roadmap.md` (2026-05-23) | Term structure slope = 0.000 (flat carry); OKX spot timeouts broke 60-cycle history. | None (Historical baseline only) | Flat term structure persistence > 30 days. |
| **Extreme Funding Scanner** | `observation_only` | `docs/roadmap.md#historical-verification--backtest-results` (2026-05-23) | 5-year settled funding verified DOGE/XRP win rate > 64%; 74d local orderbook showed 0 signals due to exchange 10.95% API capping. | Shadow scanner daemon in 1.5 env. | Zero signals > 100% annualized funding over 30d. |
| **Trend / Liquidation Scanner** | `observation_only` | [configs/base.py:L124](../configs/base.py#L124) | Vol breakout (2.5x 30d baseline) + OI cascade directional candidate. Hard stop 1.5%, max 12h hold. | Shadow simulation in 1.5 env. | Net edge $\le$ 20 bps round-trip cost over 20 signals. |
| **Tactical Carry** | `stopped` | `docs/roadmap.md` (2026-05-23) | Replaced by Extreme Funding Scanner and Basis Desk due to flat term structure. | None | Flat term structure persistence. |
| **Long-Horizon Basis Desk** | `observation_only` | [configs/base.py:L145](../configs/base.py#L145) | Multi-day carry (10-25% funding, 3-7d hold). Basis drawdown halt >50% cumulative funding income required every 8h. | Basis DB & 8h Funding Flip detector. | Cumulative basis loss > 50% funding income or maker fill rate < 70%. |
| **Cross-Sectional Factor Lab** | `stopped` | `docs/reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md` (2026-06-10) | Tested 30d/14d pure-price momentum had negative cost-scenario portfolio performance and large drawdowns; this Stage A2 evidence does not evaluate or falsify non-price factors. | Retain tested price-only specification closed; any non-price factor requires a new L2 Design. | Not applicable to untested factors. |
| **Stage 0 – 1.2 (Shadow Setup)** | `completed` | `docs/reviews/2026-06-12-external-signal-shadow-lab-stage1-2-gate-public-read-only-collector-review_CN.md` (2026-06-12) | Infrastructure and public read-only collectors verified. | Stage 1.3 signal discovery. | Network read failure rate > 5%. |
| **Stage 1.3 – 1.4E (Derivatives Stress)** | `superseded` | `docs/reviews/2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md` (2026-06-20) | Local forceorder snapshots degraded by exchange rate-limiting. Pivot to Stage 1.5 catalyst announcements. | Superseded by Stage 1.5. | Exchange rate-limiting on forceorder stream. |
| **Stage 1.3 R10 (Readmission Preflight)** | `completed` | Commit `8c6f3a0` / `docs/plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md` (2026-09-30) | Preflight code only is complete; it checks structural/PIT evidence, not forward returns or expectancy. Historical input availability remains unverified; downstream consumption stays fail-closed. | First locate the historical Git-anchored manifest, bars and event ledger; successful admission only permits proposing a separately approved exploratory expectancy Design. | Missing evidence remains a gap, not negative EV; no replacement download or frozen-contract change to rescue the old record. |
| **Perpetual OI & Downside Path Risk (2026-11-30 Readiness Check)** | `stopped` | [2026-11-30 OI readiness review](reviews/2026-11-30-perpetual-oi-downside-risk-readiness-review-and-pause_CN.md) | Local read-only readiness check (0 network, 0 market records read): confirmed non-duplication vs Stage 1.4B-Lite/1.4E/Launch OI, but `0` local mature-perp OI archives (`derivatives_stress/` absent), real-time OI PIT `unknown`, opportunity density `unknown`, and `2025-11-01..2026-11-23` cross-exposed (`< 2025-11-01` `exposure_unknown`). Technical routing `evidence_gap`; user elected **`pause`** given prospective collector + 30–90d+ blind validation waiting cost (not scientific falsification). | None automatically; do not run supplemental OI downloads, build a prospective collector, or draft a formal Design without fresh user authorization. | Remains paused/stopped absent explicit decision to fund real-time PIT verification and prospective blind collection. |
| **Perpetual Funding Conditional Price Diagnostic (11-28 ~ 11-29)** | `stopped` | Commit `5592489` / [2026-11-30 retrospective](reviews/2026-11-30-perpetual-funding-conditional-price-diagnostic-retrospective-and-closure_CN.md) | Preflight (`bounded_diagnostic_only`) proved `417/519 ≈ 80.3%` live trading USDT-M perps are non-8h (`0GUSDT` shifted `1h→4h`) and full delisting universe cannot be cheaply reconstructed. Single bound diagnostic on 6 fixed perps (`BTC/ETH/SOL/XRP/DOGE/ADA`, UTC `2025-11-01..2026-11-01`, `2,190/2,190` full coverage; Tasks 1–4 audited `complete`): TWFE `beta_F = +2.4995 bps` (opposite to pre-registered negative hypothesis), weekly-cluster bootstrap 95% CI `[-4.6568, +9.0091] bps` spans zero (`V=10,000`), halves unstable (`-0.0413 / +6.7052 bps`), 24h `mae_bps` worst `-2661.94 bps` vs `c_funding_bps` mean `+0.51 bps`. Stop fixed candidate (`stop_fixed_candidate`, `evidence_insufficient`, not universal falsification). | None automatically; do not flip to long-high-funding momentum, retune windows/controls, or build a delisting-reconstruction pipeline on this exposed window. | Retain fixed candidate closed; any future funding direction requires fresh `L2 §14.1` screening, realized `fundingTime` cadence inference, and a separately approved Design. |
| **Stage 1.3 Fixed-Universe Volume-Price Series (11-23 ~ 11-26)** | `stopped` | Commit `9df7507` / [2026-11-27 retrospective](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md) | 3 audited offline rounds on 5 spot coins (`2026-06-15..2026-11-23`, 23 blocks): single indicators thin (`16.14 / 4.08 bps`); `Q=964` joint resonance (`J=155`, `mu=43.05 bps`, `delta=55.50 bps`) has zero-spanning CI, drops to `11.97 / 10.71 bps` without `block_id=9` and `1.62 / -1.70 bps` in Blocks 11–22; cross-asset breadth `G` hit `4/155` boundary gaps (`breadth_not_estimable`) and Block-9 timeline showed severe drawdown reversals (`MAE < -1000 bps`) under `G=3` plus late-week DOGE control phase mismatch. Stop branch resource spend (`evidence_insufficient`, not universal falsification). | None automatically; do not backfill the 4 boundary slots, drop unknown rows, or tune thresholds on this exposed 23-week window. | Retain branch closed absent a genuinely new mechanism and unexposed data source screened via `L2 §14.1`. |
| **H1 S1 Pressure / Price-Deceleration Candidate** | `stopped` | [2026-11-21 retrospective](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md) | Adding X worsened evaluation MSE by about 5.16% over 28 evaluated Parents; stop this fixed candidate this round. Broader H1 remains `evidence_insufficient`, not universally falsified. | None automatically; no window/model switch or D2 restart. | Retain the fixed experiment's non-positive increment decision; no post-hoc event deletion. |
| **Stage 1.5A – 1.5C1 (Catalyst Replay)** | `completed` | `data/external_signal_shadow/stage1_5c1/price_coverage/price_coverage_expansion_summary.json` (2026-06-24) | Catalyst announcements verified to generate significant historical price response. | Stage 1.5D live collector. | Price coverage < 80%. |
| **Stage 1.5D (Live Event Collector)** | `active` | `_project_context/runtime_evidence/crypto-alpha-runtime-evidence-latest/stage1_5d/detail_retry_scheduler_state.json` (2026-07-26) | Server PID 88580 running continuously. BAPI detail parser + 202 retry scheduler active. | Maintain 7d continuous run. | Detail retry starvation > 1800s. |
| **Stage 1.5E (Static Execution Feasibility)** | `completed` | `data/external_signal_shadow/stage1_5e/execution_feasibility/execution_feasibility_audit_summary.json` (2026-06-25) | Static orderbook audit verified 500 USDT position depth capacity. | Stage 1.5F live observer. | Depth capacity < 500 USDT. |
| **Stage 1.5F (Live Depth Observer)** | `active` | `_project_context/runtime_evidence/crypto-alpha-runtime-evidence-latest/stage1_5f/live_depth_observer_summary.json` (2026-07-26) | Server PID 88770 running continuously. Launch gate active; 76 pre-bootstrap anchors terminal ignored. | Capture clean L2 orderbook evidence. | Network error rate > 5% or 0 heartbeats. |
| **Stage 1.5G (Depth Evidence Reviewer & N=3 Admission)** | `active` | `data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/stage1_5g_n3_regime_stratified_admission_summary.json` (2026-10-02) | Offline reviewer and N=3 regime-stratified admission gate active. Passed Gate 3 evidence count threshold (3 parent articles, 3 parent events, 9 formal child symbols across 3 product regimes). `stage1_5g_gate3_complete = false` (continuous collector run stability remains bounded to VPS). Downstream consumers strictly blocked fail-closed (`STOP=stage1_5g_n3_future_consumer_not_authorized`). | Consumed by Stage 1.5H N=3 regime-stratified liquidity friction diagnostic; maintain VPS live collection. | No additional clean/quarantine-valid samples after 30d continuous run. |
| **Stage 1.5H (N=3 Regime-Stratified Friction Diagnostic)** | `completed` | `data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json` (2026-10-03) | Read-only N=3 regime-stratified diagnostic evaluated P95 slippage across 9 child symbols / 3 parent events. Regime segregation confirmed: standard crypto (17.99 bps), Pre-IPO (31.58 bps), TradFi batch (80.02 bps). Classification strictly `evidence_insufficient`, `stage1_5g_gate3_complete = false`. 13 false authority flags enforced; downstream consumer fail-closed. | Await further live sample accumulation from continuous VPS collection or future read-only microstructure designs. | Any trade signal, execution feasibility claim, or consumer authority grant. |
| **Stage 1.5J-A (Historical Archive Coverage Inventory)** | `completed` | `data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/summary.json` (2026-10-10) | 365-day Binance announcement universe archive coverage inventory completed. Replacement root conforming to strict nullability and Rule 17 `stage1_5j_a_receipt_v2` profile generated. 120 complete parents (280 verified USDT children), 11 parent evidence gaps (6 detail unresolved, 4 no in-scope USDT child, 1 archive gap). Strict loader and Rule 17 v2 closure audit passed. Verdict COMPLETE / RECEIPT_CLOSURE_AUDITED_POSITIVE. Research status strictly `coverage_inventory_evidence_gap`. 13 false flags; zero Alpha/trading/execution authority. Committed as `d15ca4e`. | Consumed by Stage 1.5J-B historical aggTrades launch-response exploratory research. | Any trade signal, execution feasibility claim, synthetic fixture bypass, or consumer authority grant. |
| **Stage 1.5J-B (Historical aggTrades Launch-Anchor Price-Response Exploratory Research)** | `completed` | `data/external_signal_shadow/stage1_5j_b/historical_aggtrades_launch_response/stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z/summary.json` (2026-10-14) | Remediated streaming ZIP reduction logic and completed authorized production receipt generation across 281 in-scope USDT children / 131 target parents. Replayed 280 ZIP archives; 278 children found launch anchor within 60s, 3 exceeded delay threshold, 1 inherited archive gap. Horizon returns show consistently negative median (-40.7 bps at 5m, -81.9 bps at 1h, -85.3 bps at 4h) with extreme right-tail outlier dependency (+22004 bps top-1 event contributed 24.8% of 5m variance). Unconditioned buy-all expectancy is negative after fees and slippage (50-80 bps). Strict domain loader, Rule 17 v2 verifier, and Receipt Closure Audit passed (`RECEIPT_CLOSURE_AUDITED`). 12 false flags; zero Alpha/trading/execution authority. Committed as `981780f`. | Consumed by Stage 1.5J-C launch-time path feasibility diagnostic. | Any trade signal, execution feasibility claim, synthetic fixture bypass, or consumer authority grant. |
| **Stage 1.5J-C (Launch-Time Path Feasibility Diagnostic)** | `completed` | `docs/designs/2026-10-23-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-design_CN.md` (2026-10-24) / Commit `71a44ff` | Evaluated 71 children (18 Pre-Market, 53 Standard); >80%–90% first touch risk line (-100 bps) vs target line (+200 bps) across 15m horizon for both Long/Short. Simple 60s+3s launch momentum strategy falsified. Concluded and frozen; close unconditioned launch trading track. | Historical Route B suggestion; see current discussion in Gate 5. | Satisfied (first-touch risk > 80%, negative expectancy after 50-80 bps friction). |
| **Stage 1.6A (Futures Delisting Source Schema & Grammar)** | `completed` | `docs/reviews/2026-08-24-external-signal-shadow-lab-stage1-6a-bapi-h2-versioned-body-grammar-replay-delta-completion-audit_CN.md` (2026-08-24) | Verified Binance futures delisting notice source, BAPI H2 versioned grammar, and 3 timestamp anchors. | Stage 1.6B delisting catalog. | Ambiguous delivery/settlement semantics or missing anchors. |
| **Stage 1.6B (Delisting Catalog & Event Burst Queue)** | `completed` | `docs/reviews/2026-08-19-external-signal-shadow-lab-stage1-6b-canonical-source-deployment-checklist_CN.md` (2026-08-22) | Canonical delisting catalog, burst queue failure recovery, and checkpoint contracts verified. | Stage 1.6E capability audit. | Unrecoverable queue drop under burst load. |
| **Stage 1.6E (Market Data Observer & Capability Audit)** | `completed` | `docs/reviews/2026-09-04-external-signal-shadow-lab-stage1-6e-b-live-semantic-trigger-event-market-data-observer-completion-audit_CN.md` (2026-09-04) | Live semantic trigger observer and historical 1s kline / mark / index capability audit completed. | Stage 1.6F matched control. | Kline/mark/index coverage < 80%. |
| **Stage 1.6F (Historical Matched Control & Evidence Expansion)** | `completed` | `w2_candidate_run_20260925_001` | 180 physical source objects; 41 contracts / 27 parents; 31 contracts / 21 parents window-defined. | conclusion closure only | checksum mismatch. |
| **Stage 1.6F-W2-0 (Exploratory Terminal Basis Diagnostic)** | `completed` | `data/external_signal_shadow/stage1_6f/w2_0_exploratory_diagnostics/w2_0_exploratory_20260926T071500Z/stage1_6f_w2_0_bundle_manifest.json` | 29 contracts / 19 parents exploratory_described; outcome_seen/exploratory_only 19-parent subset does not support usual natural terminal convergence in [-24h, 0h]; 3/19 negative; 16/19 positive. | `none_from_current_evidence` | no further gate from current evidence. |
---

## 4. Current Active Chain

### 4.1 Stage 1.5 Live Catalyst Observation Chain

```text
Stage 1.5D Live Announcement Collector (PID 88580)
  ├── Binance Public Catalog API + BAPI Article Detail Parser
  └── 202 Accepted Retry Scheduler (State: detail_retry_scheduler_state.json)
        │
        ▼ (Outputs events/*.jsonl)
Stage 1.5F Live Depth Observer (PID 88770)
  ├── Launch-Time Age Gate (holds pending events until onboard time)
  ├── Watermark Schema V2 (bootstrap_max_seen_detected_at_ms)
  └── Terminal Hygiene Classifier (pre-bootstrap historical anchors -> terminal ignored, non-rejected)
        │
        ▼ (Outputs L2 depth snapshots & observer_state.jsonl)
Stage 1.5G Live Depth Evidence Reviewer (Offline Tool)
  ├── Audit L2 snapshot completeness, polarity, and initial warmup gaps
  ├── Classify events: Clean Evidence Pass vs. Quarantine Pass vs. Invalid Failure
  └── N=3 Regime-Stratified Admission Gate (3 parents, 9 symbols across 3 product regimes)
        │
        ▼
Stage 1.5H N=3 Product-Regime Stratified Liquidity Friction Diagnostic (Offline Tool)
  └── Strictly Read-Only Friction Diagnostic (13 false governance flags, regime segregated, trade_signal_allowed = False)
```

### 4.2 Stage 1.6 Delisting Research & Diagnostic Chain

```text
Stage 1.6F W1/W2 evidence
  -> 180 physical source objects
  -> 41 contracts / 27 parents; 31 contracts / 21 parents window-defined
Stage 1.6F-W2-0 exploratory diagnostic
  -> 29 contracts / 19 parents exploratory_described
  -> outcome_seen/exploratory_only 19-parent subset does not support usual natural terminal convergence in [-24h, 0h]
  -> 3/19 negative; 16/19 positive
  -> conclusion closure only
```

### 4.3 Stage 1.3 R10 Historical Signal Readmission Preflight Gate

```text
Offline Historical Artifacts & Git Commit
  ├── AST Import Boundary Guard (verify_source_code_integrity: no replay/execution/network)
  ├── Structural Bars Snapshot (read_structural_bars: 180d span, >=98% coverage, zero price leakage)
  ├── Git-Anchored Historical Manifest (read_historical_manifest_from_git: 40-hex OID, b122 ancestor)
  └── Event Ledger & PIT Causality (parse_event_ledger: exact candidate scope, bar index matching)
        │
        ▼ (reduce_r10_readmission)
Deterministic Evaluation
  ├── eligible_for_exploratory_expectancy_design (when all PIT criteria satisfied)
  └── evidence_gap (when inputs/evidence absent, fail-closed without data fabrication)
        │
        ▼ (publish_r10_receipt)
Atomic Flocked Publication & Fail-Closed Guard
  ├── fcntl.flock concurrency exclusion + pre-rename existence check
  └── load_local_published_r10_receipt (future_consumer_allowed -> hard STOP)
```

### 4.4 Stage 1.5J Historical Archive Coverage Chain

```text
Binance Public Announcement Catalog API (Two-pass scan, 335 articles)
  ├── Universe Window: [2025-10-01T00:00:00Z, 2026-10-01T00:00:00Z)
  └── Title Filter & Denominator Selection (131 target launch parents)
        │
        ▼ (Detail Query & Frozen Parser Symbol Projection)
Binance BAPI Article Details + stage1_5d Frozen Parser
  ├── 125 parents resolved -> 281 in-scope USDT children (5 out-of-scope children)
  └── 6 parents detail unresolved (coverage_evidence_gap_detail)
        │
        ▼ (Daily aggTrades Archive Streaming Download & SHA Checksum Validation)
Binance Vision Daily aggTrades Archive Repository
  ├── 280 children archive verified with post-launch trades
  └── 1 child archive gap (AIAUSDT archive/checksum missing)
        │
        ▼ (Atomic Flocked Publication & Rule 17 v2 Strict Replay)
Stage 1.5J-A Replacement Production Receipt (20261010T163500Z, 744 MB)
  ├── 120 parents complete / 11 parents evidence gap (4 no in-scope child, 6 detail, 1 archive)
  ├── Analysis state: coverage_inventory_evidence_gap
  └── Strict Loader & Rule 17 v2 Receipt Closure Audit COMPLETE (d15ca4e)
        │
        ▼ (Streaming aggTrades Launch-Anchor Reducer & Single-Package Bounded Reader)
Stage 1.5J-B Production Receipt (20261014T044500Z, 624 KB)
  ├── 281 in-scope USDT children / 131 target parents
  ├── 278 launch anchors found / 3 delay >60s / 1 inherited archive gap
  ├── Analysis state: launch_response_evidence_gap
  └── Strict Domain Loader & Rule 17 v2 Receipt Closure Audit COMPLETE (981780f)
```
---

## 5. Historical Completed and Stopped Research

Preserving historical research value and negative findings:

1. **Route C1 Price-Only Proxy 7-Day Live Smoke Test**:
   - Document: `docs/reviews/2026-07-05-route-c1-live-smoke-7d-review.md` (2026-07-05).
   - Finding: `stopped_no_promotion`. 904 / 1536 events achieved baseline/control matching (58.85416667% < 70%); the economic edge is not established. This is neither a cost-adjusted EV nor a win-rate falsification.
2. **Stage 1.4B-Lite Crowding-Only Replay**:
   - Document: `docs/reviews/2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md` (2026-06-18).
   - Finding: `stopped_crowding_only`. The 21 events across 6 days had candidate counts 13 / 0 / 8; 500 baseline resampling trials are not 500 independent opportunities, and the top five positive events contributed 89.28914131% of gross positive profit. This does not evaluate or falsify a full derivatives-stress composite.
3. **Cross-Sectional Factor Lab Stage A2 (CMOM Factor)**:
   - Document: `docs/reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md` (2026-06-10).
   - Finding: `retain_closed_for_tested_price_only_specification`. Across 77 weekly rebalances under the 30 bps cost scenario, tested 30d and 14d pure-price momentum had negative portfolio performance and large drawdowns. This does not falsify every cross-sectional factor.

---

## 6. Current Blockers

Organized by priority:

### P0 Blockers
- **None** (Server Stage 1.5D PID 4431 and Stage 1.5F PID 4470 daemons running steadily; all local research pipeline tests passing, 0 crashes).

### P1 Blockers
* **Blocker 1 (Product Regime Liquidity Friction Stratification)**:
  * **Issue**: Stage 1.5H N=3 regime-stratified diagnostic proves severe friction divergence across product regimes (`crypto_standard_perpetual` sum marginal P95 slippage 17.99 bps vs `pre_ipo_equity_perpetual` 31.58 bps vs `tradfi_equity_or_etf_perpetual_batch` 80.02 bps). Cross-regime pooling or uniform cost models are prohibited.
  * **Evidence**: `data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json` (`research_classification = "evidence_insufficient"`, `stage1_5g_gate3_complete = false`).
  * **Risk**: Pooling TradFi equity/ETF perpetuals with standard crypto severely underestimates friction, creating massive execution losses.
  * **Required Action**: Maintain strict regime segregation; keep VPS daemons accumulating natural samples; restrict downstream research to regime-isolated specifications.
  * **Stop Condition**: No execution or trade permissions; downstream consumers fail closed.

* **Blocker 2 (Historical Archive Coverage Evidence Gap)**:
  * **Issue**: Stage 1.5J-A historical archive coverage inventory confirmed 11 parent evidence gaps across the 365-day universe (6 unresolved details, 4 no in-scope USDT children, 1 archive gap `AIAUSDT`). Historical archives cannot be assumed 100% gapless.
  * **Evidence**: `data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/summary.json` (`analysis_state = "coverage_inventory_evidence_gap"`).
  * **Risk**: Extrapolating full-universe unbiased statistics while ignoring 11 parent gaps introduces survivor bias or missing-data bias.
  * **Required Action**: Downstream research must operate strictly over the 120 verified complete parents (280 verified children); never fabricate synthetic packages or bypass gaps.
  * **Stop Condition**: Never promote inventory counts to Alpha or trading permissions; downstream consumers fail closed.

* **Blocker 3 (Unconditioned Launch Negative Expectancy and Path Momentum Falsification)**:
  * **Issue**: Stage 1.5J-B proved negative median price response (-40.7 bps at 5m, -81.9 bps at 1h, -85.3 bps at 4h) with extreme outlier dependency (+22004 bps top-1 event contributed 24.8% of variance). Stage 1.5J-C path feasibility diagnosis (71 children, 60s observation + 3s latency) confirmed that >80% to 90% of events first touch the -100 bps risk barrier within 15m (vs only ~4% touching +200 bps target). Unconditioned launch trading has negative cost-adjusted expectancy.
  * **Evidence**: Stage 1.5J-B production receipt `data/external_signal_shadow/stage1_5j_b/historical_aggtrades_launch_response/stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z/summary.json` and Stage 1.5J-C Design `docs/designs/2026-10-23-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-design_CN.md` / Commit `71a44ff`.
  * **Risk**: Pursuing unconditioned opening momentum or chasing launches without prior structural edge guarantees severe fee drag and adverse execution drift.
  * **Required Action**: Retain the closed unconditioned launch-momentum specification. Route B was the historical next-step suggestion in the 2026-10-23 Decision Table; current candidate selection follows the discussion in Gate 5, not automatic execution of Route B.
  * **Stop Condition**: Launch momentum remains stopped; zero trading/execution permissions; downstream consumers fail closed.

### P2 Blockers
* **Blocker 4 (Futures Delisting VPS Live Source Observation Authorization)**:
  * **Issue**: Stage 1.6D deployment runbook is prepared, but production deployment authorization has not been granted.
  * **Evidence**: `docs/ops/2026-08-25-external-signal-shadow-lab-stage1-6d-vps-live-source-observation-runbook_CN.md` (`deployment_status: 1_6D_not_deployed`).
  * **Risk**: Live server cannot collect futures delisting events and orderbook responses until deployed.
  * **Required Action**: When prioritised, execute target preflight transcript verification and request explicit user deployment authorization.
  * **Stop Condition**: Maintain undeployed state absent explicit user authorization.

### P3 Blockers
* **Blocker 5 (Stage 1.5G Live Depth Evidence Accumulation)**:
  * **Issue**: While Gate 3 sample count threshold is passed (3 parents, 9 children across 3 regimes), the majority of recent samples have been TradFi batch perpetuals; additional natural `crypto_standard_perpetual` events are needed for robust live microstructure characterization.
  * **Evidence**: Review `20261029T154429Z` (TradFi batch clean pass/quarantine) and VPS continuous runtime heartbeats.
  * **Required Action**: Keep VPS Stage 1.5D and 1.5F background daemons running steadily to capture incoming live standard crypto events.

---

## 7. Research Gate Progression

### Gate 3: Stage 1.5G Event-Family Evidence Sufficiency
* **Prerequisite**: Stage 1.5D and 1.5F continuous server observation running cleanly.
* **Required Evidence**: Accumulate at least 3 unique symbols and 2 source articles, with stratified admission receipt.
* **Status**: **PASSED (Sample Count Met on 2026-10-02)**. Achieved 3 parent articles, 3 parent events, 9 formal child symbols across 3 regimes in production receipt `data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/`.
* **Ongoing Requirement**: Server background daemons (PID 4431 / 4470) continue continuous observation.
* **Safety Boundary**: Observation mode only (`trade_signal_allowed = False`).

### Gate 4: Stage 1.5J Historical Archive Coverage & Launch Path Feasibility
* **Prerequisite**: 365-day archive inventory (1.5J-A) and historical aggTrades price response (1.5J-B).
* **Required Evidence**: Rule 17 validated receipts, streaming ZIP reduction, and 15m path feasibility evaluation (1.5J-C).
* **Status**: **COMPLETED / FALSIFIED (Concluded on 2026-10-24)**.
  * 1.5J-A replacement root sealed (`d15ca4e`, 120 complete parents / 280 complete children).
  * 1.5J-B production receipt generated (`981780f`, negative median returns across 5m/1h/4h).
  * 1.5J-C path feasibility evaluated across 71 children (Commit `71a44ff`, >80% to 90% risk line hits). Simple launch momentum hypothesis is statistically falsified and closed.
* **Safety Boundary**: Research only; zero trading/execution authority.

### Gate 5: Next-Research Readiness Options (2026-11-22 Discussion)
* **Status**: Discussion proposal only; the earlier Route B-only `ACTIVE` label is not current work selection or execution authority. No new precheck or outcome study is reported as completed here.
* **Proposed first question: R10**: Can the original manifest, bars and event ledger satisfy the existing [readmission contract](designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md)? Negative median does not establish negative mean, but old event counts do not establish independence. If originals cannot be located, retain `EVIDENCE_GAP`; do not rebuild a historical dataset merely to reverse the decision.
* **Then compare, not develop in parallel**: Assess Route B and the derivatives cross-sectional candidate by the same end-to-end evidence cost, decision value and independent-validation feasibility. Choose at most one experiment, or defer both; preflight success does not automatically authorize a Design, implementation or run.
* **Route B remains an event-study candidate**: New perpetual announcement -> the same asset's already-listed spot on one exchange, after realistic discovery latency. The [10-23 decision table](reviews/2026-10-23-next-research-readiness-decision-table_CN.md) proposed <= 6 person-hours for source/qualification checking, not an automatically renewed budget. Separate price observability, spot buyability and shortability; unverified shorting only blocks that direction's executable claim. Do not expand by default into a cross-exchange pipeline.
* **Derivatives cross-section remains a new candidate, not a reopened CMOM strategy**: First assess point-in-time historical universe, funding/OI/Mark/Index common coverage, information timing and turnover/funding costs. No asset count, four-factor score, regime split or long-short portfolio is frozen; more rows are not necessarily independent, and dollar neutrality is not risk neutrality. No panel collection or backtest is authorized.
* **Stop / defer**: Missing identities, timing or an affordable validation path justify stopping resource use, not scientific falsification. H1 S1, D2 and the closed price-only CMOM specification are not automatically reopened.
* **Safety Boundary**: This entry records discussion only. Input access, downloads, code, fitting and runtime actions require their applicable separate authorization; no commit/push, deployment, paper/live or execution permission is granted.

---

## 8. Decision Log

* **2026-05-23**: Pivoted from `my-bitcoin-project` (flat term structure, OKX timeouts) to `crypto-alpha-lab`. Established 5k-50k USDT capital scale assumption and verbatim migration of execution layer.
* **2026-06-10**: Retained the tested 30d/14d pure-price momentum specifications closed after 77 weekly rebalances showed negative 30 bps cost-scenario portfolio performance and large drawdowns; non-price factors are outside this closure's scope and were not reopened.
* **2026-06-18**: Stopped the Stage 1.4B-Lite crowding-only branch: 21 events over 6 days, candidate counts 13 / 0 / 8, and 500 baseline resampling trials rather than independent opportunities. The evidence was sparse and concentrated; no full derivatives-stress conclusion or Alpha claim follows.
* **2026-06-24**: Approved Stage 1.5D Live Announcement Collector design and completed Stage 1.5C price coverage expansion audit.
* **2026-06-26**: Approved Stage 1.5F Live Depth Observer design and deployed real-time L2 orderbook snapshot collection on server.
* **2026-07-05**: Stopped promotion of the Route C1 price-only proxy after 904 / 1536 baseline/control matches (58.85416667% < 70%); its economic edge is not established. This is not a net-EV or win-rate falsification.
* **2026-07-12**: Approved Stage 1.5H Static Execution Proxy Report Generator with strict read-only governance flags.
* **2026-07-19**: Finalized Master Assessment (`2026-07-19-event_source_master_assessment.md`). Approved Stage 1.6A (Futures Delisting) as top priority discovery route and Stage 1.6R (Security Incident) as Risk-Veto side route.
* **2026-07-24**: Implemented and verified Stage 1.5F historical-anchor rejection hygiene hotfix (watermark schema v2, terminal ignored pre-bootstrap state tracking).
* **2026-07-26**: Verified server 1.5D and 1.5F 7-day continuous run state; finalized unified project state (`current-project-state_CN.md`) and document index (`current-document-index_CN.md`).
* **2026-08-10**: Approved Stage 1.5D/1.5F Git Ancestry Attestation design and completed implementation plan. Producer emits version 2 formal schedule revision events; consumer accepts `[1, 2]`; producer configuration remains default disabled (`EXTERNAL_SIGNAL_STAGE1_5D_SCHEDULE_REVISION_PRODUCER_ENABLED = False`).
* **2026-09-24**: Adopted project-level L2 Alpha Research Methodology: Alpha is evaluated by preregistered cost-adjusted expectancy across independent opportunities plus robustness, capacity and survivable tail risk; win rate/per-trade certainty is no longer a universal pass/fail criterion. Historical falsifications remain closed unless separately re-audited.
* **2026-09-25**: Stage 1.6F-W2 evidence expansion completed for `w2_candidate_run_20260925_001`: 180 physical source objects; 41 contracts / 27 parents; 31 contracts / 21 parents window-defined.
* **2026-09-26**: Stage 1.6F-W2-0 exploratory diagnostic completed for `w2_0_exploratory_20260926T071500Z`: 29 contracts / 19 parents exploratory_described; outcome_seen/exploratory_only 19-parent subset does not support usual natural terminal convergence in [-24h, 0h]; 3/19 negative; 16/19 positive.
* **2026-09-29**: Approved Stage 1.3 R10 Historical Signal Readmission Preflight Design (`docs/designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md`, SHA-256 `1b5088316f4f7dd28424ae37702f7b78d6c5e5b4fb3f873e73282f6137619446`) and Implementation Plan (`docs/plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md`, SHA-256 `7e79731b03fd7db76ae1cc2e75c7de4c1f461d9e057ef8532f6c5f38bf3f5e72`).
* **2026-09-30**: Implemented Stage 1.3 R10 Readmission Preflight module (`src/research/external_signal_shadow/stage1_3_r10_readmission.py`), CLI entry point (`scripts/review_external_signal_shadow_stage1_3_r10_readmission.py`), and 69 unit/integration/mutation tests. Completed 2 audit remediation cycles resolving 6 findings (nested schemas, CWD independence, fsync ordering, flock collision exclusion, symlink order, canonical fixtures). Independent Completion Audit passed with `COMPLETE` (0 OPEN findings). Committed as `8c6f3a0`.
* **2026-09-30**: Approved Stage 1.5G Cross-Root Event-Family Admission Design (`docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-design_CN.md`, SHA-256 `51a25377537dade47c7a234f93802aa445db75348f7e10b4e9c354888d4cefc7`) and Implementation Plan (`docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-implementation-plan_CN.md`, SHA-256 `8bb2a6ff906d54e209d8bca6c0885211c101664b87af65e2bee0b17483369c73`).
* **2026-09-30**: Implemented Stage 1.5G Cross-Root Event-Family Admission module (`src/research/external_signal_shadow/stage1_5g_cross_root_event_family_admission.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5g_cross_root_event_family_admission.py`), and 102 automated tests. Completed Completion Audit remediation cycles resolving P0-1 (authority packet enforcement) and P0-2 (independent frozen re-admission and child identity projection validation). Independent Completion Audit passed with `COMPLETE` (0 open findings). Generated first production admission receipt `data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/` admitting 2 parent articles, 2 parent events, and 8 formal child symbols with 13 false governance flags; downstream consumer gate active fail-closed (`STOP=stage1_5g_cross_root_future_consumer_not_authorized`).
* **2026-10-01**: Approved Stage 1.5H V3 Cross-Root Liquidity Friction Diagnostic Design (`docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-design_CN.md`, SHA-256 `416b394bf809e1dcc159f9d39ecd175b57962022434d09478f5e0d97fa5a9276`) and Implementation Plan (`docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-implementation-plan_CN.md`, SHA-256 `7a1e8a5a2b0f803677bb9342d5167b8a2ec8d9458dc3c7cf8abf543c4ec53ceb`). Implemented diagnostic core module (`src/research/external_signal_shadow/stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`), and 26 automated tests. Resolved all 4 audit findings across 3 remediation rounds (P0-1 authorization text, P0-2 shadow module preload, P0-3 manifest byte-count, P0-4 ancestor symlink traversal). Independent Completion Audit passed with `COMPLETE` (0 open findings). Generated production diagnostic receipt `data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/`; research classification strictly `evidence_insufficient`, `stage1_5g_gate3_complete = false`; downstream consumer gate active fail-closed; zero Alpha/trading/execution authority.
* **2026-10-02**: Approved Stage 1.5G N=3 Regime-Stratified Admission Design (`docs/designs/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-design_CN.md`, SHA-256 `81f7da45c882cc16430f57e4252e5530e457a95b7f36ff045d262ded9e755da0`) and Implementation Plan (`docs/plans/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-implementation-plan_CN.md`, SHA-256 `f0582a5ba03db3be8340dfa8d5d47b5c1dcb63caac19cebb5888a2c1d56eb5bb`). Implemented core module (`src/research/external_signal_shadow/stage1_5g_n3_regime_stratified_admission.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5g_n3_regime_stratified_admission.py`), and 52 automated tests. Resolved all 6 audit findings across remediation cycles (regime alignment, public writer authority, symlink ordering, git HEAD check, durability fsync). Independent Completion Audit passed with `COMPLETE` (0 open findings). Committed as `9484dd3`. Generated production admission receipt `data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/` admitting 3 parent events, 9 formal child symbols across 3 product regimes with 13 false governance flags; downstream consumer gate active fail-closed (`STOP=stage1_5g_n3_future_consumer_not_authorized`).
* **2026-10-03**: Approved Stage 1.5H N=3 Product-Regime Stratified Liquidity Friction Diagnostic Design (`docs/designs/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-design_CN.md`, SHA-256 `edc2dd3348fbf86f233ae4d236ed8202e69fc659a80d4a2b4376a0f7931d86a2`) and Implementation Plan (`docs/plans/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-implementation-plan_CN.md`, SHA-256 `9d9ebe80fa0560d9ae60df412d32fec3b5e839ec3073e93b4be9a661a5fded42`). Implemented core module (`src/research/external_signal_shadow/stage1_5h_n3_regime_stratified_liquidity_friction_diagnostic.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5h_n3_regime_stratified_liquidity_friction_diagnostic.py`), and 39 automated tests. Resolved all 5 audit findings (P0-1 approval text binding, P0-2 generation authority binding, P0-3 frozen import origin, P0-4 zero-argument production locator, P0-5 strict-loader canonical lineage). Independent Completion Audit passed with `COMPLETE` (0 open findings). Committed as `ab5043d`. Generated production diagnostic receipt `data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/`; empirical findings show severe regime stratification (`crypto_standard_perpetual` 17.99 bps vs `pre_ipo_equity_perpetual` 31.58 bps vs `tradfi_equity_or_etf_perpetual_batch` 80.02 bps marginal P95 slippage sum); research classification strictly `evidence_insufficient`, `stage1_5g_gate3_complete = false`; downstream consumer gate active fail-closed; zero live/paper/execution/alpha authority.
* **2026-10-05**: Approved Stage 1.5J-A Historical Archive Coverage Inventory Design (`docs/designs/2026-10-05-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-design_CN.md`, SHA-256 `b74c306e92b2bd72935b6791ac5ee38889d27887c90be31c55457a223e4fc15a`). Frozen scope covers 365-day Binance announcement universe (`2025-10-01T00:00:00Z` to `2026-10-01T00:00:00Z`) and daily `aggTrades` archive coverage inventory with strict one-use network authority, two-pass catalog scans, streaming archive validation, and §7.2 post-network receipt closure audit contract.
* **2026-10-06**: Approved Stage 1.5J-A Implementation Plan (`docs/plans/2026-10-06-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-implementation-plan_CN.md`, SHA-256 `fa7d2ac23a605163a3ceb476efe4c5823b94e16ef9944ced173a2cff9d07279f`). Implemented core module (`src/research/external_signal_shadow/stage1_5j_a_historical_archive_coverage_inventory.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5j_a_historical_archive_coverage_inventory.py`), Section 3.2 SSOT constants in `configs/base.py`, 5 canonical fixtures, and 88 automated unit/integration/mutation tests.
* **2026-10-07**: Completed Stage 1.5J-A Audit Remediation, Production Network Run, and Receipt Closure Audit. User formally ratified unauthorized commit `7d5f415` and authorized clean closure commit `23708b8` (P0-1 resolved). Public strict loader locked to zero/single argument and verified fail-closed on stale receipts without synthetic rebinding (P0-2 resolved). Aligned state precedence to `parent_coverage_gap_count == 0` (P1 resolved). Fixed completion audit report receipt hash binding (P1 resolved). Issued authorized network credential bound to Core `6caa5996...` and executed CLI scan, generating 744 MB production receipt (`data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261007T091336Z/`). Public strict loader passed full positive replay (RC=0). Completed Design §7.2 Receipt Closure Audit: all 6 isolated single-point semantic mutation probes (analysis_state, decision, target_parent_count formula, review markdown, authority Core SHA, manifest artifact hash) fail closed with exact expected STOP codes. Verified 335 denominator articles, 131 target parents, 125 resolved parents, 281 in-scope USDT children (278 complete, 3 gaps), 118 complete parents, 13 parent gaps (6 detail unresolved, 4 no in-scope child, 3 archive gaps). Independent Completion Audit passed with `COMPLETE`. Research status strictly `coverage_inventory_evidence_gap`, 13 false flags; zero Alpha/signal/replay/paper/live/execution authority.
* **2026-10-10**: Completed Stage 1.5J-A Nonpersisted Nullability Conformance Remediation (R1) (`docs/plans/2026-10-10-external-signal-shadow-lab-stage1-5j-a-archive-nonpersisted-nullability-conformance-remediation-implementation-plan-r1_CN.md`, SHA-256 `b578ab6b82ffcf36ff3f9bcefd3cb4989bf1be9cf64ae70d09fddfcbb2f76a82`), generating replacement production receipt `data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/` with strict null trade fields in nonpersisted packages.
* **2026-10-11**: Approved Governance Cross-Boundary Artifact Schema Integrity Design (Rule 17) (`docs/designs/2026-10-09-governance-cross-boundary-artifact-schema-integrity-design_CN.md`, SHA-256 `73006481a7a390213e7912d2bc5fb04d61dde77088176d82547cf9110951e4f4`) and Stage 1.5J-A Replacement Receipt Profile v2 (`docs/designs/2026-10-11-governance-stage1-5j-a-replacement-receipt-profile-v2-design-delta_CN.md`, SHA-256 `1d3155c8a38e53f851aaa0f51c8c2ec6ef6aaaf811e4330d8b1c0a491796a86b`). Implemented independent schema verifier (`scripts/governance/verify_artifact_schema.py`) and passed Receipt Closure Audit (`RECEIPT_CLOSURE_AUDITED_POSITIVE`). Committed as `d15ca4e`.
* **2026-10-12**: Approved Stage 1.5J-B Historical Receipt Compatibility & Config Authority Delta (`docs/designs/2026-10-12-external-signal-shadow-lab-stage1-5j-b-historical-receipt-compatibility-rule17-config-authority-design-delta_CN.md`, SHA-256 `66f70bdd77cab60135acee0469446d702d672cd1937c1122d334e2c9b0feed3f`), Governance v2 Profile Delta (`docs/designs/2026-10-12-governance-stage1-5j-b-receipt-rule17-profile-v2-design-delta_CN.md`, SHA-256 `8bdfe8de98c43e23de5b03bf53fa9cc1c9a8e6e40da02cc3ef83c8b3615b1454`), and Implementation Plan (`docs/plans/2026-10-12-external-signal-shadow-lab-stage1-5j-b-historical-receipt-compatibility-domain-implementation-plan_CN.md`, SHA-256 `ec5fbc3beeafd47ec42cdf12481751f41424fe3351a6c14845ebc0e5d5a8a319`).
* **2026-10-13**: Implemented Stage 1.5J-B core module (`src/research/external_signal_shadow/stage1_5j_b_historical_aggtrades_launch_response.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5j_b_historical_aggtrades_launch_response.py`), stage-local config (`configs/stage1_5j_b_historical_aggtrades_launch_response.py`), and independent Rule 17 v2 schema verifier (`scripts/governance/verify_stage1_5j_b_receipt_schema.py`). Passed 79 J-B automated tests and 30 governance schema tests. Resolved audit defect P0-01 (enforcing exact 8-line offline authorization parser grammar). Generated production receipt `data/external_signal_shadow/stage1_5j_b/historical_aggtrades_launch_response/stage1_5j_b_historical_aggtrades_launch_response_20261013T040000Z/` under user authorization. Conducted independent Receipt Closure Audit, resolving P0-01 by emitting canonical evidence `receipt_closure_evidence.json` with 29 flat keys and verified sidecar under `.git/plan-execution/governance_stage1_5j_b_receipt_profile_v2/ec5fbc3beeafd47ec42cdf12481751f41424fe3351a6c14845ebc0e5d5a8a319/evidence/`. Final audit verdict `RECEIPT_CLOSURE_AUDITED`. Research status strictly `launch_response_evidence_gap`, 12 false governance flags; zero Alpha/trading/execution/consumer authority. Committed as `5d72dc8`.
* **2026-10-14**: Approved Stage 1.5J-B Verified Archive Streaming Reduction Remediation Design Delta (`docs/designs/2026-10-13-external-signal-shadow-lab-stage1-5j-b-verified-archive-streaming-reduction-remediation-design-delta_CN.md`, SHA-256 `7e305093027de1d7c9f3d3221aaa237def317c4033e4bed3e837697fe94c0a9d`) and Remediation Implementation Plan (`docs/plans/2026-10-13-external-signal-shadow-lab-stage1-5j-b-verified-archive-streaming-reduction-remediation-implementation-plan_CN.md`, SHA-256 `1ee36be9faea1d8e8bf0cdde5519cc9ccedcd6fb31464b94e6602e4ac28188fd`). Implemented streaming ZIP reduction with bounded reader (`_ChunkBoundedReader`) and multi-day ascending date search. Remediated production Plan R1 (`docs/plans/2026-10-14-external-signal-shadow-lab-stage1-5j-b-verified-archive-reduction-production-receipt-generation-plan-r1_CN.md`, SHA-256 `64e14726202b53727a7627139578369cb6af54f08d5a785d4df006009eb25a2d`) resolving P0-01 (clean worktree baseline commit `981780f`), P0-02 (canonical 29 flat keys closure evidence contract under governance tree), and P0-03 (scoped Ruff gate on 7 whitelisted files). Executed authorized production run (`stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z`), replaying 280 ZIP archives. Passed domain strict loader positive replay (RC=0, 281 child rows, 843 child horizon rows, 393 parent horizon rows), Rule 17 v2 schema verifier (RC=0), scoped Ruff (RC=0), anti-shortcut scan (RC=0), and 4 isolated `/tmp` negative probes. Emitted canonical closure evidence (`receipt_closure_evidence.json`, SHA-256 `8d535303d61b3860eaa69018eff3f76645f91b3e27af1af89e1e956b948f8b6d`). Verdict `RECEIPT_CLOSURE_AUDITED`. Verified empirical findings across 278 anchored children: consistently negative median returns (-40.7 bps at 5m, -81.9 bps at 1h, -85.3 bps at 4h) and extreme right-tail outlier dependency (Top-1 event contributed 24.8% of variance). Unconditioned buy-all expectancy is negative after realistic costs. 12 false governance flags; `RISK_LIVE_TRADING_ENABLED=False`; zero Alpha/trading/execution authority.
* **2026-10-24**: Approved Stage 1.5J-C Launch-Time Path Feasibility Diagnostic Design (`docs/designs/2026-10-23-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-design_CN.md`, SHA-256 `32d5130806489c0848748060835a7c0fb8f1715a3f9fb6b479c2f02cff5d4e45`) and Plan R1 (`docs/plans/2026-10-24-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-implementation-plan-r1_CN.md`, SHA-256 `827d1bbcabdd02f1d9d566752f1185e2e7aef49bb2a236660c8fc6a621d0ebe3`). Implemented core path feasibility reduction module (`src/research/external_signal_shadow/stage1_5j_c_launch_time_path_feasibility.py`), CLI entry point (`scripts/external_signal_shadow/run_stage1_5j_c_launch_time_path_feasibility.py`), independent Rule 17 schema verifier (`scripts/governance/verify_stage1_5j_c_receipt_schema.py`), and 37 automated tests passing (Commit `71a44ff`). Executed path feasibility diagnosis across 71 selected children (18 Pre-Market, 53 Standard Crypto; 50 complete) over 15m horizon under 60s observation + 3s latency protocol. Empirical findings: Long first-touch target=2 vs risk=54; Short first-touch target=0 vs risk=53. Across both product regimes and directions, >80% to 90% of events first touch the -100 bps risk barrier (vs only ~4% touching +200 bps target). Unconditioned launch-anchor path momentum strategy is statistically non-viable / falsified. Concluded and frozen; close unconditioned launch trading track.
* **2026-10-29**: Completed Project Governance Simplification Plan (`docs/plans/2026-10-28-project-governance-simplification-implementation-plan_CN.md`, Commit `ec67c52`). Established `.agent/rules/L1_Engineering_Process.md` as authoritative SSOT, eliminated redundant legacy workflows, and simplified risk-proportionate Rule 17 verification. Restarted Stage 1.5D and Stage 1.5F daemons on VPS (`47.82.4.85`) under tmux sessions `stage1_5d_continuous_20261029T152122Z` (PID 4431) and `stage1_5f_live_depth_20261029T152122Z` (PID 4470). Completed Stage 1.5G live depth evidence review for new TradFi perpetual batch (`20261029T154429Z`).


* **2026-11-21**: The fixed H1 S1 candidate completed one exploration with about 5.16% worse evaluation MSE and stopped development this round; broader H1 remains evidence-insufficient, and D2 remains paused. The [retrospective](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md) preserves history and unresolved attribution without modifying approved documents or rules.
* **2026-11-22 (discussion, not execution approval)**: Suggested locating R10 originals first, then comparing Route B and the derivatives cross-sectional candidate by full cost and decision value, selecting at most one experiment. No automatic strategy reopening, run or new collection authority is granted.
* **2026-11-27 (Stage 1.3 Fixed-Universe Volume-Price Series Closure)**: Archived three audited offline diagnostic rounds (`2026-11-23`–`2026-11-26`) at Commit `9df7507` (Designs, Plans, domain module, 3 CLIs, and tests; zero trading/execution authority, `RISK_LIVE_TRADING_ENABLED=False`): (1) 5-coin fixed-universe mean-return diagnostic (`volume_spike_1h` `n=787`, `mu=16.14 bps`; `relative_strength_vs_btc` `n=964`, `mu=4.08 bps`; both `inconclusive_or_concentrated`); (2) volume-strength conditional increment on fixed `Q=964` (`J=155`, `mu=43.05 bps`, `delta=55.50 bps`, zero-spanning 23-block CIs; drops to `11.97 / 10.71 bps` without `block_id=9` and `1.62 / -1.70 bps` in Blocks 11–22; `inconclusive_or_concentrated`); (3) cross-asset volume breadth `G` & Block-9 (`62` rows) attribution (`151` known / `4` unknown `G` due to `eval_start` warmup boundary and Sunday-tail `block_boundary_censored`, preserving all 155 rows with 4-level return tables `null`; Block-9 timeline exposed `G=3` crash-reversal tail losses `MAE < -1000 bps` and late-week DOGE control phase mismatch; `breadth_not_estimable / stop_due_to_evidence`). Stopped further investment in this 15m spot volume-price branch (`evidence_insufficient`, not universal scientific falsification); see [2026-11-27 retrospective and closure](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md).

---

## 9. Superseded Documents

For the complete list of historical, superseded, or falsified design, plan, and review documents, refer to the unified document index:

👉 **[docs/project-status/current-document-index_CN.md](project-status/current-document-index_CN.md)**

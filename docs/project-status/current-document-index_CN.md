# Crypto Alpha Lab 当前文档索引 (Current Document Index)

> **文档生成时间：** 2026-10-07（Stage 1.5J-A 历史数据归档覆盖度盘点结项、收据闭环审计与路线图同步；Stage 1.5G N=3 / Stage 1.5H N=3 / 其它历史索引条目保留原采集时间）
> **最新研究进展指向（2026-12-25 注记）：** 本文保留 `2026-10-07`（Commit `23708b8`）全仓索引基线，`2026-10-07` 之后的新增研究归档与收口（含 Stage 1.5J-B/C、H1 S1 复盘、`2026-11-23`～`2026-11-26` Stage 1.3 固定五币量价系列收口、`2026-11-28`～`2026-11-29` 普通永续资金费条件价格信息诊断收口 `stop_fixed_candidate`、`2026-11-30` 成熟永续 OI 准备度核查暂停 `pause`、`2026-12-06`～`2026-12-12` ETH 双币低买 R1–R1.3 趋势否决收口 `evidence_insufficient` 与 O0 期权报价准备度核查 `partially_ready`、`2026-12-22`～`2026-12-23` B1.1 BTC/ETH 多周期风险、恢复与价格往返诊断结项 `completed`、`2026-12-24`～`2026-12-25` B1.2 BTC/ETH 简单现货再平衡增量价值诊断结项 `completed`（`BU70`/`EU70` `pause`，仅 `BE50` `discuss_cost_evidence`），以及 `2026-12-25` **B1.3-B BTC/ETH `BE50` 多入场时点与本金生存诊断暂停收口 `stopped`**（`principal_screen = observed_breach` `34/84`、`increment_screen = pause_increment`，用户决定暂停本方向并免除 `M` 继续复核））请以 [docs/roadmap.md](../roadmap.md) 与 [docs/roadmap_CN.md](../roadmap_CN.md) 为最新入口，直至下次全量文档索引刷新。
> **使用说明：** 本文档为仓库中所有研究、设计、计划、审查与状态文档的**统一事实索引入口**。未来的 AI Agent 在开展任何工作前，必须遵循《10. AI 使用规则》，严禁直接以历史被替代 (superseded) 或已证伪 (falsified) 的文档指导新开发。
> **历史治理纠偏注记：** 2026-09-28 曾执行局部历史决策记录修正（纠偏 Design SHA-256: `37ff23045de7519b426ff1da71e04ec8d61ce371ccafe3fae96711802201583f`，仅规范 C1、B-Lite 与 Factor Lab 历史措辞，未重新全仓扫描）。

---

## 1. 索引元数据 (Index Metadata)

| 属性 | 统计值 / 事实 | 凭据与说明 |
|---|---|---|
| **generated_at** | `2026-10-07` | Stage 1.5J-A 历史数据归档覆盖度盘点结项与收据闭环审计更新 |
| **local_commit** | `23708b824ca0ff6ff82ad31e13cb36136fa5b8d2` | 本次治理更新时的 `git rev-parse HEAD` |
| **server_git_commit** | `unknown` | 2026-07-26 服务器快照未成功采集 Git commit；仅能证明三份关键部署文件 SHA256 与本地匹配 |
| **selected_deployed_file_hash_match** | `true` | `configs/base.py`、1.5D runner、1.5F runner 与 2026-07-26 服务器快照文件 SHA256 匹配 |
| **scanned_document_count** | `293+` (历史基线 `180`) | 历史全仓静态扫描基线 180 篇 (2026-08)；当前 `docs/` 下 Markdown 文档扩展至 293 篇 (含 1.5J-A Design 与 Plan) |
| **unknown_status_count** | `2` | 包含 `docs/reviews/2026-06-03-route-c1-phases-and-practical-usage-explanation_CN.md` 与 `docs/production_artifacts/Crypto_Trading_101.md` |
| **conflict_count** | `1` | 1.5D 详情页重试调度重叠计划冲突 (见 8. 文档冲突) |

---

## 2. 当前权威入口 (Current Authority Entrypoints)

| 领域 / 阶段 | Current Design | Current Plan | Current Review | Code Status | Deployment Status | 凭据与证据文件 |
|---|---|---|---|---|---|---|
| **项目全局状态** | N/A | N/A | N/A | N/A | N/A | [current-project-state_CN.md](current-project-state_CN.md) |
| **项目 Roadmap** | [roadmap.md](../roadmap.md) | N/A | N/A | N/A | N/A | [docs/roadmap.md](../roadmap.md) |
| **Alpha 研究方法论** | [.agent/rules/L2_Alpha_Research_Methodology.md](../../.agent/rules/L2_Alpha_Research_Methodology.md) | N/A | N/A | N/A | N/A | 项目级研究方法 SSOT；L0/L1 优先级更高 |
| **Stage 1.5D** (公告采集+BAPI详情) | [1.5D Design](../designs/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-design_CN.md) | [1.5D BAPI Plan](../plans/2026-07-22-external-signal-shadow-lab-stage1-5d-bapi-article-detail-source-hotfix-implementation-plan_CN.md) | [1.5D Review](../reviews/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-review_CN.md) | `implemented` | `deployed` (PID 88580) | `server_runtime_snapshot...txt:L24` |
| **Stage 1.5F** (L2盘口观察+上线时间闸门) | [1.5F Design](../designs/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-design_CN.md) | [1.5F Terminal Hygiene Plan](../plans/2026-07-24-external-signal-shadow-lab-stage1-5f-historical-anchor-terminal-ignore-rejection-hygiene-hotfix-plan_CN.md) | [1.5F Review](../reviews/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-review_CN.md) | `implemented` | `deployed` (PID 88770) | `server_runtime_snapshot...txt:L26` |
| **Stage 1.5G** (N=3产品机制分层准入) | [1.5G N=3准入 Design](../designs/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-design_CN.md) | [1.5G N=3准入 Plan](../plans/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-implementation-plan_CN.md) | [1.5G N=3 生产准入回执](../../data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/stage1_5g_n3_regime_stratified_admission_summary.json) | `implemented` | `implemented` (Offline) | 52 项自动化测试全通；独立审计评定 COMPLETE (Commit `9484dd3`)；达成 Gate 3 样本数量门槛（3 篇独立公告、3 个父事件、9 个正式子标的按 3 类产品机制分层 clean pass）；下游消费强制 Fail-Closed 硬阻断 |
| **Stage 1.5H** (N=3产品机制分层流动性摩擦诊断) | [1.5H N=3分层诊断 Design](../designs/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-design_CN.md) | [1.5H N=3分层诊断 Plan](../plans/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-implementation-plan_CN.md) | [1.5H N=3 生产诊断回执](../../data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json) | `implemented` | `implemented` (Offline) | 39 项自动化测试通过；独立审计评定 COMPLETE (Commit `ab5043d`)；基于 1.5G N=3 的 3 个父事件与 9 个子标的完成机制分层 P95 滑点摩擦诊断；证实三种产品机制摩擦显著分化（标准加密 17.99 bps vs Pre-IPO 31.58 bps vs 传统股指 80.02 bps），严禁跨机制池化或统一定价；结论保持 `evidence_insufficient`，`stage1_5g_gate3_complete=false`；下游消费强制 Fail-Closed 硬阻断，无任何交易或执行权限 |
| **Stage 1.5J-A** (历史归档覆盖度盘点) | [1.5J-A Design](../designs/2026-10-05-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-design_CN.md) | [1.5J-A Plan](../plans/2026-10-06-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-implementation-plan_CN.md) | [1.5J-A 生产盘点回执](../../data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261007T091336Z/summary.json) | `implemented` | `implemented` (Offline) | 88 项测试全通；独立审计与 Design §7.2 变异审计评定 COMPLETE (Commit `23708b8`)；盘点 365 天窗口内 335 篇公告，131 篇目标新上线公告，125 篇解析成功 (281 USDT 标的，278 标的归档完整，3 标的归档缺口)，118 篇父事件完整，13 篇父事件存在证据缺口 (6 detail unresolved, 4 no in-scope child, 3 archive gaps)；状态严格为 `coverage_inventory_evidence_gap`；13 项权限开关全 False，下游消费强制 Fail-Closed 硬阻断 |
| **Stage 1.3 R10** (历史信号准入前置校验) | [1.3 R10 Design](../designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md) | [1.3 R10 Plan](../plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md) | Task 6 Independent Review Receipt (`7671bd...`) & Completion Audit (Commit `8c6f3a0`) | `implemented` | `implemented` (Offline) | 69 项自动化测试通过；独立审计评定 COMPLETE；下游消费者硬阻断；严禁任何收益泄漏或实盘权限 |
| **Stage 1.6 Futures Delisting & Terminal Basis** | [1.6F Conclusion Closure Design](../designs/2026-09-26-external-signal-shadow-lab-stage1-6f-terminal-basis-conclusion-closure-delta-design_CN.md) | [1.6F Conclusion Closure Plan](../plans/2026-09-27-external-signal-shadow-lab-stage1-6f-terminal-basis-conclusion-closure-implementation-plan_CN.md) | [1.6F W2-0 Diagnostic Manifest](../../data/external_signal_shadow/stage1_6f/w2_0_exploratory_diagnostics/w2_0_exploratory_20260926T071500Z/stage1_6f_w2_0_bundle_manifest.json) | `implemented` | `diagnostic_completed` (Offline) | 1.6A-C 已实现并通过完成审计；1.6F-W2-0 探索性诊断完成（180 物理源对象，41 标的 / 27 父事件，19 个 window-defined 父事件子集证实终局基差发散/非自然收敛，严格保持 exploratory/outcome_seen，无后续交易权限，结项 closure only）；1.6D 远端实盘观察保持未授权部署 ([Current 1.6D Runbook](../ops/2026-08-25-external-signal-shadow-lab-stage1-6d-vps-live-source-observation-runbook_CN.md)) |

---

## 3. External Signal Shadow Lab (Stage 0 – 1.5J-A)

| Stage | Document Type | File | Status | Decision | Implemented | Deployed | Supersedes | Superseded By | Notes |
|---|---|---|---|---|---|---|---|---|---|
| **Stage 0** | Review | [docs/reviews/2026-06-12-external-signal-shadow-lab-stage0-review_CN.md](../reviews/2026-06-12-external-signal-shadow-lab-stage0-review_CN.md) | `historical_reference` | Passed | Yes | Completed | None | None | 基础设施前置检查完成 |
| **Stage 1.1** | Review | [docs/reviews/2026-06-12-external-signal-shadow-lab-stage1-1-manual-payload-dry-run-review_CN.md](../reviews/2026-06-12-external-signal-shadow-lab-stage1-1-manual-payload-dry-run-review_CN.md) | `historical_reference` | Passed | Yes | Completed | None | None | 手动 Payload Dry Run 审查 |
| **Stage 1.2** | Review | [docs/reviews/2026-06-12-external-signal-shadow-lab-stage1-2-gate-public-read-only-collector-review_CN.md](../reviews/2026-06-12-external-signal-shadow-lab-stage1-2-gate-public-read-only-collector-review_CN.md) | `historical_reference` | Passed | Yes | Completed | None | None | 只读采集关卡通过 |
| **Stage 1.3** | Review | [docs/reviews/2026-06-13-external-signal-shadow-lab-stage1-3-candidate-signal-discovery-review_CN.md](../reviews/2026-06-13-external-signal-shadow-lab-stage1-3-candidate-signal-discovery-review_CN.md) | `historical_reference` | Passed | Yes | Completed | None | None | 候选信号发现完成 |
| **Stage 1.3 R10** | Design | [docs/designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md](../designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md) | `current_authority` | Approved | Yes | Offline Tool | None | None | 历史信号准入前置校验设计规范 (L2 方法论落地、PIT 与结构化只读门禁) |
| **Stage 1.3 R10** | Plan | [docs/plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md](../plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Offline Tool | None | None | 历史信号准入前置校验实施计划 (69 项测试全通，审计评定 COMPLETE，Commit `8c6f3a0`) |
| **Stage 1.4A** | Review | [docs/reviews/2026-06-14-external-signal-shadow-lab-stage1-4-derivatives-stress-data-feasibility-review_CN.md](../reviews/2026-06-14-external-signal-shadow-lab-stage1-4-derivatives-stress-data-feasibility-review_CN.md) | `superseded` | Feasibility Degraded | Yes | Completed | None | Stage 1.4E | 衍生品压力数据受限于交易所限频 |
| **Stage 1.4B** | Review | [docs/reviews/2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md](../reviews/2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md) | `historical_reference` | `stopped_crowding_only` | Yes | Completed | None | Stage 1.4C | 21 events / 6 days; 500 baseline resampling trials are not independent opportunities; evidence sparse/concentrated, not a full derivatives-stress or no-Alpha conclusion |
| **Stage 1.4C** | Review | [docs/reviews/2026-06-18-external-signal-shadow-lab-stage1-4c-joint-decision-review_CN.md](../reviews/2026-06-18-external-signal-shadow-lab-stage1-4c-joint-decision-review_CN.md) | `historical_reference` | Shift to Catalyst | Yes | Completed | Stage 1.4B | Stage 1.5A | 决定从衍生品拥挤度转向催化剂公告 |
| **Stage 1.4E** | Review | [docs/reviews/2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md](../reviews/2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md) | `superseded` | Degraded | Yes | Completed | Stage 1.4A | Stage 1.5A | 去杠杆代理敏感性分析通过，但确定转向公告 |
| **Stage 1.5A** | Plan | [docs/plans/2026-06-23-external-signal-shadow-lab-stage1-5a-binance-reviewed-high-confidence-source-audit-implementation-plan_CN.md](../plans/2026-06-23-external-signal-shadow-lab-stage1-5a-binance-reviewed-high-confidence-source-audit-implementation-plan_CN.md) | `implemented` | Approved | Yes | Completed | None | None | Binance 离线源审计实施计划 |
| **Stage 1.5A** | Review | [docs/reviews/2026-06-23-external-signal-shadow-lab-stage1-5a-binance-reviewed-high-confidence-source-audit-review_CN.md](../reviews/2026-06-23-external-signal-shadow-lab-stage1-5a-binance-reviewed-high-confidence-source-audit-review_CN.md) | `review_approved` | Passed | Yes | Completed | None | None | 审定通过高置信度事件源表 |
| **Stage 1.5B** | Plan | [docs/plans/2026-06-23-external-signal-shadow-lab-stage1-5b-minimal-historical-event-table-implementation-plan_CN.md](../plans/2026-06-23-external-signal-shadow-lab-stage1-5b-minimal-historical-event-table-implementation-plan_CN.md) | `implemented` | Approved | Yes | Completed | None | None | 最小历史事件表构建计划 |
| **Stage 1.5B** | Review | [docs/reviews/2026-06-23-external-signal-shadow-lab-stage1-5b-minimal-historical-event-table-review_CN.md](../reviews/2026-06-23-external-signal-shadow-lab-stage1-5b-minimal-historical-event-table-review_CN.md) | `review_approved` | Passed | Yes | Completed | None | None | 审定通过最小历史事件表 |
| **Stage 1.5C** | Plan | [docs/plans/2026-06-23-external-signal-shadow-lab-stage1-5c-external-catalyst-replay-implementation-plan_CN.md](../plans/2026-06-23-external-signal-shadow-lab-stage1-5c-external-catalyst-replay-implementation-plan_CN.md) | `implemented` | Approved | Yes | Completed | None | None | 外部催化剂历史重放计划 |
| **Stage 1.5C** | Review | [docs/reviews/2026-06-23-external-signal-shadow-lab-stage1-5c-external-catalyst-replay-review_CN.md](../reviews/2026-06-23-external-signal-shadow-lab-stage1-5c-external-catalyst-replay-review_CN.md) | `review_approved` | Passed | Yes | Completed | None | None | 重放结果证实公告后显著响应 |
| **Stage 1.5C1** | Plan | [docs/plans/2026-06-24-external-signal-shadow-lab-stage1-5c1-price-coverage-expansion-implementation-plan_CN.md](../plans/2026-06-24-external-signal-shadow-lab-stage1-5c1-price-coverage-expansion-implementation-plan_CN.md) | `implemented` | Approved | Yes | Completed | None | None | 价格覆盖扩充实施计划 |
| **Stage 1.5C1** | Review | [docs/reviews/2026-06-24-external-signal-shadow-lab-stage1-5c1-price-coverage-expansion-review_CN.md](../reviews/2026-06-24-external-signal-shadow-lab-stage1-5c1-price-coverage-expansion-review_CN.md) | `review_approved` | Passed | Yes | Completed | None | None | 价格覆盖扩展成功 |
| **Stage 1.5D** | Design | [docs/designs/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-design_CN.md](../designs/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-design_CN.md) | `current_authority` | Approved | Yes | Deployed | None | None | 实时公告采集器基础设计规范 |
| **Stage 1.5D** | Plan | [docs/plans/2026-07-22-external-signal-shadow-lab-stage1-5d-bapi-article-detail-source-hotfix-implementation-plan_CN.md](../plans/2026-07-22-external-signal-shadow-lab-stage1-5d-bapi-article-detail-source-hotfix-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Deployed | 2026-07-02 Hotfix Plan | BAPI 详情页解析与正文 Symbol 提取规范 |
| **Stage 1.5D** | Review | [docs/reviews/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-review_CN.md](../reviews/2026-06-24-external-signal-shadow-lab-stage1-5d-live-event-source-smoke-collector-review_CN.md) | `review_approved` | Passed | Yes | Deployed | None | None | 采集器基础审查通过 |
| **Stage 1.5E** | Plan | [docs/plans/2026-06-25-external-signal-shadow-lab-stage1-5e-execution-feasibility-data-audit-implementation-plan_CN.md](../plans/2026-06-25-external-signal-shadow-lab-stage1-5e-execution-feasibility-data-audit-implementation-plan_CN.md) | `implemented` | Approved | Yes | Completed | None | None | 执行可行性静态深度审计计划 |
| **Stage 1.5E** | Review | [docs/reviews/2026-06-25-external-signal-shadow-lab-stage1-5e-execution-feasibility-data-audit-review_CN.md](../reviews/2026-06-25-external-signal-shadow-lab-stage1-5e-execution-feasibility-data-audit-review_CN.md) | `review_approved` | Passed | Yes | Completed | None | None | 静态深度证实 500 USDT 承载力 |
| **Stage 1.5F** | Design | [docs/designs/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-design_CN.md](../designs/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-design_CN.md) | `current_authority` | Approved | Yes | Deployed | None | None | L2 盘口观察器主设计规范 |
| **Stage 1.5F** | Plan | [docs/plans/2026-07-24-external-signal-shadow-lab-stage1-5f-historical-anchor-terminal-ignore-rejection-hygiene-hotfix-plan_CN.md](../plans/2026-07-24-external-signal-shadow-lab-stage1-5f-historical-anchor-terminal-ignore-rejection-hygiene-hotfix-plan_CN.md) | `current_authority` | Approved | Yes | Deployed | 2026-07-23 Hotfix Plan | 水印 v2 与 Pre-bootstrap 历史锚点终端 Ignore 规范 |
| **Stage 1.5F** | Review | [docs/reviews/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-review_CN.md](../reviews/2026-06-26-external-signal-shadow-lab-stage1-5f-live-depth-observer-review_CN.md) | `review_approved` | Passed | Yes | Deployed | None | None | 盘口观察器框架审查通过 |
| **Stage 1.5G** | Design | [docs/designs/2026-07-06-external-signal-shadow-lab-stage1-5g-live-depth-evidence-review-design_CN.md](../designs/2026-07-06-external-signal-shadow-lab-stage1-5g-live-depth-evidence-review-design_CN.md) | `current_authority` | Approved | Yes | Offline Tool | None | None | 盘口证据质量离线审查设计规范 |
| **Stage 1.5G** | Plan | [docs/plans/2026-07-11-external-signal-shadow-lab-stage1-5g-raw-snapshot-quarantine-implementation-plan_CN.md](../plans/2026-07-11-external-signal-shadow-lab-stage1-5g-raw-snapshot-quarantine-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Offline Tool | 2026-07-06 Impl Plan | 快照 Quarantine 机制实施规范 |
| **Stage 1.5G** | Review | [data/external_signal_shadow/stage1_5g/reviews/20260722T023908Z/stage1_5g_live_depth_evidence_review_summary.json](../../data/external_signal_shadow/stage1_5g/reviews/20260722T023908Z/stage1_5g_live_depth_evidence_review_summary.json) | `current_authority` | Clean Pass | Yes | Offline Tool | 2026-07-24 Review | SPCXUSD1 已通过 Clean；SKHYUSDT 为 Quarantine；POPMARTUSDT 为 invalid/quarantine candidate |
| **Stage 1.5G** (历史跨Root) | Design | [docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-design_CN.md](../designs/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-design_CN.md) | `superseded` | Approved | Yes | Offline Tool | None | Stage 1.5G N=3 | 跨 Root 事件族准入设计规范 (已被 N=3 产品机制分层准入替代) |
| **Stage 1.5G** (历史跨Root) | Plan | [docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-implementation-plan_CN.md](../plans/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-implementation-plan_CN.md) | `superseded` | Approved | Yes | Offline Tool | None | Stage 1.5G N=3 | 跨 Root 事件族准入实施计划 (已被 N=3 产品机制分层准入实施计划替代) |
| **Stage 1.5G** (历史跨Root) | Receipt | [data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/stage1_5g_cross_root_admission_summary.json](../../data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/stage1_5g_cross_root_admission_summary.json) | `historical_reference` | Admission Pass | Yes | Offline Tool | 2026-09-23 Moonshot / 2026-09-30 Batch7 | Stage 1.5G N=3 | 首份跨 Root 生产准入回执：2 篇独立公告、2 个父事件、8 个子标的 clean pass (已被 N=3 准入回执替代) |
| **Stage 1.5G N=3** | Design | [docs/designs/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-design_CN.md](../designs/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-design_CN.md) | `current_authority` | Approved | Yes | Offline Tool | Stage 1.5G 跨Root Design | None | N=3产品机制分层准入规范 (Gate 3 样本数量门槛、3独立公告/父事件/9子标的按 3 类产品机制分层隔离) |
| **Stage 1.5G N=3** | Plan | [docs/plans/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-implementation-plan_CN.md](../plans/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Offline Tool | Stage 1.5G 跨Root Plan | None | N=3产品机制分层准入实施计划 (52项测试全通，审计评定 COMPLETE，Commit `9484dd3`) |
| **Stage 1.5G N=3** | Receipt | [data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/stage1_5g_n3_regime_stratified_admission_summary.json](../../data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/stage1_5g_n3_regime_stratified_admission_summary.json) | `current_authority` | Admission Pass | Yes | Offline Tool | 2026-09-30 跨Root回执 | None | 生产准入回执：3篇独立公告、3个父事件、9个子标的按 3 类产品机制分层 clean pass；达成 Gate 3 样本数量门槛 |
| **Stage 1.5H** (历史) | Design | [docs/designs/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-governance-design_CN.md](../designs/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-governance-design_CN.md) | `historical_reference` | Approved | Yes | Offline Tool | 2026-07-12 Static Proxy Design | Stage 1.5H V3 | 静态只读报告生成器治理规范 (已被 Stage 1.5H V3 替代) |
| **Stage 1.5H** (历史) | Plan | [docs/plans/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-implementation-plan_CN.md](../plans/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-implementation-plan_CN.md) | `historical_reference` | Approved | Yes | Offline Tool | None | Stage 1.5H V3 | 静态只读报告实施规范 |
| **Stage 1.5H** (历史) | Review | [docs/reviews/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-governance-review_CN.md](../reviews/2026-07-12-external-signal-shadow-lab-stage1-5h-read-only-report-generator-governance-review_CN.md) | `historical_reference` | Passed | Yes | Offline Tool | None | Stage 1.5H V3 | 审定证实严禁交易/无模拟器解构；原始运行 artifact 未同步进本地 |
| **Stage 1.5H V3** | Design | [docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-design_CN.md](../designs/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-design_CN.md) | `superseded` | Approved | Yes | Offline Tool | 2026-07-12 1.5H Design | Stage 1.5H N=3 | 跨 Root 流动性摩擦只读诊断规范 (已被 Stage 1.5H N=3 替代) |
| **Stage 1.5H V3** | Plan | [docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-implementation-plan_CN.md](../plans/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-implementation-plan_CN.md) | `superseded` | Approved | Yes | Offline Tool | 2026-07-12 1.5H Plan | Stage 1.5H N=3 | 跨 Root 流动性摩擦诊断实施计划 (已被 Stage 1.5H N=3 替代) |
| **Stage 1.5H V3** | Receipt | [data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/stage1_5h_v3_cross_root_friction_summary.json](../../data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/stage1_5h_v3_cross_root_friction_summary.json) | `historical_reference` | Diagnostic Complete | Yes | Offline Tool | None | Stage 1.5H N=3 | 生产诊断回执：8 个子标的 P95 流动性摩擦评估 (已被 N=3 诊断回执替代) |
| **Stage 1.5H N=3** | Design | [docs/designs/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-design_CN.md](../designs/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-design_CN.md) | `current_authority` | Approved | Yes | Offline Tool | Stage 1.5H V3 Design | None | N=3产品机制分层流动性摩擦诊断设计规范 (严禁跨机制池化、13项false治理标志) |
| **Stage 1.5H N=3** | Plan | [docs/plans/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-implementation-plan_CN.md](../plans/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Offline Tool | Stage 1.5H V3 Plan | None | 39项测试全通，5项P0闭环审计评定 COMPLETE，Commit `ab5043d` |
| **Stage 1.5H N=3** | Receipt | [data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json](../../data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json) | `current_authority` | Diagnostic Complete | Yes | Offline Tool | 2026-10-01 V3诊断回执 | None | 生产诊断回执：9个子标的机制分层 P95 滑点摩擦评估；标准加密 17.99 bps vs Pre-IPO 31.58 bps vs 传统股指 80.02 bps；严格 evidence_insufficient，无交易/执行权限 |
| **Stage 1.5J-A** | Design | [docs/designs/2026-10-05-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-design_CN.md](../designs/2026-10-05-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-design_CN.md) | `current_authority` | Approved | Yes | Offline Tool | None | None | 365天全量历史公告与 Vision aggTrades 归档覆盖度盘点设计规范 (严格单次网络凭据、两阶段扫描、流式归档解包校验、§7.2变异闭环审计协议) |
| **Stage 1.5J-A** | Plan | [docs/plans/2026-10-06-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-implementation-plan_CN.md](../plans/2026-10-06-external-signal-shadow-lab-stage1-5j-a-historical-archive-coverage-inventory-implementation-plan_CN.md) | `current_authority` | Approved | Yes | Offline Tool | None | None | 历史归档覆盖度盘点实施计划 (88项测试全通，独立审计与变异审计评定 COMPLETE，Commit `23708b8`) |
| **Stage 1.5J-A** | Receipt | [data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261007T091336Z/summary.json](../../data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261007T091336Z/summary.json) | `current_authority` | Inventory Complete | Yes | Offline Tool | None | None | 生产盘点回执 (744 MB)：盘点 365 天 335 篇公告，131 篇目标父事件，125 篇解析成功 (281 USDT 标的，278 标的归档完整，3 标的归档缺口)，118 篇父事件完整，13 篇父事件证据缺口；严格 coverage_inventory_evidence_gap，13 项权限开关全 False，下游消费强制 Fail-Closed 硬阻断 |

---

## 4. 其它研究路线 (Other Strategy & Research Routes)

### 4.1 Carry / MR 路线 (Frozen)
- **状态**：`falsified` / `historical_reference`
- **主要文档**：[docs/roadmap.md](../roadmap.md)
- **结论**：BTC 期限结构处于 Flat 状态 (Term structure slope = 0.000)，资金费率无法支付交易成本；OKX 现货 API 频繁超时打破 60 周期历史连续性。已停止开发，逻辑冻结作为历史基线。

### 4.2 Extreme Funding (Priority 1 Strategy)
- **状态**：`implemented` (代码存在于 `src/strategies/base.py`, `configs/base.py`)
- **核心文档**：
  - [docs/plans/extreme_funding_scanner_impl.md](../plans/extreme_funding_scanner_impl.md) (`implemented`)
  - [docs/reviews/2026-05-25-extreme-funding-historical-basis-aware-replay-review.md](../reviews/2026-05-25-extreme-funding-historical-basis-aware-replay-review.md) (`review_approved`)
  - [docs/reviews/2026-05-26-extreme-funding-parameter-sensitivity-audit-review.md](../reviews/2026-05-26-extreme-funding-parameter-sensitivity-audit-review.md) (`review_approved`)
- **结论**：5 年历史数据验证 >100% 年化阈值下 DOGE/XRP 胜率 >64%，年化 >30% + 贴水吸收检查契约成立。

### 4.3 Trend Regime / Liquidation Cascade (Priority 2 Strategy & Route A/B/C/C1)
- **状态**：`implemented` (核心策略在 `configs/base.py`) / `stopped_no_promotion` (Route C1 price-only proxy)
- **核心文档**：
  - [docs/plans/2026-05-26-trend-liquidation-phase1a-implementation-plan.md](../plans/2026-05-26-trend-liquidation-phase1a-implementation-plan.md) (`implemented`)
  - [docs/plans/2026-06-02-route-c1-price-only-implementation-plan_CN.md](../plans/2026-06-02-route-c1-price-only-implementation-plan_CN.md) (`implemented`)
  - [docs/reviews/2026-07-05-route-c1-live-smoke-7d-review.md](../reviews/2026-07-05-route-c1-live-smoke-7d-review.md) (`stopped_no_promotion`: 904 / 1536 baseline/control matches; 58.85416667% < 70%; economic edge not established)
- **结论**：Route A/B 受到 API 限频与数据完整性拦截，Route C1 纯价格代理因 baseline/control matching failed 而停止推广，不构成成本后 EV 或胜率证伪；现仅保留 1h 波动率突破 (2.5x) + OI 动量方向性框架。

### 4.4 Cross-Sectional Factor Lab (截面因子实验室)
- **状态**：`historical_reference` / `retain_closed_for_tested_price_only_specification`
- **核心文档**：
  - [docs/strategy_specs/cross_sectional_factor_lab_implementation_guide_CN_v3.md](../strategy_specs/cross_sectional_factor_lab_implementation_guide_CN_v3.md) (`historical_reference`)
  - [docs/reviews/2026-06-09-cross-sectional-factor-lab-stageA1-closure-review_CN.md](../reviews/2026-06-09-cross-sectional-factor-lab-stageA1-closure-review_CN.md) (`review_approved`)
  - [docs/reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md](../reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md) (`retain_closed_for_tested_price_only_specification`: tested 30d/14d pure-price momentum had negative 30 bps cost-scenario portfolio performance and large drawdowns)
- **结论**：已测试 pure-price 截面动量规格保持关闭；该结果不评估、也不证伪所有 cross-sectional factors。任何非价格因子研究必须另起 L2 Design。

### 4.5 Stage 1.6 Futures Delisting & Terminal Basis (研究候选登记与终局基差结项)
- **状态**：`implemented_offline` / `conclusion_closure_only`
- **核心文档**：
  - [2026-08-24 Stage 1.6 Futures Delisting 路线地图](2026-08-24-stage1-6-futures-delisting-route-map_CN.md) (`current_authority`)
  - [Stage 1.6F 终局基差结项 Design](../designs/2026-09-26-external-signal-shadow-lab-stage1-6f-terminal-basis-conclusion-closure-delta-design_CN.md) (`current_authority`)
  - [Stage 1.6F 终局基差结项 Plan](../plans/2026-09-27-external-signal-shadow-lab-stage1-6f-terminal-basis-conclusion-closure-implementation-plan_CN.md) (`current_authority`)
  - [Stage 1.6F-W2-0 诊断回执 Manifest](../../data/external_signal_shadow/stage1_6f/w2_0_exploratory_diagnostics/w2_0_exploratory_20260926T071500Z/stage1_6f_w2_0_bundle_manifest.json) (`current_authority`)
- **结论**：Futures Delisting 历史证据链（1.6A-C）已完成并通过审计；1.6F-W2-0 探索性诊断（2026-09-26）覆盖 180 个物理源对象、41 标的 / 27 父事件，19 个 window-defined 父事件子集证实终局基差发散（仅 3/19 负值，16/19 正值），不支持自然收敛假设，保持结项 closure only；1.6D 远端实盘观察保持未授权部署。

---

## 5. 当前有效实施链 (Active Implementation Chains)

仅保留当前可用于后续开发与运行维护的完整链路：

1. **Stage 1.5D 实时公告与 BAPI 详情采集链**：
   `Design (2026-06-24)` -> `Plan (2026-07-22 BAPI Hotfix Plan)` -> `Review (2026-06-24)` -> `Code (src/.../stage1_5d_*)` -> `Test (tests/.../test_stage1_5d_*)` -> `Deployment (Server PID 88580)` -> `Runtime Evidence (detail_retry_scheduler_state.json)`
2. **Stage 1.5F 实时 L2 深度观察与终端 Ignore 链**：
   `Design (2026-06-26)` -> `Plan (2026-07-24 Hygiene Hotfix Plan)` -> `Review (2026-06-26)` -> `Code (src/.../stage1_5f_*)` -> `Test (tests/.../test_stage1_5f_*)` -> `Deployment (Server PID 88770)` -> `Runtime Evidence (live_depth_observer_summary.json)`
3. **Stage 1.5G 离线盘口质量审查与 N=3 机制分层准入链**：
   `单 Root 审查: Design (2026-07-06) -> Plan (2026-07-11) -> Summary (Clean/Quarantine)` -> `N=3 机制分层准入: Design (2026-10-02) -> Plan (2026-10-02) -> Code (stage1_5g_n3_regime_stratified_admission.py) -> Test (52 passed) -> Production Receipt (stage1_5g_n3_regime_stratified_admission_20261002T110403Z)`
4. **Stage 1.5H N=3 产品机制分层流动性摩擦诊断链**：
   `Design (2026-10-03 N=3 Design)` -> `Plan (2026-10-03 Plan)` -> `Code (stage1_5h_n3_regime_stratified_liquidity_friction_diagnostic.py)` -> `Test (39 passed)` -> `Production Receipt (stage1_5h_n3_regime_stratified_friction_20261003T070500Z)` -> `Markdown Review (stage1_5h_n3_regime_stratified_friction_review_CN.md)`
5. **Stage 1.6 Futures Delisting 历史证据、审计与终局基差诊断链**：
   `1.6A Source/Schema Contract (2026-08-18)` -> `1.6B Historical Capture and Sealed Export` -> `1.6C Sealed-Export Adapter v2` -> `H2 Grammar Delta` -> `Independent Completed-Consumer Audit (source_audit_passed=true)` -> `1.6D Deployment Authorization Design & Runbook` -> `1.6D Live Observation (not deployed)`；`1.6F 历史对照与终局基差探索性诊断: W1/W2 扩展 -> W2-0 诊断 (w2_0_exploratory_20260926T071500Z) -> 终局基差发散探索性结项 (conclusion closure only)`。
6. **Stage 1.5J-A 历史数据归档覆盖度盘点与闭环审计链**：
   `Design (2026-10-05 1.5J-A Design)` -> `Plan (2026-10-06 Plan)` -> `Code (stage1_5j_a_historical_archive_coverage_inventory.py)` -> `Test (88 passed)` -> `Production Scan (744 MB Receipt: stage1_5j_a_historical_archive_coverage_inventory_20261007T091336Z)` -> `Strict Loader Full Replay & §7.2 Semantic Mutation Closure Audit (COMPLETE)` -> `Summary JSON & Review Markdown`。

---

## 6. Superseded 文档 (Superseded Documents)

| 旧文档 (Old File) | 替代文档 (Superseded By) | 替代原因 (Reason) | 历史保留价值 (Historical Value) |
|---|---|---|---|
| `docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-design_CN.md` | `docs/designs/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-design_CN.md` | 被 N=3 产品机制分层准入设计规范替代 | 记录首个跨 Root 事件族准入框架设计 |
| `docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-implementation-plan_CN.md` | `docs/plans/2026-10-02-external-signal-shadow-lab-stage1-5g-n3-regime-stratified-admission-implementation-plan_CN.md` | 被 N=3 产品机制分层准入实施计划替代 | 记录双 Root 事件族准入实施历程 |
| `docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-design_CN.md` | `docs/designs/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-design_CN.md` | 被 N=3 产品机制分层流动性摩擦诊断设计规范替代 | 记录 V3 跨 Root 摩擦诊断初版设计 |
| `docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-implementation-plan_CN.md` | `docs/plans/2026-10-03-external-signal-shadow-lab-stage1-5h-n3-regime-stratified-liquidity-friction-diagnostic-implementation-plan_CN.md` | 被 N=3 产品机制分层流动性摩擦诊断实施计划替代 | 记录 V3 跨 Root 摩擦诊断实施历程 |
| `docs/plans/2026-07-01-external-signal-shadow-lab-stage1-5d-u-settlement-contract-symbol-hotfix-plan_CN.md` | `docs/plans/2026-07-22-external-signal-shadow-lab-stage1-5d-bapi-article-detail-source-hotfix-implementation-plan_CN.md` | 被更完善的 BAPI 详情页正文解析与 202 重试调度计划覆盖 | 记录 U 本位标的识别规则演进 |
| `docs/plans/2026-07-03-external-signal-shadow-lab-stage1-5f-delayed-launch-age-gate-hotfix-plan_CN.md` | `docs/plans/2026-07-23-external-signal-shadow-lab-stage1-5f-launch-time-gated-depth-observation-hotfix-plan_CN.md` | 被正式上线时间闸门与挂起注册表计划覆盖 | 记录开盘前空盘口抓取缺陷修复 |
| `docs/plans/2026-07-06-external-signal-shadow-lab-stage1-5f-request-manifest-symbol-key-hotfix-plan_CN.md` | `docs/plans/2026-07-24-external-signal-shadow-lab-stage1-5f-historical-anchor-terminal-ignore-rejection-hygiene-hotfix-plan_CN.md` | 被终端 Ignore 状态与 Rejection Hygiene 规范覆盖 | 记录 Request Manifest Symbol 补全逻辑 |
| `docs/reviews/2026-06-16-route-c1-live-smoke-7d-review.md` | `docs/reviews/2026-07-05-route-c1-live-smoke-7d-review.md` | Route C1 7 天测试最终期满审定，结论确定为不达标终止 | 记录 Route C1 纯价格代理测试历程 |
| `docs/strategy_specs/2026-07-08-后续事件源路线说明-external_catalyst_event_sources_personal_investor_route_guide_CN.md` | `docs/strategy_specs/2026-07-13-整理的后续事件源研究路线图-external-catalyst-event-sources-unified-research-roadmap_CN.md` | 被 07-13 统一研究路线总纲完全替代 | 保留个人投资者早期视角分析 |

---

## 7. Blocked / Required Fixes (阻塞与待修订项)

1. **Stage 1.5G 事件族样本量阻塞（数量门槛已解封，连续运行观测维持）**：
   - **证据文件**：`data/external_signal_shadow/stage1_5g/n3_regime_stratified_admissions/stage1_5g_n3_regime_stratified_admission_20261002T110403Z/stage1_5g_n3_regime_stratified_admission_summary.json`
   - **内容**：N=3 分层准入已成功准入 3 篇独立公告、3 个父事件、9 个子标的（`CTUSDT` + `MOONSHOTUSDT` + 7 个 `batch7` 标的），已满足配置的事件族样本数量门槛（$\ge 3$ 个独立事件且 $\ge 3$ 篇公告）。
   - **解封与后续要求**：维持服务器 1.5D 与 1.5F 连续运行以捕获更多独立样本，同时推进下游 Stage 1.5H N=3 机制分层诊断及后续只读微观结构研究。

---

## 8. 文档冲突 (Document Conflicts)

1. **Conflict 1 (1.5D 详情页重试策略冲突)**：
   - **Document A**：`docs/plans/2026-07-10-external-signal-shadow-lab-stage1-5d-detail-endpoint-degraded-retry-cadence-and-fallback-hotfix-plan_CN.md`
   - **Document B**：`docs/plans/2026-07-10-external-signal-shadow-lab-stage1-5d-detail-retry-scheduler-starvation-hotfix-plan_CN.md`
   - **冲突内容**：Document A 提议使用固定指数退避退化节奏，而 Document B 提议使用基于优先级的动态重试队列以解决超时饥饿。
   - **推荐事实来源 (Recommended Source of Truth)**：以 `Document B` (`detail-retry-scheduler-starvation-hotfix-plan`) 及后续 `2026-07-22-bapi-article-detail-source-hotfix-implementation-plan` 为准（已被代码实现并部署运行）。

---

## 9. 缺失文档 (Missing Documents)

1. **Stage 1.6 历史证据与探索性诊断链路已闭环**：
   - **现状**：1.6A-C 历史源契约、密封导出与适配器完成审计；1.6F-W2-0 终局基差探索性诊断已结项（`w2_0_exploratory_20260926T071500Z`）；1.6D 远端实盘源观察保持未授权部署（需 target preflight transcript 与显式用户部署授权）。
2. **Stage 1.6R Security Incident Risk-Veto 设计文档尚未立项**：
   - **现状**：Roadmap 已确定 1.6R 为风控旁路线，但 `docs/designs/` 下尚无相关设计与 SOP 文档。
3. **缺失 Stage 1.5G Clean Markdown 正式审查报告索引**：
   - **现状**：本地已同步 `SPCXUSD1` Clean summary JSON，但 `docs/reviews/2026-07-22-external-signal-shadow-lab-stage1-5g-live-depth-evidence-review_CN.md` 曾被 pytest quarantine 产物污染；若需要人类可读正式结论，应以服务器正式 Markdown 覆盖或补写索引说明。

---

## 10. AI 使用规则 (Rules for Future AI Agents)

所有未来的 AI Agent 在本仓库中工作时，必须严格遵守以下规则：

1. **阅读顺序强制要求**：
   - **第一步**：必读 [docs/project-status/current-project-state_CN.md](current-project-state_CN.md)（获取服务器真实运行状态与安全硬开关）。
   - **第二步**：必读本文档 [docs/project-status/current-document-index_CN.md](current-document-index_CN.md)（获取领域权威文档入口）。
   - **第三步**：仅阅读本文档第 2 节中列出的 `current_authority` 权威设计与计划文档。
2. **严禁使用旧文档指导新开发**：
   - 严禁阅读被标记为 `superseded`、`falsified` 或 `historical_reference` 的文档并将其作为新代码实现的依据。
3. **严格区分文档类型与状态**：
   - 严禁将 `Design` 当作 `Implementation Plan`，严禁将 `Plan` 当作已完成代码，严禁将本地代码误写为服务器已部署。
4. **Alpha / 策略研究条件路由**：
   - 若任务涉及 alpha discovery、策略假设、event study、factor、replay/backtest、策略评估、promotion/falsification、expectancy、PnL 或 economic-edge claim，必须额外读取 `.agent/rules/L2_Alpha_Research_Methodology.md`。
   - L2 只规范研究方法，不覆盖 L0/L1，也不允许把 `phenomenon_supported`、`alpha_candidate` 或统计正期望升级为 paper/live/execution authority。

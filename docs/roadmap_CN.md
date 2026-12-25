# Crypto Alpha Lab 研究路线图与决策记录

**创建时间：** 2026-05-23
**最新状态审计点：** 2026-09-30（证据时间戳：2026-09-30T10:48:59Z）
**研究状态更新：** 2026-12-25（B1.3-B BTC/ETH `BE50` 多入场时点、市场环境与本金生存能力离线诊断经用户决定正式 **`stopped`（暂停）** 并收口归档：绑定批准 Plan v0.2 SHA-256 `0db44dfc...07ddbde8`；初版封存根 `O=20261225T160000Z` 覆盖 84 起点 / 252 路径 / 321,837 唯一路径日 / 672 窗口 / 7,044 决定且 `O2` 回归 `11,858` 行 NAV 与 `237` 动作零差异，经 Model A 独立经济复算通过并确认双暂停裁决——`principal_screen = observed_breach` 三臂均 `34/84` 越限〔月初 `33/83` + 峰日 `2021-11-08` `L=76.80%/76.00%/76.02%`、静态家庭损失 `23.04%/22.80%/22.80%`、`asof` 未回本 `15/14/14` 个月初〕→ `pause_full_be50_as_meeting_1_3_principal_constraint`，`increment_screen = pause_increment`〔`6/10` 项未过：`1,095d` 全体 `-1.01%/-1.22%`、`≥2022` `-2.43%/-2.58%`、6 段删最佳 `-0.90%/-0.96%`〕；3 项门一/合成测试 P1 已在 `M=20261225T180000Z` 完成离线返修〔`6/6 PASS`、静态扫描 `clean`、外部 16/16 负向拒绝与真实 GREEN 放行、AST `33/36` 完全一致 / 零经济改动、`0` 历史重跑〕；用户决定暂停本方向并免除对 `M` 的继续复核；仅文档收口，不构成 B1.3-A、B1.3-C、提交、VPS 审计或执行授权）
**主状态快照文件：** [docs/project-status/current-project-state_CN.md](project-status/current-project-state_CN.md)
**有效文档索引入口：** [docs/project-status/current-document-index_CN.md](project-status/current-document-index_CN.md)

---

## 1. 使命与风险边界 (Mission and Risk Boundary)

`crypto-alpha-lab` 是一个个人 Alpha 验证实验室和安全执行底座，针对 **5,000 – 50,000 USDT** 的资本规模进行研究，不以自动化利润为第一目标，而是验证可重复的统计优势。

### 核心安全不变量 (Hard Safety Invariants)

* **纯只读观察（Observation First）**：所有未经验证的策略候选均严格视为研究假设，系统严格运行于影子和观测模式。
* **禁用实盘交易（Live Trading Disabled）**：[configs/base.py](../configs/base.py) 与 [src/risk/limits.py](../src/risk/limits.py) 中锁定 `RISK_LIVE_TRADING_ENABLED = False`。
* **零交易信号 / 零执行可行性声明**：全观测管线强行断言 `trade_signal_allowed = False`、`paper_trading_allowed = False`、`live_trading_allowed = False`、`execution_engine_allowed = False`、以及 `execution_feasibility_claim_allowed = False`。
* **执行层冷冻保护（Execution Layer Preservation）**：包含 355 行的双腿原子化执行层代码（[src/execution/order_executor.py](../src/execution/order_executor.py)）原样迁移并冷冻，以保留经过实盘检验的 7 条失败恢复路径（限价挂单超时、净边际校验、对冲腿异常、微量成交回滚、异常中止、重复意图拦截、去杠杆锁定）。

### Alpha 研究方法论 v1 (Alpha Research Methodology v1)

全实验室 Alpha 研究遵循 [.agent/rules/L2_Alpha_Research_Methodology.md](../.agent/rules/L2_Alpha_Research_Methodology.md)。方法论的升级**绝不放宽** L0 资金安全或证据质量要求。它将核心研究问题从“是否每个事件都赚钱？”转变为“预注册规则是否在独立机会中表现出具有可承受尾部风险的成本后正期望收益？”

核心准则：

* 单凭胜率不是 Alpha 判定通过/失败的唯一标准；赔率分布、MAE/MFE、尾部亏损、摩擦成本以及资金容量同等重要。
* 日历时长不等于统计样本量；策略结论必须使用声明的独立事件/时段单元，必要时采用聚类切分（Clustered Splits）。
* 允许存在亏损样本；但绝不允许无上限的破产路径、扣除成本后为负的期望、后视调参、无效的时点（Point-in-time, PIT）数据或经济意义可忽略的微小容量。
* `phenomenon_supported`（现象支持）、`alpha_candidate`（候选 Alpha）、`alpha_validated`（已验证 Alpha）、`evidence_insufficient`（证据不足）与 `falsified`（已证伪）为严格区分的研究状态。
* 历史已被判定为 `falsified/stopped/superseded` 的路线不会自动重启。重新复议必须经过独立的方法论审计，证明旧的否决决策主要依赖于不完整或无效的判定口径；因扣除成本后边际非正或数据无效而关停的路线，在没有真正新证据支持下维持关闭。

---

## 2. 当前位置与运行状态 (Current Position)

**研究更新（2026-12-25 — B1.3-B BTC/ETH `BE50` 多入场时点与本金生存诊断暂停收口）：**已完成并由用户决定暂停离线历史描述性诊断 **B1.3-B**（[Brief Plan v0.2](plans/2026-12-25-btc-eth-b1-3-b-multi-entry-principal-survival-brief-plan_CN.md)，SHA-256 `0db44dfc87734f5ec22b856db40c330f615b9592a9260f3993657fad07ddbde8`），只读复用 B1.1 `B/daily.csv` 与 B1.2 `O2` 验证引擎（0 网络、0 USD），全部封存产物留存仓外 `/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-25-btc-eth-b1-3-b-multi-entry-principal-survival/`。初版 `O=20261225T160000Z` 评估 84 个起点（83 个月初 `2020-01-01..2026-11-01` + 峰日 `peak_stress = 2021-11-08`）、252 条路径、`321,837` 唯一路径日、`672` 窗口与 `7,044` 条决定（`O2` 回归 `11,858` 行 NAV 与 `237` 条动作零差异），经 Model A 独立完工审计确认经济复算通过，仅因 3 项门一/合成测试覆盖 P1 判 `incomplete`（`BLOCKED_IMPLEMENTATION_DEFECT`）。经用户授权在 `M=20261225T180000Z`（`191,271 B`，`0` 次历史重跑）闭合全部 3 项 P1（`RED` 复现旧 7 键误放行；`GREEN` `6/6 PASS`；静态扫描 `clean`；外部只读 16/16 负向拒绝与真实 GREEN 放行；AST `33/36` 顶层定义完全一致 / 零经济逻辑改动；`2/2 SHA256SUMS OK`）；随后用户明确暂停本方向并免除对 `M` 的继续复核（`m_independent_closure_confirmation = waived_by_user_on_direction_pause`）。两条独立裁决均触发暂停：（1）**`principal_screen = observed_breach`**，三臂均 `34/84` 越限（月初 `33/83 = 39.76%` + 峰日 `True`；最早 `2020-02-01` 于 `2020-03-12` 越限 `L=45.06%/44.57%/44.58%`；最深 `2021-11-08` `L=76.80%/76.00%/76.02%`、静态家庭损失 `23.04%/22.80%/22.80%`、首越后回本 `1,039d`；截至 `2026-11-22` 仍有 `15/83 H`、`14/83 R` 右删失未回本）→ **`pause_full_be50_as_meeting_1_3_principal_constraint`**；（2）**`increment_screen = pause_increment`**，`6/10` 项未通过（`1,095d` 全体中位 `g = -1.01%/-1.22%`、`≥2022` `-2.43%/-2.58%`、6 段不重叠 `365d` 删最佳正段均 `g = -0.90%/-0.96%`；`365d` 中位仅微正 `+0.63%/+0.55%` 与 `+0.37%/+0.33%` 且含 `24` 例跑赢仍亏与 `13` 例 `(g>0, ΔL<0)`；`1,825d` `+14.75%/+14.38%` 全部落在 `2022` 前 `n=23`，`≥2022 n=0`）。BTC/ETH 简单现货再平衡（`BE50`）方向正式暂停（`stopped`），不自动启动 B1.3-A 或 B1.3-C。详见 [2026-12-25 B1.3-B 阶段复盘与暂停收口](reviews/2026-12-25-btc-eth-b1-3-b-multi-entry-principal-survival-retrospective-and-pause_CN.md)。`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-12-25 — B1.2 BTC/ETH 简单现货再平衡增量价值诊断结项）：**已完成并归档离线历史描述性诊断 **B1.2**（[Brief Plan v0.2](plans/2026-12-24-btc-eth-b1-2-simple-spot-rebalancing-brief-plan_CN.md)，SHA-256 `374534f7840e623f809e5ac70b228c451dc5fc69a3d6a7fdd13197e232c448ab`），只读复用 B1.1 `B/daily.csv`（5,036 行 UTC 日末 `[2020-01-01, 2026-11-22]`，0 网络、0 USD），全部封存产物留存仓外 `/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-24-btc-eth-b1-2-simple-spot-rebalancing/`。初版 `O1=20261224T100000Z`（`4,043,235 B`）经 Model A 独立复算全量 27 路（`65,790` 行 NAV / `986,850` 项字段、`1,375` 条动作 / `31,625` 项字段零差异，三主档裁决一致），因 4 项工程/输出 P1 与 1 项 P2 评定 `incomplete`（`BLOCKED_IMPLEMENTATION_DEFECT`）；经用户授权在 `O2=20261224T160000Z`（`4,082,031 B`）完成局部返修，闭合全部 4 项 P1 与 1 项 P2（`nav.csv.gz`/`actions.csv` 与 `O1` 字节 100% 一致，133/133 `flipped_or_zero` 0 错误，27/27 JSON 17 位有效数字 0 差异，9/9 自检 PASS，静态扫描 `clean`，5/5 `SHA256SUMS OK`；本会话未记录 Model A 对 `O2` 的书面闭环确认，按用户指令收口归档）。每 `10,000 USDT` 实证结论（每 30 日次日执行 `R` vs 原样持有 `H`，假设单腿 10/20 bps，事前冻结账户初始本金 `1/3` 损失上限 `3*NAV<2*V0` 与 `0%` 现金下限）：（1）**`BU70`**（`pause` / `not_eligible`）：全期主成本 `ΔU = -4,118.77`（`g = -6.58%`），MDD `73.28% → 62.17%`（改善 `11.11 百分点`），压力 `-6.80%`，2021 换起点 `+18.25%`，删最优块 `-14.55%`（终值未一致改善、回撤均缩小）；（2）**`EU70`**（`pause` / `not_eligible`）：全期主成本 `ΔU = +6,364.52`（`g = +6.68%`），MDD `78.39% → 63.60%`（改善 `14.79 百分点`），恢复 `1,383d → 852d`，但删最优块翻负 `-10.76%`、删 2022/2025/2026 均翻负（`-28.63%/-2.73%/-12.29%`）；（3）**`BE50`**（`discuss_cost_evidence` / `eligible_for_personal_research_discussion`）：全期主成本 `ΔU = +23,440.87`（`g = +21.61%`，两腿累计摩擦 `530.29`），压力 `+21.08%`，换起点 `+18.50%`，删最优块 `+13.71%`，逐年剔除 `+10.16%~+39.27%`（7/7 年全正），MDD `77.80% → 76.28%`（`1.51 百分点`），ES5 `8.49% → 8.01%`；（4）27 路相对 2020/2021 初始本金 `1/3` 上限均 `0` 越限，且截至 `2026-11-22` 三类对象末段仍右删失水下（`BTC/USDT` 自 `2025-10-06` `412d`、`ETH/USDT` 自 `2025-08-22` `457d`、`BTC/ETH` 自 `2025-08-13` `466d`），但 `BE50` 零现金防线、`76.28%` 峰谷 MDD（水下 `1,109d`），高点满额 30% 建仓静态家庭冲击约 `22.88%` 远超 `10%` 容忍度。下一步候选（尚未授权）：`BE50` 直接 `ETH/BTC` 与两腿 USDT 真实执行成本核查，以及“顶层仓位防线 + 底层 `BE50` 再平衡”分层讨论。详见 [2026-12-25 B1.2 阶段复盘与收口](reviews/2026-12-25-btc-eth-b1-2-simple-spot-rebalancing-retrospective-and-closure_CN.md)。`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-12-23 — B1.1 BTC/ETH 多周期风险、恢复与价格往返诊断结项）：**已完成并经 Model A 独立完工审核及闭环确认评定 `COMPLETE`（`remaining_p0 = 0`、`remaining_p1 = 0`）的 **B1.1** 离线历史描述性诊断（[Brief Plan v0.2](plans/2026-12-22-btc-eth-b1-1-multi-cycle-risk-volatility-opportunity-brief-plan_CN.md)，SHA-256 `5749ed97457a2d99bd3b3a6cf3f0049ddfa557a64df8128fceb9c4317c49a5cc`），全部重型归档与封存产物留存仓外 `/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-22-btc-eth-b1-1-multi-cycle-risk-volatility/`（`A/A2/B/B2` 合计 `3,310,130 B`）。Gate A（`A=20261223T100000Z` 为历史数据生产者；`A2=20261223T120000Z` 仅为已关闭的 P1-01 HTTP 提前 EOF 离线返修证据）完成 208 对 / 416 件币安现货原件核验（`104` 对 ETH 15m + `77` 对新增 BTC 1d + `27` 对 BTC 15m，UTC `[2020-01-01, 2026-11-23)`，两币各 2,518 个连续 UTC 日末）。Gate B（`B=20261223T130000Z`，经 Model A 108,911 项独立复算零差异；`B2=20261223T140000Z` 补充封存冻结脚本 `11/11` 自检与静态扫描凭证闭合 P1-01）确认四项正式历史结论：（1）长期持有不保证回本——BTC/ETH 最大回撤 `76.63%`（水下 `847` 天）/ `79.30%`（水下 `1,383` 天），ETH 1,825 日滚动窗仍有 `31.75%`（`220/693`）亏损、最差 `−61.88%`（且仅 1 个完整不重叠 5 年段）；（2）跌 30% 后风险未充分释放——90 日内最深进一步下跌达 `31.58%`（BTC）/ `45.94%`（ETH），删除最深簇 `C01` 后四项重复支持判定均为 `evidence_insufficient`；（3）两币极端下跌高度共压——日对数收益 Pearson 相关 `0.8365`，同处 `DD >= 30%` 占 `47.10%` 天数（最长连续 `675` 天），两币各自最差 5% 交易日中另一币同跌 `97.62%` / `100.00%`；（4）83 个完整 30 日块往返幅度 `W`（`2ΣW/ΣV`：`BTCUSDT 26.67%`、`ETHUSDT 26.42%`、`ETHBTC 22.39%`）均独立通过逐年剔除必要筛选，记 `discuss_simple_benchmark`（`W` 不是再平衡利润，不可年化）。下一步候选（尚未授权）：待用户明确资金上限、现金底线、损失承受度及上涨卖出意愿后，另行讨论 **B1.2（原样持有 vs 简单现货再平衡增量比较）**。详见 [2026-12-23 B1.1 阶段复盘与收口](reviews/2026-12-23-btc-eth-b1-1-multi-cycle-risk-volatility-retrospective-and-closure_CN.md)。`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-12-12 — ETH 双币低买 R1–R1.3 与 O0 阶段收口）：**已完成并经 Model B 独立审计 `complete` 的 ETH 双币低买离线诊断系列（**R1 v2 / R1.1 / R1.2 / R1.3 Gate A `20261210T100000Z` / R1.3 Gate B `20261210T150000Z`**）与公开期权报价准备度核查（**O0 `20261209T082302Z`**），所有重型归档与逐笔账本继续留存仓外 `/Users/tanshuai/crypto-alpha-lab-evidence/`。Gate A 完成 104 对 / 208 件官方 Binance Spot `ETHUSDT` 15m 原件核验与结构普查（`[2020-01-01, 2026-11-23)`，`241,728` 格：`241,568 C` [`241,558 C+` + `10 C0`]、`7 S`、`1 Qa`、`0 Qp`、`152 M`、`0` 未决包）。Gate B 评估 `10,072` 个 7 年独立订单机会与 `34` 条连续账户（`[2022-01-01 08:15Z, 2026-11-22 08:15Z]`，`1,787` 个日频 NAV 时点；`2020/2021` 账户因 2021 两天定盘缺失标 `not_evaluated`）：主配对（`08:15 / −2% / 0.50% / cap=2 / touch`）继续条件判定 **`evidence_insufficient`**（4/4 项核查未通过——90d 独立订单 `veto − equal_count` 全期 `−1,602.5 USDT`、P3 `−539.05 USDT`、P2 `+36.16 USDT` 删单周/删最亏簇均严格翻负；`cash_only` 8/8 与 `15:30` 8/8 账户均跑输 Baseline；主配对 Baseline 因极少数滞留 `788.8–1,338.4` 天的尾单有 `1,471/1,786 = 82.4%` 天被 `cap=2` 锁死）。停止在 7 年历史数据上继续开发滞后均线趋势否决器。O0 准备度评定 **`partially_ready`**（Binance Options `blocked` 451/404；Deribit 实时公开报价 `ready`，23 项字段+5 档盘口齐全、`$20` 行权距；两家均不可免费回溯历史 Bid/Ask）。下一候选重点（须用户另行明确授权）：Q0/Q1 真实双币报价与历史打平线（`0.51%–0.64%`）/ Deribit 实时 Put `best_bid` 对照，以及 R2 深套库存处分机制。详见 [2026-12-12 R1–R1.3 与 O0 阶段复盘收口](reviews/2026-12-12-eth-dual-investment-r1-to-r1-3-and-o0-retrospective-and-closure_CN.md) 与 [ETH 双币研究长期记忆与交接档案 v1.1](strategy_specs/dual-investment/2026-12-09_ETH双币研究长期记忆与Agent交接_CN.md)。`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-11-30 — 成熟永续 OI 与下行路径风险准备度核查暂停）：**已按 [Brief Plan](plans/2026-11-30-perpetual-oi-downside-risk-readiness-brief-plan_CN.md)（SHA-256 `5d114e46e28c904d64f0df46eb48f13c5dbdb4d36d2f6e53f8ad5e00fe61c696`）完成本地只读准备度核查（零联网、零行情记录读取、耗时约 `0.103` 人时）。核查证实新问题（成熟普通 USDⓈ-M 永续在相近下跌+波动+成交条件下，加入当时可知 OI 数量变化对未来路径最大下探 `MAE` 的增量区分）不重复 Stage 1.4B-Lite / 1.4E / 11 月 Launch OI；但本地无任何成熟永续 OI 原件（`data/external_signal_shadow/derivatives_stress/` 不存在）、OI 实时可得时间（real-time PIT）未验证，且主流币过去一年（`2025-11-01..2026-11-23`）已跨研究高度暴露（`< 2025-11-01` 为 `exposure_unknown`），无现成历史盲验窗口。技术分流为 `evidence_gap`；权衡前瞻留样采集器开发及 30–90 天以上自然等待成本后，用户决定 **`pause`** 该方向（不构成科学证伪），待按 `L2 §14.1` 转向其他研究方向，详见 [2026-11-30 OI 准备度核查复盘与暂停收口](reviews/2026-11-30-perpetual-oi-downside-risk-readiness-review-and-pause_CN.md)。`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-11-30 — 普通永续资金费诊断收口）：**2026-11-28 至 2026-11-29 的普通永续资金费数据准备度预检（`bounded_diagnostic_only`）与普通永续资金费条件价格信息探索性诊断（固定 6 个普通 USDT-M 加密永续 `BTCUSDT / ETHUSDT / SOLUSDT / XRPUSDT / DOGEUSDT / ADAUSDT`，UTC `[2025-11-01, 2026-11-01)`，`2,190 / 2,190` 完整覆盖；Tasks 1–4 均独立审计 `complete`，0 个未闭环 P0/P1/P2；已归档于 Commit `5592489`）已以 **`stop_fixed_candidate` 正式收口**（`no_robust_negative_conditional_association_observed`、`not_supported_in_fixed_candidate`、`alpha_research_status = evidence_insufficient`、`execution_feasibility = not_evaluated`）。TWFE 主系数 `beta_F = +2.4995 bps` 与预注册负向假设方向相反，周簇 Bootstrap 95% 区间 `[-4.6568, +9.0091] bps` 跨零（`V = 10,000`，退化 `0`），前后半年 `-0.0413 / +6.7052 bps` 不稳定，详见 [2026-11-30 复盘与收口](reviews/2026-11-30-perpetual-funding-conditional-price-diagnostic-retrospective-and-closure_CN.md)。禁止在该已暴露窗口反手立项高资金费做多动量或调参扩池，亦不构成对广义资金费机制的全面证伪；`RISK_LIVE_TRADING_ENABLED = False`。

**研究更新（2026-11-27）：**2026-11-23 至 2026-11-26 的 Stage 1.3 固定五币 15m 现货量价诊断系列（固定五币均值诊断、放量条件增量、跨币放量广度与特殊周归因，代码与方案归档于 Commit `9df7507`）已**停止继续投入**（`evidence_insufficient`，`stop_due_to_evidence / pause_for_new_evidence`），详见 [2026-11-27 复盘与收口](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md)。H1 S1 固定候选维持停止（`no_increment_observed`，见 [H1 复盘](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md)），广义 H1 仍为 `evidence_insufficient`，D2 继续暂停。当前尚未选定或授权新研究方向，后续新方向须先经 `L2 §14.1` 四问初筛。当前更新优先于下文旧的下一步建议，不改变历史契约。

下列工程、进程及 PID 快照保留原证据日期；本次未核验当前 VPS 状态。

*(本节更新至 2026-10-01，基于 Stage 1.5H V3 跨 Root 流动性摩擦诊断完成、Stage 1.5G 跨 Root 准入、Stage 1.3 R10 历史信号准入前置校验完成与 Stage 1.5 服务器实时观察)*

* **Stage 1.3 R10 历史信号准入前置校验状态**：
  * 完成离线前置读取模块（[`src/research/external_signal_shadow/stage1_3_r10_readmission.py`](../src/research/external_signal_shadow/stage1_3_r10_readmission.py)）与 CLI 入口（[`scripts/review_external_signal_shadow_stage1_3_r10_readmission.py`](../scripts/review_external_signal_shadow_stage1_3_r10_readmission.py)）。
  * 强制执行纯只读结构化校验、AST 模块导入边界（阻断回测/执行/网络库导入）、Git 锚定 Manifest 准入、PIT 事件因果验证，以及基于 `fcntl.flock` 的原子目录发布碰撞互斥。
  * 69 项自动化测试全通，独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。
  * 下游消费者 Fail-Closed 硬阻断生效（`STOP=stage1_3_r10_readmission_future_consumer_binding_missing`）；零实盘/模拟/执行权限。
* **Stage 1.5G 跨 Root 事件族准入状态**：
  * 完成跨 Root 事件族准入模块（[`src/research/external_signal_shadow/stage1_5g_cross_root_event_family_admission.py`](../src/research/external_signal_shadow/stage1_5g_cross_root_event_family_admission.py)）与 CLI 入口（[`scripts/external_signal_shadow/run_stage1_5g_cross_root_event_family_admission.py`](../scripts/external_signal_shadow/run_stage1_5g_cross_root_event_family_admission.py)）。
  * 强制执行纯只读结构校验、AST 模块导入边界、Git HEAD/base SHA 权威校验、感知父公告聚合聚类（2 篇独立公告、2 个父事件、8 个正式子标的）、基于 `fcntl.flock` 原子目录发布碰撞互斥，以及 13 项 false 治理安全标志。
  * 102 项自动化测试全通，独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。
  * 成功生成首份生产准入回执：`data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/`（状态 `receipt_published`，2 个父事件、8 个子标的）。
  * 下游消费者门禁生效（`STOP=stage1_5g_cross_root_future_consumer_not_authorized`）；零实盘/模拟/执行权限。
* **Stage 1.5H V3 跨 Root 流动性摩擦诊断状态**：
  * 完成跨 Root 流动性摩擦诊断模块（[`src/research/external_signal_shadow/stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`](../src/research/external_signal_shadow/stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py)）与 CLI 入口（[`scripts/external_signal_shadow/run_stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`](../scripts/external_signal_shadow/run_stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py)）。
  * 强制校验不可变用户授权文本、阻断项目内阴影模块预加载、严格校验 Manifest byte_count 与元数据、全线防御向上至文件系统根路径的祖先目录符号链接穿透，实施 `fcntl.flock` 目录发布碰撞互斥与 14 项 false 治理否定授权标志。
  * 26 项自动化测试全通，完成 3 轮审计闭环整改，独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。
  * 成功生成生产诊断回执：`data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/`（状态 `receipt_published`，评估 2 个父事件、8 个子标的 P95 滑点摩擦）。
  * 研究结论严格判定为 `evidence_insufficient`，`stage1_5g_gate3_complete = false`；下游消费门禁生效 Fail-Closed；零实盘/模拟/执行/Alpha 权限。
* **服务器活跃进程**：
  * **Stage 1.5D 实时公告采集器**：运行进程 PID 4431（tmux `stage1_5d_continuous_20261029T152122Z`），运行根目录为 `data/external_signal_shadow/stage1_5d/live_event_source_continuous_20261029T152122Z`。
  * **Stage 1.5F 实时盘口观察器**：运行进程 PID 4470（tmux `stage1_5f_live_depth_20261029T152122Z`），运行根目录为 `data/external_signal_shadow/stage1_5f/live_depth_observer_20261029T152122Z`。
* **活跃验证状态**：
  * Stage 1.5D：BAPI 详情页解析与 202 异步重试调度器稳定挂载，已消除重试饥饿。
  * Stage 1.5F：Watermark Schema V2 升级完成；已统计 2643 个 Heartbeat；76 个 pre-bootstrap 历史锚点被终端 Ignore 去重。
* **Stage 1.6F 历史研究状态**：
  * **Stage 1.6F-W2 证据扩展**：`w2_candidate_run_20260925_001`；180 个物理数据对象；41 个标的 / 27 个父事件；31 个标的 / 21 个父事件窗口完整。
  * **Stage 1.6F-W2-0 终局基差探索性诊断**：`w2_0_exploratory_20260926T071500Z`；29 个标的 / 19 个父事件完成探索性描述；`outcome_seen/exploratory_only` 19-parent 子集在 [-24h, 0h] 未显示常规自然终局收敛；3/19 负向；16/19 正向。

---

## 3. 研究路线矩阵 (Research Track Matrix)

> **状态枚举口径**：`active` (正在推进), `blocked` (被阻塞), `observation_only` (仅影子观测), `completed` (已结题), `falsified` (已证伪), `stopped` (已停止), `superseded` (已被替代), `planned` (仅计划).

| 研究方向 / 阶段 | 状态 (Status) | 最新证据时间/路径 | 核心决策 (Decision) | 下一阶段关卡 (Next Gate) | 停止条件 (Kill Criteria) |
|---|---|---|---|---|---|
| **Original Carry / MR** | `stopped` | `docs/roadmap.md` (2026-05-23) | BTC 期限斜率长期趋近 0.000（平坦 Carry）；OKX 现货超时破坏 60 周期历史。 | 无（历史基线） | 期限结构斜率持续趋平 > 30 天。 |
| **Extreme Funding Scanner** | `observation_only` | `docs/roadmap.md#historical-verification--backtest-results` (2026-05-23) | 5 年历史结算费率证实 DOGE/XRP 胜率 > 64%；74 天本地订单簿因交易所 10.95% API 封顶显示为 0 信号。 | 1.5 环境下的影子扫描器守护进程。 | 30 天内年化费率 > 100% 的信号为 0。 |
| **Trend / Liquidation Scanner** | `observation_only` | [configs/base.py:L124](../configs/base.py#L124) | 波动率突破 (2.5x 30d 基准) + OI 踩踏方向性候选。硬止损 1.5%，最大持仓 12h。 | 1.5 环境下的影子模拟回放。 | 20 个信号单次净边际扣除 20 bps 成本后 $\le 0$。 |
| **Tactical Carry** | `stopped` | `docs/roadmap.md` (2026-05-23) | 在平坦期限结构下无法获利，被 Extreme Funding 和 Basis Desk 替代。 | 无 | 期限结构斜率持续为负或零。 |
| **Long-Horizon Basis Desk** | `observation_only` | [configs/base.py:L145](../configs/base.py#L145) | 多日 Carry (10-25% 费率，持仓 3-7 天)。每 8h 必须通过基差回撤 > 50% 累计资金收益的熔断校验。 | 基差 DB 与 8h Funding Flip 检测器。 | 累计基差亏损 > 50% 费率收益，或挂单成交率 < 70%。 |
| **Cross-Sectional Factor Lab** | `stopped` | `docs/reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md` (2026-06-10) | 已测试的 30d/14d 纯价格动量在成本情景下组合表现为负且出现大幅回撤；此 Stage A2 证据不评估亦不证伪非价格因子。 | 保持已测试的纯价格规格关闭；任何非价格因子需另起 L2 Design。 | 不适用于未经测试的因子。 |
| **Stage 0 – 1.2 (Shadow Setup)** | `completed` | `docs/reviews/2026-06-12-external-signal-shadow-lab-stage1-2-gate-public-read-only-collector-review_CN.md` (2026-06-12) | 基础设施与公共只读采集器验证通过。 | Stage 1.3 信号发现。 | 网络读取失败率 > 5%。 |
| **Stage 1.3 – 1.4E (Derivatives Stress)** | `superseded` | `docs/reviews/2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md` (2026-06-20) | 本地强平快照受交易所频控降级。转向 Stage 1.5 催化剂公告。 | 被 Stage 1.5 替代。 | 强平数据流被交易所限频。 |
| **Stage 1.3 R10 (Readmission Preflight)** | `completed` | Commit `8c6f3a0` / `docs/plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md` (2026-09-30) | 仅准入代码完成：校验结构与 PIT，不计算未来收益或期望值。历史输入可得性尚未重验，下游仍 Fail-Closed。 | 先定位 Git 锚定历史 manifest、bars 和事件账本；准入成功最多支持另提经批准的探索性 expectancy Design。 | 缺证据保持缺口，不当作负 EV；不靠补下载或改冻结契约挽救旧记录。 |
| **BTC/ETH B1.3-B `BE50` 多入场时点与本金生存诊断（12-25）** | `stopped` | [2026-12-25 B1.3-B 暂停收口复盘](reviews/2026-12-25-btc-eth-b1-3-b-multi-entry-principal-survival-retrospective-and-pause_CN.md) | 消费 B1.1 `daily.csv` 84 起点（83 月初 + `2021-11-08` 峰日）、252 路径、`672` 窗口、`7,044` 决定（`O=20261225T160000Z`，`O2` 回归 `11,858` 行 NAV 与 `237` 动作零差异，0 网络/0 USD）。Model A 独立经济复算 PASS 并确认双暂停裁决：`principal_screen = observed_breach` 三臂均 `34/84` 越限（月初 `33/83` + 峰日 `L=76.80%/76.00%/76.02%`，静态家庭损失 `23.04%/22.80%/22.80%`，`asof` 未回本 `15/14/14` → `pause_full_be50_as_meeting_1_3_principal_constraint`）；`increment_screen = pause_increment`（`6/10` 未过：`1,095d` 全体 `-1.01%/-1.22%`、`≥2022` `-2.43%/-2.58%`、6 段删最佳 `-0.90%/-0.96%`）。3 项门一/测试 P1 已在 `M=20261225T180000Z` 离线闭合（`6/6 PASS`、扫描 `clean`、外部 16/16 门禁校验、AST `33/36` 一致 / 零经济改动、`0` 历史重跑）；用户决定暂停本方向并免除对 `M` 的继续复核。仅暴露历史假设成本描述，无 Alpha/执行声明。 | 不自动启动 B1.3-A 或 B1.3-C；未来任何新方向须先经 `L2 §14.1` 四问初筛并另行立项。 | 双裁决触发后由用户正式暂停；不在该 7 年已暴露历史上调参择时，保持 `RISK_LIVE_TRADING_ENABLED=False`。 |
| **BTC/ETH B1.2 简单现货再平衡增量价值诊断（12-24～12-25）** | `completed` | [2026-12-25 B1.2 收口复盘](reviews/2026-12-25-btc-eth-b1-2-simple-spot-rebalancing-retrospective-and-closure_CN.md) | 消费 B1.1 `daily.csv` 精确有理数 27 路（`65,790` 行 NAV、`1,375` 条动作，0 网络/0 USD）。初版 `O1=20261224T100000Z` 经 Model A 独立复算全量经济路径零差异，因 4 P1 + 1 P2 判 `incomplete`；用户授权返修 `O2=20261224T160000Z` 闭合全部 4 P1 + 1 P2，`nav.csv.gz`/`actions.csv` 与 `O1` 字节 100% 一致、133/133 标签 0 错、27/27 JSON 17 位字面 0 差、9/9 自检通过、扫描 clean、5/5 清单 OK（按用户指令归档，本会话未记录 Model A 对 `O2` 书面闭环确认）。`BU70` **`pause`**（`g=-6.58%`, `k=11.11 百分点`）；`EU70` **`pause`**（`g=+6.68%` 但删最优块 `-10.76%` 且 3 年删年翻负）；`BE50` **`discuss_cost_evidence`** 且合个人讨论资格（`g=+21.61%`, 压力 `+21.08%`, 换起点 `+18.50%`, 删最优块 `+13.71%`, 7/7 删年全正），但零现金防线、`76.28%` 峰谷 MDD（水下 `1,109d`）。仅已暴露历史假设成本描述，无 Alpha/执行声明。 | 仅在用户另行明确授权后，讨论 `BE50` 真实执行成本（`ETH/BTC` vs 两腿 USDT）及顶层仓位防线与底层 `BE50` 分层。 | 已结项封存；维持 `BU70`/`EU70` 增值方向暂停，不自动启动 B1.3，保持 `RISK_LIVE_TRADING_ENABLED=False`。 |
| **BTC/ETH B1.1 多周期风险、恢复与往返诊断（12-22～12-23）** | `completed` | [2026-12-23 B1.1 收口复盘](reviews/2026-12-23-btc-eth-b1-1-multi-cycle-risk-volatility-retrospective-and-closure_CN.md) | Model A 独立审计与闭环确认 `COMPLETE`（`P0=0/P1=0`，108,911 项复算零差异；`A=20261223T100000Z` 208 对/416 件、`A2=20261223T120000Z` P1-01 离线返修、`B=20261223T130000Z` 5,036 行 UTC 日末、`B2=20261223T140000Z` P1-01 测试凭证）。BTC/ETH MDD `76.63%`/`79.30%`（水下 `847`/`1,383` 天；ETH 5 年滚动 `31.75%` 亏损、最差 `−61.88%`）；跌 30% 后 90 日最深再跌 `31.58%`/`45.94%`（四项冲击簇重复支持全为 `evidence_insufficient`）；日收益相关 `0.8365`、最差 5% 日同跌 `97.62%`/`100%`；30 日往返 `W` 三条序列均通过删年必要筛选标 `discuss_simple_benchmark`（仅暴露历史描述，`W`≠利润，无 Alpha/执行声明）。 | 待用户明确资金上限、现金底线、损失承受度及上涨卖出意愿并另行授权后，讨论 **B1.2（原样持有 vs 简单现货再平衡）**。 | 已结项封存；不把 `W` 当作净收益，不自动启动 B1.2，保持 `RISK_LIVE_TRADING_ENABLED=False`。 |
| **ETH 双币低买 R1–R1.3 趋势否决诊断（12-06～12-12）** | `stopped` | [2026-12-12 R1–R1.3 与 O0 收口复盘](reviews/2026-12-12-eth-dual-investment-r1-to-r1-3-and-o0-retrospective-and-closure_CN.md) | Model B 审计 `complete`（Gate A `N=20261210T100000Z` 104 对/208 件；Gate B `B=20261210T150000Z` 10,072 订单与 34 连续账户 `2022–2026`）。主配对（`08:15/−2%/0.50%/cap=2/touch`）4/4 继续与敏感性条件未通过（`evidence_insufficient`）：90d `veto−eq` 全期 `−1,602.5`、P3 `−539.05`、P2 `+36.16` 删单周/簇严格翻负；`cash_only`（8/8）与 `15:30`（8/8）均跑输 Baseline；极少数滞留 `788.8–1,338.4` 天尾单导致 `cap=2` 82.4% 天数锁死。停止滞后均线趋势否决分支（仅固定假设奖励描述性诊断，无 Alpha/执行声明）。 | 停止滞后趋势否决开发；后续仅在用户明确授权后转向 Q0/Q1 真实报价与期权比价，以及 R2 深套库存处分。 | 维持滞后 SMA/R7 趋势否决关闭，不在 7 年 ETH 历史数据上调参凑过关。 |
| **ETH 期权报价数据准备度 O0（12-09）** | `completed` | [2026-12-12 R1–R1.3 与 O0 收口复盘](reviews/2026-12-12-eth-dual-investment-r1-to-r1-3-and-o0-retrospective-and-closure_CN.md) | 单次公开接口核查（`20261209T082302Z`，30/30 GET，0 USD）：**`partially_ready`**。Binance Options `blocked`（HTTP 451 / 2026 EOHSummary 404）；Deribit 实时公开报价 `ready`（全部 23 字段 + 5 档盘口，`$20` 行权距）；两家均不可免费回溯历史 Bid/Ask（`last` 较 `best_bid` 偏离 `+83%`）。 | 待用户汇总 Q0 真实双币报价并决定是否授权数日同步 Deribit 轻量快照及 Q1 Brief Plan。 | 仅限数据准备度核查，不授权常驻采集、期权交易或自动进入 Q1。 |
| **成熟永续 OI 与下行路径风险（11-30 准备度核查）** | `stopped` | [2026-11-30 OI 准备度复盘](reviews/2026-11-30-perpetual-oi-downside-risk-readiness-review-and-pause_CN.md) | 本地只读准备度核查（0 联网、0 行情读取）：确认不重复 Stage 1.4B-Lite/1.4E/Launch OI，但本地成熟永续 OI 原件为 `0`（`derivatives_stress/` 不存在）、实时 OI PIT `unknown`、机会密度 `unknown`，且 `2025-11-01..2026-11-23` 已跨研究暴露（`< 2025-11-01` 为 `exposure_unknown`）。技术分流 `evidence_gap`；权衡前瞻留样采集器开发与 30–90 天以上等待成本后，用户决定 **`pause`**（非科学证伪）。 | 不自动发起最小补证下载、不开发前瞻采集器，亦不起草正式 Design。 | 保持暂停/关闭，除非用户另行明确批准实时 PIT 核验与前瞻盲验采集投入。 |
| **普通永续资金费条件价格信息诊断（11-28～11-29）** | `stopped` | Commit `5592489` / [2026-11-30 复盘与收口](reviews/2026-11-30-perpetual-funding-conditional-price-diagnostic-retrospective-and-closure_CN.md) | 预检（`bounded_diagnostic_only`）实证 `417/519 ≈ 80.3%` 在交易普通 USDT-M 永续为非 8h 结算（`0GUSDT` 曾由 `1h→4h`），且全市场历史退市名录无法轻量重建。单次绑定 6 币诊断（`BTC/ETH/SOL/XRP/DOGE/ADA`，UTC `2025-11-01..2026-11-01`，`2,190/2,190` 完整覆盖；Tasks 1–4 均独立审计 `complete`）：TWFE `beta_F = +2.4995 bps`（与预注册负向假设方向相反），周簇 Bootstrap 95% 区间 `[-4.6568, +9.0091] bps` 跨零（`V=10,000`），前后半年 `-0.0413 / +6.7052 bps` 不稳定，24h 最差 `mae_bps = -2661.94 bps` 而 `c_funding_bps` 均值仅 `+0.51 bps`。停止该固定候选（`stop_fixed_candidate`、`evidence_insufficient`，非广义证伪）。 | 不自动反手做高资金费做多动量，不在该已暴露窗口调参/扩池，亦不建设全市场退市补史平台。 | 保持本固定候选关闭；未来若另起资金费方向须经 `L2 §14.1` 初筛、按实测 `fundingTime` 推算间隔并另批 Design。 |
| **Stage 1.3 固定五币量价系列（11-23～11-26）** | `stopped` | Commit `9df7507` / [2026-11-27 复盘与收口](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md) | 固定 5 币现货 23 周（`2026-06-15..2026-11-23`）三轮独立审计离线诊断：单指标毛均值偏薄（`16.14 / 4.08 bps`）；固定 `Q=964` 共振增量（`J=155`，`mu=43.05 bps`、`delta=55.50 bps`）名义 CI 跨零，剔除 `block_id=9` 后降至 `11.97 / 10.71 bps`，后半段 Blocks 11–22 降至 `1.62 / -1.70 bps`；跨币广度 `G` 因边界缺口 `4/155` 触发 `breadth_not_estimable`，特殊周时间线同时暴露 `G=3` 在见顶回撤段的深尾损（`MAE < -1000 bps`）及 DOGE 同周对照阶段错配。停止本分支投入（`evidence_insufficient`，非广义证伪）。 | 不自动补齐 4 个边界槽位、不删未知样本，不在该已暴露 23 周区间调参寻优。 | 保持本分支封存，除非出现经 `L2 §14.1` 初筛的新机制与未暴露数据源。 |
| **H1 S1 成交压力与价格减速候选** | `stopped` | [2026-11-21 复盘](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md) | 28 个评价 Parent 上，加入 X 后 MSE 恶化约 5.16%，停止本固定候选的本轮开发；广义 H1 仍为 `evidence_insufficient`，不是全面证伪。 | 不自动改窗/换模型，也不恢复 D2。 | 保留固定实验非正增量的资源决定，不事后删事件翻案。 |
| **Stage 1.5A – 1.5C1 (Catalyst Replay)** | `completed` | `data/external_signal_shadow/stage1_5c1/price_coverage/price_coverage_expansion_summary.json` (2026-06-24) | 催化剂公告在历史重放中被证实产生显著的价格响应。 | Stage 1.5D 实时采集器。 | 价格覆盖率 < 80%。 |
| **Stage 1.5D (Live Event Collector)** | `active` | `_project_context/runtime_evidence/crypto-alpha-runtime-evidence-latest/stage1_5d/detail_retry_scheduler_state.json` (2026-07-26) | 服务器 PID 88580 持续运行。BAPI 详情页解析器 + 202 重试调度器保持活跃。 | 保持 7 天连续稳定运行。 | 详情页重试饥饿 > 1800 秒。 |
| **Stage 1.5E (Static Execution Feasibility)** | `completed` | `data/external_signal_shadow/stage1_5e/execution_feasibility/execution_feasibility_audit_summary.json` (2026-06-25) | 静态订单簿审计证实可承载 500 USDT 仓位深度。 | Stage 1.5F 实时观察器。 | 深度承载力 < 500 USDT。 |
| **Stage 1.5F (Live Depth Observer)** | `active` | `_project_context/runtime_evidence/crypto-alpha-runtime-evidence-latest/stage1_5f/live_depth_observer_summary.json` (2026-07-26) | 服务器 PID 88770 持续运行。上线时间闸门正常；76 个 pre-bootstrap 历史锚点终端 Ignore。 | 捕获 Clean 级 L2 订单簿盘口证据。 | 网络错误率 > 5% 或 0 心跳。 |
| **Stage 1.5G (Depth Evidence Reviewer)** | `active` | `data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/stage1_5g_cross_root_admission_summary.json` (2026-09-30) | 离线审查器与跨 Root 准入门禁活跃。跨 Root 事件族准入已通过 Gate 3 证据数量门槛（2 篇独立公告、2 个父事件、8 个正式子标的：`MOONSHOTUSDT` + 7 个 `batch7` 标的）。`stage1_5g_gate3_complete = false`（采集器连续运行稳定性边界仍在 VPS）。下游消费者严格 Fail-Closed 硬阻断（`STOP=stage1_5g_cross_root_future_consumer_not_authorized`）。 | 已被 Stage 1.5H V3 跨 Root 流动性摩擦诊断安全消费；保持 VPS 实时采集。 | 连续运行 30 天无新增 clean/quarantine-valid 样本。 |
| **Stage 1.5H (Cross-Root Liquidity Friction Diagnostic)** | `completed` | `data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/stage1_5h_v3_cross_root_friction_summary.json` (2026-10-01) | 只读诊断模块完成 2 个父事件 / 8 个子标的 P95 滑点摩擦诊断。结论严格为 `evidence_insufficient`，`stage1_5g_gate3_complete = false`。强制 14 项 false 否定授权标志；下游消费 Fail-Closed。 | 等待 VPS 持续采集累积更多独立上线事件样本，或规划后续多交易所微观结构只读研究。 | 出现任何交易信号、执行可行性声明或授权外泄。 |
| **Stage 1.5J-A (历史归档覆盖度盘点)** | `completed` | `data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/summary.json` (2026-10-10) | 365天全量上线公告归档盘点。替换根符合严格空值语义与 Rule 17 `stage1_5j_a_receipt_v2` profile。120 篇父事件完整（280 个完整 USDT 子标的），11 篇父事件证据缺口。严格加载器与闭环审计全通；状态严格为 `coverage_inventory_evidence_gap`；13 项 false 标志；下游强制 Fail-Closed。 | 作为 Stage 1.5J-B 历史 aggTrades 价格反应探索研究输入。 | 出现任何交易信号、执行可行性声明或下游消费越权。 |
| **Stage 1.5J-B (上线锚点价格反应探索性研究)** | `completed` | `data/external_signal_shadow/stage1_5j_b/historical_aggtrades_launch_response/stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z/summary.json` (2026-10-14) | 重放 280 个 ZIP 归档；278 个标的成功捕获上线锚点。多周期价格反应中位数持续为负（5m -40.7 bps, 1h -81.9 bps, 4h -85.3 bps），呈现显著右偏长尾异值依赖。无条件开盘买入在扣除手续费与滑点（50-80 bps）后期望为负。严格加载器、Rule 17 v2 校验器与闭环审计全通。12 项 false 标志；零 Alpha/交易权限。 | 作为 Stage 1.5J-C 路径可行性诊断输入。 | 出现任何交易信号、执行可行性声明或下游消费越权。 |
| **Stage 1.5J-C (上线时间与路径可行性诊断)** | `completed` | `docs/designs/2026-10-23-external-signal-shadow-lab-stage1-5j-c-launch-time-path-feasibility-design_CN.md` (2026-10-24) / Commit `71a44ff` | 评估 71 个标的（18 个 Pre-Market，53 个 Standard）；实测证实首分钟后入场在 15m 内先触及 -100 bps 风险线的概率超 80%~90%，先触及 +200 bps 目标线仅占 ~4%。简单开盘动量追涨/追空策略被确凿证伪。结题封存，关闭无条件开盘动量路线。 | 历史 Route B 建议；当前取舍见关卡 5。 | 满足（首触风险线 > 80%，扣除摩擦后期望持续为负）。 |
| **Stage 1.6A (Futures Delisting Source Schema & Grammar)** | `completed` | `docs/reviews/2026-08-24-external-signal-shadow-lab-stage1-6a-bapi-h2-versioned-body-grammar-replay-delta-completion-audit_CN.md` (2026-08-24) | 验证币安期货下架公告源、BAPI H2 版本化语法及 3 个时间戳锚点。 | Stage 1.6B 下架目录。 | 交割/结算语义不明确或缺失时间戳锚点。 |
| **Stage 1.6B (Delisting Catalog & Event Burst Queue)** | `completed` | `docs/reviews/2026-08-19-external-signal-shadow-lab-stage1-6b-canonical-source-deployment-checklist_CN.md` (2026-08-22) | 规范下架目录、突发队列故障恢复及 Checkpoint 契约已完成验证。 | Stage 1.6E 标的能力审计。 | 突发负载下出现不可恢复的队列丢包。 |
| **Stage 1.6E (Market Data Observer & Capability Audit)** | `completed` | `docs/reviews/2026-09-04-external-signal-shadow-lab-stage1-6e-b-live-semantic-trigger-event-market-data-observer-completion-audit_CN.md` (2026-09-04) | 实时语义触发观察器与历史 1s kline / mark / index 标的能力审计完成。 | Stage 1.6F 匹配对照。 | Kline/mark/index 覆盖率 < 80%。 |
| **Stage 1.6F (Historical Matched Control & Evidence Expansion)** | `completed` | `w2_candidate_run_20260925_001` | 180 个物理数据对象；41 个标的 / 27 个父事件；31 个标的 / 21 个父事件窗口完整。 | 仅限结论收敛闭环 (conclusion closure only) | 校验和不匹配。 |
| **Stage 1.6F-W2-0 (Exploratory Terminal Basis Diagnostic)** | `completed` | `data/external_signal_shadow/stage1_6f/w2_0_exploratory_diagnostics/w2_0_exploratory_20260926T071500Z/stage1_6f_w2_0_bundle_manifest.json` | 29 个标的 / 19 个父事件完成探索性描述；`outcome_seen/exploratory_only` 19-parent 子集在 [-24h, 0h] 未显示常规自然终局收敛；3/19 负向；16/19 正向。 | 当前证据无后续门禁 (`none_from_current_evidence`) | 当前证据下无进一步关卡。 |

---

## 4. 当前活跃实施链 (Current Active Chain)

### 4.1 Stage 1.5 实时催化剂观察链 (Stage 1.5 Live Catalyst Observation Chain)

```text
Stage 1.5D 实时公告采集 (Tmux PID 88580)
  ├── 轮询币安公共 Catalog API + BAPI Article 详情页解析
  └── 处理 202 异步状态的重试调度器 (detail_retry_scheduler_state.json)
        │
        ▼ (输出 events/*.jsonl)
Stage 1.5F 实时盘口观察 (Tmux PID 88770)
  ├── 上线时间闸门 (拦截早于 onboardDate 的事件)
  ├── 锚点不可变水印 v2 保护 (bootstrap_max_seen_detected_at_ms)
  └── 历史数据 Ignore 分流 (pre-bootstrap 历史锚点 -> 终端 Ignore，非 Rejection)
        │
        ▼ (输出 L2 盘口快照及 observer_state.jsonl)
Stage 1.5G 盘口质量离线审查 (Offline reviewer)
  ├── 审计 L2 快照完整度、极性交叉与开盘预热空盘口 gap 延迟
  ├── 标记事件状态为: Clean Pass / Quarantine Pass / Invalid Failure
  └── 跨 Root 事件族准入门禁 (准入 2 个父事件、8 个正式子标的)
        │
        ▼
Stage 1.5H V3 跨 Root 流动性摩擦诊断 (Offline Tool)
  └── 严格只读流动性摩擦诊断 (14 项 false 否定授权标志，trade_signal_allowed = False)
```

### 4.2 Stage 1.6 下架研究与诊断链 (Stage 1.6 Delisting Research & Diagnostic Chain)

```text
Stage 1.6F W1/W2 证据扩展
  -> 180 个物理数据对象
  -> 41 个标的 / 27 个父事件；31 个标的 / 21 个父事件窗口完整
Stage 1.6F-W2-0 探索性诊断
  -> 29 个标的 / 19 个父事件完成探索性描述
  -> outcome_seen/exploratory_only 19-parent 子集在 [-24h, 0h] 未显示常规自然终局收敛
  -> 3/19 负向；16/19 正向
  -> 仅限结论收敛闭环 (conclusion closure only)
```

### 4.3 Stage 1.3 R10 历史信号准入前置校验链 (Stage 1.3 R10 Readmission Preflight Gate)

```text
离线历史 Artifacts 与 Git Commit
  ├── AST 模块导入安全边界 (verify_source_code_integrity: 阻断回测/执行/网络)
  ├── 结构化 Bars 快照 (read_structural_bars: 180天跨度, >=98% 覆盖率, 严禁泄漏价格收益)
  ├── Git 锚定历史 Manifest (read_historical_manifest_from_git: 40位 OID, b122 祖先校验)
  └── 事件账本与 PIT 因果检验 (parse_event_ledger: 候选范围白名单, Bar 索引匹配)
        │
        ▼ (reduce_r10_readmission)
确定性准入归约
  ├── eligible_for_exploratory_expectancy_design (当满足全部结构与因果门槛)
  └── evidence_gap (当输入/证据缺失时, fail-closed 记录证据断层, 绝不捏造数据)
        │
        ▼ (publish_r10_receipt)
原子加锁发布与下游防线
  ├── fcntl.flock 并发排他 + 重命名前碰撞检查 + 目录双重 fsync
  └── load_local_published_r10_receipt (future_consumer_allowed -> 抛出硬 STOP 阻断)
```

---

## 5. 历史已结题与已停止研究 (Historical Completed and Stopped Research)

为保留历史研究价值与负结论证据：

1. **Route C1 现货价格代理 7 天实盘烟雾测试 (Route C1 Price-Only Proxy 7-Day Live Smoke Test)**：
   - 证明文件：`docs/reviews/2026-07-05-route-c1-live-smoke-7d-review.md` (2026-07-05)。
   - 结论：`stopped_no_promotion`。904 / 1536 个事件达到基线/对照匹配（58.85416667% < 70%）；经济优势未建立。这既不是成本调整后 EV 证伪，也不是胜率证伪。
2. **Stage 1.4B-Lite 衍生品拥挤度反转重放 (Stage 1.4B-Lite Crowding-Only Replay)**：
   - 证明文件：`docs/reviews/2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md` (2026-06-18)。
   - 结论：`stopped_crowding_only`。跨 6 天的 21 个事件候选计数为 13 / 0 / 8；500 次基线重抽样试验并非 500 个独立机会，前 5 大正向事件贡献了 89.28914131% 的毛利润。这并不评估亦未证伪完整的衍生品压力复合因子。
3. **Cross-Sectional Factor Lab 阶段 A2 (CMOM 动量因子) (Cross-Sectional Factor Lab Stage A2 (CMOM Factor))**：
   - 证明文件：`docs/reviews/2026-06-10-cross-sectional-factor-lab-stageA2-cmom-diagnostic-review_CN.md` (2026-06-10)。
   - 结论：`retain_closed_for_tested_price_only_specification`。在 30 bps 成本情景下经过 77 次周度调仓，所测试的 30d 和 14d 纯价格动量组合表现为负且出现大幅回撤。这并不证伪所有截面因子。

---

## 6. 当前阻塞项 (Current Blockers)

按优先级整理：

### P0 阻塞项
- **无**（服务器 1.5D 进程 PID 4431 与 1.5F 进程 PID 4470 稳定运行；本地离线测试全通，0 崩溃）。

### P1 阻塞项
* **阻塞项 1 (产品机制流动性摩擦分化)**：
  * **问题描述**：Stage 1.5H N=3 机制分层诊断证实三种产品机制的流动性摩擦显著分化（标准加密货币 17.99 bps vs Pre-IPO 31.58 bps vs 传统股票/ETF 永续 80.02 bps），严禁跨机制池化或统一定价。
  * **事实证据**：`data/external_signal_shadow/stage1_5h/n3_regime_stratified_friction/stage1_5h_n3_regime_stratified_friction_20261003T070500Z/stage1_5h_n3_regime_stratified_friction_summary.json` (`research_classification = "evidence_insufficient"`, `stage1_5g_gate3_complete = false`)。
  * **潜在风险**：若跨机制池化或采用统一定价，将严重低估传统股票/ETF 永续的高额摩擦，引发巨大执行亏损。
  * **解封动作**：维持机制分层隔离；继续保持服务器 1.5D 与 1.5F 连续影子观察以累积长期自然样本；仅在机制分层约束下推进下游只读研究。
  * **停止条件**：严禁授予任何交易或执行权限；下游消费保持 Fail-Closed。

* **阻塞项 2 (历史归档覆盖度证据缺口)**：
  * **问题描述**：Stage 1.5J-A 历史归档盘点证实 365 天窗口内存在 11 篇父事件证据缺口（6 篇详情解析未决，4 篇无 in-scope USDT 子标的，1 篇归档校验缺口 AIAUSDT），不能将历史归档假设为 100% 无损完整。
  * **事实证据**：`data/external_signal_shadow/stage1_5j_a/historical_archive_coverage_inventory/stage1_5j_a_historical_archive_coverage_inventory_20261010T163500Z/summary.json` (`analysis_state = "coverage_inventory_evidence_gap"`)。
  * **潜在风险**：若下游研究无视 11 个父事件缺口并强行外推全集无偏统计，将引入幸存者偏差或数据缺失偏差。
  * **解封动作**：下游微观结构研究仅能严格基于 120 个完整父事件（280 个完整子标的）展开；严禁填补合成数据或伪造缺口标的。
  * **停止条件**：严禁将覆盖度盘点提升为 Alpha 或交易权限；下游消费保持 Fail-Closed。

* **阻塞项 3 (新币上线无条件买入负期望与路径动量证伪)**：
  * **问题描述**：Stage 1.5J-B 实证揭示开盘买入具有持续为负的中位数价格反应（5m -40.7 bps, 1h -81.9 bps, 4h -85.3 bps）且均值严重依赖极端右偏异值；Stage 1.5J-C 进一步对 71 个标的完成 15m 路径可行性诊断，实测证实首分钟后入场在 15m 内先触及 -100 bps 风险线的概率超 80%~90%，先触及 +200 bps 目标线仅占 ~4%。开盘追涨动量策略期望持续为负。
  * **事实证据**：Stage 1.5J-B 生产回执与 Stage 1.5J-C 诊断结果（Commit `71a44ff`）。
  * **潜在风险**：在缺乏前置微观结构优势下盲目开盘追单，将面临极高概率的开盘套牢与滑点损耗。
  * **解封动作**：保持已关闭的无条件开盘动量规格封存。10-23 决策表曾建议下一步核查 Route B；当前候选取舍见关卡 5 的讨论记录，不自动执行 Route B。
  * **停止条件**：开盘追涨路线永久停机；下游消费保持 Fail-Closed。

### P2 阻塞项
* **阻塞项 4 (期货下架 VPS 实时源观察部署授权)**：
  * **问题描述**：Stage 1.6D 运维 Runbook 就绪但未获生产环境部署授权。
  * **事实证据**：`docs/ops/2026-08-25-external-signal-shadow-lab-stage1-6d-vps-live-source-observation-runbook_CN.md` (`deployment_status: 1_6D_not_deployed`)。
  * **潜在风险**：服务器无法实时采集期货下架事件与盘口响应。
  * **解封动作**：如需推进 1.6D 部署，须先完成目标环境 preflight transcript 验证并获得用户显式部署授权。
  * **停止条件**：用户显式授权或维持未部署状态。

### P3 阻塞项
* **阻塞项 5 (Stage 1.5G 实时盘口深度样本累积)**：
  * **问题描述**：虽然 Gate 3 样本数量门槛已达成（3 篇公告、3 个事件、9 个标的），但近期捕获的样本多为 TradFi 批次永续合约；仍需持续积累加密货币标准永续（`crypto_standard_perpetual`）的新上线样本。
  * **事实证据**：`20261029T154429Z` 审查回执与 VPS 连续运行心跳。
  * **解封动作**：保持 VPS 端 1.5D（PID 4431）与 1.5F（PID 4470）后台稳定运行以累积自然加密货币样本。

---

## 7. 下一阶段关卡校验门槛 (Next Gates)

### 关卡 3：Stage 1.5G 事件族证据充分性校验
* **前置依赖**：Stage 1.5D 和 1.5F 持续稳定运行。
* **所需证据**：累积至少 3 个独立上线标的的 `stage1_5g_live_depth_evidence_review_summary.json`，并通过分层准入生成 `stage1_5g_n3_regime_stratified_admission_summary.json`。
* **当前状态**：**已通过（样本数量门槛已于 2026-10-02 达成）**。3 篇独立公告、3 个父事件、9 个子标的已通过生产准入回执 `stage1_5g_n3_regime_stratified_admission_20261002T110403Z` 验证，分属 3 种产品机制。
* **持续要求**：服务器后台守护进程（PID 4431 / 4470）维持挂机采集。
* **安全边界**：观察模式 (`trade_signal_allowed = False`)。

### 关卡 4：Stage 1.5J 历史归档盘点与开盘路径可行性关卡
* **前置依赖**：365 天历史归档盘点（1.5J-A）与 aggTrades 价格反应（1.5J-B）。
* **所需证据**：Rule 17 严格校验收据、流式 ZIP 归约及 15m 路径可行性评估（1.5J-C）。
* **当前状态**：**已结题 / 已证伪（2026-10-24 结项）**。
  * 1.5J-A 替换根生成并通过闭环审计（Commit `d15ca4e`，120 个完整父事件 / 280 个完整子标的）。
  * 1.5J-B 生产回执确立无条件买入负期望（Commit `981780f`）。
  * 1.5J-C 路径可行性完成 71 个标的诊断（Commit `71a44ff`），证实多空双向超 80%~90% 先击穿 -100 bps 止损线，开盘路径动量策略证伪并关闭。
* **安全边界**：仅限研究；零交易/执行权限。

### 关卡 5：后续研究准备度候选（2026-11-22 讨论）
* **状态**：仅记录讨论建议；旧 Route B 单线 `ACTIVE` 标签不等于当前选题或执行授权。本节不报告任何新预审或收益实验已经完成。
* **建议先问 R10**：原 manifest、bars 和事件账本能否满足既有[再准入契约](designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md)？负中位数不证明负均值，但旧事件数也不证明独立性。找不到原件则保留 `EVIDENCE_GAP`，不为翻案重建历史数据集。
* **随后比较，不并行开发**：以同口径的完整取证/研究成本、结果决策价值和独立验证可行性，比较 Route B 与衍生品截面候选；最多选择一个实验，也允许全部暂缓。预审通过不自动授权 Design、实施或运行。
* **Route B 仍是事件研究候选**：新永续公告对同所既有现货，在真实获知时延后是否仍有持续反应。[10-23 决策表](reviews/2026-10-23-next-research-readiness-decision-table_CN.md)的最多 6 人时是来源/资格核对建议，不自动续期。价格可观察、现货可买入、可做空分别记录；做空未验证只阻断对应方向的可执行声明，不默认扩建跨所管道。
* **衍生品截面是新候选，不是重开 CMOM**：先评估历史时点币池、资金费/OI/Mark/Index 共同覆盖、信息可得时间与换手/资金费成本。尚未冻结币数、四因子评分、行情分组或多空组合；更多行不等于更多独立样本，金额中性不等于风险中性。不授权面板采集或回测。
* **停止/暂缓条件**：身份、时间或可承受的验证路径缺失，可以停止投入，不冒称科学证伪；H1 S1、D2 和已关闭的纯价格 CMOM 规格均不自动重开。
* **安全边界**：本节仅记录讨论。输入读取、下载、代码、拟合及 runtime 动作仍须适用的单独授权；不授予 commit/push、部署、paper/live 或 execution 权限。

---

## 8. 决策日志记录 (Decision Log)

* **2026-05-23**：旧 carry/MR 期限趋平且频繁超时，决策封存，转向 `crypto-alpha-lab` 新架构。建立 5k-50k USDT 资金规模假设，原子化执行层原样迁移并冻结。
* **2026-06-10**：77 次周度调仓在 30 bps 成本情景下显示负表现与大幅回撤后，保持已测试的 30d/14d 纯价格动量规格关闭；非价格因子不在本次结题范围内且未重新开放。
* **2026-06-18**：停止 Stage 1.4B-Lite 仅拥挤度 (crowding-only) 分支：跨 6 天 21 个事件，候选计数为 13 / 0 / 8，且 500 次试验为基线重抽样而非独立机会。证据稀疏且集中；无完整衍生品压力结论或 Alpha 声明。
* **2026-06-24**：批准 Stage 1.5D 实时公告采集器设计，完成 Stage 1.5C 价格覆盖扩展审计。
* **2026-06-26**：批准 Stage 1.5F 实时盘口观察器设计，服务器上部署实时 L2 深度快照采集。
* **2026-07-05**：在 904 / 1536 个基线/对照匹配事件（58.85416667% < 70%）后停止 Route C1 纯价格代理推广；其经济优势未建立。这并非净 EV 或胜率证伪。
* **2026-07-12**：批准 Stage 1.5H 静态代理只读报告生成器，确立严格只读治理契约。
* **2026-07-19**：发布 Master Assessment (`2026-07-19-event_source_master_assessment.md`)。批准 Stage 1.6A (期货下架) 作为最高优先级发现路线，Stage 1.6R (安全事故) 作为 Risk-Veto 辅助路线。
* **2026-07-24**：实施并验证 Stage 1.5F 历史锚点 Rejection Hygiene 热装补丁（水印 Schema v2、终端 Ignore 分流以防污染 `events_rejected`）。
* **2026-07-26**：验证服务器 1.5D/1.5F 影子运行状态；完成项目当前状态报告（`current-project-state_CN.md`）与统一文档事实索引（`current-document-index_CN.md`）。
* **2026-08-10**：批准 Stage 1.5D/1.5F Git Ancestry Attestation 设计并完成实施计划。Producer 发出版本 2 正式调度变更事件；Consumer 兼容 `[1, 2]`；Producer 配置维持默认禁用 (`EXTERNAL_SIGNAL_STAGE1_5D_SCHEDULE_REVISION_PRODUCER_ENABLED = False`)。
* **2026-09-24**：全实验室采纳 L2 Alpha 研究方法论：Alpha 评估依据独立机会下经过预注册的成本后数学期望、稳健性、资金容量与可生存尾部风险进行；胜率/单笔确定性不再作为通用通过/失败门禁。历史证伪路线除非经过单独重新审计，否则维持关闭。
* **2026-09-25**：完成 Stage 1.6F-W2 证据扩展 (`w2_candidate_run_20260925_001`)：180 个物理数据对象；41 个标的 / 27 个父事件；31 个标的 / 21 个父事件窗口完整。
* **2026-09-26**：完成 Stage 1.6F-W2-0 终局基差探索性诊断 (`w2_0_exploratory_20260926T071500Z`)：29 个标的 / 19 个父事件完成探索性描述；`outcome_seen/exploratory_only` 19-parent 子集在 [-24h, 0h] 未显示常规自然终局收敛；3/19 负向；16/19 正向。
* **2026-09-29**：批准 Stage 1.3 R10 历史信号准入前置校验设计（`docs/designs/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-design_CN.md`，SHA-256 `1b5088316f4f7dd28424ae37702f7b78d6c5e5b4fb3f873e73282f6137619446`）与实施计划（`docs/plans/2026-09-29-external-signal-shadow-lab-stage1-3-r10-readmission-preflight-implementation-plan_CN.md`，SHA-256 `7e79731b03fd7db76ae1cc2e75c7de4c1f461d9e057ef8532f6c5f38bf3f5e72`）。
* **2026-09-30**：完成 Stage 1.3 R10 离线准入校验模块（`src/research/external_signal_shadow/stage1_3_r10_readmission.py`）、CLI 入口（`scripts/review_external_signal_shadow_stage1_3_r10_readmission.py`）及 69 项单元/集成/变异测试。完成 2 轮审计闭环整改并解决 6 项发现（嵌套模式严格校验、CWD 路径独立性、fsync 顺序、flock 碰撞互斥、软链接顺序、规范测试夹具）。独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。代码及文档已固化提交为 `8c6f3a0`。
* **2026-09-30**：批准 Stage 1.5G 跨 Root 事件族准入设计（`docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-design_CN.md`，SHA-256 `51a25377537dade47c7a234f93802aa445db75348f7e10b4e9c354888d4cefc7`）与实施计划（`docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5g-cross-root-event-family-admission-implementation-plan_CN.md`，SHA-256 `8bb2a6ff906d54e209d8bca6c0885211c101664b87af65e2bee0b17483369c73`）。
* **2026-09-30**：完成 Stage 1.5G 跨 Root 事件族准入模块（`src/research/external_signal_shadow/stage1_5g_cross_root_event_family_admission.py`）、CLI 入口（`scripts/external_signal_shadow/run_stage1_5g_cross_root_event_family_admission.py`）及 102 项自动化测试。完成审计闭环整改并解决 P0-1（授权数据包严格校验）与 P0-2（独立重新准入与子标的投影身份校验）。独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。成功生成首份生产准入回执 `data/external_signal_shadow/stage1_5g/event_family_admissions/stage1_5g_cross_root_admission_20260930T104859Z/`，准入 2 篇独立公告、2 个父事件、8 个正式子标的及 13 项 false 治理安全标志；下游消费门禁生效 Fail-Closed（`STOP=stage1_5g_cross_root_future_consumer_not_authorized`）。
* **2026-10-01**：批准 Stage 1.5H V3 跨 Root 流动性摩擦诊断设计（`docs/designs/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-design_CN.md`，SHA-256 `416b394bf809e1dcc159f9d39ecd175b57962022434d09478f5e0d97fa5a9276`）与实施计划（`docs/plans/2026-09-30-external-signal-shadow-lab-stage1-5h-v3-cross-root-liquidity-friction-diagnostic-implementation-plan_CN.md`，SHA-256 `7a1e8a5a2b0f803677bb9342d5167b8a2ec8d9458dc3c7cf8abf543c4ec53ceb`）。完成核心模块（`src/research/external_signal_shadow/stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`）、CLI 入口（`scripts/external_signal_shadow/run_stage1_5h_v3_cross_root_liquidity_friction_diagnostic.py`）及 26 项自动化测试。完成 3 轮审计闭环整改并解决全部 4 项 P0 发现（不可变授权文本、阴影模块预加载防御、Manifest byte_count 校验、全线祖先目录软链接穿透防御）。独立 Completion Audit 评定为 `COMPLETE`（0 项 OPEN finding）。成功生成生产诊断回执 `data/external_signal_shadow/stage1_5h/v3_cross_root_friction/stage1_5h_v3_cross_root_friction_20261001T120000Z/`；研究结论严格为 `evidence_insufficient`，`stage1_5g_gate3_complete = false`；下游消费门禁生效 Fail-Closed；零实盘/模拟/执行/Alpha 权限。
* **2026-10-07**：完成 Stage 1.5J-A 归档覆盖度盘点与生产网络扫描，生成 744 MB 生产回执并完成收据闭环审计。365 天窗口内 335 篇公告，120 篇父事件完整（280 个完整 USDT 子标的），11 篇父事件证据缺口；状态定级为 `coverage_inventory_evidence_gap`。
* **2026-10-14**：完成 Stage 1.5J-B 生产回执生成（`stage1_5j_b_historical_aggtrades_launch_response_20261014T044500Z`），完整重放 280 个归档包。实测证实无条件开盘买入具有持续为负的中位数价格反应（5m -40.7 bps, 1h -81.9 bps, 4h -85.3 bps）与极强的右偏异值依赖，扣除手续费与滑点后期望为负。
* **2026-10-24**：完成 Stage 1.5J-C 新合约上线时间与路径可行性诊断核心模块实现（Commit `71a44ff`，37 项测试全通）。对 71 个标的在 60s 观察 + 3s 延迟入场、15m 终点协议下完成路径回放。实测证实多空双向先触及 -100 bps 风险线的概率超 80%~90%，先触及 +200 bps 目标线仅占 ~4%。开盘路径动量追涨/追空策略被确凿证伪，路线正式结题并关闭。
* **2026-10-29**：完成项目治理精简计划（Commit `ec67c52`），确立 L1 为唯一工程规则权威，精简工作流与 Rule 17 验证分层。VPS 端重启 1.5D（PID 4431）与 1.5F（PID 4470）守护进程，完成最新 TradFi 批次深度审查（`20261029T154429Z`）。

* **2026-11-21**：H1 S1 固定候选完成一次探索，评价 MSE 恶化约 5.16%，停止本轮开发；广义 H1 仍为证据不足，D2 继续暂停。[复盘](reviews/2026-11-21-h1-research-retrospective-and-lessons_CN.md)保留发展过程及未证实归因，不修改历史批准文件或规则。
* **2026-11-22（讨论记录，非执行批准）**：建议先核清 R10 原件可得性，再按完整成本与决策价值比较 Route B 和衍生品截面候选，最多选一条进入实验；没有自动策略重开、运行或新数据采集权限。
* **2026-11-27（Stage 1.3 固定五币量价系列收口）**：将 `2026-11-23`～`2026-11-26` 三轮经独立审计的离线诊断代码、测试与原始 Design/Plan 归档为 Commit `9df7507`（零实盘/模拟/执行权限，`RISK_LIVE_TRADING_ENABLED=False`）：（1）固定五币单指标均值诊断（`volume_spike_1h` `n=787`、`mu=16.14 bps`；`relative_strength_vs_btc` `n=964`、`mu=4.08 bps`；均 `inconclusive_or_concentrated`）；（2）固定 `Q=964` 放量条件增量（`J=155`、`mu=43.05 bps`、`delta=55.50 bps`，23 块 CI 跨零；剔除 `block_id=9` 后降至 `11.97 / 10.71 bps`，后半段降至 `1.62 / -1.70 bps`；`inconclusive_or_concentrated`）；（3）跨币放量广度 `G` 与 `block_id=9`（62 行）归因（受预热起点与周日块尾 `block_boundary_censored` 影响，已知 `151` / 未知 `4`，保留全部 155 行并将四级收益表置 `null`；特殊周时间线暴露 `G=3` 回撤段深尾损 `MAE < -1000 bps` 及 DOGE 对照阶段错配；`breadth_not_estimable / stop_due_to_evidence`）。正式停止该 15m 现货量价分支继续投入（`evidence_insufficient`，不冒称广义科学证伪），详见 [2026-11-27 复盘与收口](reviews/2026-11-27-stage1-3-volume-price-series-retrospective-and-closure_CN.md)。

---

## 9. 已替代历史文档清单 (Superseded Documents)

查看所有因热装补丁升级、证伪或架构转向而被后续设计/计划替代的历史文档清单与索引，请访问：

👉 **[docs/project-status/current-document-index_CN.md](project-status/current-document-index_CN.md)**

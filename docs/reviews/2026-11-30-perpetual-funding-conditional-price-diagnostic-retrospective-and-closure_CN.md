# 普通永续资金费条件价格信息诊断复盘与收口（2026-11-28 至 2026-11-29）

日期：2026-11-30（Asia/Shanghai）。性质：`retrospective / branch_stopped / no_alpha_claim`。

本文基于 `2026-11-28` 数据准备度预检（Preflight，含 Run 2 离线勘误与资源对账版 `report_CN_v2.md`）以及 `2026-11-28` 至 `2026-11-29` 普通永续已结算资金费条件价格信息探索性诊断（Tasks 1–3 与 Task 4 均通过独立审计 `complete`，0 个未闭环 P0/P1/P2）整理，用于封存当前固定 6 币 / 1 年 / 24h 线性条件诊断分支。本文不修改任何已批准的 Design、Implementation Plan、Brief Plan、代码、测试、规则或仓外原始证据，也不授予任何联网、重跑、`commit`/`push`、部署、SSH、生产 runtime、Producer、paper 或 live 权限（`RISK_LIVE_TRADING_ENABLED = False`）。

---

## 1. 两阶段探索总览与核心实测事实

本轮按 `L2 §14.1` 先做轻量数据准备度预检，再在明确受限的 6 币便捷队列上完成一次性只读有界条件价格信息诊断：

| 阶段与主题 | 固定样本与核心实测值（均经原件核对） | 独立复核与路由结论 |
| --- | --- | --- |
| **阶段 1（11-28）**<br>普通永续资金费数据准备度预检（Preflight） | 3 个锁定技术探针（`BTCUSDT`、`0GUSDT`、`1000WHYUSDT`）共 6 个单元在 `data.binance.vision`（`1h` K 线 ZIP + `.CHECKSUM`）与 `fapi/v1/fundingRate` 上 **6/6 返回 `HTTP 200`**，CHECKSUM 全匹配，0 错行/0 重复/0 缺口；<br>结构性实测：`519` 个当前 `TRADING` 普通 USDT-M 加密永续中 **`417/519 ≈ 80.3%` 为非 8h**（`412` 个 4h、`5` 个 1h，仅 `102` 个 8h），且 `0GUSDT` 在 `2025-11` 实测为 `1h`（720 条）、`2026-10` 变为 `4h`（186 条），反证当前 `fundingInfo` 不可回填历史间隔；`exchangeInfo` 遗漏已退市标的 `BDXNUSDT`，S3 顶层目录在 `1,000` 处截断，CMS 161 前两页缺失 `2025-11-01..2026-02-04`；<br>`report_CN_v2.md` 勘误了 Run 1 `HTTP 451` 后仍发出 8 次请求的事实，并保留两项待核对记录（两轮累计 4 次目录响应与“至多 2 个列表响应”口径；外部 4.00 人时预检预算余额未核实） | 路由：`bounded_diagnostic_only`；不默认批准 `16–30` 人时全市场补史 |
| **阶段 2（11-28～11-29）**<br>6 币 1 年 24h 条件价格信息诊断（Tasks 1–4） | 固定 6 币便捷队列 `BTCUSDT / ETHUSDT / SOLUSDT / XRPUSDT / DOGEUSDT / ADAUSDT`（`convenience_cohort / selection_exposed`），UTC `[2025-11-01, 2026-11-01)`（365 日 / 53 个 UTC 自然周 / `2,190` 行）；`84/84` K 线 ZIP（`52,848` 根 1h K 线）与 `84/84` 资金费窗口（`6,594` 条 `Regular` 记录）校验全通；主样本、路径集、现金流集均为 **`2,190 / 2,190`（100% 覆盖，0 缺口）**；<br>TWFE 主回归（控制币种与日期双固定效应及 24h/168h 收益与已实现波动率；M0 秩 `3`、M1 秩 `4`）：**`beta_F = +2.4995 bps`**（精确 `2.499466060139603`，独立显式 dummy 复算 `2.499466060139696`），**方向与预注册负向假设相反**；残差化 `F` IQR = `1.2981 bps`，条件幅度（`IQR × beta_F`）= `+3.2445 bps`；<br>周簇 Bootstrap（`B = 10,000`、`K = 53`、`PCG64(20261128)`、`V = 10,000`、退化 `0`）：名义 95% 区间 **`[-4.6568, +9.0091] bps`**（显著跨零；`n_minus = 2,369` [23.69%]、`n_zero = 0`、`n_plus = 7,631` [76.31%]；独立复算最大差 `3.38e-14`）；<br>全部 61 项稳定性检验可估计：前半段（181 日）`beta_F = -0.0413 bps`、后半段（184 日）`beta_F = +6.7052 bps`；留一币 6/6 全正（`+1.2716 .. +3.4269 bps`）；留一周 53/53 全正（`+1.0188 .. +4.3230 bps`，0 项为负）；<br>分离分布（`N = 2,190`）：`y_price_bps` 均值 `-14.16` / 中位 `-17.85` / P05 `-494.52` / P95 `+538.28` / min `-1836.91` / max `+1983.06`；`mae_bps` 均值 `-260.68` / 中位 `-195.90` / P05 `-705.58` / 最差 `-2661.94`；`mfe_bps` 均值 `+241.18` / max `+2674.50`；`c_funding_bps` 均值 `+0.51` / 中位 `+0.78` / P05 `-2.61` / P95 `+2.96` / min `-16.93` / max `+3.30`；`price - funding` 均值 `-14.67 bps` | Tasks 1–3 与 Task 4 均独立审计 **`complete`**（0 P0/P1/P2）；<br>研究路由：`no_robust_negative_conditional_association_observed` / `not_supported_in_fixed_candidate` / **`stop_fixed_candidate`** / `evidence_insufficient` |

> **事实与边界区分**：本次独立审计 `complete` 仅证明“代码实现、单次受限取数、统计复算与证据完整性无误”，**不代表 Alpha 验证通过**。研究结论严格限定为当前固定 6 币 / 1 年 / 24h 线性候选不值得继续投入，而非对广义资金费机制的全面科学证伪。

---

## 2. 分维度归因与收口决策

按 `AGENTS.md` 文档规范分离以下五类维度，并区分已证实事实、假设边界与开放项：

- **`data failure`（数据可得性与历史币池边界）**：
  - **固定 6 币窗口内零数据缺口**：Task 4 全部 `84/84` ZIP 与 `84/84` 资金费窗口通过完整校验，2,190 行主样本、路径与现金流覆盖率 100%，不存在因本轮样本缺失导致的不可估计。
  - **全市场历史无幸存者偏差币池仍不可轻量重建（Preflight 实证）**：`exchangeInfo` 会静默移除部分已退市合约（如 `BDXNUSDT`），S3 顶层目录在 `1,000` 个前缀截断，CMS 161 前两页缺少 `2025-11-01..2026-02-04`，且 `binance-public-data` 官方 `README.md` 声明历史归档可能事后修订（非不可变 PIT）。
- **`density failure`（队列代表性、有效独立周数与暴露边界）**：
  - 6 个头部主流币属于 `convenience_cohort / selection_exposed`，且 `blind_validation_period_available = false`（过去 12 个月已在 2026-05 Extreme Funding、2026-06 Stage 1.4B-Lite、2026-11 Launch OI/Basis 及 Stage 1.3 五币现货研究中交叉暴露，其余窗口属 `exposure_unknown`）。
  - 虽有 `2,190` 合约日行，但横截面同日高度相关，近似聚类单位仅 `K = 53` 个自然周（相邻周仍可能存在状态延续），统计把握度有限，体现为周簇 Bootstrap 95% 区间宽达 `13.67 bps`（`[-4.6568, +9.0091]`）。
- **`structure failure`（方向反转、区间跨零与前后半年不稳定）**：
  - 预注册经济假设为“控制基础价量后，较高已结算资金费与未来 24h 相对价格收益呈负向条件关联（拥挤多头回撤）”，实测主系数 **`beta_F = +2.4995 bps` 方向相反**，且 95% 区间显著跨零。
  - 前后半年存在明显结构断层（前半段 `-0.0413 bps` 近零，后半段 `+6.7052 bps` 转正），无法证明存在跨时段稳定的条件价格信号；同时 `+3.2445 bps` 的 IQR 条件幅度淹没在 24h 价格波动（P05/P95 `-494.52 / +538.28 bps`）之中。
- **`execution/cost failure`（未测成本边界与路径尾险不对称）**：
  - `execution_feasibility = not_evaluated`；全部 6 类未测成本（`actual_account_fees`、`bid_ask_spread`、`slippage`、`market_impact`、`capacity`、`margin_and_adl_liquidation_risk`）均显式列明且未填零。
  - 1h K 线收盘价与 `markPrice` 均非可执行成交价；分离分布显示 24h 路径逆向回撤极大（`mae_bps` 中位 `-195.90 bps`、P05 `-705.58 bps`、最差 `-2661.94 bps`），而同期 24h 资金费现金流 `c_funding_bps` 极薄（均值 `+0.51 bps`、P05/P95 `-2.61 / +2.96 bps`），与方向性价格风险相差两个数量级。
- **`confirmed next action`（确认的下一步动作与未决事项）**：
  1. **正式停止本固定 6 币 / 1 年 / 24h 线性普通永续资金费条件价格信息候选分支**，状态标记为 `stopped`（`resource_decision = stop_fixed_candidate`，`alpha_research_status = evidence_insufficient`，不宣称广义科学证伪）。
  2. **禁止事后翻转方向或扩窗寻优**：不得因为主系数为正（`+2.4995 bps`）就在同一已暴露 1 年样本上反手立项“高资金费做多动量”，也不得微调持有期、控制变量、币池或回填全市场退市补史平台。
  3. 后续如考虑任何新研究方向，须先通过 [L2 §14.1](../../.agent/rules/L2_Alpha_Research_Methodology.md#141-lightweight-research-direction-screening) 四问轻量初筛，再决定是否另起独立 Design。
  4. **待用户决策的仓库治理事项（开放项）**：本轮新增的 7 个仓内文件（3 份方案/设计文档 + 4 份代码/测试）与本次收口文档均保留在工作区未提交；是否执行 `git commit` 及预检阶段两项遗留口径说明（4 次目录响应口径、外部预检 4.00 人时口径）的归档方式，交由用户显式决定。

---

## 3. 对后续研究的可复用经验

1. **永续结算间隔必须从实测 `fundingTime` 反推，严禁静态假设 `8h` 或用当前 `fundingInfo` 回填**：当前 `TRADING` 普通 USDT-M 加密永续中 `80.3%` 已为非 8h 结算，`0GUSDT` 实证历史结算频率会随时间切换（`1h → 4h`），且 `fundingTime` 存在 `0..16 ms` 整点正向偏移并含 `rateType` 字段。未来任何永续研究必须逐窗口校验实测间隔、整点偏移与 `rateType`，并留出因果安全缓冲避免未来泄漏。
2. **价格增量、路径尾险与资金费现金流必须分离记账**：在 6 大主流币 24h 维度上，单日资金费现金流（约 `0.5–3 bps`）比价格单日涨跌与 MAE（数百至数千 bps）小两个数量级；把两者混成一个“总收益”极易掩盖主导驱动源与真实尾部风险。
3. **先做小预算预检 + 有界诊断，能低成本挡住重资产基建投入**：本轮两阶段合计在严格硬预算内跑通（Task 4 实耗 HTTP `256/400`、ZIP `84/84`、目录列表 `0/0`、响应体 `4,758,675 B`、解压 `12,659,476 B`，累计投入约 `2.55 / 8.00` 人时），在未花 `16–30` 人时（未批准估算）搭建全市场退市补史平台前就完成了固定候选的明确停手判断。

---

## 4. 仓内文件与仓外证据定位

- **仓内待归档文档、代码与测试（当前位于工作区 `untracked`，尚未 `commit`；基于基线 Commit `1ccde53`）**：
  - 预检 Brief Plan：[2026-11-28-perpetual-funding-data-readiness-preflight-brief-plan_CN.md](../plans/2026-11-28-perpetual-funding-data-readiness-preflight-brief-plan_CN.md)（SHA-256 `9deb88cd2116803b97fb767f2d04d5bd31e417f919c75f9a7c9c14f97d25637f`）
  - 诊断 Design：[2026-11-28-perpetual-funding-conditional-price-information-exploratory-design_CN.md](../designs/2026-11-28-perpetual-funding-conditional-price-information-exploratory-design_CN.md)（SHA-256 `1c3d596ad28cbc81e496aefeb453789ee438ca9bccfee94c9d216f6f813cf920`）
  - 诊断 Implementation Plan：[2026-11-28-perpetual-funding-conditional-price-information-implementation-plan_CN.md](../plans/2026-11-28-perpetual-funding-conditional-price-information-implementation-plan_CN.md)（SHA-256 `00b2f3c588279cf21ae1f6618dda853246320d21d0f7c95b4967735675cc5f97`）
  - 诊断核心模块：[perpetual_funding_conditional_price_diagnostic.py](../../src/research/perpetual_funding_conditional_price_diagnostic.py)（SHA-256 `5939d8295a3a361623b0dec13fe5a1285a889c7edb693ced1206010280a2b8e9`）
  - 诊断 CLI：[run_perpetual_funding_conditional_price_diagnostic.py](../../scripts/run_perpetual_funding_conditional_price_diagnostic.py)（SHA-256 `ba73e943f2e5e93d46df731d454b358976396fc40848b1555ce3d56892496776`）
  - 核心测试：[test_perpetual_funding_conditional_price_diagnostic.py](../../tests/research/test_perpetual_funding_conditional_price_diagnostic.py)（SHA-256 `2ece0334cd3682815ee0868d68f827f7b7e757474681e8c089b446d2070f4d83`）
  - CLI 测试：[test_run_perpetual_funding_conditional_price_diagnostic.py](../../tests/scripts/test_run_perpetual_funding_conditional_price_diagnostic.py)（SHA-256 `9ac2bb64e4d2a546a3f94a9296bf90ec8730beecab17981f316d038424f18d7c`）
- **仓外只读运行产物（不提交进 Git，仅供来源定位，不授予重新运行或下游自动消费权限）**：

| 阶段 / 运行 | 仓外证据根目录 | 核心文件与 SHA-256 |
| --- | --- | --- |
| 预检 Run 1（`451` 受阻留痕） | `/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-data-readiness/20261128T015317Z` | 原始台账 `logs/http_ledger.jsonl`（10 次 HTTP：`8×200`、`2×451`）原样保留 |
| 预检 Run 2（离线勘误 v2） | `/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-data-readiness/20261128T021834Z` | `report_CN_v2.md`：`39dad7d1420ac75623d8cc6b798d93aa4937058474ef5c6a4dbcf030701462e4` |
| 诊断 Task 4（唯一绑定运行） | `/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-conditional-price/20261129T021720Z` | `summary.json`：`967f63a3c54e4074a608cf67994da1830d099f5d5ec8efb8182bb86775502183`<br>`report_CN.md`：`14c0d1dc3e81c0536d9e82a8138300c18fd5dd02e61f50655cd75ae5d5faa7f1`<br>`SHA256SUMS`（267 项全通）：`f2fcfc5ece4de1cbf46b16907ca2a5a898bbc329b3e854acabc9a9745e29c381`<br>绑定 `source_binding_v2.json`：`d36eed478ca7171dc4a74d7a6a988a24d4f4056a34ef0f475d32d411846e86b9` |

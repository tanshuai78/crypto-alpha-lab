# ETH 双币低买（R1–R1.3）与期权报价准备度（O0）阶段复盘与收口

- **日期**：2026-12-12
- **状态**：`milestone_archived_pending_commit`（R1 v2、R1.1、R1.2、R1.3 Gate A `N`、R1.3 Gate B `B` 均已完成 Model B 独立审计 `complete`；O0 已完成并封存；**本收口不包含 Q1、R2/R3、交易或部署授权**）
- **声明上限**：`historical_multi_regime_descriptive_diagnostic / hypothetical_reward_only / option_data_readiness_partially_ready / no_alpha_claim / no_execution_authority`
- **安全边界**：`RISK_LIVE_TRADING_ENABLED = False`、`RiskLimits().live_trading_enabled = False`、`trade_signal_allowed = False`、`paper_trading_allowed = False`、`live_trading_allowed = False`、`next_stage_auto_authorized = False`

---

## 1. 本阶段核心决策与总判定

1. **停止继续围绕滞后价格均线（`SMA20 AND R7`）开发双币低买趋势否决 / 择时模型**：R1.3 Gate B（`20261210T150000Z`，Model B 独立 Completion Audit 已确认 `complete`）在预冻结主配对（`08:15 UTC / −2% / 0.50% / cap=2 / touch`）上的继续条件总判定为 **`evidence_insufficient`**（`P2_2023_2024`、`P3_2025_20260615` 及奖励/成交代理两项单因素核查 4/4 未通过）。不在已覆盖的 7 年 ETH 现货历史数据上调参寻优或挑选其他配对过关。
2. **确认 7 年官方 ETH 15m 现货已验归档底座与两类窗口口径**：R1.3 Gate A（`N=20261210T100000Z`，`complete / complete / admitted`）原地核验并封存 104 对 / 208 个官方文件（UTC `[2020-01-01, 2026-11-23)`，`241,728` 格点），作为只读仓外证据资产保留。
3. **期权报价数据源准备度（O0）定性为 `partially_ready`**：Deribit 实时公开报价（`www.deribit.com`）已验证 `ready`；Binance Options（`eapi.binance.com` + `data.binance.vision`）在本机环境 `blocked`（`HTTP 451` / `404`）；两家均**无法免费追溯真实历史 Bid/Ask 与盘口深度**。
4. **下一阶段研究聚焦**（均需用户另行明确授权，不自动启动）：转向 **Q0/Q1 真实双币报价与期权市场定价对照**（检验真实 APR 相对历史打平线与 Deribit 可成交 `best_bid` 是溢价还是折价），以及后续基于真实报价与长尾滞留数据的 **R2 深套库存处置**（而非开仓前均线猜涨跌）。

---

## 2. 阶段成果与绑定身份（Facts — 全部经工作区及仓外原件 SHA-256 核验）

所有重型行情归档、逐笔账本、临时脚本与实测报告均保留于仓外证据根 `EVIDENCE=/Users/tanshuai/crypto-alpha-lab-evidence/`，不拷入 Git 仓库。

| 阶段 | 仓内批准方案（SHA-256） | 仓外封存根与 `SHA256SUMS` 自身 SHA-256 | 审计状态与核心实测事实 |
|---|---|---|---|
| **R1** 交割后恢复机会 | [R1 Brief Plan](../plans/2026-12-06-eth-post-assignment-recovery-opportunity-inventory-risk-brief-plan_CN.md) (`fd11f473...48262`) | `2026-12-06-eth-r1-post-assignment-recovery/20261206T045958Z_remediation_v2/` (`dc8f3f01...dac1b`) | `complete`。161 天（`2026-06-15..11-23`）`08:15/−2%/24h` 确定交割 `24/160`，触价 `17/24`，156 笔明确终值均值 `0.9977187919`；区分触价、清仓与足额回本。 |
| **R1.1** 资金循环与库存压力 | [R1.1 Brief Plan](../plans/2026-12-08-eth-r1-1-capital-recycling-inventory-pressure-brief-plan_CN.md) (`6a5b6d70...f4970`) | `2026-12-07-eth-r1-1-capital-cycling-inventory-stress/20261208T033119Z/` (`7dac1161...07ffd`) | `complete`。48 情景：固定 `0.50%` 24/24 低于 `10,000`，`0.88%` 24/24 高于；期末滞留库存浮亏是核心拖累。 |
| **R1.2** 申购时机与日内波动率 | [R1.2 Brief Plan](../plans/2026-12-08-eth-r1-2-subscription-timing-intraday-volatility-brief-plan_CN.md) (`a886c67e...b3b8d9`) | `2026-12-08-eth-r1-2-subscription-timing-intraday-volatility/20261208T090916Z/` (`07d062ab...9ba08`) | `complete`（已补齐归档说明）。12 格点（1,932 键）：晚时钟降低价格波动与交割率，但库存改善删周不稳；`15:30/−3%` 共同 24h `159` 日点库存 `4/159`。 |
| **O0** 期权报价数据准备度 | 单次授权（无独立仓内 Plan） | `2026-12-09-eth-option-quote-readiness/20261209T082302Z/` (`20b6f2da...083d2b`) | 已封存（30/30 请求、0 USD）。总评 `partially_ready`：Binance Options `blocked`（451/404）；Deribit 实时 `ready`（23 项字段+5 档深度齐全，`$20` 行权距），历史 Bid/Ask 不可免费追溯。 |
| **R1.3 Gate A** 7 年归档获取与结构普查 | [Brief Plan](../plans/2026-12-09-eth-r1-3-multi-regime-trend-veto-brief-plan_CN.md) (`4b4ea2e4...a6ee4`) + 2 份 Design Delta (`f6f548b6...`, `54296e3c...`) + 2 份 Plan Delta (`2cfc5cd7...`, `db1cbac7...`) + [Supplement](../plans/2026-12-10-eth-r1-3-gate-a-remaining-archives-plan-supplement_CN.md) (`488ca28b...`) | 成功根 `N=2026-12-09-eth-r1-3-multi-regime-trend-veto/gate_a/20261210T100000Z/` (`SHA256SUMS`: `b1b4fb83...2752`; `acceptance.json`: `1a580758...17a4`) | `ACCEPT_COMPLETED_RECEIPT`（`complete / complete / admitted`）。104 对 / 208 件原件、241,728 格点：`241,568 C`（`241,558 C+` + `10 C0`）、`7 S`、`1 Qa`、`0 Qp`、`152 M`、`0` 未决包；5,036 行 `availability.jsonl` 与 3 项实物对照全通过。 |
| **R1.3 Gate B** 多阶段风险与趋势否决 | [Gate B Design Delta](../designs/2026-12-10-eth-r1-3-gate-b-continuous-account-window-design-delta_CN.md) (`d40059a0...5034`) + [Gate B Plan Delta](../plans/2026-12-10-eth-r1-3-gate-b-continuous-account-window-implementation-plan-delta_CN.md) (`0c539988...9b83fc`) | 失败留存根 `B0=gate_b/20261210T140000Z/` (`STOPPED`, `d8ed863f...2406`)；最终成功根 `B=gate_b/20261210T150000Z/` (`SHA256SUMS`: `574943c8...bb9b9`, 18/18 OK) | **Model B `complete`**（F1–F5 修复后 `self-test orders` 11/11、`self-test accounts` 7/7、`research-once` `RC=0`）。总判定 **`evidence_insufficient`**；全过程 `467.5 s`，项目 `G` 磁盘 `41,531,805 B ≤ 500 MB`，零网络。 |

---

## 3. 按项目审查维度拆解关键发现

### 3.1 数据与结构边界（Data Failure）

- **真实交易所停市与数据异常已完整隔离，无静默插值**：7 年 241,728 格中存在 15 段共 152 根 `M`、7 根截断 `S`、1 根倒挂 `Qa`（`2020-12-21` row 1976）与 10 根全零完整柱 `C0`（可估值、不可成交确认）。经实测，10 根 `C0` 在 161 日重叠区与 7 年全期（1,814 个索引键）均造成 **`0` 键首次确认差异**。
- **2021 年定盘缺失导致账户窗口调整**：`2021-04-25` 与 `2021-09-29` 缺失次日定盘柱，故 34 条连续账户统一从结构完备的 `2022-01-01 08:15 UTC` 初始化至 `2026-11-22 08:15 UTC`（1,787 NAV 时点 / 1,786 日变动区间），`2020/2021` 账户与原七年连续账户明确标记 `not_evaluated`；独立订单（B1）保持完整 7 年（10,072 键）。
- **期权历史数据硬缺口**：Binance Options 在本机受 `HTTP 451` 阻断；Deribit 无法免费回溯历史 `Bid/Ask` 与深度，且历史成交价相对可成交 `best_bid` 偏离高达 `+83%`。

### 3.2 机会密度与集中度（Density Failure）

- **单笔长尾深套可冻结 `cap=2` 账户逾八成时间**：7 年全期 `08:15 / −2%` 交割后 90 天恢复率虽达 `[94.1%, 95.6%]`，但剩余 4%–6% 极端滞留单最长占资 **1,338.4 天**（B2 2022–2026 账户窗口内 **788.8 天**）。主配对 Baseline 在 1,786 个候选日中因 `cap_limit` 被跳过 **1,471 天（82.4%）**，近 5 年仅申购 315 次。
- **P2 订单层微弱正向高度依赖单一周/簇**：主配对在 `P2_2023_2024`（`D_90d=558`）上 `veto − equal_count = +36.16 USDT`，剔除单个结算周（`2024-07-29`）即严格翻号为 `−132.22 USDT`，剔除单个最亏簇（`08:15:ep_0399_downtrend_2024-07-31`）即严格翻号为 `−135.50 USDT`。

### 3.3 机制与结构缺陷（Structure Failure）

- **滞后均线趋势否决未证明独立择日增量**：
  - 全期 `D_90d=1,697` 上 `veto − equal_count = −1,602.5 USDT`（247/247 删周与删最亏簇均同负）；`P1_2020_2022` 为 `−958.2 USDT`（55/55 删周同负）；`P3_2025_20260615` 为 `−539.05 USDT`（64/64 删周与删最亏簇均同负）。
  - **机制根因**：最重 90d 尾部损失发生在高位见顶转折期（如 `2022-04-05` `−66.60%` 与 `2025-01-04` 最亏簇均处于 `uptrend`），滞后 20 日均线无法事前挡住；而在已转空的 `downtrend` 中，90d 点打平奖励（`0.5118%`）反而略低于 `uptrend`（`0.5231%`）与 `mixed`（`0.6431%`），否决掉的 705 天中 77.6% 原本纯返现、20.9% 在 90 天内顺利退出。
  - **跨情景稳健性不成立**：在 `cash_only`（全部 8/8 组）与 `15:30` 时钟（全部 8/8 组，含 `cap=2`）下，Trend Veto 期末净值**全部跑输 Baseline**（`−57.7` 至 `−6,048.4 USDT`）；奖励敏感性（`0.50% vs 0.88%`）与成交代理敏感性（`touch vs penetration`）在 B2 全期 `ΔMDD` 均发生方向翻转。

### 3.4 成本、假设与执行边界（Execution & Cost Failure / Assumptions）

- **假设奖励局限（Assumptions）**：R1.1–R1.3 均采用固定单期假设奖励 `r ∈ {0.50%, 0.88%}`（跨时钟、跨 `−2%/−3%` 距离、跨市场状态保持不变），目的是隔离价格路径差异，**不代表真实历史双币产品菜单或可执行收益**。
- **`−3%` vs `−2%` 尚缺真实报价折价检验**：7 年 90d 共同日期上，`−3%` 将交割频次削减约 1/3（`08:15`: `359→239`，`15:30`: `261→168`）并改善条件 P05（`−16.88%→−9.75%` / `−21.03%→−0.60%`），但真实市场对 `−3%` 支付更低 APR，净收益优劣留待 Q1 真实报价检验。
- **限价成交代理与期权基差**：触价/穿透均为 K 线代理，不含队列与滑点；币安双币与 Deribit 期权存在 `$20` 离散行权距、结算指数/汇率基差与币本位凸性差异。

---

## 4. 未决问题（Open Questions）与确认的下一步（Confirmed Next Action）

### Open Questions
1. 用户已记录的 Q0 人工双币真实报价（实际天数与单期奖励 `r` 分布）相对 R1.3 7 年历史打平线（`0.51%–0.64%`）是否具备正风险补偿空间？
2. 若启动数日同步的 Deribit 轻量化公开快照（6–7 GET/时点），币安双币等效权利金 `p_DI = K·r/(1+r)` 相对 Deribit 可成交 `best_bid`（扣费）是溢价还是折价？
3. 针对占总订单 4%–6% 但造成 82% 额度锁死的长尾滞留单，哪种退出/处分机制（主动折价止损、双币高卖 Wheel、或仅在真实报价高于阈值时申购）在统一成本下最具改善空间？

### Confirmed Next Action
- **本次仅完成文档收口与仓库状态同步**，待用户审阅确认后另行授权单次 `docs:` 提交。
- **维持停止**：不再在 7 年 ETH 现货历史数据上开发或调优滞后价格均线趋势否决器。
- **不自动进入下一阶段**：Q1 真实报价对照、Deribit 同步快照脚本、R2 高卖/库存处置均须待用户逐项明确授权；继续保持 `RISK_LIVE_TRADING_ENABLED = False`。

# 成熟永续 OI 与下行路径风险：准备度核查复盘与暂停收口（2026-11-30）

日期：2026-11-30（Asia/Shanghai）。性质：`readiness_review / paused_by_user / no_alpha_claim`。

本文记录依据已批准 [Brief Plan](../plans/2026-11-30-perpetual-oi-downside-risk-readiness-brief-plan_CN.md)（SHA-256 `5d114e46e28c904d64f0df46eb48f13c5dbdb4d36d2f6e53f8ad5e00fe61c696`，基线 Commit `5592489`）执行的纯本地只读准备度核查结论与用户确认的 **`pause`** 决定。本轮核查全程零联网、零插件调用、零市场行情记录读取、零仓内原件改动（33/33 读取来源与 Git 基线前后校验全通；实测执行墙钟 `2026-11-30T09:03:11Z` 至 `09:09:23Z`，约 `0.103` 人时，外部费用 `0`）。本文不修改任何已批准历史文档、代码或规则，也不授予任何联网、下载、拟合、`commit`/`push`、部署、SSH、生产 runtime、Producer、paper 或 live 权限（`RISK_LIVE_TRADING_ENABLED = False`）。

---

## 1. 核查核心事实与证据汇总

| 核查步骤 | 核心事实（均经源码、清单与目录实查验证） | 对决策的影响 |
| --- | --- | --- |
| **Step 1：旧／新问题排重与暴露隔离** | **非重复**：<br>• [Stage 1.4B-Lite](2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md)（[stage1_4b_lite_replay.py](../../src/research/external_signal_shadow/stage1_4b_lite_replay.py#L43-L82)、[stage1_4b_lite_loader.py](../../src/research/external_signal_shadow/stage1_4b_lite_loader.py#L125-L309)）：仅测 5 币固定阈值 3 类拥挤事件（`21` 笔 / `6` 天），结果为 `close→close` 终点收益，loader 不保留 `low`，无波动率/成交量条件对照；<br>• [Stage 1.4E](2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md)（[stage1_4e_deleveraging_proxy_replay.py](../../src/research/external_signal_shadow/stage1_4e_deleveraging_proxy_replay.py#L56-L87)、[run_stage1_4e](../../scripts/external_signal_shadow/run_stage1_4e_deleveraging_proxy_sensitivity_review.py#L80-L89)）：仅测 5 币单边 `OI 下降` 极端阈值代理（15m `11` 笔 / 9 天；1h `1` 笔 / 1 天），结果为 `open→close` 终点收益，`left_tail_bps_after_50bps` 实为 4h 终点净收益 p05，replay 从未读取 `low` 或计算未来路径最大下探 (`MAE`)；对照仅按涨跌幅阈值匹配，无波动率与成交量控制；<br>• [11 月 Launch OI](2026-11-06-launch-price-oi-basis-incremental-information-research-summary_CN.md)：仅限新币上市 $T_0+25\text{m}$ 终点收益。<br>**历史暴露边界**：核心 5 币（`BTC/ETH/SOL/XRP/DOGE`）在 `2025-11-01 .. 2026-11-23` UTC（含 `ADAUSDT` 至 `2026-11-01`）已跨 Stage 1.4A1/1.4B-Lite/1.4E、Stage 1.3 量价与 2026-11 资金费诊断深度暴露；`< 2025-11-01` 为 `exposure_unknown`（不可升级为未暴露）。 | 问题本身不重复，但不具备现成可证未暴露的历史盲验窗口。 |
| **Step 2：本地 OI／价格来源定位与 PIT** | **成熟永续本地 OI 原件数量 = `0`**：`data/external_signal_shadow/derivatives_stress/oi/binance_vision_metrics_oi_180d.jsonl`、`data/external_signal_shadow/derivatives_stress/cache` 与 `data/external_signal_shadow/derivatives_stress/` 均不存在（[.gitignore](../../.gitignore#L31) 已忽略，未入库）；全仓 `data/` 仅存 71 个新币上市日 metrics ZIP 与 1 个 `PREDICTUSDT` holdout 包，仓外 `/Users/tanshuai/crypto-alpha-lab-evidence/` 亦无任何 OI/metrics 原件。<br>**价格定位**：仓内无成熟永续 USDⓈ-M K 线；仓外 `20261129T021720Z/raw/klines/` 仅有 1h 粒度 K 线且无下游自动消费授权。<br>**技术抽查与 PIT**：因本地无任何 `BTCUSDT`/`ETHUSDT` OI 对象，不存在 OI/价格共同覆盖日，按规跳过全部原件抽查（`0` 合约 / `0` 日 / `0` 条记录被消费）；OI 实时可得时间（`received_at_ms - data_time_ms`）与 Binance Vision 日包口径一致性均为 **`unknown / unverified`**。 | 核查技术分流为 `evidence_gap`，不能直接推荐立项 Design。 |
| **Step 3：验证成本与用户分流决定** | 补齐本地对齐与实时延迟需先做最小补证（另批限定 2 币单日日包 + 实时接口快照，`<= 12` 次 HTTP / `<= 5 MiB` / 约 `0.5–1.0` 人时，费用 `0`）；若要同时满足“无历史暴露 + 真实 PIT 验证”，则需另建只读前瞻定时采集器（未批准估算约 `4–8` 人时）并承担**数周至数月（30–90 天以上）**自然日历等待成本以积累独立市场下跌冲击簇。<br>评估上述等待与投入性价比后，用户于 `2026-11-30` 明确选择 **`pause`**，暂不执行最小补证或前瞻留样，转向其他研究方向。 | 最终路由：**`pause`**（状态表归入 `stopped` 枚举并注明暂停原因；**非科学证伪**）。 |

---

## 2. 分维度归因与收口决策

按 `AGENTS.md` 文档规范分离以下五类维度，明确区分“资源／等待成本暂停”与“科学证伪”：

- **`data failure`（本地原件缺失与实时 PIT 未验证）**：
  - 历史 Stage 1.4A1 在 2026-06-15 曾下载的 `derivatives_stress/oi/binance_vision_metrics_oi_180d.jsonl` 已不在本机，本地无任何成熟普通永续 OI 原件，无法验证 `sum_open_interest` 单位、5m 网格缺口与 USDⓈ-M K 线闭合边界对齐；
  - Binance Vision daily `metrics` 系 UTC 日终后事后归档包，`configs/base.py:L1233` 的 5 分钟 lag 仅为人为设定，真实实时可得时间（`received_at_ms - data_time_ms`）及实时 API 与事后日包的口径一致性均未实测。
- **`density failure`（独立下跌冲击机会密度未知与历史暴露覆盖）**：
  - 未消费市场记录，符合“相近下跌+波动+成交”条件的真实独立机会密度为 `unknown`（天数、时间块与合约数不得冒充独立机会数）；
  - 主流币过去一年（`2025-11-01..2026-11-23`）已跨研究高度暴露，且大跌多为全市场共同冲击，跨币高度相关，必须按共同冲击簇／时间块计数。
- **`structure failure`（本轮未进入建模或结构检验）**：
  - 本轮未计算任何未来路径下探（`MAE`）标签、未做任何价量基准回归或拟合，不对“OI 数量变化是否含下行路径增量信息”作正向或负向结构断言。
- **`execution/cost failure`（验证等待成本高于当前阶段回报比；交易成本未评估）**：
  - 本方向即便后续证实有效，最先改变的也只是“是否值得为风险过滤另做验证”的投入判断，不产出开仓或收益结论；而获得真正未暴露且具真实 PIT 的验证集需要另建前瞻采集器并等待 30–90 天以上自然日历，当前阶段综合等待成本不划算；
  - 费用、价差、滑点、资金费、容量与强平/保证金执行风险均未评估，且未填零。
- **`confirmed next action`（确认的下一步动作）**：
  1. **正式暂停成熟永续 OI 与下行路径风险方向**（用户决定 `pause`，路线矩阵按允许枚举标为 `stopped` 并注明因 `evidence_gap` 与前瞻验证等待成本暂停），**不启动最小补证下载、不开发前瞻 OI 采集器、不起草正式 Design**。
  2. **不将本次暂停曲解为对 OI 信息价值的科学证伪**，亦不重开已关闭的 Stage 1.4B-Lite、Stage 1.4E 或普通永续资金费候选。
  3. 后续转向其他研究方向时，继续先按 [L2 §14.1](../../.agent/rules/L2_Alpha_Research_Methodology.md#141-lightweight-research-direction-screening) 四问（买单机制、独立机会与容量、可验证性与成本边界、最小预算与停手条件）完成轻量初筛。

---

## 3. 关联文件定位

- 批准的准备度核查 Brief Plan（原样保留未改动）：[2026-11-30-perpetual-oi-downside-risk-readiness-brief-plan_CN.md](../plans/2026-11-30-perpetual-oi-downside-risk-readiness-brief-plan_CN.md)（SHA-256 `5d114e46e28c904d64f0df46eb48f13c5dbdb4d36d2f6e53f8ad5e00fe61c696`）
- 历史排重对照文档：[Stage 1.4B-Lite 评审](2026-06-18-external-signal-shadow-lab-stage1-4b-lite-funding-oi-price-crowding-replay-500trials-real-review_CN.md)、[Stage 1.4E Design](../designs/2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review-design_CN.md)、[Stage 1.4E 评审](2026-06-20-external-signal-shadow-lab-stage1-4e-deleveraging-proxy-sensitivity-review_CN.md)、[Stage 1.4A1 OI 摘要](../../reports/external_signal_shadow/stage1_4a1_binance_vision_oi_metrics_summary.json)、[2026-11-30 资金费诊断收口](2026-11-30-perpetual-funding-conditional-price-diagnostic-retrospective-and-closure_CN.md)

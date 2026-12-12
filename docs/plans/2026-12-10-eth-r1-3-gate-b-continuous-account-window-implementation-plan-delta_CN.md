# R1.3 Gate B 连续账户窗口 | Implementation Plan Delta

> Model C 仅在本 Plan 通过 Model B 审核、用户按实际 SHA 批准并另行明确授权后，按项目 `.agent/workflows/execute-approved-plan.md` 执行。本文不授予任何实施、原件读取或研究执行权限。

**目标：** 在同一个离线 Gate B 中保持 B1 完整订单历史，只替换原 34 个连续账户的共同起点及对应的统计范围。
**实现：** 仓外单写者 Python runner，B1 完成消费者重验与订单账本，B2 消费同一已验数据及首次确认索引；沿用现有解析/分类函数。不建共享模块。

## Allowed Change Scope

`R=/Users/tanshuai/Desktop/AI-test/crypto-alpha-lab`；`G=/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-09-eth-r1-3-multi-regime-trend-veto`。候选 **RUN_ID=`20261210T140000Z`**（绑定标签，非开工时间），**B=`G/gate_b/20261210T140000Z`**，唯一操作 `r13_gate_b_research_once`。编制时 B 不存在；执行前须再次检查整条路径，若根已存在或越界即停，不换名、不续跑。

| 类别 | 白名单 |
|---|---|
| Allowed implementation paths | 获批后仅 `B/run_gate_b.py`。 |
| Allowed verification paths | 上述 runner 的两个公开自检入口，内存或 `B/tmp/` 的合成 fixture；测试与运行记录写 `B/logs/`。 |
| Allowed documentation paths | 本轮仅新增本文；执行时仅 `B/report_CN.md`，仓内变更为 none。 |
| Allowed generated/runtime artifacts | `B/opportunity_ledger.jsonl`、`B/account_actions.jsonl`、`B/account_nav.jsonl`（三份账本可用同名 `.gz` 替换，不同时保留两版）；`B/summary.json`、`B/tables.json`、`B/SHA256SUMS` 及上述自检/运行记录。 |
| Affected but unchanged | O/F/H/J/N、已绑定历史成果与依赖、全部上游文档、共享源码/模型、规则与配置；由实算摘要及仓库基线核对。 |
| Forbidden | 白名单外写入、联网/下载、重跑 A、改动旧证据、重试真实入口、修改风险或交易逻辑、Q1/R2/R3、账户/API 凭据、申购、paper/live、commit/push、部署；`RISK_LIVE_TRADING_ENABLED=False`。无独立 Verifier、数据库或账户分叉。 |

## 1. 权威及执行绑定

本表摘要已实算；N 中的原件摘要**只是执行期应核对的预期值**，本轮未读取原件。未被本次账户窗口明确替换的义务继续有效，尤其原 Brief §3–6、缺口 Plan §3、§5 全部 B 验收、普查 Plan §2 B 与 §3，以及 Supplement §4。

| 文档 | SHA-256 |
|---|---|
| [获批账户窗口 Design](../designs/2026-12-10-eth-r1-3-gate-b-continuous-account-window-design-delta_CN.md) | `d40059a069a7b3d614236a7180241e068fa40e4389727371f5c438e3baba5034` |
| [原 Brief Plan](2026-12-09-eth-r1-3-multi-regime-trend-veto-brief-plan_CN.md) | `4b4ea2e44d9eb4287ceb2712e7641c2571d74388e9d4333c2a53c3b5188a6ee4` |
| [缺口 Design](../designs/2026-12-09-eth-r1-3-observation-gap-contract-design-delta_CN.md) | `f6f548b6a58847234af5bcdcfb4ca99b298940a05a606a0df8a97ba3663fd39f` |
| [缺口 Plan](2026-12-09-eth-r1-3-observation-gap-contract-implementation-plan-delta_CN.md) | `2cfc5cd76f99fb4acd5662347d1c33770d8c84b1db8a7c71eb1005fc18d77503` |
| [归档普查 Design](../designs/2026-12-09-eth-r1-3-archive-survey-quarantine-design-delta_CN.md) | `54296e3c282e15ebc00701c915a7b99ac7bedcbcbf8571dad4c81057a9b2e719` |
| [归档普查 Plan](2026-12-09-eth-r1-3-archive-survey-quarantine-implementation-plan-delta_CN.md) | `db1cbac7e57eb4d162ff6bd09a78066dd7bddac33a5d7e5eb169a5da5fe330ad` |
| [剩余归档 Supplement](2026-12-10-eth-r1-3-gate-a-remaining-archives-plan-supplement_CN.md) | `488ca28b2232c2c1cffcfa2accc305a284a1d0d30352d20e6f4baaabe06859f7` |

**Gate A 唯一接收根 `N=G/gate_a/20261210T100000Z`**：Model B 已验收 `complete / complete / admitted`，原 `gate_b_execution_authorized=false` 保留。

| N 下文件 | SHA-256 |
|---|---|
| `acceptance.json` | `1a580758b10c7ef72da60114ead5475f4c501e2c6a6b1a8faabe09ed53d117a4` |
| `coverage_receipt.json` | `c8b17083df6edf32f59ec9288cd3b681c4fda17945f513ea61d1f09fc263760c` |
| `SHA256SUMS` 本身 | `b1b4fb8373734eccdcbb2095eb9164479988cecca3e39d754f4c1666ca072752` |
| `availability.jsonl` | `34aa0c7760f4e4055dfa3910ca04b908db6b44ebf16f29141185fab4f3e08703` |
| `run_gate_a.py` | `2926eb177df317115a83c131d8f87df288a1927f877c2b81d4dd91dcf68862f5` |

用户的**另行操作授权**须绑定本 Plan 实际 SHA（及 Design）、上述 N 证据、B 的绝对根/RUN_ID/操作、§2 的精确 104 对只读集合与依赖、冻结窗口和矩阵以及 §4 限额。保存批准原文，开工前拍下 HEAD、暂存/未暂存 patch、未跟踪路径/摘要与项目磁盘基线。最终自检后、真实入口前登记 B runner SHA、实际依赖路径/SHA、解释器及版本，两端复验；不装包，不切换解释器或依赖。命令以 `cd "$R"`、`PY="$R/.venv/bin/python"`、`export PYTHONPATH="$R/src:$R"` 为执行环境，使用 `-B` 不写字节缓存。不能满足身份、环境或限额即停。

## 2. B1 | 消费门、基准及独立订单（INV-01–07）

**前置：** §1 授权。**文件/入口：** `B/run_gate_b.py self-test orders`（合成）、同一 runner 的 `research-once`（真实，仅一次）。B1 输出的已验证柱视图、机会账本和首确认索引供 B2 使用；B2 不用 A 的未来可用性字段决定是否申购。

- [ ] **RED：** 从原 Brief §6、缺口 Plan §5 的 B 项、普查 Plan §3 继承反例。至少覆盖：有效清单不变但 ZIP 实物 SHA 改变；状态为 denied、路径或依赖身份变化；待审 Q/未决包；完整零成交柱可估值但不可模拟成交；`K=100,F=101,[98,103],M=90` 的点未交割及双分支 [0.9,1]；共同窗口不借下个分区、缺格后确认只是首次可观测、缺失未知不改成未退。故障夹具可用本地合成；正向兼容必须以 canonical 解析/封存和本次授权真实字节确认，合成不证明归档覆盖（Rule 15）。
- [ ] **实现消费门：身份先于解析。** 核对 §1 全部身份；解析接受记录的 `bound_artifacts`、`sha256sums_self_sha256`、三状态、A 封存时的资源终态（不以 B 开工后的 G 大小替代）并核对实际 N 清单所列安全路径及实物。以冻结规则和既有附录重建 `O27/F2/H10/J38/N27`（82 月包、22 日包），而非把 receipt 当路径白名单。O/F/H 用普查 Plan 附录，J 用 Supplement 附录（排除 J 的 2024-03 半对），N 仅 2024-03 至 2026-05 的 `N/raw/archives/` 固定同名对。与 N receipt 的 104 个对象键、根、路径、粒度、月份/日期、摘要及体积对照；拒绝重复、跨根、链接、未归属成员，重新验证 **208 件**实际 SHA，逐对核对 CHECKSUM 文本的文件名与 ZIP 摘要。N 清单所含对象的实物核验可在同一轮复用同一哈希结果，不重复读；不得因总数/清单摘要正确放行。按 N receipt 的 `bound_dependencies` 与 `bound_source_roots` 逐项重验其绑定的源码/元数据（非另一批行情）；HTTP 依赖只验身份，不调用。
- [ ] **实现结构及价格接线。** 身份检查后从精确路径加载绑定模块，只调用 `N/run_gate_a.py` 的 `survey_verified_package_offline`、`reconcile_surveyed_packages`、`build_availability_rows_and_summary_v3` 及 `run_dense_us_2026_06_equivalence_new_gate`，不调用 A 主入口、封存函数替代消费验证、下载或写回函数。以验证过的不可变包字节离线重建逐包及 241,728 格的 C/S/Q/M、Q 理由、双用途标记及 5,036 行可用性；按键和字段核对，不只比行数或用清单标记反填。保留 2020-02 的 2,756C/1S/0Q/27M、2020-12 的 2,956C/0S/1Q/19M、2026-06 的稠密 µs 对照。全域接受值 C/S/Q/M=241,568/7/1/152（C 中 10 根全零），待审 Q/未决包均为 0。仅可用完整 C 供应价格，只有正成交 C 供应确认；全零 C 不把完整窗口变为删失。
- [ ] **最小适配：** N 分类器返回时间键与用途，不返回可供经济计算的价格序列。消费门中只从同一份已验字节中提取这些 C 键，复用 `read_verified_zip_member_strict` 的有界读（CSV ≤8,000,000 B，不能探读超限）、仓内 `build_stage1_3_binance_15m_bars.py::parse_spot_kline_row`（ms）、H 的 `parse_us_complete_row_to_historical_bar`（稀疏 µs）、`stage1_3_fixed_universe_diagnostic.py::parse_kline_zip_bytes`（全格点合法完整的稠密 µs，不能凭物理行数选路）。如需第二次解码，逐包对**同一已验字节**在内存执行，断言价格键精确等于 `price_ok`，成交掩码逐键相符；不复制归档或落地解压文件，不重写 Decimal/Q/ZIP 校验。复用 R1.2 runner 的纯 `classify_fixing(lo,hi,F,K)`，不运行旧 runner 主入口。R1 v2 的 `lot_horizon_ledger.jsonl`（`c58ede43686480bb258e591a7b5c8cbd67aa2e03840dd89c83ff6104126cbe47`）、R1.2 的 `timing_risk_ledger.jsonl`（`bf9e182ad78dca6c150817f17fd7b2a86e15f0b36b67837b78e8274b75fc15df`）及同根 `run_r1_2_subscription_timing.py`（`eaa2cc295a477b93e4220b8ad6cc60ac79566c9ffea1eaf202a5009d1ed00cff`）路径以缺口 Plan §3、原 Brief §1 为准；对照前复验三件实物。沿用同版接口的实际调用位置须进交接，不能只列 import。
- [ ] **先复现，再计算新结果。** 在真实入口中，结构重验与逐键对账通过后，隔离重叠的旧 161 天、不套趋势与账户约束，先验证原 R1 08:15 −2% 分流 24/132/4/1、17/24、156 笔零奖励终值系数均值 0.9977187919078122（绝对误差 ≤1e−10）；R1.2 共同 159 日、15:30 −3% 分流 7/150/3/1、3/7、点库存 4/159，依原 Brief §6 按键抽核两钟两档的 F、K、分类和首次确认柱。再在重叠区逐键对照旧/新触价和穿透：列零成交柱首达依赖、确认推迟、到截止不再确认的键、日期和分母。基准或差异归因不通过，不计算/发布新经济结果；不额外运行旧口径账户。
- [ ] **订单输出：** UTC `[2020-01-01T00:00:00Z,2026-11-23T00:00:00Z)` 的 **2,518 日 × 2 时钟 × 2 距离 = 10,072** 唯一预定机会键，含预热、缺失、末日、删失。2020–21 年完整纳入订单与长期恢复研究义务。继承缺口 Plan §3 B1 的 E/I/U、双分支及共同完整窗、全期/年/分区/状态截点、原 Brief §5 的同月等次数精确期望及独立订单删周/删簇；分开申购时已知量和事后信息。全期可跨界，分区完整窗不借下个分区。首确认索引覆盖确交及所有定盘不明，包括 F>K；两代理共用价格视图，不为每个账户扫一遍行情。“P1 严格 90d”对照机械数 **365 / 367，交集 365**，不改封存报告。
- [ ] **GREEN：** `"$PY" -B "$B/run_gate_b.py" self-test orders`：RC=0、无 skip、无历史输入或网络；保留首次 RED 的非零 RC 及期望来源。真实完整证据记录于唯一 `research-once`，不提前开历史试跑。

## 3. B2 | 连续账户、终评与报告（INV-04/05/06/08）

**前置：** B1 验收，真实账户须等本次消费者与旧基准门禁通过。**文件/入口：** 同一 runner 的 `self-test accounts` 与 `research-once`。复用 B1 机会键、价格视图及确认柱末事件；可用现金、锁资、库存、pending 及回款顺序按原 Brief §5 与缺口 Plan §3 B2，不直接套用 R1.1 单一日时钟状态机。

- [ ] **RED/手算：** 先在公开账户自检中增加下表，再补起止与报告约束；旧故障验收一并保留。夹具期望独立推算，不由待测函数生成。
- [ ] **实现：** 全部 **32+2** 个账户以 `2022-01-01T08:15:00Z` 同时开账且只开一次，10,000 USDT、其它资金/持币/pending/原成本/累计损益均零。共同 08:15 NAV 在处理可见回款及到时结算后、新申购前记入；早钟首日 08:15，晚钟同日起账但只在 15:30 决策。只让柱末时间不晚于当时钟、且在合法挂单后的确认事件提供资金；B1 早期机会绝不导入账户。最后新申购日 2026-11-21，终评 `2026-11-22T08:15:00Z` 只结算/入可见回款/估值，两个时钟均无新单。完整路径每账户 **1,787 个不同的 NAV 时点 / 1,786 个相邻日变动区间**，候选日数不等于接单数。真实故障时保留停点与未决，不为凑数续路。分段由共同净值桥接，不能按分区、状态或年份重置。
- [ ] **GREEN 与唯一真实入口：** `"$PY" -B "$B/run_gate_b.py" self-test accounts` RC=0、无 skip、无历史输入或网络；保留 RED/GREEN 日志。两项自检通过、身份/预算/授权均就绪后才可运行一次 `"$PY" -B "$B/run_gate_b.py" research-once`。RC=0 仅代表流程与封存检查通过，统计不可评可作为合法结果；身份、基准、时序、账务、资源或封存失败须 RC≠0，不发布成功。

| 账户窗口直接验收 | 独立预期（`self-test accounts`；真实断言由 `research-once` 留痕） |
|---|---|
| B1/B2 起点隔离 | 合成 2021 年底 B1 已交割批次在 2022 首日确认恢复，则 B1 可记 E；B2 初始无对应 lot、回款、奖励或成本。34 条首个申购前共同 NAV 都为 10,000，早/晚首个合法决策分别在 08:15/15:30。 |
| 首日特征依赖 | 日末 20 个 close 均 100、同钟 7 日前 100、当前 99：SMA20=100、R7=−1%，否决。置入 `2021-12-24 04:45` 非日末截断仍同值；删任一必需日末则特征不可评。实际只用 12-12 至 12-31 的 20 根日末柱及 12-25 相同申购钟的已完柱，不要求各日 96 根全合法，未来柱变化不改变决策。 |
| 跨 P2/P3 与时序 | 用 P=1,000、K=100、r=0.005 的在手批次：边界原成本 1,000、数量 10.05 ETH、上期末 NAV=下期初 NAV。若最后一根合法退出柱在边界后确认，净回款 998.975025 只入一次（0.995K，费 10 bps）；若当钟未收盘不得回款。不改变早晚申购/到账先后。 |
| 末日与停路 | 11-21 的最后订单可在 11-22 按规则结算；终评后到物理数据尾部的触达只对 B1 可见，B2 不追加。缺定盘且已锁 1,000 时保留锁资和未决并停止该路径，后续无结算、NAV 或申购；缺 NAV 价且有库存仍分别核现金/锁资/数量守恒，不填 NAV、完整 MDD 不可评。已知定盘但缺到账参考价不得阻止正常资金结算。 |
| 范围及比较 | JSON 和人读报告分别标 B1 全期、B2 全期；B2 的 2020/21、原七年连续账户均 `not_evaluated`，P1 账户仅 2022 年。P2/P3 用本段净值变化之差而非段末余额之差，回撤以段内日频 NAV 计算，不冒充盘中。 |

**研究解释不变。** 参数、固定奖励及暴露分区沿用原 Brief §3–4。主要配对仍为 08:15、−2%、cap=2、0.50%、触价；P2 和 P3 各要求账户本段净值增量>0、ΔMDD≤0，另核 90d 独立订单 veto−等次数>0 且删周/删最亏簇不失方向，并保留原 §6 奖励及成交代理单因素方向核查。方向反转、触零/失支持按原规则报 `evidence_insufficient`，不换情景过关。账户定盘敏感性和账户删周/删簇重放仍 `not_evaluated`；两个比较段的账户期初状态非独立重置。不增参数或结论；`historical_multi_regime_descriptive_diagnostic / hypothetical_reward_only / no_alpha_claim / no_execution_authority`。

## 4. 工时、封存与独立验收（INV-01/03/07/08）

1. **全部工作计入 B。** 候选全过程 ≤2,700 秒，0 网络请求、0 重试、0 USD。首次写 runner/建根/自检前实测 G 全树逻辑字节、记录 UTC 与同机单调时钟；真实入口开始另记，不覆盖前值。编写、RED/GREEN、208 件实物复验、结构/经济回归、计算、账本报告、核对及封存全部计入。G 累计磁盘峰值 ≤500,000,000 B（含旧 F/H/J/N 和其它已保留文件、B 的临时/失败/日志及封存共存文件，不复制 O，不删除证据换空间）。N 接受记录的历史峰值与本轮开工值都保留。编制时按文件元数据核算 G 为 30,194,235 B，仅作快照；未实测 B 工时/账本体积，开工前重新核算。写前留足封存空间，写后测峰值，封存后复核终态，临近任一上限停止新工作。不挪用 A 余额。
2. **交付及断言。** 机会、动作、NAV 账本及汇总表保留唯一键、时间/样本窗、NA 原因及分母；报告列假设奖励、守恒、账户和订单范围、方向证据与未评项。交授权、基线、实际命令/RC、用量和输入/依赖/runner 绑定记录；完成产物和日志后冻结 `SHA256SUMS`（不自散列），核对清单及其自身 SHA 并交接；以封存后实际字节、UTC/单调耗时及不变性对账判定完成，不能只看 RC=0。未通过写明实际 STOP/缺口及资源，不补写成功；Rule 16 按实现、范围、规格偏差分流，无自动重跑。
3. **不自审。** Model B 按项目 `audit-plan-completion` 独立核对摘要、工作区前后、实际调用、公开 RED/GREEN 和真实对账；手算及独立复核抽查结构/订单分母、两种代理和现金桥接，不能由生产者再调用同一输出自证（Rule 17，探索性证据不新增独立脚本）。通过亦不授权新一轮研究或交易。

当前仅交 Model B 审核此 Delta。任何开工和原件消费须等待用户对实际 SHA 及 §1 操作绑定的明确授权。

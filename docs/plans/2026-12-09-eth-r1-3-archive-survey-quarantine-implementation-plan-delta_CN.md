# R1.3 Implementation Plan Delta | 归档获取、结构普查与异常隔离

2026-12-10 · Model A 编制，待 Model B 独立审核。**本文件不是操作批准。** 目标是拿齐已授权原件后，一次查清哪些格可解释、哪些问题仍阻断研究，而不是保证 Gate B 能运行。

## Allowed Change Scope

| 类别 | 白名单及边界 |
|---|---|
| 本轮文档 | 仓内仅本 Markdown。除本次 Design 明示替换条款外，原 Brief Plan、Observation Gap Design/Plan 仍有效；旧失败凭证保持失败。 |
| 后续实施 / 验证 | A 获批后仅新根的 `A/run_gate_a.py`（含合成自检）；B 另批后仅 `B/run_gate_b.py` 及原 B 产物。测试用内存或本门 `tmp/`。执行者按各切片先验证公开入口 RED，再实现并记录 GREEN；不得以自检代替真实归档兼容证据。 |
| 后续 A 产物 | `raw/archives/` 仅新 65 对；必要的失败传输留痕沿用 `raw/failed_attempts/`；`coverage_receipt.json` 含逐包与异常明细，`availability.jsonl`、`summary.json`、`report_CN.md`、`logs/` 下的批准原文、基线、HTTP、自检及资源日志、`SHA256SUMS`、最后的 `acceptance.json`。不落地解压 CSV 或行情副本。 |
| 不变 / 禁止 | O/F/H、共享下载器/解析器及 HistoricalBar 只读。仓内无代码、测试或配置修改；不运行旧主入口，不修改旧成果，不建 Verifier、数据库、恢复平台、账户分支。无 commit、取数以外的联网、账户、部署、paper/live 授权；保持 `RISK_LIVE_TRADING_ENABLED=False`。 |

## 1. 权威、对象与操作身份

文档路径相对于 crypto-alpha-lab；以下 SHA-256 在编制时对**文档及派生文件**实算。附录的原件摘要是待验期望，不是本轮读取原件的结果。

| 权威对象 | SHA-256 |
|---|---|
| [本次批准 Design](../designs/2026-12-09-eth-r1-3-archive-survey-quarantine-design-delta_CN.md) | `54296e3c282e15ebc00701c915a7b99ac7bedcbcbf8571dad4c81057a9b2e719` |
| [原 R1.3 Brief Plan](2026-12-09-eth-r1-3-multi-regime-trend-veto-brief-plan_CN.md) | `4b4ea2e44d9eb4287ceb2712e7641c2571d74388e9d4333c2a53c3b5188a6ee4` |
| [原缺口 Design](../designs/2026-12-09-eth-r1-3-observation-gap-contract-design-delta_CN.md) | `f6f548b6a58847234af5bcdcfb4ca99b298940a05a606a0df8a97ba3663fd39f` |
| [原缺口 Plan](2026-12-09-eth-r1-3-observation-gap-contract-implementation-plan-delta_CN.md) | `2cfc5cd76f99fb4acd5662347d1c33770d8c84b1db8a7c71eb1005fc18d77503` |
| O/coverage.json | `98818c6b073fedfcca0946fea90f2e725944ab50082827c2b23a255b1e39ed9f` |
| F/coverage_receipt.json；F/SHA256SUMS 自身；F/run_r1_3_gate_a.py | `78677b207d9aecf317095c93e911fa19ad8b452f264cdb83b0080e37009fd515`；`b16212dcfd7685eeb36c2d217d3586df5422c69b53ae0305c76083c00111492f`；`30249afa9d9b2388af81b5ba25ab2254ee7de437e9cbba56978385e92b015719` |
| H/coverage_receipt.json；H/SHA256SUMS 自身；H/run_gate_a.py | `a4778133765c847febb57bf20e1863497c12f0d016352b867523f65a284db992`；`5af027d637ee998e9286f17d032ab929f979390a7d839045e5cace2ebd2cb734`；`eefeca374d93113be88032e88f6a051d2b4b52d6d330ecee6f253086a46f0155` |

- `E=/Users/tanshuai/crypto-alpha-lab-evidence`；`G=E/2026-12-09-eth-r1-3-multi-regime-trend-veto`。只读 `O=E/2026-11-24-stage1-3-fixed-universe/20261125T062144Z`、`F=G/gate_a/20261209T120942Z`、`H=G/gate_a/20261209T133831Z`。O 的 27 对、F 的 2 对、H 的 10 对按附录原地复验，不复制；本地错件不联网替换。
- 新 A 候选标签 `20261210T000000Z`，`A=G/gate_a/20261210T000000Z`，不是开工时间。明确批准实施本 Plan 实际 SHA 后，另行批准 **一次** `r13_archive_survey_quarantine_once`：绑定本 Plan 与上表、附录、下述 130 个 URL、新根和 §4 限额。根已存在或授权不符即停，不续跑或换名。B 在 A 独立审核后另绑 `G/gate_b/<新RUN_ID>`、消费证据及独立限额。
- 网络集合是 2021–2025 各 01–12 月和 2026 年 01–05 月，与两个后缀的笛卡尔积：只允许 GET `https://data.binance.vision/data/spot/monthly/klines/ETHUSDT/15m/ETHUSDT-15m-{YYYY-MM}.zip` 及该 URL 逐字追加 `.CHECKSUM`。不含 query、重定向、探测、目录、API 或替代源。新摘要待取得后固化；目的路径 `A/raw/archives/<同名文件>`。共 82 月包、22 日包，即 104 对/208 件，物理及分析范围 UTC [2020-01-01, 2026-11-23)。

## 2. 实施切片与公开入口

以下是**未来验收命令**；`PY=<repo>/.venv/bin/python`，A/B 为 §1 绝对根。各切片在同一新 runner 中交付，不分拆为多次真实取数授权。Rule 15：失败分流及会计用独立手算/最小合成；跨归档正向验证必须用绑定真实字节和原 strict loader。Rule 16：局部内容证据按本契约隔离；与冻结契约真正矛盾则停止并报告，不放宽门禁。

**A1｜验证身份与获取（INV-01；前置：本轮操作获批）。** 先做 §4 开工基线及身份核验；记录实际解释器、两版 runner、网络/解析/模型和批准文档的路径与摘要。复用旧 Plan §2 表中已绑定的共享文件及哈希。用 H 的 manifest 构造方式改为附录和 65 个月；不调用旧的硬编码 29/75 检查或旧 inventory 主循环。通过 F 的全祖先无链接检查和 `parse_and_verify_checksum` 验 78 件名称、路径、两个实物摘要及文本指向，全部通过才发首个请求。用 H 的精确响应限额包装及 `make_guarded_transport` 调用共享 `_BoundedFetcher.fetch_bytes`/无重定向传输，保留失败实收日志。核验所有对象后才置 acquisition=complete；**到此不得解压分类、因坏行停止取下一包或颁发覆盖成功**。普查中不联网。验证：`"$PY" -B "$A/run_gate_a.py" self-test acquire`，成功 RC=0；假传输记录无重复/越表请求，错本地摘要首个请求数为 0，读失败/超额有日志且不准入。

**A2｜逐包普查与可用性（INV-02/03；前置：A1）。** 在新 `A/run_gate_a.py` 局部适配 ZIP 读取，不直接调用 H 的 `read_single_csv_strict_decimal`，也不捕获其 `empty_csv` 作未决分流。H 在 F 成员验证之前即返回空内容错误；F 的旧整段读取也不作为限额守卫。不改 F/H 或共享模块，复用 F 的既有成员检查逻辑、H 的十进制限额及已核验字节上的解析/对照能力。普查和稠密 µs 对照共用下列入口，不经旧 helper 的间接调用：

1. **先验容器和成员。** 核 ZIP 长度、结构及唯一成员；成员名须逐字等于本期预期 CSV 名，非目录、非链接，类型/安全属性须通过 F 的原判据，声明解压长度不得超限。此步失败即全局 STOP，包括错误成员名但声明长度为零的情形。
2. **再验实际读取。** 逐次请求的解压字节数不超过剩余额度，核实际长度与声明一致、CRC 及成员完整 EOF；零字节成员也不豁免。仅凭长度字段或已读到上限不能证明 EOF。恰到 8,000,000 B 时，只有不再读取即可证明完整 EOF 且其余完整性检查通过才接受；否则全局 STOP，禁止 `read(1)` 探测或换旧 helper 重读以判 EOF。CRC 不符、提前中断、长度不符或无法确认完整性均硬停，不发布本包格点。
3. **最后才分流内容。** 只有上两步全部通过且实读为零的 CSV 才记空内容 `unresolved_package`：整包不供价格、不推断 M，继续普查下一合法包，研究准入仍 denied。

每包先按**全部真实物理行**核行边界与起点，到 EOF 后才提交分类；不沿用旧的空行过滤、不排序纠错。源单位在 2025-01 前为 ms、之后为 µs，保留整数原精度；起点须属于该期、15m 对齐、原序严格递增且唯一。不能定位、重复或行边界不可信：整个已验安全包 `unresolved_package`，不供应任何价格，不从中构造 M。网络/身份/不安全成员/CRC/资源/I/O/程序或重算矛盾则**全局 STOP**；只有能从绑定字节重现的内容问题可继续下一包。不捕获任意异常冒充内容问题。

| 可归属格 | 分类与输出 |
|---|---|
| C、S | 严格校验其余字段；宽度 w 为原单位 15 分钟，e=t+w−1 为 C，t≤e<t+w−1 为 S。S 无价格/成交。仅整包全日历、全合法 C 可走严格稠密 µs 路径；行数相等不充分。其余可归属包的合法 C 调原毫秒 `parse_spot_kline_row` / H 的 `parse_us_complete_row_to_historical_bar`。 |
| Q 认可 / Q 待审 | 唯一异常为同单位整数 e<t，其余字段、成交关系及起点全过才为认可；不要求零成交。可定位但其他未经批准的内容异常为待审，两者均不供应价格或成交。保留来源/成员身份、真实行号、可读原始时戳、行指纹、理由及归属依据。不改写时间，也不凭日期或维护猜测认可。 |
| M | 仅从整包归属可靠且已到 EOF 的日历减去**全部**实有格，含首尾；S/Q 不能重复记 M。跨包可并列显示连续缺口但分别归属。 |
| C 的两种用途 | 在仍持有校验后的原始 12 列时，按精确数值读取 base/quote volume、trades、taker-buy base/quote（0-based 5/7/8/9/10）。五项全零：`price_ok=true,fill_ok=false`；成交笔数和两项总量为正且其余合法：两者为 true，唯 taker 两项为零不排除成交。互相矛盾走待审 Q。不得从 HistoricalBar.quote_volume 反推五项；不改共享模型。 |

沿用 H 的缺格区间函数与 `build_availability_rows_and_summary` 的日历/窗口逻辑，替换只识别 C/S/M 的部分。按包记录 T、R、C/S/Q认可/Q待审/M、全部异常位置、零成交 C 的位置和用途；可归属包断言 T=C+S+Q+M，R=C+S+Q。全域 **241,728** = 可归属已盘点包 T + 身份通过但未决包 T + 身份通过未盘点包 T + 未取得/身份未验包 T；四项互斥，不拿差额算 M。普查完成应有 **5,036** 个唯一 (UTC日，08:15/15:30) 键。沿用缺口 Plan §2 的 S、20 个完整日末、7 日前同钟、两根定盘柱、到账及 08:15 NAV 依赖；各全期/年度/原分区窗口（1/3/7/15/30/90 天及至截止）分列理论格、各类格、零成交位置/计数、边界删失、截止估值可用性及原因。未决/未检依赖标未知，非 M；硬停部分输出不能冒称全表。A 不输出策略价格、触达、交割或绩效。

验证：`"$PY" -B "$A/run_gate_a.py" self-test survey`，RC=0；对应 §3。A1–A3 的唯一真实入口为 `"$PY" -B "$A/run_gate_a.py" survey-once`；必须用新生产路径完成三项实物对照后才可提请准入。

**A3｜最终封存与研究准入（INV-01/03；前置：A1、A2）。** 凭证分别写 `archive_acquisition_status=complete|incomplete`、`structural_survey_status=complete|incomplete`、`research_admission_status=denied|admitted`；普查 complete 允许有未决包，但未决包或待审 Q 非零时必为 denied。仅前两项 complete、全集/逐格/可用性守恒、三项实物核验、依赖、封存及预算全部通过才有效 admitted。逐对象绑定精确双路径/双 SHA/大小、校验文本目标、分类与依赖；报告和清单明确是否只交诊断。验证 `"$PY" -B "$A/run_gate_a.py" self-test seal` RC=0；真实入口约定 RC=0 仅候选准入，RC=3 全量普查但拒绝准入，其他非零为未完成/硬停；消费者必须另验 §4，不凭 RC 采信。

**B｜消费门及经济语义差异（INV-01 至 08；前置：A3 交付、独立确认研究可评性及用户另批 B）。** 保持原 B 公开入口 `"$PY" -B "$B/run_gate_b.py" self-test orders`、`self-test accounts`（分别 RC=0）及一次 `research-once`。先验用户绑定的 A 终态、清单和接受记录实际 SHA、资源终态及双方实际依赖；再从规则重建 104 对路径、复验 208 实物及 CHECKSUM，离线用绑定分类器重建逐包/全域等式、Q 理由、双掩码、5,036 键并对账。旧失败凭证、旧 `structural_inventory_complete`、仅取得/普查成功、篡改文件或待审未决都不能消费。不运行 A 入口、不重新下载。

继承原 INV-04 至 08：事前 S/SMA20/R7 不可用则两组共同不准申购；事后定盘缺失不得提前跳单，已锁资则保留未决、停该账户，之后无申购或 NAV；仅到账标价缺失不推翻已知结算。原索引覆盖确交及所有包络不明（含 F>K）的两条终值分支。触价和穿透均只从 g 起在 `fill_ok` 的完整柱末确认；全零 C 是已知不可成交，不删共同完整窗。E=已观察确认，I=完整窗无确认，U=未确认且有未知/右删失；恢复率区间 [E/N,(E+U)/N]，N=0 为 NA。Q/S/M 可遮住真实首次，后续 E 只报首次可观测确认。零成交柱不回款、不释放名额，可供估值；Q 不可估值。NAV 缺价时按原规则对现金、锁资、数量独立守恒，不能拼出完整 MDD。仅跑原 32+2 账户；不新增一套旧口径账户。重叠期先验旧口径，再对新旧触价、穿透各按相同键、窗、分母列首达是否依赖全零、推迟、至截止仍无确认及差异日期；未核清的差异不发布研究结果。

## 3. 验收映射（期望来自独立规格，不来自待测函数）

| 任务 / 入口 | 反例或实物；必须观察的结果 |
|---|---|
| A1/A2 acquire、survey；INV-01/02/03 | 构造两包：首包有唯一可定位但待审的坏行，第二包合法。获取两包时分类调用数为 0；离线均被盘点，Q 待审不供价，两项 complete 仍 denied。不可靠起点、末行重复或经上述完整安全验证的空 CSV使整包未决；不得提交此前看似合法的行或造 M。 |
| A2 self-test survey；INV-02/03 | 使用同一生产读取入口，独立构造内存样例（空内容样例都跟一个合法包）：① 唯一、同名、安全且完整的空 CSV → 整包未决、不造 M、后包完成普查；② 错成员名＋空 → 全局 STOP；③ 同名但成员为链接＋空 → 全局 STOP；④ CRC 错误或读取提前中断 → 全局 STOP。②–④ 均不进入内容分类，也不普查后包。 |
| A2 self-test survey；INV-02/03 | ⑤ 记录读取请求及累计实收的测试流：恰达 8,000,000 B 但无可核 EOF → 全局 STOP；每次请求 ≤ 当时余额，余额为零后调用次数为 0。⑥ 安全同名、未超限且 CRC/EOF 完整的合法 CSV → 字节与预置内容一致，进入正常分类。以上为公开自检的用例，不新增测试文件或 Verifier。 |
| A1/A3 acquire、seal；INV-01/03 | 注入来源/路径链接/摘要变更、网络超限及内部日历断言错误：全局停，不按质量问题继续。只有下载、自身 SHA 正确的旧失败 receipt、报告未封存、接受文件缺失、清单未变但某 ZIP 被替换、最后一次写入越预算，消费者均拒绝。 |
| A2 survey；INV-02/03 | ms 和 µs 各做全起点含一短柱：S=1,M=0，不走稠密；左右包各缺一端分别 M=1；重复不能以缺一补一抵消。合法单一倒挂为已认可 Q；倒挂并成交字段矛盾为待审；错来源/错成员仍硬停。旧“所有 e<t、所有内容异常均全局停”断言仅在本 Design 明示处改路由，其余失败义务不删。 |
| A2 survey-once；INV-01/02/03 | 真实 H/2020-12：T=2,976，R=2,957，C/S/Q认可/Q待审/M=2,956/0/1/0/19；0-based 行 1976 原 t/e=1608559200000/1608558440528，差 −759472 ms。该行两用途均禁，前两根完整五零柱可估值不可成交。真实 F/2020-02：T=2,784，R=2,757，2,756/1/0/0/27；比对短柱及两段缺口。真实 O/2026-06：2,880 行复用 H/`run_dense_us_equivalence_check` 的逐行比较逻辑（仅在新 A 中适配读取点：严格 loader 消费已通过 A2 完整性门的同版原 ZIP，稀疏适配消费该门返回的 CSV，不原样调用旧入口）对照 canonical strict loader 与稀疏适配的标的、起止、OHLC、quote_volume；另从原列核双标记。不符硬停排查，不按预期改原件。 |
| B orders、accounts；INV-04 至 08 | L=100、穿透线=100.10；从 g 起三根合法柱 high 依次为 100.20（全零）、100.05、100.12（后两根有成交）。旧两代理均首柱确认，新触价第二柱末、穿透第三柱末。若完整窗止于首柱，新两代理 I、零回款；若另有未知格且仍未确认则 U。不将 gap 之后 E 回填到 gap。 |
| B orders、accounts、research-once；INV-01 至 08 | 缺口 Plan §5 全十类及 Brief Plan §6 未替换的义务继续执行：预热、七日前同钟、不同钟回款、等号/等次数、双分支、跨分区库存、缺定盘停路、缺 NAV 资金仍守恒等。旧口径隔离 161 天：08:15 −2% 四分流 24/132/4/1、17/24，156 笔零奖励系数均值 0.9977187919078122（绝对误差≤1e−10）；R1.2 共同完整 159，15:30 −3% 分流 7/150/3/1、3/7、点库存 4/159。任一旧基准不复现即停，不用新口径掩盖。 |

## 4. 资源、封存与交接

1. **时间与磁盘起点不同于 inventory 起点。** 单写者在写 runner、自检或创建新根之前记录开工 UTC、同机单调时钟和 G 全树逻辑字节；保存仓库 HEAD、暂存/未暂存 patch、未跟踪清单及身份。进入 `survey-once` 时再记同组三值，不覆盖第一组。保留开工到最终封存的墙钟与单调耗时及各阶段记录；时钟缺失或差异无法解释即不得接受。
2. **硬限额。** A 独立 2,700 秒，零外部费用；最多 130 次串行请求，每对象至多一次，间隔≥1.05 秒，超时 15 秒，零重试。每 ZIP ≤2,000,000 B、每 CHECKSUM ≤4,096 B、新 ZIP 实收累计 ≤64,000,000 B、每 CSV 解压 ≤8,000,000 B。按实际收到和失败尝试记账；读取不超过剩余额度，无法确认 EOF 不多读探测。每次写入前预留终态空间，写后更新累计，高水位计 G 中旧 F/H、新根、临时共存及失败文件；O 原地不复制不重复计。**整个项目**逻辑峰值 ≤500,000,000 B，不是净增量，不删除旧证据换额度。范围或预算不足交拒绝/部分结果，不续跑。
3. **最后才接受，不作循环散列。** 报告、runner、授权/依赖、资源过程日志、结果及新增原件完成后冻结并写实际 `SHA256SUMS`（排除清单自身和最后接受记录；O/F/H 由 receipt 的双绝对路径与摘要绑定）。核对清单全项、两份基线、阶段计数、峰值与身份未变。最后的 `acceptance.json` 绑定版本、RUN_ID、三状态、清单实际 SHA、收尾 UTC/单调读数、实收字节/请求、峰值、含自身的最终字节及限额；同目录暂存、预算内定长写毕原子发布，暂存亦计峰值。不得再改已散列文件来补写终态。发布后只读核对实际全树字节、接受记录 SHA、收尾 UTC/单调终点及两种总耗时；把这组终态校验随交接提交，供独立审核并由用户在 B 授权中绑定。任一超限、缺证或实测不符，即使文件已存在亦**无有效接受**。封存前 receipt 的状态只可作为候选，不能独立消费。
4. **交接。** 执行者提供真实命令/RC、封存和前后不变性，交独立会话按 `audit-plan-completion` 审查；合成通过、取得 104 对、甚至取得有效 admitted 都不自动授权 B。Gate B 的独立核查须同时判断可评样本是否足以回答原问题。未来 65 个包的实物摘要、未决形态、全零柱是否影响成交、届时预算余额及账户可评范围均未知；不得用假定结果补齐。保留原研究声明上限，无 Alpha 或执行权限。

## 附录：39 对本地原件的精确读取集合

每行代表恰好两个绝对路径：`<根>/raw/archives/ETHUSDT-15m-<period>.zip` 和该路径追加 `.CHECKSUM`。月/日由所列 period 唯一确定；不得 glob 扩大。摘要分别是 ZIP 字节及 **CHECKSUM 文件自身字节** 的 SHA-256。来源为 O 的绑定 coverage 或 F/H 的绑定清单，并与 H 失败凭证的对象元数据交叉核对；失败凭证不是准入依据。

| 根 | period | ZIP SHA-256 | CHECKSUM SHA-256 |
|---|---|---|---|
| F | 2020-01 | `29bd369f073f5b31720d3a5d34f6b03edf5440fa1069a3ef2bb0fa0b7941471d` | `2b846864d577b71b3cb6a5b48e39263da02085476c9b1ad121eb0ca572f126d7` |
| F | 2020-02 | `0b3d30806c4bb5e61880d006fd3ec8eeaa8da413fc6e158b1f6bafcd8feb0cc5` | `98926ea4a290e150809c7da838639796424a4a241b9b927faf2dc93577062628` |
| H | 2020-03 | `01698aaf54e78df4f41701571abb5907128524c684de4ca95d9855a74bf360f0` | `b7e7665605a2831db51f7503a3f5a1725ca872a47705ce858981c7790ba5fab1` |
| H | 2020-04 | `b72c9f2a6b4a6d52b4dc688639b83cb023d44415ec19e75f9107188eca40a53a` | `bf43e9a483b36983e1d55955df2a4e1415a0ce447613feaa966c06530fc45ffd` |
| H | 2020-05 | `f0883d2159492e9285c74a0245b054aea393a35bc5590d6a55f9190e8a81fd7d` | `39e8587ac2e0d32b5605062336e8dbeed03dd88c5b47ded32e20d0079eaf83d3` |
| H | 2020-06 | `232ff520baa375b6fb5c92dbfa07612104c3b1bf62063ba2ff9e4c10149058be` | `4077544a73e773cbc940b81b59a7c2a236967e06c2e8d284c963401d3a63f8bb` |
| H | 2020-07 | `397a07dfb7cb8d5ace27b074abe47a73bf74c7cd82bcdcf4d5241a2b3389607e` | `8514ec5c07474e25172050a67bbf7b41a8a03b63948ef6a9df62b183b1be86c0` |
| H | 2020-08 | `658dfdbeb68a7c691cc253a97aa275fede546159e0b2815e300606b2617308cc` | `f47ca4b53fc3df59bc09a2a1adecda858b82b8c37e0d232dc7c431581876988e` |
| H | 2020-09 | `a70e210c356176d89757fc0f4f522144c6046425e725375f7d157ea80e1369de` | `77dff7342cff2c30912aee8e551e2441ac9afc74a710070f271e48c32c66a6c3` |
| H | 2020-10 | `1464a6821df78bd8adfc545e1657d8e7ce6b953ec27d3fe91ec9f548902acfbd` | `694fdf14b595fcf3877b3c2a3aa6d6d51c923eaa524751d6dead61d32b5f57de` |
| H | 2020-11 | `e048dde908e906136b83143e16301f529fb92faa21587a9fe158558925dd6641` | `6ba9351755cdab00ff623a78aa66a89a833a0694acb013bc4cc496c7cb37c1d9` |
| H | 2020-12 | `947e21b6ee307cdbdc1dc22a556ebd5c553d1fd127993bef46ff6e085c949992` | `8d99eff7acef54fddc2d0eb4a30cb5449e2fa901ac263f8d926abf4ac49b5a99` |
| O | 2026-06 | `be1199a81d8064fe6193f2993de58f75f4a57fd9ca11a5e8c7c7ba2ca50fa9ce` | `292acd5e9d312863267fc301a8bebb994c6924d799abc1f5348e1499ce3b0bbd` |
| O | 2026-07 | `d4742ef1a072a4662f371ddd56b4388fb2af68310c70831ccfadda89bd29b8c8` | `9aa82af675e45f96694c7f8ed602a0c175f917ab97f21746cda96913cc8d5926` |
| O | 2026-08 | `9fee5627c59a8eba386ea8574db136dced264ffb0c41e69975008a25d6e18ebb` | `38cba5c033d81196de1ab38843d47b9289562d407838fe9c3e8f0c0faa870dd9` |
| O | 2026-09 | `88bb25ae0989bc335a1a1eb0e661a32b3984369ff94b6e8db888a82e916b4b1f` | `86f4d3015356d7fb9bc649c29b68ed65af983aeb51ae44081f8c4b9373d15166` |
| O | 2026-10 | `d7998e6cb9c3992b8862e66b5d665231aa4b63482cca9ee070a624e7e3e6f693` | `048acbd09f2521853f103a07a4869f57dade0cc25c998209619f841b76db3bc8` |
| O | 2026-11-01 | `d3f92e198e64b9f56918700738aa31fbd4724a13cc661da58433e3c69ce09c1c` | `9cb3dcd1aab74b2d64226445dff9dea21bf797444d97e865d0cafbd0e7f88fb7` |
| O | 2026-11-02 | `5b1a2b6ec177487daf8c97d8a5545cd4488f592dddf91aa948cd639b5fffefec` | `7824f8a7bdae9d9d3d70ae4b00c4763507b676b66faafed99cb669052e47d66e` |
| O | 2026-11-03 | `50d6989b2471d7bebbcb663a0f030de7a5e07b1e5890c96e7bef3f3ae8dda0ae` | `b9b75644395c891d85d6d007f871c36989c178ca10706839066298ed5cb353ae` |
| O | 2026-11-04 | `cd9be6f878dc4acb14848df29503a6b79c8ec13b711d5462f42e4a015edb7485` | `00cadb50f836c785775fd1a3e9d52516aeabc28b4f7eafec5282a4b978ebedf2` |
| O | 2026-11-05 | `9c4de0c7e94a4ff209c9283085ff6ec4173771d7dbbd617f987b47e687736572` | `565e03e2dd0d718fe7f1c420e8c8b74a68a0ca9c56d1fcfb10490e3914c1d7a4` |
| O | 2026-11-06 | `1cbb5dde0143c301bf6d115eb8896877ee7f56574c0be3bb0f69af5f35a68000` | `6356f9cecde38b10cdef772f038d22582b0cdedef608ab146c175a1c27ff2b65` |
| O | 2026-11-07 | `c40cadb42e9961789c306371db198ac62deba5175d26e3d13b8e2b17c15198d2` | `1cf66c08456089cb6fb0e5c43371fa988860cf6b15dccd25cbf29ca1e4f6da80` |
| O | 2026-11-08 | `824245eb63fec8a6fe4ac55ef878a6cc861922e3fbb423889432338e653cfbc5` | `db8fc8abaf46a8bdd21c9166ad4a52c232fe299c8a9834bcaa0d50cf7791b674` |
| O | 2026-11-09 | `b5b50c386a7dbb327d657ee912f6a2e94903483386a5a65c6ddaa9367d2129a1` | `03c5521825acb242af8a52235fc646cef0b683751f90ad88c7cfa7caa93626d2` |
| O | 2026-11-10 | `e7f95d901681e2140a8e08bb719070c50f38ec2e7dfb1bd1f80d72336534bada` | `54ba543cc19843ba61058d690eae79579a34d7ebcae082e1f5c35b0b592dd020` |
| O | 2026-11-11 | `7c935727d9a68836cf055a93818683f82a5a64dac2523bfbea75f2c2ba4785f3` | `1dd475021fda824c79582c6fbe25803504d37a700e593d566007949d26e8bcfd` |
| O | 2026-11-12 | `670a7aa6ff12a3eba7218e70bb00fe09bcf4dcbe7a5c0e7d23870d3a59ffdd5f` | `f4c74017eb84b5994c84f426a0365e5db438b92be879fadc45232faf77e7b939` |
| O | 2026-11-13 | `01d13b3cdec4b0af087f2d66bc3470f6400eb039f98ee46c4d2e8c973bf80833` | `b1b71ea19096766ba3585b21fb7fd6e10913435db41789df4b367991460d2756` |
| O | 2026-11-14 | `57908a9e92bfe3bc0a544954e3d3d4d77bbfe05444561e076edce12b0f038d73` | `21b5c83f19e4654ff33ab9d14ddf21be8767120af1b853918b9b6965828fe367` |
| O | 2026-11-15 | `3d90abaeaca42c0d50ef9d1b3333059da64979684fcf80b4d7c0cde643efbe2c` | `3d6139aadb8fbae38a745d54b46306c69bca1af0721ebbbdfb1ec809828ca50a` |
| O | 2026-11-16 | `0f750d8c1469b640bea6a53ddab50474f6a483714dae6cb486a818cb7f3d6c60` | `c1c3dbcfe3279a5661eb2daa99607224536f89667dc4ae62bea49fd65024e03c` |
| O | 2026-11-17 | `ea063d770d020241b2d6a02564cebcd0c2055c90585e194dc25cfbdb319b6121` | `5ffdf6bdebd2dd3127e7431ea3785dedba6cd7394667aef9570e55fdced9db18` |
| O | 2026-11-18 | `de9466c66fb9b8f39844703fd2a7376a5e182f8581906714ac2c46f412d3784d` | `6b6482c871e51f0aa21275fe20d237e853e38f176e808756f0625ab85af5832e` |
| O | 2026-11-19 | `10a8296289e3aafcb1060afa480b0d910e0ce6217a44bb855e3f76ef7d131640` | `652bc3967440477e9d36b1fba656ceda2908913b5479144ae444a3763cec3fcf` |
| O | 2026-11-20 | `7f0a9591a035801a8a804afd80d6640c556adeecd3cbb7d17b7bfae6edfee1a7` | `8792d6cd7014378caed146661c9ef3fc942b38fb83f00a4ef29e2cf81a9a52b3` |
| O | 2026-11-21 | `a92d9ea9a88717ad30595775194beb7e0ed81f066f0744d9a8f7db045374ab7f` | `ac4013a5ed88cdf20f206b00ef1b40af8d9a4a9beb1f2b09b71d4ed83efb80c6` |
| O | 2026-11-22 | `ee6c6f9a5ed5789a1e41da14fccfd3cf7ec98cc94fdc1cda916543941ec67787` | `4b585e1e68c07dceef638be396f334fdbcde220a132bc254c05cbb11b9b6dc4a` |

特别说明：H 的 2020-12 对象保留两件摘要，但失败行的 `checksum_parsed_digest` 未回填，不能据此声称旧运行核准了该包。新 A 仍须读取所授权的两个实物独立核对 CHECKSUM 文本所指文件名和摘要，并做 §3 的真实结构复验。

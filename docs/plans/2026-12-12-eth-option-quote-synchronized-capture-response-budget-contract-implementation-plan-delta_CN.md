# O1-A 响应预算契约 | Implementation Plan Delta

2026-12-12 · Model A · 待 Model B 审核。只落实获批 Design Delta 对 `P0-02 / R3-02` 的修订：用发送前固定的端点额度替代响应前缀猜测，让读取、硬停、保存和消费各自可对账。**本文件不授予实施、联网或真实采集权限。**

## Allowed Change Scope

`R=/Users/tanshuai/Desktop/AI-test/crypto-alpha-lab`，`G=/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-12-eth-option-quote-synchronized-capture`，`V4=G/20261212T085106Z_remediation_v4`；候选唯一新离线根 **`W=G/20261212T085106Z_remediation_v5`**（修订标识，非真实观察 RUN_ID）。编制时 W 不存在；另行批准实施后再核验 W 及祖先，若存在或路径/链接不符即停，不换根或续跑。

| 类别 | 白名单 |
|---|---|
| Allowed implementation paths | 只可从 V4 的实际字节派生、局部改 `W/capture_o1.py`。 |
| Allowed verification paths | 同一 runner 内现有 `self-test`；离线假子进程、合成夹具及 RED/GREEN 检查日志只在 `W/tmp/`。 |
| Allowed documentation paths | 当前仅新增本 Plan；实施交接仅写 `W/verification.json`，无仓内修改。 |
| Allowed generated/runtime artifacts | 上述纯离线验证产物；真实 `authorization.json`、观察目录和采集产物：none。测试授权仅由既有隔离夹具生成，不放到真实入口可消费位置。 |
| Affected but unchanged | 原 Brief Plan、Design Delta、O0/勘误、v1–v4、共享代码、配置及安全开关；开工/交付实算摘要，报告不变性。 |
| Forbidden | 运行真实 `capture`、联网、下载、发起操作授权、接触账户、增写独立 Verifier/客户端/数据库、越界写入、全库格式化、删除旧证据、Q1/O1-B/R2/R3、commit/push、部署、paper/live。 |

## 1. 冻结身份、开工门禁

| 对象 | SHA-256（编制时实算） |
|---|---|
| [获批 Response Budget Design Delta](../designs/2026-12-12-eth-option-quote-synchronized-capture-response-budget-contract-design-delta_CN.md) | `272f897a0c5cb8408f26bf9c395e0ad460b87aeb76f22f2b448c3acce76fd954` |
| [原 O1 Brief Plan](2026-12-12-eth-option-quote-synchronized-capture-brief-plan_CN.md) | `cc3bb07ffbcd6f062809ba9e58ef6a10c1d7e76c38a90937f759066c12170c5f` |
| V4 的 `capture_o1.py` / `verification.json` | `2dffced25f95ee9a344bc3af90adb5f5b027ee7f1b04e515fa0a983ca4a27b26` / `3c3ad698be538e9e0a1cdcfbab6526c1f07eb37eb633bbee79dd37f177dc4bfe` |
| O0 / 勘误 `SHA256SUMS` 自身 | `20b6f2da72a658a99d3ef4283ce14d0b9224263f0d12e37924501d7372083d2b` / `eb0191d19e5910ac713e1c32711272bf49ee04841bea42e510ae418171ed6f89`；按 Design §1 两根逐项复验 5/5 和 2/2。 |

**开工前。** Model B 通过本 Plan、用户明确批准实际 Plan SHA 和上述离线根后，记录批准原文、`BASE_SHA`、已暂存/未暂存 patch、未跟踪路径及摘要、v1–v4 实物与 O0 身份、仓库风险开关；v1–v3 预期摘要用已绑定 V4 `verification.json::prior_versions_immutability`。按 V4 的 `identities` 复验既有解释器/传输路径、版本和 SHA，不安装或换工具。身份、授权、路径和余额无一可默认为通过。留存唯一用户批准文本，不以执行者自评替代。

**工时及原限额。** V4 记录累计 49.37 分钟，原建议上限 60 分钟，参考余量 10.63 分钟。开工前与实际已耗对账；该差不证明仍全数可用，也不获准自动续时。离线适配、RED/GREEN、独立对账交接均纳入剩余额度；不足即留证停止。Design §4 的单场、请求、并发、超时、窗口、时钟、5,000,000 B 磁盘峰值及零费用全部保持；本离线实施的**真实网络调用上限是 0**。

**统一验证命令（只在后续获批实施时运行）。** `cd "$R"`，`PY="$R/.venv/bin/python"`（先确认解析到 V4 记录的实物），经白名单创建 `"$W/tmp"` 后：

```sh
TMPDIR="$W/tmp" "$PY" -B "$W/capture_o1.py" self-test
```

保存实际命令、退出码与结果 JSON；RED 应为 RC=1 且为指定断言失败，GREEN 应为 RC=0、`failed=0`、`skipped=0`、`real_network_requests=0`。无网络或错身份不能成为“预期失败”的假证据。保留原真实传输禁用和安全开关，不运行真实命令作负测；对外行为通过上述离线入口驱动原管道及原控制器。

## 2. T1｜实际管道读取 → 即时硬停（INV-R1、INV-R2）

**前置：** §1。**位置：** `W/capture_o1.py` 的 `TransportResult`、`run_curl_subprocess_transport()`、`TransportSession.execute_request()` 和同文件自检 C3/C5/C6。

- [ ] **RED 优先。** 给现有假子进程扩充 D-01–06、D-08，先在 v4 派生副本用统一命令重现未知长度超 1 B、转义错误前缀误判，以及头尾同块的计数差。按独立造出的 header/body 帧、fixture 长度和管道实际返回字节对账，包括未保留字节、普通循环与子进程先退出的分支；仅发已分类 `TransportResult` 不能证明无超读。D-03/04 使用合法 JSON-RPC 错误体和已知限制码，含字段重排，不从待测解析器生成预期。
- [ ] **固定预算和读闸。** 发前核对 URL 与 `endpoint_kind`、批准额度是同一对象：唯一目录 2,000,000 B，每个 book 32,768 B；错误返回不改额度，未知端点拒绝。复用现有 curl 单子进程、有界头内存和回收，不动 TLS、时钟、间隔、前发意图/时限重验及零重试。把普通读、退出排空、头尾混合交给同一剩余字节判定；实际 body 与尚未确认为头的字节保守扣款，夹具见 D-02/05/06。满额后不做 1 B 探读或隐式排空；现有证据不足以证明完整就停止回收并记不完整，不新建 EOF 探测系统。删 `_prefix_proves_normal_result_list()`、动态 `eff_error_cap/current_cap` 升级路及对应事后旧上限重标。
- [ ] **原安全优先级。** 完整正常/错误仍走既有严格 JSON 解析及 `_is_jsonrpc_restriction_error()`；移除以 `_prefix_indicates_jsonrpc_restriction()` 猜测不完整 JSON 的路径，不完整且无法排除限制仍硬停。已知 HTTP 451/429/401/403 或确定的限制错误为 `source_locked`，否则响应不明为 `response_unresolved`；两者均不因超限、丢字节或写入失败降级。对首次限制/不明之后的实际 transport 调用计 **0**，保留原明确未开始响应故障路由，R3-01 零磁盘头临时件不变。
- [ ] **验收。** 运行统一命令，核上述 D 子情景通过，保存读前余额/实际 pipe body 读数和限制调用证据。T2 尚未完成时，遗留失败只能是记录中明确归属 T2 的 RED；其它非零退出停止，不得说 T1 或整体已完成。

## 3. T2｜原文落盘 → 证据消费及双重绑定（INV-R2、INV-R3）

**前置：** T1 管道与硬停验收。**位置：** 同一 runner 的 `run_capture()::_persist_attempt`、请求/收尾凭证、`validate_authorization()`、`load_and_verify_observation()`、现有自检；仅写白名单内产物。

- [ ] **RED。** 在同一入口加 D-07/09/10：目录错误实际读 60,119 B、保存前 32,768 B；已确认完整时以独立 SHA 核对两段，差 27,351 B。分别注入头尾同块、决定性限制信息在前缀之后、写盘/封存失败、缺或换 Design Delta 摘要、只绑定旧 Brief Plan。绑定无效需零调用；硬停保留，任何无成功封存或不合格样本均不产生 S/X。
- [ ] **分别记录读、存及物理未测。** 从 T1 真实计数到请求记录、验收汇总及末写凭证同步写 `application_body_bytes_read` 和 `persisted_body_bytes`；逐尝试直接求和，不用 `max(len(...), ...)` 或保留 body 长度回推。头边界不可核则保留已知数/未归属及保守上界，不以零代替未知；失败成件及临时磁盘按 Design §3。新版本以规范字段为准，不再写 `wire_body_bytes_read` 冒充网络字节；核对原 `bytes_received` / `total_bytes_received` 写入与读取点，若需历史别名只允许新版本显式同义值，不作为消费兜底。物理接收未测。
- [ ] **只在保存处裁剪。** 复用 `atomic_write_bytes`、原磁盘预算跟踪、清单和成功凭证单向发布。完整合格目录保存全量原字节；错误、不完整或无法分类只存 ≤32,768 B 真实前缀，不重序列化。分开记录传输完整性、保存截断/原因、可核的实际文件长度及 `raw_sha256`；`complete_response_body_sha256` 仅有完整读取证明时才给，不可核时为 null。写坏的文件路径或预计算摘要不能冒充已保存证据。已知限制在写前生效，保存的限制事实与派生字段分开；尾部证据不能独立核实则标未核清，绝不授权继续。原 R3-03 不改为先发布后撤销；验证写失败时生产返回、重读与消费者都拒绝。
- [ ] **双重身份与消费。** 在既有校验入口及消费端的摘要检查落实原 Plan + 本获批 Design Delta 的路径和实际 SHA；在离线验证记录另绑定本 Plan Delta 的实际 SHA、V4、W、最终 runner 和工具身份（不在 runner 写自身摘要）。保留原授权及消费门禁，不对 v1–v4 迁移或回写。新消费者重验两份规范计数、端点限额、不完整/截断标签、文件实际长度/摘要及原 `complete`/配对/时序/S/X；缺少新口径字段、原件未齐或限制终态未核清即拒。**本次不创建真实操作包**；未来若另获批，由用户另绑唯一真实根、RUN_ID、时点、新额度、三份文档和最终 runner/工具的实际身份，旧授权不得继承。
- [ ] **GREEN 并核覆盖。** 运行统一命令：D-01–D-11 全覆盖，真实调用 0。D-11 核原 **43 项**名称/义务逐项有对应，不强制只能 43 个输出项。只替换 C5 非 200 目录的旧读取上限断言、C6(b) 动态额度断言为设计规定的固定读限/严格存限/硬停组合；保留 C3、C5 其他项、C6(a/c/d) 及其它已关闭义务。记录旧→新断言和原因，不能只删旧断言。G1 用已验 O0 节选核字段；约 651 KB 目录使用独立合成完整体，不冒充 O0 原始 wire 层或真实联网证据。

| 不变量 | 任务及独立验收证据 |
|---|---|
| INV-R1：事前额度、实际上限 | T1，D-01/02/05/06：在两个端点的不定长满额及 +1 B 证明零余额后实际读取次数为 0；全场理论体上限 2,131,072 B，不以持久化大小自证。 |
| INV-R2：限制/未知优先、零后续调用 | T1 D-03/04/08；T2 D-09：完整/不完整和写盘失败的优先级并存，真实输出来不及写不成放行依据。 |
| INV-R3：误差可复核及一致消费 | T2 D-07/10/11：独立体长/前缀/完整体 SHA、真实落盘/凭证/S/X、绑定及 43 项回归；不增加独立 Verifier（Rule 17）。 |

## 4. 停止与交接

最终另用 `"$PY" -B "$R/.agent/tools/anti_shortcut_scan.py" --base-sha "$BASE_SHA" --all-lines "$W/capture_o1.py"` 做单文件静态门禁，记录实际 RC（预期 0，警告逐项处置）。仓外路径必须显式传入并全行扫描，不接受默认 Git 差异扫描零文件。

工时不足、身份/预算/管道/消费断言失败、需要新增 I/O 基础设施或改变 Design 语义时立即停止；按 Rule 16 区分本地缺陷、范围外和规格冲突，不弱化安全条件换 PASS，不重置工时。实现者只交 `W/verification.json`（命令、RC、RED/GREEN、实际计量和独立期望、原件及仓库前后对账、最终 runner SHA、预算耗用和剩余证据缺口），不自审宣布完成。Model B 之后按 `audit-plan-completion` 定向核对 R3-02、直接影响边与回归，不重开无关已闭项。即使离线验收通过，也不能证明现实 Deribit 接口或同步采集可用。

当前仅 Plan 待审；`implementation_allowed=false`、`network_execution_authorized=false`、`real_capture_allowed=false`、`quote_collection_authorized=false`、`RISK_LIVE_TRADING_ENABLED=False`。

# 普通永续资金费条件价格信息诊断 — Implementation Plan

日期：2026-11-28；状态：`DRAFT_FOR_INDEPENDENT_REVIEW`。本文件只安排实施，不表示已经获准实施或获取数据。

## Allowed Change Scope

| 类别 | 精确白名单及边界 |
| --- | --- |
| Allowed implementation paths | 新建 `src/research/perpetual_funding_conditional_price_diagnostic.py`（下称 `CORE`）；新建 `scripts/run_perpetual_funding_conditional_price_diagnostic.py`（`CLI`）。 |
| Allowed verification paths | 新建 `tests/research/test_perpetual_funding_conditional_price_diagnostic.py`（`UT`）；新建 `tests/scripts/test_run_perpetual_funding_conditional_price_diagnostic.py`（`CT`）。 |
| Allowed documentation paths | 本 Plan 的起草/审核修订；获批实施后为 `none`，不得由执行者改变获批 Design/Plan。 |
| Allowed generated/runtime artifacts | `.git/plan-execution/perpetual-funding-conditional-price/<IMPLEMENTATION_RUN_ID>/` 仅保存批准、基线和验证记录；新建 `/private/tmp/funding-conditional-implementation.*/` 保存测试输入、日志、清单和审计临时产物。Task 4 才能新建 `/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-conditional-price/<RUN_ID>/`，保存官方原件和研究输出；精确目录在 Task 3 binding 及 Task 4 批准中绑定。 |
| Affected but unchanged | 获批 Design、`AGENTS.md`、L0/L1/L2、`configs/base.py`、`src/risk/limits.py`、roadmap；下文只读 HTTP helper 及其自测；旧来源证据。检查摘要/基线不变，HTTP helper 运行原有合成反例及新适配回归。不要求无关联的 D/F 或全库测试。 |
| Forbidden | 白名单外修改、修改旧 helper/旧证据、新增共享配置或策略阈值、依赖安装、全库格式化、更新 Graphify、真实数据入仓、自动重跑取数、`git add/commit/push/reset/checkout/clean`、SSH/部署/生产启停、Producer 启用、paper/live/执行引擎操作。 |

## 1. 权威、目标与四任务边界

唯一研究权威：[获批 Design](../designs/2026-11-28-perpetual-funding-conditional-price-information-exploratory-design_CN.md)，SHA-256：

```text
1c3d596ad28cbc81e496aefeb453789ee438ca9bccfee94c9d216f6f813cf920
```

批准依据为用户本轮原文“我批准 Design：……（上述 SHA）……本次仅批准该 Design”；Design 中保留的草案状态是历史编写快照，不覆盖这条批准，也不因此授予实施权限。本 Plan 自身 SHA 必须在独立审查后由用户精确批准；不一致即 `STOP=design_authority_mismatch` 或 `STOP=plan_authority_mismatch`。

目标是交付一次**固定六币、固定年度、价量基准之外的历史资金费负向条件关联诊断**，不是预测回测、全市场选币或可交易收益研究。模型、方向、期限、分流和权限均继承 Design，不在 Plan 中重新选择。

| Task | 独立可验收的垂直切片 | Dependencies |
| --- | --- | --- |
| 1 | 固定对象目录 → 有界 HTTP → 严格来源解析与离线反例 | 先核对本 Plan/Design、预算和执行基线；仅本地代码与合成测试。 |
| 2 | 合法来源记录 → 日度账本与三个有效集 → 可手算标签/现金流 | Task 1。 |
| 3 | 共同面板 → 固定回归/周簇诊断 → 分流；全链合成验证并生成 source binding | Tasks 1–2。 |
| 4 | 单独授权 → 官方取数/自身来源核验 → 一次真实分析/交付 → 独立审计 | Tasks 1–3 独立验收、预算余额核实及新 binding 的真实运行批准。 |

Tasks 1–3 不联网、不读取真实行情 ZIP/资金费正文、不构造真实标签或拟合真实数据。已有样本在此阶段仅通过 Design 内的摘录及摘要定位，真实字节兼容性留到 Task 4；不能将合成通过冒称官方来源已验收。实施批准也不自动包含 Task 4。

## 2. 已核实复用能力与环境

### 2.1 必须落实的主要复用

旧预审根：`/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-data-readiness/20261128T021834Z`，下称 `PRE`。

| 能力/来源 | 实际接口、调用位置和适配边界 |
| --- | --- |
| `PRE/helper/preflight_probe.py` | SHA `dc75ff47e620bafe0d9d567820ef5337a26e9efc696afe574a74d7d7ff4d16a1`。`BudgetedHttpClient.fetch()` 已有发送前计数、严格限字节读取、失败留痕、最多一次临时重试和 403/429/451 停止；`_append_ledger()` 保存记录，`inspect_kline_zip_streaming()` 核对 CHECKSUM 并有界检查 CSV。新 CLI 必须实际调用，不复制一份简化 HTTP 实现。 |
| 本轮 `FundingHttpClient` 窄适配 | 在 CLI 内继承上述类，只覆盖 `_pre_send_checks(url, method, category, funding_page_no)`，先核对本轮固定 URL/参数/分类，再调用 `super()._pre_send_checks(...)`；拒绝请求也用原 `_append_ledger()` 留痕。旧允许的文档/CMS/S3 等 URL 本轮全部拒绝。不得覆盖发送、读取、重试或异常日志主体；构造器显式传入本轮全部配额。 |
| `PRE/helper/verify_helper_synthetic.py` | SHA `f60bf29fafb1f6f11a7fed0f85326b18af13363cdad584d8112178f502731f7a`；原 8 个合成案例重新运行到新的临时目录，不改断言、不写回 PRE。新适配另测固定来源与新配额。 |
| 标准库与现有 NumPy | 使用 `csv/json/zipfile/hashlib/datetime`、`numpy.linalg.lstsq`、`numpy.quantile(method="linear")`；不手写逆矩阵、重造分位算法或新增回归库。 |
| 旧研究只作边界参考 | `scripts/fetch_funding_history.py` 有目录创建副作用和固定三次结算年化；旧 Stage 1.3 parser/统计绑定五币现货、15m 和旧区间，不能作为本轮 1h 永续模型直接调用。旧 launch OLS 是 Parent 前推预测，不是本轮双向固定效应。上述入口均不导入/运行，不复制旧治理流程。 |

旧 helper 顶层只有定义和常量，未发现取数/建目录调用；CLI 在核对精确文件位置、非链接祖先和 SHA 后，以 `importlib.util.spec_from_file_location` 加载，注册模块名后执行定义，不能从不受控 `PYTHONPATH` 解析同名模块。其默认 80 次/6 ZIP/64 MiB **不能继承**；只复用能力，不继承旧授权或余额。若此单一适配做不到，按 Rule 16 停止，不静默重写或复制整份 helper。

`inspect_kline_zip_streaming()` 返回检查统计而非全部价格记录。CLI 随后为面板再做一次有界 CSV 解码，二次解压同样计入同一 256 MiB 累计额度；不把旧检查器的 gap 统计当成来源损坏，也不能忽略其重复/乱序/不可解析统计。CHECKSUM 必须精确匹配目标文件名，CSV 必须为预定单成员，无路径穿越/链接；新解析补齐语义检查，不削弱旧预算逻辑。

二次解码按 `min(65536, remaining_unzip_bytes)` 分块，先累计实读字节到同一 client，再解析内容；不得 `read(remaining+1)`、无界 `read()`、遗漏末尾无换行记录或重复解码却重置额度。到限额时以已知成员大小/读位置判断完整性，不额外读取一个字节试探。完整路径检查先检查未 resolve 的祖先，再核对解析后位置；读取前与发布前使用同一检查，不能只复算 SHA。

**EG-01 源码补证。** 以下为上述两个已绑定 SHA 文件的最小相关摘录；各段保留原始内容和原行号，彼此不连续，不是新实现。`__init__` 由 dataclass 生成，配额和锁定对象是构造实参，不是在父类中写死的三探针名单。作者在零联网、只写临时目录的探针中，向同一原类传入新配额和六币窗口，六个资金费 URL 及一个 ETH ZIP 均通过父类门禁；7 次 fake transport 调用计为 7 次尝试、1 次 ZIP，两次检查同一合成 CSV 累计解压 324 B（每次 162 B）。原自测以未优化 Python 运行，8/8 通过。这只证明父类接口兼容，不代表未来子类/CLI 或市场来源已验收。

<details>
<summary>EG-01：原文件关键源码摘录</summary>

`preflight_probe.py:253–269`，dataclass 构造字段；传输可注入用于合成测试，真实运行仍使用原 HTTPS transport：

```text
@dataclass
class BudgetedHttpClient:
    ledger_path: Path
    max_attempts: int = MAX_HTTP_ATTEMPTS
    max_kline_zips: int = MAX_KLINE_ZIPS
    max_dir_listings: int = MAX_DIR_LISTINGS
    max_total_bytes: int = MAX_TOTAL_RESPONSE_BYTES
    max_single_bytes: int = MAX_SINGLE_RESPONSE_BYTES
    max_unzipped_bytes: int = MAX_TOTAL_UNZIPPED_BYTES
    min_interval_sec: float = MIN_REQUEST_INTERVAL_SEC
    timeout_sec: float = REQUEST_TIMEOUT_SEC
    transport: Callable[[str, str, float], RawTransportResponse] = _default_https_transport
    clock: Callable[[], float] = time.monotonic
    sleeper: Callable[[float], None] = time.sleep
    allowed_cms_article_codes: set[str] | None = None
    locked_kline_urls: set[str] | None = None
    locked_funding_windows: dict[str, list[tuple[int, int]]] | None = None
```

`preflight_probe.py:167–180`，`validate_allowed_url()` 消费传入的窗口及 URL 集，而非旧探针固定对象：

```text
            if locked_funding_windows is not None:
                allowed_wins = locked_funding_windows.get(sym, [])
                if not any(w_start <= st_ms <= et_ms <= w_end_inc for (w_start, w_end_inc) in allowed_wins):
                    raise BudgetStopError("unauthorized_url", f"fundingRate {sym} [{st_ms},{et_ms}] outside locked unit windows")
            return
        raise BudgetStopError("unauthorized_url", f"fapi.binance.com path not allowed: {path}")

    if host == "data.binance.vision":
        m = _KLINE_ZIP_RE.match(path)
        if not m or parsed.query:
            raise BudgetStopError("unauthorized_url", f"data.binance.vision path restricted to UM 1h kline ZIP/CHECKSUM: {url}")
        if locked_kline_urls is not None and url not in locked_kline_urls:
            raise BudgetStopError("unauthorized_url", f"kline archive URL not in pre-locked sample table: {url}")
        return
```

`preflight_probe.py:302–309`，`_pre_send_checks()` 将实例的锁定参数传入 URL 验证器；其后第326行起使用 `self.max_attempts` 等实例配额比较：

```text
            validate_allowed_url(
                url,
                category=category,
                allowed_cms_article_codes=self.allowed_cms_article_codes,
                locked_kline_urls=self.locked_kline_urls,
                locked_funding_windows=self.locked_funding_windows,
                funding_page_no=funding_page_no,
            )
```

`preflight_probe.py:401–424`，每个 `_single_attempt()` 经虚方法门禁后，在发送前计数；子类应只追加准入并调用父类门禁一次，不能另发请求：

```text
        self._pre_send_checks(url, method, category, funding_page_no)

        now = self.clock()
        if self._last_attempt_ts is not None:
            elapsed = now - self._last_attempt_ts
            if elapsed < self.min_interval_sec:
                self.sleeper(self.min_interval_sec - elapsed)

        # Count attempt BEFORE sending so failures/timeouts are always accounted
        self.attempts_used += 1
        attempt_id = self.attempts_used
        if category == "kline_zip":
            self.kline_zips_used += 1
        elif category == "dir_listing":
            self.dir_listings_used += 1
        self._last_attempt_ts = self.clock()
        fetched_utc = _utc_now()

        raw_resp: RawTransportResponse | None = None
        buf = bytearray()
        bytes_this_attempt = 0
        try:
            raw_resp = self.transport(method, url, self.timeout_sec)
            status = raw_resp.status
```

`preflight_probe.py:650–669`，`fetch()` 的临时重试重新进入同一 `_single_attempt()`；`BudgetStopError` 不重试，不能绕过累计门禁：

```text
            while True:
                try:
                    res = self._single_attempt(
                        current_url,
                        method=method,
                        category=category,
                        funding_page_no=funding_page_no,
                    )
                except BudgetStopError:
                    raise
                except (OSError, TimeoutError, socket.timeout, http.client.HTTPException) as exc:
                    if retries_used < MAX_TRANSIENT_RETRIES:
                        retries_used += 1
                        continue
                    raise BudgetStopError("transient_network_failed", f"{type(exc).__name__}: {exc}") from exc

                if res.status is not None and 500 <= res.status < 600 and retries_used < MAX_TRANSIENT_RETRIES:
                    retries_used += 1
                    continue
                break
```

`preflight_probe.py:688–694`，ZIP inspector 的实际接口：

```text
    def inspect_kline_zip_streaming(
        self,
        zip_path: Path,
        *,
        checksum_text: str,
        expected_zip_filename: str,
    ) -> dict[str, Any]:
```

`preflight_probe.py:737–747`，解压余额和累计数来自同一实例；第716行另有成员声明大小的提前检查。下面旧异常详情中的“64 MiB”是历史文案，实际限制由 `self.max_unzipped_bytes` 决定；本轮保留原详情并另报实际配额/计数，不按文案推断额度：

```text
            with zf.open(csv_name, "r") as raw_fh:
                remainder = b""
                while True:
                    remaining_unzip = self.max_unzipped_bytes - self.total_unzipped_bytes_read
                    if remaining_unzip <= 0:
                        raise BudgetStopError("unzip_byte_budget_exhausted", f"exceeded 64 MiB unzip cap on {csv_name}")
                    chunk = raw_fh.read(min(STREAM_CHUNK_BYTES, remaining_unzip))
                    if not chunk:
                        break
                    bytes_unzipped_this += len(chunk)
                    self.total_unzipped_bytes_read += len(chunk)
```

`verify_helper_synthetic.py:348–357`，输出根来自调用参数；本 Plan 传入 W 下的新目录，不能传 PRE：

```text
def main() -> int:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = run_all_cases(out_dir / "synthetic_ledgers")
    (out_dir / "synthetic_verification.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0
```

</details>

### 2.2 固定实现细节

当前基线 `1ccde532716d8b00de55e54b8cdc9efb49e0d2b4`；当前仅 Design 和旧 Brief Plan 为既有未跟踪文件。本 Plan 保存后也属于实施前既有文档。执行前重新核对并保存所有既有未跟踪内容，不能把空 tracked diff 当作无基线变更。

固定 `REPO/.venv/bin/python`，实测 Python `3.11.14`、NumPy `2.4.6`；解释器实际目标为 `/Users/tanshuai/.local/share/uv/python/cpython-3.11.14-macos-aarch64-none/bin/python3.11`。binding 记录两种路径和版本；不匹配即停，不安装依赖或另起解释器。RNG 为 `numpy.random.Generator(numpy.random.PCG64(20261128))`；对升序非空周集合生成 `rng.integers(0,K,size=(10000,K),dtype=numpy.int64)`，不在分半/留一中另做 Bootstrap。

所有拟合用 `lstsq(..., rcond=None)`；按该版本返回秩分别要求 M0=3、M1=4，系数有限，不加 epsilon、不标准化后改变系数单位、不按结果更换 `rcond`。记录默认机器精度秩规则、奇异值和条件数；控制后资金费无可辨变化如实 `not_estimable`。

## 3. 执行前基线与统一命令约定

**本节及后文命令只供未来获批执行，不在 Plan 起草时运行。** `APPROVED_PLAN_SHA` 必须取自届时实际用户批准，不能用当前文件自行计算值代替授权。

```bash
set -euo pipefail
export REPO=/Users/tanshuai/Desktop/AI-test/crypto-alpha-lab
cd "$REPO"
export PY="$REPO/.venv/bin/python"
export CORE=src/research/perpetual_funding_conditional_price_diagnostic.py
export CLI=scripts/run_perpetual_funding_conditional_price_diagnostic.py
export UT=tests/research/test_perpetual_funding_conditional_price_diagnostic.py
export CT=tests/scripts/test_run_perpetual_funding_conditional_price_diagnostic.py
export PRE=/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-data-readiness/20261128T021834Z
export H="$PRE/helper"
export DESIGN=docs/designs/2026-11-28-perpetual-funding-conditional-price-information-exploratory-design_CN.md
export PLAN=docs/plans/2026-11-28-perpetual-funding-conditional-price-information-implementation-plan_CN.md
export DESIGN_SHA=1c3d596ad28cbc81e496aefeb453789ee438ca9bccfee94c9d216f6f813cf920
: "${APPROVED_PLAN_SHA:?STOP=missing_actual_plan_approval}"
test "$(shasum -a 256 "$DESIGN" | awk '{print $1}')" = "$DESIGN_SHA"
test "$(shasum -a 256 "$PLAN" | awk '{print $1}')" = "$APPROVED_PLAN_SHA"
export BASE_SHA=1ccde532716d8b00de55e54b8cdc9efb49e0d2b4
test "$(git -c core.fsmonitor=false rev-parse HEAD)" = "$BASE_SHA"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$REPO/src:$REPO"
export W=$(mktemp -d /private/tmp/funding-conditional-implementation.XXXXXX)
export IMPLEMENTATION_RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
export BASELINE="$REPO/.git/plan-execution/perpetual-funding-conditional-price/$IMPLEMENTATION_RUN_ID"
test ! -e "$BASELINE"
mkdir -p "$BASELINE"
git -c core.fsmonitor=false rev-parse HEAD > "$BASELINE/HEAD.txt"
git -c core.fsmonitor=false status --short --untracked-files=all > "$BASELINE/before.status"
git -c core.fsmonitor=false diff --binary > "$BASELINE/before.worktree.patch"
git -c core.fsmonitor=false diff --cached --binary > "$BASELINE/before.index.patch"
git ls-files --others --exclude-standard -z > "$BASELINE/before.untracked.z"
```

同时保存实际批准原文、当前 UTC 起止、既有 untracked 文件逐项 SHA、规则/配置/Design/Plan/helper 摘要。四个新文件必须原先不存在；若已存在或基线不符则停止核对，不覆盖用户文件。运行及测试日志保存完整命令、stdout/stderr、实际 RC；RED 单独捕获预期 RC=1，须确认目标测试因所测行为失败，不能以收集错误、缺文件或前置授权错误代替 RED。GREEN/其他门禁非零立即停止，不能靠管道尾命令吞掉失败。

## 4. Task 1：固定来源到严格记录

**目标/不变量：** `INV-01/02/03/07`。**文件：** CORE、CLI、UT、CT。**前置：** §3 完成；预算上界已核实；没有真实数据读取许可。

- [ ] TDD：先写 `test_t1_*`，覆盖固定对象、记录类型/时间及实际 HTTP 调用边界，记录 RED。对新入口可先给最小签名，但 RED 必须执行到目标行为，不接受单纯 ImportError。
- [ ] 新建接口（以下是拟实施 API，不是声称工作区已存在）：`CORE.parse_funding_records(payload: bytes, *, symbol: str, start_ms: int, end_ms: int) -> list[dict]`；区间为 `[start_ms,end_ms)`。CORE 定义 `DiagnosticStopError(reason: str, detail: str = "")`，公开 `reason` 并输出 `STOP=<reason>`；CLI 同时保留原 helper 的 `BudgetStopError.reason`，不抹掉具体失败原因。`CLI.main(argv: list[str] | None = None) -> int` 提供且仅提供 `prepare`、`run`。
- [ ] CLI 构造固定 catalog：六币各 2025-11 至 2026-10 的 12 个 monthly 1h ZIP，加 2025-10-31、2026-11-01 两个 daily ZIP，共 84 个及其 CHECKSUM；不做目录扫描。每个 ZIP 的 `archive_start_ms/archive_end_ms` 由固定 UTC 月/日计算，不能从实际首尾记录推断。资金费也是每币 12 月加两边界窗口，末边界只查询到 `2026-11-01T01:00:00.000Z`（API 闭区间，含退出边界用于判未知），parser 的半开右界对应该时刻加 1ms，不额外拉取之后的费率。
- [ ] `FundingHttpClient` 显式设置 `max_attempts=400, max_kline_zips=84, max_dir_listings=0, max_total_bytes=128*1024**2, max_single_bytes=16*1024**2, max_unzipped_bytes=256*1024**2, min_interval_sec=4.0, timeout_sec=20.0`。所有请求统一 4s 间隔满足 Design 两类最低间隔，减少额外调度分支。ZIP 重试亦计入 84 次 ZIP 请求上限，可能因此无法拿齐全部对象，不准抬高上限。
- [ ] 窄准入只允许 GET：两项无 query 的 fapi 元数据、固定 ZIP/CHECKSUM、六币锁定资金费窗口。每 query 参数恰有一个值，`limit=1000`，符号/起止/页号由 catalog 与实际上一页末时间决定；最多两页、`last_time+1ms`，不得越界/回退。固定 `follow_redirects=False`；禁止旧 helper 的其余 host/path/category，禁止直接调用其 transport 绕过 client。
- [ ] 原始 JSON 数组、符号、整型毫秒时间、有限费率、严格升序和精确 `rateType="Regular"` 全部核对；不补类型、不静默去重。`markPrice` 缺字段/null/空字符串只表示可选 mark 未知，不妨碍形成 F；提供的 mark 若非有限正数则来源无效。类型/顺序等错误准确 STOP，不变成市场缺失。
- [ ] 短页或末时间到达窗口终点才结束；第二页仍截断即停止，不自动第三页。空返回、间隔异常如实记覆盖/来源假设，不用当前参数补齐；元数据仅核对六个普通 USDT、`PERPETUAL/COIN` 身份，保留历史持续可交易未知。
- [ ] ZIP 用既有 inspector，追加严格 12 列解码（可有已核对表头），UM 1h 毫秒网格、`close_time=open_time+3600000-1`、有限正 OHLC 与合法高低范围、非负 quote volume。重复/乱序/坏记录 STOP；真正缺小时为 coverage 缺口。ZIP/校验缺失、乱序等不可凭统计通过旗标忽略。ZIP 404 可记对象缺口且不补采；ZIP 200 但 CHECKSUM 不可验证则 STOP，元数据/API 故障不能冒充行情缺口。
- [ ] 每条 K 线须满足其对象的 `archive_start_ms <= open_time < archive_end_ms`，越界即 `STOP=kline_object_time_out_of_range`，即使 CHECKSUM、网格和 OHLC 均正确也不放行。各对象内部先验原始顺序；按 catalog 对象起点排序后合并，再核对每币全局时间键唯一且严格递增，重复/回退即 `STOP=kline_global_sequence_invalid`。不得先排序/去重原始行或用越界行填其他对象缺口。

归档归属用 `test_t1_archive_time_membership` 单独覆盖：11月 ZIP 的 `11-30 23:00` 接受，`12-01 00:00` 精确归属 STOP；合并层重复送入同一已合法校验分片须精确全局重复 STOP（不是假称不相交月份正常重叠）；正确窗口内缺一小时仅报 coverage。越界反例的文件名、CHECKSUM 与其他字段均合法，确保失败不是提前哈希错误。

最小类型反例（其余字段都合法，隔离失败原因）：

```python
def test_t1_rejects_special_funding():
    raw = b'[{"symbol":"BTCUSDT","fundingTime":1001,"fundingRate":"0","markPrice":"100","rateType":"Special"}]'
    with pytest.raises(DiagnosticStopError, match="STOP=funding_rate_type_invalid"):
        parse_funding_records(raw, symbol="BTCUSDT", start_ms=1000, end_ms=2000)
```

HTTP 案例核对实际 send 次数/实读字节/精确 STOP 和失败日志：401st 请求、85th ZIP 请求、单次/累计/解压超限、无 Content-Length 超限、先收两字节再 timeout、重试耗尽、302 不跟随、403/429/451 后下一请求发送数不再增长。前置越权须为零发送；失败/重试共享额度、不截掉实际接收数冒充未接收；真实 HTTPS transport 保持有界读取。测试使用原 `RawTransportResponse` 构造器及 fake transport，不发网。

```bash
# GREEN；RED 使用相同选择，另存日志并核对确切失败原因。
"$PY" -B -m pytest "$UT" "$CT" -k 't1_' --basetemp "$W/t1-green" -p no:cacheprovider -ra
PYTHONPATH="$H" "$PY" -B "$H/verify_helper_synthetic.py" "$W/legacy-http-selftest"
```

期望 RC=0、原自测 `case_count=8/all_passed=true`；新增 t1 全部执行，无 skip/xfail；目录列表尝试数为零。自测只写 W；不改变旧模块或旧结果。此时不声称官方数据兼容已验证。

## 5. Task 2：来源记录到日度面板和独立有效集

**目标/不变量：** `INV-02/03/06`。**Dependencies：** Task 1。**文件：** CORE、CLI、UT、CT。

- [ ] 为 `test_t2_*` 写 RED；实现 `CORE.build_daily_panel(klines: dict[str,list[dict]], funding: dict[str,list[dict]], *, protocol: dict, coverage: dict) -> dict`。域函数只消费已校验记录，不读文件/网络/全局业务配置；返回 `rows/common_dates/path_counts/cashflow_counts/coverage_counts`，内部持久化时使用同一 serializer，不能由 CT 手拼成功面板来绕过构造。
- [ ] 账本始终保留按日期、Design 名单顺序排列的 2,190 行，每行含 symbol、D/e/u 毫秒时间、F/r24/rv24/log_q24、两个实际端点及 `y_price_bps`、主集资格/原因、MAE/MFE 及路径状态、资金费/价格减资金费及各缺口原因。逐行链接所用来源对象/时间戳；缺项用 null，JSON 禁止 NaN/Infinity，不虚构来源 SHA。
- [ ] 严格执行 Design §3：形成日完整 24 根、实际结算时间 `[D-24h,D)`，参考价 O(e)/O(u)，窗口 24h；整点后毫秒不能提前归整。任一币形成或端点缺口使该日期六行退出主集；不按收益大小排除。未来合法价格/费率变化不得影响 F 或形成控制项。
- [ ] 内部结果 K 线缺口只令该合约 MAE/MFE=null，不能删六行主样本；结果路径 24 根全有效才计算 `10000*(min(low)/O(e)-1)` 和 `10000*(max(high)/O(e)-1)`。路径/现金流状态仅在主集上单独统计，不反向选择主集。
- [ ] 未来费率采用 `e<t<u` 逐笔 `10000*rate*mark/O(e)`；查询或记录覆盖未知、空窗、mark 缺失都为现金流 null，差额同步 null；结算恰在 e/u 单列边界未知。允许实际零费率或有效正负记录相抵为数值零；来源损坏/权限硬失败不能降级成这些 null。
- [ ] coverage 核对原日历 365 日期/53 周（含空周）；主可用行=`6*len(common_dates)`；总行守恒，原因与联动删除数可复算，反向暴露选择和完整案例偏差如实披露。

独立手算向量：形成日每小时 O=C=100、quote volume=10，则 `r24=rv24=0、log_q24=log(240)`；前日三条 rate=0.0001 得 F=3 bps；e=100/u=105 得 y=500 bps。未来一条 rate=0.001、mark=105 得 C=10.5、差额=489.5 bps；结果 H=106/L=97 得 MFE=600、MAE=-300 bps。用 `pytest.approx` 容纳浮点舍入，不能调用目标函数生成期望值。

另覆盖：1h/4h/8h 改间隔、过去 mark 缺失仍可构造 F、未来/形成日界、一个合约 23 根结果路径但保留六行、端点缺失删除六行、未来空记录/已知缺口/真实零记录三对照、类型冲突仍 STOP。CLI 正向合成链须真正调用 parser 和 panel builder，不绕过生产入口。

```bash
"$PY" -B -m pytest "$UT" "$CT" -k 't2_' --basetemp "$W/t2-green" -p no:cacheprovider -ra
```

期望 RC=0、无 skip/xfail；完整构造、缺口与 cashflow 反例分别断言具体状态、分母和原因，不只看非零 RC。

## 6. Task 3：固定统计、分流、全链合成和 binding

**目标/不变量：** `INV-01/04/05/07`，汇总全部 INV。**Dependencies：** Tasks 1–2。**文件：** CORE、CLI、UT、CT；产物仅 BASELINE/W，不创建真实 RUN_ROOT。

- [ ] 为 `test_t3_*` 写 RED；实现 `CORE.fit_twfe(rows: list[dict], *, rcond: float | None) -> dict` 和 `CORE.summarize_diagnostic(panel: dict, *, protocol: dict) -> dict`。前者给 M0/M1 系数/秩/奇异值/条件数/可估计性，后者给主估计、Bootstrap 逐轮诊断、分半/留一、分布和 Design 分流。无数据或秩亏与运行错误分开处理，不将异常吞成退化。
- [ ] 仅主共同日期的 balanced panel，M0 三列 `r24/rv24/log_q24`，M1 再加 F；合约日等权、每次重新双向去均值。IQR 使用主样本 `F_tilde-X0_tilde@lstsq(X0_tilde,F_tilde)` 的残差，不把未经控制的 F 分散当成控制后变化。RSS 改善只作诊断，不作成功条件。
- [ ] S 为共同日期筛选后升序非空周，K=len(S)，每次抽 K 次、整周重复加权，不含 coverage 空周；保存 10,000×K 的实际抽样索引或等价逐轮权重及其 SHA、逐轮 beta/退化原因。固定 `method="linear"`、有效 V 分母与负/零/正计数；V=0 区间/比例 null，不补抽，不以程序错误填退化。
- [ ] 前半 `[2025-11-01,2026-05-01)`、后半 `[2026-05-01,2026-11-01)`；逐一留一币/非空周都只删除原主集对应行，不引回原无效日期。全部沿用同一列与 rcond；辅助不可估计阻止正线索，但不改写主估计状态。
- [ ] 与 Design §5 完全一致：主模型可估计、beta<0、非 null 区间上界<0、两半及所有留一均可估计且负、V=B 才可报告受限现象线索。主可估计但任一条件不满足，停止固定候选；主不可估计/数据或资源不足则 evidence_insufficient/pause。所有 alpha 状态仍 evidence_insufficient，成本/执行不评估，所有交易/运行权威标志为 false。
- [ ] 构造含已知系数、币/日期效应的整数合成面板，独立 dummy 矩阵与去均值两路比较；加入常量/共线 F、空周、不等长周和重复周。小型 oracle：A/B/C 有 2/0/1 日，抽 [A,A]/[A,C]/[C,C] 分别 24/18/12 行；用满秩已知 beta=-2 的前两向量、仅一天的退化第三向量验证重拟合及 V=2/退化1。分位向量 [-4,-2,0,2] 的 2.5%/97.5% 为 -3.85/1.85；符号向量 [-1,0,2,null] 的三类各 1、V=3、退化=1，不能把 null 当零。
- [ ] 端到端合成 run 使用新 canonical catalog/parser/builder/serializer 和旧 HttpResult/RawTransportResponse；fake transport 是测试输入，不是官方取数证据，不产生伪造真实批准或官方收据。测试切断真实 socket；准确覆盖路径越权、祖先符号链接、读后目录替换但字节不变、输入/代码变更、发布前变更和失败不得写完成标记。不新增生产 `--test-mode` 或权限绕过开关。

上述数值 oracle 可直接采用固定矩阵 `P=[[1,0,0,0],[-1,1,0,0],[0,-1,1,0],[0,0,-1,1],[0,0,0,-1],[0,0,0,0]]`；三日 X 分别为 `P/-P/2P`，各加列偏移 `[0,10,10,0]`，系数 `[0.3,0.7,-0.2,-2.0]`，再加币效应 `i/2`、日期效应 `[2,-1,3]` 生成 y。列偏移保证波动代理非负且由固定效应吸收；这是纯数值 fixture，不冒充真实价格路径。已知系数来自构造，独立 dummy 回归只作第二条核对路径，不能反过来调用待测函数生成期望值。

**P1-01：另加相对权重可辨错 oracle，不能用上面精确线性向量替代。** 在同一 P 上构造四日 `X=[P,-P,2P,3P]+[0,10,10,0]`，同系数、币效应 i/2，日期效应 `[2,-1,3,4]`，仅令 `Y[2,3] += 1`。A 周为日期0/1，B 为空，C 为日期2，D 为日期3，故 S=[A,C,D]、K=3。`test_t3_bootstrap_relative_weight_guard` 通过实际 Bootstrap 重拟合路径检查固定抽样 `[A,A,C]`：30 行、`beta_F=-88/45=-1.9555555555555556`（`rel=0, abs=1e-10`）；错误去重 `[A,C]` 则18行、`beta_F=-68/35=-1.9428571428571429`，不能通过。独立解析依据：正确抽样的日期倍数去均值平方和为 36/5、C 倍数偏差8/5，`(P'P)^-1 P[3]^T` 的末分量为1/5，故系数扰动为2/45；去重时对应14/3、4/3，扰动为2/35。独立 dummy 回归再核对，不以目标程序的结果反推 expected。

正式 RNG/10,000 次不变；测试可用 pytest 注入的确定性抽样矩阵固定其中一行为 `[0,0,1]`，但须经过同一索引展开、重复权重和实际重拟合，不能仅验证事前行数/日志或直接调用 `fit_twfe()` 冒充 Bootstrap 链路。临时将回归样本去重而保留原日志时，这个数值断言必须变红；不新增生产开关或常驻 mutation 框架。

**P1-03：`test_t3_cli_estimable_regression_wiring` 必须从合成原始 funding JSON/K线 ZIP 经真实 CLI、catalog、parser、`build_daily_panel()`、`fit_twfe()/summarize_diagnostic()` 到落盘结果。** 不注入手写通过面板，不缩短正式区间。可只在固定六币的 `2025-11-03/11-06/11-17/11-24` 四个互不干扰观察日提供完整形成日及 e/u 端点，其他日期按真实缺口规则处理；其余预定归档由 fake transport 明确返回404/空记录，固定84对象及2,190行日历不变。所有 payload、CHECKSUM 和上游中间产物通过 canonical 构造/serializer 生成，仅为标明 synthetic 的内部集成证据，不声称官方来源通过。

一个无需搜索参数的满秩原始字节 recipe：i 为六币索引，d 为上述四日，`t=[1,-1,2,3]`；令 `a=1e-5*t[d]*P[i,0]`、`b=1e-4*(10+t[d]*P[i,1])`、`z=0.1*t[d]*P[i,2]`。形成日从 O0=100 开始，第 h 小时对数收益 `g_h=a+b*(-1)^h`，依次设 C_h=O_h*exp(g_h)、下一 O=C_h，H/L 为 max(O,C)*1.001 与 min(O,C)*0.999，quote volume=10*exp(z)。独立可得 `r=10000*expm1(24*a)`、`rv=10000*sqrt(24*(a*a+b*b))`、`log_q=log(240)+z`；该日 F=`t[d]*P[i,3]` bps，在前日00/08/16点后1ms各写一条 rate=F/(3*10000)、Regular、mark=100 的记录。令 `y=0.3*r+0.7*rv-0.2*log_q-2*F+i/2+[2,-1,3,4][d]`，写 e 的 O=100、u 的 O=100*(1+y/10000)，端点记录其余 OHLC 合法；数值以17位有效数字序列化。这些公式独立定义 fixture 及期望，不调用目标 panel/fit 生成标签。

该用例至少断言：主共同日期精确为上述四日、24个精确 `(symbol,D)` 成员，M0秩3/M1秩4、两模型的实际 `sample_keys` 完全一致且等于这24行，落盘 `fit.json` 的有限 `beta_F≈-2`（`rel=0, abs=1e-7`）。观察日全在前半，后半无样本，因此辅助状态为不可估计，`summary.json` 应为主可估计的第二分支 `no_robust_negative_conditional_association_observed` 并注明 `diagnostic_status=not_estimable`，不能报主模型不可估计或 phenomenon_supported。其余路径/现金流缺口仍按原契约为 null，不影响主样本。

在同一 raw fixture 上做局部负向注入：F 错接/清零、错误共同日期或跳过拟合时，上述最终数值/成员断言必须失败，不能因 RC=0/报告存在而放行；另向实际拟合入口注入带唯一标识的 `DiagnosticStopError`，应得到对应 STOP、RC=2且无完成标记，证明调用没有被绕过。只在 UT/CT 内用 pytest 注入，不修改生产源/研究参数或新增测试模式。

### 6.1 最小消费者契约及路径门禁

`prepare --plan-sha --run-root --output` 只读取代码、权限/规则元数据，生成 W 内新的 `source_binding.json`，不得读市场原件或创建 RUN_ROOT。binding 包含：`schema_version/operation/base_sha/repo_root/design/plan/code_files/dependencies/protocol/objects/run_root`。operation 固定 `perpetual_funding_conditional_price_once`；dependencies 绑定 helper、自测、解释器和 NumPy 身份；protocol 固定全部获批研究参数/资源上限和本 Plan 数值实现细节；objects 是固定 URL、符号、窗口及预定相对输出路径，不在取数前伪造市场字节 SHA。

CLI 重验上述字段语义，不只是摘要：未知符号/窗口、超上限、不同 Design/Plan/代码/基线、非预定根均 STOP；要求四个新增文件及规则/配置清单与绑定匹配。运行根必须为固定外置父目录下全新单层 RUN_ID；来源/代码/清单/输出的相关祖先链接均拒绝。实际输入位置从固定对象构造，不信任 coverage 任意路径；绝对路径、`..`、跨根或目录迁移后链接回原位置均拒绝。

`run` 在读取前及发布成功前复验完整路径链、对象摘要和必要语义，保留同一只读输入集合；未完成的结果不能冒充成功。报告是单进程、单写者、可重算产物，不建封树/锁服务或 standalone Rule 17 Verifier。binding 描述待授权操作，不是执行许可证；实际用户批准仍须单独留存并由独立审计确认。

精确 STOP 至少区分：`design_authority_mismatch / plan_authority_mismatch / source_binding_mismatch / input_path_violation / funding_rate_type_invalid / funding_sequence_invalid / kline_schema_invalid / kline_object_time_out_of_range / kline_global_sequence_invalid`，以及原 helper 的 `unauthorized_url / checksum_mismatch / byte_budget_exhausted / unzip_byte_budget_exhausted / access_restricted_or_rate_limited / network_halted / transient_network_failed / redirect_not_followed`。不接受仅 `returncode!=0` 的反例断言。

### 6.2 全量门禁、清单与独立审计交接

```bash
"$PY" -B -m pytest "$UT" "$CT" -k 't1_archive_time_membership or t3_bootstrap_relative_weight_guard or t3_cli_estimable_regression_wiring' --basetemp "$W/closure-oracles-green" -p no:cacheprovider -ra
"$PY" -B -m pytest "$UT" "$CT" --basetemp "$W/all-green" -p no:cacheprovider -ra
"$REPO/.venv/bin/ruff" check --no-cache "$CORE" "$CLI" "$UT" "$CT"
"$PY" -B .agent/tools/anti_shortcut_scan.py --base-sha "$BASE_SHA" "$CORE" "$CLI"
git -c core.fsmonitor=false diff --check
git -c core.fsmonitor=false diff --cached --check
test "$(git -c core.fsmonitor=false rev-parse HEAD)" = "$BASE_SHA"
"$PY" -B - <<'PY'
from configs import base
from risk.limits import RiskLimits
if (base.RISK_LIVE_TRADING_ENABLED is not False
        or base.EXTERNAL_SIGNAL_STAGE1_5D_SCHEDULE_REVISION_PRODUCER_ENABLED is not False
        or RiskLimits().live_trading_enabled is not False):
    raise SystemExit("STOP=safety_config_mismatch")
print("local_safety_config=OK")
PY
export EVIDENCE_PARENT=/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-conditional-price
export RUN_ID=$(date -u +%Y%m%dT%H%M%SZ)
export RUN_ROOT="$EVIDENCE_PARENT/$RUN_ID"
test ! -e "$RUN_ROOT"
"$PY" -B "$CLI" prepare --plan-sha "$APPROVED_PLAN_SHA" --run-root "$RUN_ROOT" --output "$W/source_binding.json"
shasum -a 256 "$W/source_binding.json" "$CORE" "$CLI" "$UT" "$CT"
```

以上全部期望 RC=0；pytest 应全部收集执行，无 skip/xfail/删测试或降低断言；真实来源字节兼容性尚未执行不能算 passed。静态扫描 warning 须逐项说明，不伪称 clean。实际复用位置、四文件之外无新增变更、既有 untracked 内容/Design/规则/配置/helper 未变都要核对；补齐 after.status、worktree/index patch 及 untracked 清单。测试/数据不入仓。

此处停止，交独立 Tasks 1–3 Completion Audit（不得自行宣告 complete）。Task 4 需另外实际批准，绑定新 binding 路径/完整 SHA、operation、RUN_ROOT 和累计预算余额；修复改变 code/binding 时，保留旧清单，生成新清单/新目录再核对授权，不沿用旧 SHA。

## 7. Task 4：单独批准的一次官方取数和分析

**Dependencies：** Tasks 1–3 验收通过、无新增未关闭 finding、当前 source binding 与批准匹配、预算已核实、RUN_ROOT 仍不存在。**不修改代码。**

先保存实际用户 Task 4 批准原文到 `$W/task4.approval_verbatim.txt`，不能把拟稿当成已批准；独立审计后续向用户核实该原文确实发送。`APPROVED_BIND_SHA` 从该条批准取得，RUN_ROOT 取 binding 已绑定值，不临时换目录或日期重算。

```bash
set -euo pipefail
: "${APPROVED_BIND_SHA:?STOP=missing_actual_task4_approval}"
test -s "$W/task4.approval_verbatim.txt"
test "$(shasum -a 256 "$W/source_binding.json" | awk '{print $1}')" = "$APPROVED_BIND_SHA"
test ! -e "$RUN_ROOT"
"$PY" -B "$CLI" run --source-binding "$W/source_binding.json" \
  --binding-sha "$APPROVED_BIND_SHA" --approval "$W/task4.approval_verbatim.txt"
```

该命令只启动一个真实数据进程、一个共享 `BudgetedHttpClient`，依序完成以下事项；不是可任意重跑的 fetch/analyze 双入口：

1. 完整重验授权绑定、版本、路径、主/安全配置、预算及真实运行目录非存在；显式条件检查，不用可被优化模式跳过的 assert。
2. 先获取必要身份快照并核对六币，再按固定 catalog 获取 ZIP/CHECKSUM 和费率窗口。逐次保存原始响应、URL/UTC/RC/状态/SHA/实收计数；404 对象保留缺口，不扫描替代品。原 helper 的硬停止、超页/超限不能转成辅助 null 后继续。
3. 用本次实际官方字节完成 Rule 15 正向来源兼容验证：核对 CSV 字段、毫秒单位、CHECKSUM 与文件名，逐行核对所属 catalog UTC 月/日窗口，合并后核对每币全局时间键唯一及顺序；逐条校验 Regular、符号、分页与窗口。越界/重复不能作为普通 coverage 缺口，也不能补填其他归档。原件摘要和解析后的语义均核验，不能只信 coverage 的 passed 标志。资金费完整性仍是 Design 明示假设，不升级为实际账户证明。
4. 先完成来源/coverage，再构造全量日度账本；硬门禁失败就不计算后续标签或拟合。普通缺口则按主集/路径/现金流三类规则分别处理，禁止删极端值、填零、缩窗、改币池。
5. 主模型可估计时只执行一次固定统计链及预定诊断；不可估计时交付数值/覆盖原因，不伪造 10,000 次失败重复（报告 `bootstrap_status=not_run` 与实际执行次数零）。主可估计但辅助不可估计按 Design 第二分支，不冒充广义证伪。
6. 发布前重验位置、字节、配置/代码/权限和累计资源；不修改原件。输出 `EXECUTION_FINISHED` 只表示已完成本阶段报告交付，不是独立 complete 或 Alpha 通过。硬失败 RC=2、准确 STOP 与失败日志，禁止成功标记；保留失败目录，不自动删除、续跑或换根重试。合法的零线索/不可估计诊断报告可 RC=0，但结果状态必须真实。

### 7.1 最小结果包与复核内容

| 产物 | 实际消费者与必须保留的语义 |
| --- | --- |
| `raw/`、`source_manifest.json`、`logs/http_ledger.jsonl` | 本次 panel 构造及独立审计；catalog 全部对象有实际取得/缺口/未请求状态，原始位置/URL/UTC/摘要/RC、内成员与分段来源可核对；获取前未知摘要不能伪造。 |
| `coverage.json`、`panel.jsonl`、`exposure.json` | 本次数值阶段及审计；2,190 行守恒、主共同日期、各自路径/现金流分母、所有缺口和来源链接、完整案例偏差与既往暴露。 |
| `fit.json`、`bootstrap.json`、`stability.json` | 人工报告及独立重算；原尺度系数/秩/奇异值/条件数/IQR、M0/M1实际使用的 `sample_keys`、S/K、实际抽样权重、10,000 轮值或 null/原因、符号分母、全部分半/留一结果。不可估计时明确未运行/null，不编造结果。 |
| `summary.json`、`report_CN.md`、`resource_usage.json`、`SHA256SUMS` | 用户和独立审计；Design 三分流、价格分布/MAE/MFE 覆盖、资金费独立列账、成本和容量未知、alpha=evidence_insufficient、所有权限 false；命令/RC、前后不变性及累计资源。 |

新文件 schema 声明所需字段、有限值/null 与状态语义；缺必需字段 STOP，不能 `.get(..., default)` 掩盖不匹配。可重算研究材料采用上述结构与独立语义检查，不声明通过旧 J-A/B/C profile，也不新增 Schema Verifier。

独立审计直接读取已保存来源与代码，不二次联网：复算形成时间与字段、价格/现金流/null、主/辅助分母、回归 dummy oracle、固定 RNG 抽样和周权重/分位、全部稳定性及分流。独立读取 ZIP 的新增解压字节亦记入累计额度，在独立审计目录留痕而不改原结果；不能因报告/哈希齐全而跳过语义。完整来源证据不足的结论必须降级，不能用局部样本验证冒称全部覆盖通过。

## 8. 预算、分流与安全收尾

Design 的 **8.00 人时累计硬上限不重置**，包含首次起草、返修、两轮 B 审、本 Plan、实施/测试、真实运行和独立审计。当前本地能查到部分作者核验记录，但外部 B 审及讨论耗时未有完整计时，不能给出可信已耗上界/余额。本 Plan 不记零、不虚构余额；开始 Task 1 前须由用户结合已有记录确认累计上界和余额。该未知是执行前资源门禁，不重开旧预审，也不改变研究协议。

剩余预算按用途参考预留：Task 1 0.75h、Task 2 0.75h、Task 3/整链验证 1.00h、Task 4 0.75h、独立审计 0.75h，合计 4.00h，仅为本轮剩余工作的未保证估算，不能自动占有这 4h；先扣除全部已发生工作，再检查实际余额能否容纳。每段记录实际起止及未计时估算，不用自然等待天数或文件 mtime 冒充人时，边际预算不足则停，不靠少测或追加余额赶过关。

所有真实尝试/重试累计受 400 HTTP、84 ZIP 请求、128 MiB 响应体、单次 16 MiB、256 MiB 解压、资金费每窗口两页约束；不按进程/目录重置。旧任务累计四次目录响应与旧 4h 余额未知继续保留，既不继承其权限，也不利用新预算追认旧操作。执行前核对当时官方限频，若更严就从严；不能为获取成功换地址、代理绕过或扩大准入。

| Design 不变量 | 实施任务 | 实际验证与审计入口 |
| --- | --- | --- |
| INV-01 | 1、3、4 | t1 来源准入、t3 CLI 全链与权限断言、§6.2 静态/范围检查、Task 4 前后基线。 |
| INV-02 | 1、2、3、4 | t1 CHECKSUM/坏源、UTC对象内时间归属/全局重复、t2 分母与独立缺口、t3 路径/发布前变化、Task 4 原件语义复验。 |
| INV-03 | 1、2、4 | t1 类型/对象时间归属精确 STOP、t2 日界/未来扰动/改间隔，Task 4 官方字节兼容。 |
| INV-04 | 3、4 | t3 已知系数与独立 dummy 解、共线/常量反例、raw→CLI落盘的24行满秩数值用例；真实两模型同集及列数/秩。 |
| INV-05 | 3、4 | t3 空周/退化/分位/分流、扰动向量区分重复权重与去重、CLI最终系数/成员/辅助状态断言；独立核对抽样矩阵及全部稳定性。 |
| INV-06 | 2、4 | t2 手算 10.5 bps、空窗/真零/null 和主集不变；真实现金流分母及未测成本未知。 |
| INV-07 | 1、3、4 | 原 8 案例+t1 新预算/访问拒绝/读超时、累计人时及实收/解压日志，不重置、不自动恢复。 |

局部实现违约按 `BLOCKED_IMPLEMENTATION_DEFECT` 在本四文件内修；需新增路径按 `BLOCKED_SCOPE_DRIFT` 做有限增补；需改变六币、区间、窗口、模型、现金流/分母、分流或权限则 `BLOCKED_SPEC_DRIFT`，停止并回到用户/B，不由执行者重定义。

本次编制只新增本 Plan，未开始上述任务。下一步为 B 独立 Plan Review 与用户精确 SHA 批准；Tasks 1–3、Task 4 分段授权、独立 Completion Audit 顺序不得跳过。`complete` 仅指当前获批范围满足要求，不授予 commit、push、deployment、SSH、生产 runtime、Producer、paper 或 live 权限。

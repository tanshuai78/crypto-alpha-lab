# R1.3 Gate A Plan Supplement | 剩余 27 个月的独立操作绑定

2026-12-10 · Model A · 待 Model B 有限范围确认和用户新授权。**本文件不授权读取原件、取数、普查或 Gate B。** J 因网络超时按原契约停机；不是新的规格冲突。变更仅为新运行身份、原件复用分区、剩余请求额度，以及使成交字段判定符合已批准的精确数值契约。未明示替换的全部条款仍以最终 Plan 为准。

## 1. 权威与变更白名单

| 绑定对象 | SHA-256 |
|---|---|
| [已批准 Design](../designs/2026-12-09-eth-r1-3-archive-survey-quarantine-design-delta_CN.md) | `54296e3c282e15ebc00701c915a7b99ac7bedcbcbf8571dad4c81057a9b2e719` |
| [已批准最终 Plan](2026-12-09-eth-r1-3-archive-survey-quarantine-implementation-plan-delta_CN.md)（含 §1 上游权威、§3 验收及附录 39 对） | `db1cbac7e57eb4d162ff6bd09a78066dd7bddac33a5d7e5eb169a5da5fe330ad` |
| J/coverage_receipt.json | `2f2790686199962016a30b0e8d110daf3bc97e49c7ab1de186cdeb719ce52f8c` |
| J/SHA256SUMS 文件自身 | `67f7bb25117081226bbc8be7b08ffe7d14d1026183c3a947203c1d73607ebd00` |
| J/acceptance.json | `cdbbd91d8570398a99f60ee1f787f25bef8f715dde5985a1a29e0b1272d6d318` |
| J/run_gate_a.py（只读适配来源，非新入口） | `f7fd48ecf482fb3019bc53cdd1762ccaa2e7069dd9e91433f2509cbb95311bdd` |
| J/logs/http_requests.jsonl（已列入 J 清单） | `caac8b84dd66a9637d748b704701bd117ea330bfc3acf52de97ab042aa8def27` |

`G=/Users/tanshuai/crypto-alpha-lab-evidence/2026-12-09-eth-r1-3-multi-regime-trend-veto`；第三次运行只读根 `J=G/gate_a/20261210T000000Z`。J 的三状态仍是 `incomplete / incomplete / denied`，`effective_gate_b_consumable=false`。日志 #77 为 2024-03 CHECKSUM（200，89 B）；#78 为该月 ZIP（TLS 握手 15 s 超时，无 HTTP 状态、实收 0 B）。J 的“已取得但未普查”记录可用来指认文件，不能证明任何行可用于研究，不能原地补写或升级。

**Allowed Change Scope。** 本轮仓内仅新增本 Markdown。后续若获批准，候选 `RUN_ID=20261210T100000Z`（绑定标签，非开工时间），唯一新根 `N=G/gate_a/20261210T100000Z`，独立一次性操作 `r13_archive_survey_quarantine_remaining_27_once`。新根已存在或路径/祖先链接不符即停，不续跑、不自选新根。仅可在 N 内适配 `N/run_gate_a.py`（包括原有公开自检）、写入原 Plan 的生成物白名单；其中新增行情仅 §2 的 27 对。所有旧根、旧凭证、Design/Plan、下载器、共享解析器、研究和风险配置只读。无新增 Verifier、恢复系统或 B 实施任务。

## 2. 固定对象集合：先本地，后网络

- **本地 77 对 / 154 件。** 原附录 O=27、F=2、H=10 的逐件路径及 SHA 不变，不重复抄表；仅新增本文件附录 J=38。A1 从冻结的根、月份、文件名重建白名单，逐件检查路径链、实际字节 SHA、CHECKSUM 自身 SHA 及文本所指 ZIP 文件名/摘要。原地只读，不复制；全部通过之前网络请求为零。本地错件即停，不用网络替换。
- **远端 27 对 / 54 个精确 GET。** 月份仅 `2024-03..2024-12`（10）、`2025-01..2025-12`（12）、`2026-01..2026-05`（5）。对每个所列月份 m，设 `b=ETHUSDT-15m-{m}.zip`，唯一前缀 `https://data.binance.vision/data/spot/monthly/klines/ETHUSDT/15m/`。按月顺序先 GET `前缀+b+.CHECKSUM` 再 GET `前缀+b`；只写 `N/raw/archives/<同名文件>`。无 HEAD/列表/探测、重定向、查询参数、并发、镜像或重试。两件身份一致才接受该对；未知新摘要由本次同根取得的官方校验文本及实收字节绑定，不伪造先验摘要。
- **半对不拼接。** J 中 2024-03 的单个 CHECKSUM 留作失败证据，不列为第 78 对本地输入，不用于新 ZIP 的校验，也不抵扣请求。N 的第 1、2 个候选 GET 即该月 CHECKSUM、ZIP。新独立授权不是旧请求的自动重试。断言本地和远端**成对月份/日期键**无交集，合集仍为原 104 对（82 月包、22 日包）/208 件；月份缺失或重复不能靠总数抵消。

## 3. 新 runner 的最小适配及验收（仅供获批后执行）

1. **绑定与获取（A1）。** 以绑定 SHA 的 J 源文件为起点，仅在 N 适配运行根、操作标识、文档/证据身份、根映射、`build_exact_manifests`、数量断言、对应自检和资源记录。不得原样执行 J 或把新 runner 的摘要冒充 J 的摘要。按最终 Plan 记录开工基线、实际授权、依赖及新源包身份；自检完毕、真实读取前再验绑定与最终新 runner SHA，执行/封存一致。合成 `self-test acquire` 应证明 77/27/54 精确集合、J 错摘要导致零请求、2024-03 只接受 N 中的一对，获取阶段行级分类次数为零。
2. **局部实现修正（A2，非 Design 变更）。** J 的 `_check_ohlc_and_five_volume_fields` 把四个量字段转为 float，并将 taker 上界放宽为 `total*(1+1e-9)+1e-12`；笔数实际按整数读。新 runner 仅将五项活动判定改为在原始 12 列上用精确十进制字符串值（四个量优先用 Decimal 直接从原串构造）及原非负整数笔数比较。先拒绝非法、非有限、负值；分别要求 taker base/quote 不大于对应总量，不加容差，不经 float、中间舍入或差值阈值。五项精确为零才是全零；笔数、base、quote 俱正且其余检查均过才是正成交，taker 单独为零可合法。其余矛盾为 invalid。正常 C 的 `price_ok/fill_ok` 仍按原 Plan；可归属但字段非法/矛盾的行走待审 Q，不变成 C、M 或认可 Q；包不能归属及硬错误另按原路由。离线普查与稠密对照使用同一已修正的活动判定；不改 OHLC 估值、成交代理、共享模型及上游定义。
3. **完成原 A2/A3。** A1 核齐全体后才离线普查。保留 2020-02（2,756C/1S/0Q/27M）、2020-12（2,956C/0S/1 个认可 Q/19M）、2026-06（2,880 行稠密 µs 与旧 strict loader 对照）三项真实验收，以及 241,728 格对账、5,036 个可用性键；J 未执行这些检查，不能沿用旧 PASS。沿用最终 Plan 的全部未替换门禁、三状态及拒绝/封存规则，不增加策略计算。

**独立 RED → GREEN。** 在 N 的公开 `self-test survey` 先加入下表期望，针对尚保留 J 旧行为的新副本留下 RED；只修上项并在相同入口得 GREEN。用合法 12 列合成行、完整尾戳、唯一可归属起点，五项顺序为 (base, quote, trades, taker_base, taker_quote)。期望是原始十进制关系的直接推论，不由待测函数生成；前三项不是已观察到的真实档案异常。

| 五项活动字段（字符串表示） | 期望；检查实际分类/用途 |
|---|---|
| (1,1,1,1.0000000005,0)，另交换 base/quote 的超界侧 | taker > 对应总量，invalid/待审 Q，禁价禁成交；不得返回 positive。 |
| (1e-400,0,0,0,0) | 正值不等于零，与成交笔数/总量矛盾，invalid/待审 Q；不是 all_zero。 |
| (-1e-400,0,0,0,0) | 非法负值，invalid/待审 Q；不能因下溢视为零。 |
| (0,0,0,0,0)；(1,1,1,0,0)；(1,1,1,1,1) | 分别为 C 全零（可估值不可成交）、C 正成交、C 正成交；精确等于上界不误拒。 |

保留原 P1-01 六项 ZIP 自检：安全同名空 CSV → 未决、后包继续；错名空、链接空、CRC/提前中断 → 各自全局停；8,000,000 B 无法确认 EOF → 拒绝且余额为零后读取次数为零；正常未超限 CSV → 进入正常分类。用同一新 runner 分别运行 `"$PY" -B "$N/run_gate_a.py" self-test acquire`、`self-test survey`、`self-test seal`（GREEN 均 RC=0、无原件/网络）；一次真实入口仍是 `"$PY" -B "$N/run_gate_a.py" survey-once`。自检或绑定不符，不进入真实操作。

## 4. 资源与交接

新操作独立全过程 ≤2,700 秒（含最初编写/适配、RED/GREEN、原件核验至封存）；新请求 ≤54，每件最多一次、零自动重试、外部费用 0 USD。沿用串行间隔 ≥1.05 s、超时 15 s、单 ZIP ≤2,000,000 B、单校验文本 ≤4,096 B、新实收 ZIP 累计 ≤64,000,000 B、单 CSV 解压 ≤8,000,000 B，失败尝试亦计数。不得加长超时、探测后重跑、继承 J 的时间或剩余请求。

沿用最终 Plan §4：在开工与 inventory 启动分别记录 G 的逻辑字节、UTC/单调时钟；G 项目累计峰值 ≤500,000,000 B，包含 F/H/J/N 全部保留物和临时/封存共存字节，O 原地不重复计。历史实测峰值与本轮开工实测均保留，不重置、不删旧证据腾额度。A3 清单、报告、接受记录实际 SHA、终态资源及独立核查仍是消费条件；J 的 denied 不是 N 的研究输入凭证。B 如将来另批，只能按新绑定在 O/F/H/J/N 五根重建 104 对并重验；无有效封存或有待审 Q/未决包即拒绝，不能仅凭已取得文件或 RC=0 放行。

本轮仅提交 Supplement。Model B 有限范围确认后，用户须明确批准本文件实际 SHA，并单独绑定本次操作（新 RUN_ID/绝对根、父 Plan/Design、J 证据身份、77 对本地与 54 个网络对象、配额）；无授权或目标根碰撞即停。即便 N 最终 admitted，也不授权 Gate B、R2/R3、交易或部署；`RISK_LIVE_TRADING_ENABLED=False`。

## 附录：仅新增 J 根的 38 对

下表第一列是 ZIP 相对 J 的精确路径；第二件的精确路径为同一路径逐字追加 `.CHECKSUM`。最后一列是 **CHECKSUM 文件自身**的 SHA，不是其文本中指向 ZIP 的 SHA。已逐件核对 J/coverage_receipt.json、J/SHA256SUMS 及 J/logs/http_requests.jsonl 的成功请求（#1–76，先 CHECKSUM 后 ZIP）；这只是元数据交叉一致，154 个本地文件的实物复验留待新授权。

| ZIP 相对路径（校验件追加 `.CHECKSUM`） | ZIP SHA-256 | CHECKSUM SHA-256 |
|---|---|---|
| `raw/archives/ETHUSDT-15m-2021-01.zip` | `8edc903436445c97a800c3c3859a47663245bf8570b47e86c3b06736b454df00` | `f038642bb195021785c55c03878e24165634b32491e005252989e56fa73a16c5` |
| `raw/archives/ETHUSDT-15m-2021-02.zip` | `a89838e59572696d8524402600cb7cc6ded07eb8a4cc69d13d22514d0f088518` | `3b5eec6edc11f52bf265ef3e09a2b7852311e472baa9e3a94a778c8ae9acfda9` |
| `raw/archives/ETHUSDT-15m-2021-03.zip` | `b19829af188eed9448e6dcb5d1fa5c77ae04a49b3039292faa13c5f3414d803e` | `693ab00e82038e089652139fac640e75ad9b573efe60e31aa0f3b6e6b5c34063` |
| `raw/archives/ETHUSDT-15m-2021-04.zip` | `0044bc8e84a9f16285dc5f1bc1706234f61543839a8e6619b5ed069681c3d61f` | `766bcff4a75bfb395be60ccb09e4c43179ecee0373e450b6e3cc231971316bbf` |
| `raw/archives/ETHUSDT-15m-2021-05.zip` | `53f84fa5070ce1fc017dfdbcab02282bd9301886131d9e054f5be6c0e10dd2af` | `074e494498d41e58fe495020c478ebb7ede21003acd221534e130122488fca3d` |
| `raw/archives/ETHUSDT-15m-2021-06.zip` | `12609de7cf35765a70be9380bbd839d1766d50f0675dfcedd57de807bbee46d4` | `4625ebcf3499c76e15f6ab732be3f44931b7798475af3515a5bee9a1dffa10d6` |
| `raw/archives/ETHUSDT-15m-2021-07.zip` | `7894581c3e4c17f54f832c44c88ccd002d4a497e088e58f516b789bf9c82094a` | `c1dcd25bdab2478316a6197975d7e3065fd5258384d47e9ee21d52616d239621` |
| `raw/archives/ETHUSDT-15m-2021-08.zip` | `f5fa5199358586df77da71ffaa6c40eccf6e53e1fc5224bac5814eec70597211` | `933aa2ddb51c34cf7b7381b95941ffe45edfb20ebed4947a5f5448bbd235238e` |
| `raw/archives/ETHUSDT-15m-2021-09.zip` | `5780f76bee3a169a5d13a4d2cb178c5e87f8005775b6092be24f79191fbad531` | `d94c39b7500c78e9fb316e8c58a53c3bfeb9e826dfdee8f82e313555a841f67e` |
| `raw/archives/ETHUSDT-15m-2021-10.zip` | `39189bbd2f4ab81b91f2aa73f49a97d3343c663af47b48a2d0092f11d7fc2a97` | `9bceb99361252655ef5362ec6c9953bb08bf2b36a8fe7cc40917b1c39538b469` |
| `raw/archives/ETHUSDT-15m-2021-11.zip` | `55f98422c66835dd208dcb59a8cef5f24a8e49ea164e38a811ad89dd9c86990f` | `a972db0d4bbe00077846ffcebc08d3bfb3ff5d6bfc905cc2c7685c3c4bd1d8b9` |
| `raw/archives/ETHUSDT-15m-2021-12.zip` | `5f67b5cfc6122db50b2546db64fb1c135fe8ec96aa40990ecc8242ab941549db` | `b6fdd298c6e6fc3a3884212eb42a5ef32fdf21f70182493810d8a7d774d6f92a` |
| `raw/archives/ETHUSDT-15m-2022-01.zip` | `fbf8e9d4b0f0fa533ca2efe5f9f5d5add0f0c363823f930f938907fb8fb7699c` | `5ce3d7a0d57874caf4db0b5a9b5c99f726ac295b806ffdd3d8fa175f5ceee544` |
| `raw/archives/ETHUSDT-15m-2022-02.zip` | `d883f4ee0879395dc33ad8e26ec1ea9e06f76d86b07848386557432dc7a1f5bd` | `f79ce0e0ad1afff80be73d5e6cf9abaf0549d38d840100cabc041527c03ce77d` |
| `raw/archives/ETHUSDT-15m-2022-03.zip` | `da8f35afe58f968800ef5f32208f0092e90325f3e3d73b9e44bf551627b36195` | `de644cc9a1d2957f8e1b78c1008a1020eed574e13b9940de14a85dd995779ff8` |
| `raw/archives/ETHUSDT-15m-2022-04.zip` | `00bda6572dde6a7bfdac52fc6eb5f71a35b1282edb1df5dcb38e33a0ff231e3a` | `245be60a8b578f1ef038e8b44a4e734de299f0ca32e6bf9745d81573897c82e7` |
| `raw/archives/ETHUSDT-15m-2022-05.zip` | `17910dcd95567fc435a1f89322dc12e8bd6af471aaab8451d273b3017893a7fe` | `f023b2c878fe5004c2824976f2dbb3d3082586b9cad4f76adc20331ad6c4f87d` |
| `raw/archives/ETHUSDT-15m-2022-06.zip` | `d0516b7fd012c7f5463c6176cbdd65251357ea63e336f42459e3d75e2584d0ff` | `43e8bdc4c371e4aec30e417d0c01200af01da35a4c2a12c1326bce15e1d8dfc4` |
| `raw/archives/ETHUSDT-15m-2022-07.zip` | `2382dc533b1663d3d44ec8dd778386ef97d6a4bc5c0addc075448ef8c6fedb9b` | `6959e4cfba5289e21e2d3fa928fafd4149c5fc0c69a0a0d257adcc8c6c0109b5` |
| `raw/archives/ETHUSDT-15m-2022-08.zip` | `abcca9d5ba3d43ea709937699dc2a705c1f15d062489375d1f98b7f34ca787ef` | `b10ded1d0078fffdd927710f4f3a2e8ac3dc852be38e884c748e6505468a8135` |
| `raw/archives/ETHUSDT-15m-2022-09.zip` | `abc5d7d500b0260cabeb5496c92db0b5b0e8b9fd4f29b3fb08d270724c98b7c6` | `4670ad2282da98f4219a4a9e7fae03ab97870f1b7925afba82456d40b97811ea` |
| `raw/archives/ETHUSDT-15m-2022-10.zip` | `ce3aee6ea123bea8668df209766a3fe441f0462798983b16f63bf52d61d1e028` | `443e89b04c239c6b5f838739fe5825428618b722c6e44af312f207eca4218abf` |
| `raw/archives/ETHUSDT-15m-2022-11.zip` | `a85f85d6dd7b4ed2235d07de06309420bf6d4b4486adb55f978613b2e8701ccb` | `2423069c5d525a2da27084b2b8a82a1d6144b5bb618f881b0446931518f29879` |
| `raw/archives/ETHUSDT-15m-2022-12.zip` | `a3db71ca486fc15f4cc70e1f6d3d16ded7dffb6357ed7ea0710335a38ad8a039` | `ac2e96037612084da5cc3233f06d4019545734273c72176be3adc78c1c48399b` |
| `raw/archives/ETHUSDT-15m-2023-01.zip` | `1575719192e93650a4f1aea522ed4c7beb909cf7ca46beb047918aa838897d34` | `e6a246e70391e6d661748406898fd88abfb3a97df9671d7e8e20e4f9b85189dc` |
| `raw/archives/ETHUSDT-15m-2023-02.zip` | `a76ad91c947eebdadfcc89ff7cf210204f3e4609c0716dad992db7e83ea4ad43` | `c2052e4b2688d5d004b0a1a365de693a217f3bc002e5634647a191ee4ee990c9` |
| `raw/archives/ETHUSDT-15m-2023-03.zip` | `63f591e35691c501c232b06a980641f87aded1f9497281ad279999babaca1e71` | `e8bf0dd73ab22b993c3983d5e5e9861ecb9dfc900fb7154ae9ab8d26164b2455` |
| `raw/archives/ETHUSDT-15m-2023-04.zip` | `c4931decfaf9c153071727bfeb004c7689aeae1f7e0704b82a04edbf2834f1d1` | `75fce57c1824fbfbd255ca58b8ae03955ea2786187d73f3021046cebdbf3e6ab` |
| `raw/archives/ETHUSDT-15m-2023-05.zip` | `52258dbce42595e70fe2073a9f8324fca6a6da5fe4b5223e1540b82442837849` | `c600662a0bc3b73ec5ed7140310baee0e76f56343ad4e3bbcb661c13fb2d14d3` |
| `raw/archives/ETHUSDT-15m-2023-06.zip` | `d6b6868b735a099f099a77fe51ef5cd8eb86d83aaf85c86d5c8e745e90d4dbaf` | `8e66707e220be340ebdd8d7218d15ba2a04d24d8f76e20f0a3a70c2732f17cee` |
| `raw/archives/ETHUSDT-15m-2023-07.zip` | `b874cf5e8e2396dd8d13bab1340bc528574a658ad339b249f3f0dc95050dffd1` | `fd7d7c5d43e521ee9434e3946ae4dbafeace5442fcda3f337b0f6e098e11d000` |
| `raw/archives/ETHUSDT-15m-2023-08.zip` | `ba3c20e3309010d3d175cc76d13eb1acc71f6d32b483da5b48152b623e17ac38` | `65c44c8b124be4fd209a913a4a892fcd61be6219754a601c2122ac985dc65d1e` |
| `raw/archives/ETHUSDT-15m-2023-09.zip` | `79639262ec81de75316658777b3caf4ecbaf477c2968f56941a0a738c7d26969` | `4e2ab3d635784ca3b4e7b0c226f9f5c43b8e75649e5285059a6c1aedac410896` |
| `raw/archives/ETHUSDT-15m-2023-10.zip` | `6445662660f6f715b510ff8e1caf8d775cf5b72fd7b96f70082adfac1336cddf` | `294adce5eadf2959078ff6b9cdb22c93281bbec5862fb11cded00103e97b163e` |
| `raw/archives/ETHUSDT-15m-2023-11.zip` | `b1feac3245419158f0017a82f95f2199e2172373638f0751ace1c8323ed99f43` | `a429016530e2cd44dc6830001ce09298d9422697b9b90d91b7285c176232df18` |
| `raw/archives/ETHUSDT-15m-2023-12.zip` | `8d74c7e0013b6e5e5dd372073de9bd80d11ce271be2addf9a6b06561705e239e` | `5e58a2e7bc59432e027f093335dd1489ba3b46b0aa0ea238288ecdab8e5a1afc` |
| `raw/archives/ETHUSDT-15m-2024-01.zip` | `a52f64be0752ffd8f1abeed7446045ff2d3c39855e77b636c30ccf2c06ddd008` | `82700a59a24a77c9e389d49ab3bf236fe3eb784e5d924987e55a02b9393d611e` |
| `raw/archives/ETHUSDT-15m-2024-02.zip` | `1e02fac59990c6eeec1f37f5e7fffb0e34279834a78c5934896c098380c59d2a` | `f3cdbf8477ac4835333b16bb2a4df5d22a410b38321594e872aa4c9fa6808c21` |

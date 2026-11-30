"""CLI & HTTP adapter tests for run_perpetual_funding_conditional_price_diagnostic (Tasks 1–3 TDD)."""
from __future__ import annotations

import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

# Import CLI module directly from scripts/
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

import run_perpetual_funding_conditional_price_diagnostic as cli_mod  # noqa: E402

from research.perpetual_funding_conditional_price_diagnostic import (  # noqa: E402
    DiagnosticStopError,
    build_fixed_catalog,
)

HOUR_MS = 3_600_000


def _ms(iso_z: str) -> int:
    return int(datetime.strptime(iso_z, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000)


def _make_zip_and_checksum(csv_filename: str, zip_filename: str, csv_text: str) -> tuple[bytes, str]:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(csv_filename, csv_text.encode("utf-8"))
    zbytes = buf.getvalue()
    zsha = hashlib.sha256(zbytes).hexdigest()
    return zbytes, f"{zsha}  {zip_filename}\n"


def _make_raw_resp(probe_mod, status: int, body: bytes = b"", headers: dict[str, str] | None = None):
    pos = 0
    hdrs = dict(headers or {})

    def _read_chunk(n: int) -> bytes:
        nonlocal pos
        if pos >= len(body):
            return b""
        chunk = body[pos : pos + n]
        pos += len(chunk)
        return chunk

    def _has_more() -> bool:
        return pos < len(body)

    return probe_mod.RawTransportResponse(
        status=status,
        headers=hdrs,
        read_chunk=_read_chunk,
        has_more_hint=_has_more,
    )


def test_t1_cli_subcommands_only_prepare_and_run() -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli_mod.main(["unknown-cmd"])
    assert exc_info.value.code != 0


def test_t1_http_adapter_allowlist_and_zero_send_on_disallowed(tmp_path: Path) -> None:
    probe_mod = cli_mod.load_verified_preflight_probe()
    cat = build_fixed_catalog()
    sends = 0

    def fake_transport(method: str, url: str, timeout: float):
        nonlocal sends
        sends += 1
        return _make_raw_resp(probe_mod, 200, b"[]", {"content-length": "2"})

    client = cli_mod.create_funding_http_client(
        tmp_path / "ledger.jsonl",
        cat,
        transport=fake_transport,
        clock=lambda: 100.0,
        sleeper=lambda _: None,
    )
    assert client.max_attempts == 400
    assert client.max_kline_zips == 84
    assert client.max_dir_listings == 0
    assert client.max_total_bytes == 128 * 1024 * 1024
    assert client.max_single_bytes == 16 * 1024 * 1024
    assert client.max_unzipped_bytes == 256 * 1024 * 1024
    assert client.min_interval_sec == 4.0
    assert client.timeout_sec == 20.0

    # All legacy/disallowed URLs/methods must fail pre-send with ZERO sends
    disallowed = [
        ("https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/?delimiter=/&prefix=data/futures/um/monthly/klines/", "GET", "dir_listing"),
        ("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo=1&pageSize=50", "GET", "cms_list"),
        ("https://developers.binance.com/en/docs/catalog/test", "GET", "docs"),
        ("https://raw.githubusercontent.com/binance/binance-public-data/master/README.md", "GET", "docs"),
        ("https://fapi.binance.com/fapi/v1/exchangeInfo", "POST", "metadata"),
        ("https://data.binance.vision/data/futures/um/monthly/klines/0GUSDT/1h/0GUSDT-1h-2025-11.zip", "GET", "kline_zip"),
        ("https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&symbol=BTCUSDT&startTime=1761955200000&endTime=1764547199999&limit=1000", "GET", "funding_api"),
    ]
    for url, method, category in disallowed:
        with pytest.raises(probe_mod.BudgetStopError) as exc:
            client.fetch(url, method=method, category=category)
        assert exc.value.reason == "unauthorized_url"

    assert sends == 0
    assert client.attempts_used == 0
    assert client.dir_listings_used == 0
    ledger_lines = (tmp_path / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(ledger_lines) == len(disallowed)
    assert all(json.loads(ln)["event"] == "blocked_pre_send" for ln in ledger_lines)


def test_t1_http_adapter_quotas_timeout_redirect_and_access_halts(tmp_path: Path) -> None:
    probe_mod = cli_mod.load_verified_preflight_probe()
    cat = build_fixed_catalog()
    meta_url = "https://fapi.binance.com/fapi/v1/exchangeInfo"
    zip_url = cat["klines"][0]["zip_url"]

    # 1) 401st request blocked pre-send
    sends_count = [0]

    def t_ok(m, u, t):
        sends_count[0] += 1
        return _make_raw_resp(probe_mod, 200, b"{}", {"content-length": "2"})

    c1 = cli_mod.create_funding_http_client(
        tmp_path / "l1.jsonl",
        cat,
        transport=t_ok,
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    for _ in range(400):
        c1.fetch(meta_url, category="metadata")
    with pytest.raises(probe_mod.BudgetStopError) as exc1:
        c1.fetch(meta_url, category="metadata")
    assert exc1.value.reason == "http_attempt_budget_exhausted"
    assert sends_count[0] == 400

    # 2) 85th ZIP request blocked pre-send
    zip_sends = [0]

    def t_zip(m, u, t):
        zip_sends[0] += 1
        return _make_raw_resp(probe_mod, 200, b"PK", {"content-length": "2"})

    c2 = cli_mod.create_funding_http_client(
        tmp_path / "l2.jsonl", cat, transport=t_zip, clock=lambda: 0.0, sleeper=lambda _: None
    )
    for _ in range(84):
        c2.fetch(zip_url, category="kline_zip")
    with pytest.raises(probe_mod.BudgetStopError) as exc2:
        c2.fetch(zip_url, category="kline_zip")
    assert exc2.value.reason == "kline_zip_budget_exhausted"
    assert zip_sends[0] == 84

    # 3) Receive 2 bytes then TimeoutError -> accounts partial bytes, retries once (2 sends, 4 bytes)
    to_sends = [0]

    def t_timeout(m, u, t):
        to_sends[0] += 1
        first = [True]

        def _rc(n: int) -> bytes:
            if first[0]:
                first[0] = False
                return b"ab"
            raise TimeoutError("read timed out")

        return probe_mod.RawTransportResponse(status=200, headers={}, read_chunk=_rc)

    c3 = cli_mod.create_funding_http_client(
        tmp_path / "l3.jsonl", cat, transport=t_timeout, clock=lambda: 0.0, sleeper=lambda _: None
    )
    with pytest.raises(probe_mod.BudgetStopError) as exc3:
        c3.fetch(meta_url, category="metadata")
    assert exc3.value.reason == "transient_network_failed"
    assert to_sends[0] == 2
    assert c3.total_bytes_read == 4
    assert c3.failed_attempts == 2

    # 4) 302 redirect not followed
    r302_sends = [0]

    def t_302(m, u, t):
        r302_sends[0] += 1
        return _make_raw_resp(probe_mod, 302, b"", {"location": "https://fapi.binance.com/fapi/v1/fundingInfo"})

    c4 = cli_mod.create_funding_http_client(
        tmp_path / "l4.jsonl", cat, transport=t_302, clock=lambda: 0.0, sleeper=lambda _: None
    )
    with pytest.raises(probe_mod.BudgetStopError) as exc4:
        c4.fetch(meta_url, category="metadata")
    assert exc4.value.reason == "redirect_not_followed"
    assert r302_sends[0] == 1

    # 5) 403 / 429 / 451 immediately halt network; next call sends 0
    for code in (403, 429, 451):
        h_sends = [0]

        def t_halt(m, u, t, _code=code, _cnt=h_sends):
            _cnt[0] += 1
            return _make_raw_resp(probe_mod, _code, b"denied")

        ch = cli_mod.create_funding_http_client(
            tmp_path / f"l_{code}.jsonl", cat, transport=t_halt, clock=lambda: 0.0, sleeper=lambda _: None
        )
        with pytest.raises(probe_mod.BudgetStopError) as e_first:
            ch.fetch(meta_url, category="metadata")
        assert e_first.value.reason == "access_restricted_or_rate_limited"
        with pytest.raises(probe_mod.BudgetStopError) as e_next:
            ch.fetch(meta_url, category="metadata")
        assert e_next.value.reason == "network_halted"
        assert h_sends[0] == 1


def test_t1_kline_zip_streaming_two_pass_accounting_and_archive_membership(tmp_path: Path) -> None:
    probe_mod = cli_mod.load_verified_preflight_probe()
    cat = build_fixed_catalog()
    nov_obj = next(k for k in cat["klines"] if k["symbol"] == "BTCUSDT" and k["period"] == "2025-11")

    header = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore"
    t1 = _ms("2025-11-30T23:00:00Z")
    t_oob = _ms("2025-12-01T00:00:00Z")
    row_ok = f"{t1},100,101,99,100.5,10,{t1 + HOUR_MS - 1},1000,10,5,500,0"
    row_oob = f"{t_oob},100,101,99,100.5,10,{t_oob + HOUR_MS - 1},1000,10,5,500,0"

    # Valid CSV without trailing newline -> both passes counted into total_unzipped_bytes_read
    csv_ok = f"{header}\n{row_ok}"
    zbytes, cs_text = _make_zip_and_checksum(nov_obj["csv_filename"], nov_obj["zip_filename"], csv_ok)
    zpath = tmp_path / nov_obj["zip_filename"]
    zpath.write_bytes(zbytes)

    client = cli_mod.create_funding_http_client(
        tmp_path / "l_zip.jsonl", cat, clock=lambda: 0.0, sleeper=lambda _: None
    )
    inspect_res, rows = cli_mod.decode_verified_kline_zip(
        client, zpath, checksum_text=cs_text, archive_obj=nov_obj
    )
    assert inspect_res["checksum_sha_match"] is True
    assert len(rows) == 1
    assert rows[0]["open_time_ms"] == t1
    assert client.total_unzipped_bytes_read == 2 * len(csv_ok.encode("utf-8"))

    # Unzipped budget exhausted on second pass -> raises unzip_byte_budget_exhausted
    client_tight = cli_mod.create_funding_http_client(
        tmp_path / "l_zip_tight.jsonl", cat, clock=lambda: 0.0, sleeper=lambda _: None
    )
    client_tight.max_unzipped_bytes = len(csv_ok.encode("utf-8")) + 10
    with pytest.raises(probe_mod.BudgetStopError) as exc_u:
        cli_mod.decode_verified_kline_zip(
            client_tight, zpath, checksum_text=cs_text, archive_obj=nov_obj
        )
    assert exc_u.value.reason == "unzip_byte_budget_exhausted"

    # Valid ZIP + valid CHECKSUM with 12-01 00:00 row inside Nov archive -> STOP=kline_object_time_out_of_range
    csv_oob = f"{header}\n{row_ok}\n{row_oob}\n"
    zbytes_oob, cs_oob = _make_zip_and_checksum(nov_obj["csv_filename"], nov_obj["zip_filename"], csv_oob)
    zpath_oob = tmp_path / "oob.zip"
    zpath_oob.write_bytes(zbytes_oob)
    client_oob = cli_mod.create_funding_http_client(
        tmp_path / "l_zip_oob.jsonl", cat, clock=lambda: 0.0, sleeper=lambda _: None
    )
    with pytest.raises(DiagnosticStopError, match="STOP=kline_object_time_out_of_range"):
        cli_mod.decode_verified_kline_zip(
            client_oob, zpath_oob, checksum_text=cs_oob, archive_obj=nov_obj
        )


def test_t1_funding_pagination_max_2_pages_and_truncation_stop(tmp_path: Path) -> None:
    probe_mod = cli_mod.load_verified_preflight_probe()
    cat = build_fixed_catalog()
    fw = next(w for w in cat["funding_windows"] if w["symbol"] == "BTCUSDT" and w["period"] == "2025-11")
    st = fw["start_ms"]

    # Two full 1000-row pages without reaching window end -> STOP=funding_pagination_truncated (no 3rd page)
    sends = [0]

    def t_two_full(m, u, t):
        sends[0] += 1
        base = st + (sends[0] - 1) * 1000 * 1000
        rows = [
            {
                "symbol": "BTCUSDT",
                "fundingTime": base + i * 1000,
                "fundingRate": "0.0001",
                "markPrice": "100.0",
                "rateType": "Regular",
            }
            for i in range(1000)
        ]
        b = json.dumps(rows).encode("utf-8")
        return _make_raw_resp(probe_mod, 200, b, {"content-length": str(len(b))})

    client = cli_mod.create_funding_http_client(
        tmp_path / "l_pag.jsonl", cat, transport=t_two_full, clock=lambda: 0.0, sleeper=lambda _: None
    )
    with pytest.raises(DiagnosticStopError, match="STOP=funding_pagination_truncated"):
        cli_mod.fetch_funding_window(client, fw)
    assert sends[0] == 2


# =========================
# Task 2 CLI Wiring Test (test_t2_*)
# =========================

from research.perpetual_funding_conditional_price_diagnostic import (  # noqa: E402
    DEFAULT_PROTOCOL,
    FIXED_SYMBOLS,
    build_daily_panel,
    merge_kline_archives,
    parse_funding_records,
)


def test_t2_cli_parser_to_panel_builder_wiring(tmp_path: Path) -> None:
    """Verify real CLI ZIP decoder + funding parser feed directly into build_daily_panel."""
    cat = build_fixed_catalog()
    client = cli_mod.create_funding_http_client(
        tmp_path / "l_t2.jsonl", cat, clock=lambda: 0.0, sleeper=lambda _: None
    )

    d_form = _ms("2025-10-31T00:00:00Z")
    d_obs = _ms("2025-11-01T00:00:00Z")
    e_ms = d_obs + HOUR_MS
    u_ms = e_ms + 24 * HOUR_MS
    header = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore"

    klines_by_sym: dict[str, list[dict]] = {}
    funding_by_sym: dict[str, list[dict]] = {}

    for sym in FIXED_SYMBOLS:
        # 2025-10-31 daily archive (24 bars)
        obj_oct31 = next(k for k in cat["klines"] if k["symbol"] == sym and k["period"] == "2025-10-31")
        csv_oct31 = "\n".join(
            [header]
            + [
                f"{d_form + h * HOUR_MS},100,100,100,100,1,{d_form + (h + 1) * HOUR_MS - 1},10,1,0.5,5,0"
                for h in range(24)
            ]
        ) + "\n"
        zb1, cs1 = _make_zip_and_checksum(obj_oct31["csv_filename"], obj_oct31["zip_filename"], csv_oct31)
        p1 = tmp_path / obj_oct31["zip_filename"]
        p1.write_bytes(zb1)
        _, rows1 = cli_mod.decode_verified_kline_zip(client, p1, checksum_text=cs1, archive_obj=obj_oct31)

        # 2025-11 monthly archive (bars at e_ms and u_ms)
        obj_nov = next(k for k in cat["klines"] if k["symbol"] == sym and k["period"] == "2025-11")
        csv_nov = "\n".join(
            [
                header,
                f"{e_ms},100,102,99,101,1,{e_ms + HOUR_MS - 1},10,1,0.5,5,0",
                f"{u_ms},105,106,104,105,1,{u_ms + HOUR_MS - 1},10,1,0.5,5,0",
            ]
        ) + "\n"
        zb2, cs2 = _make_zip_and_checksum(obj_nov["csv_filename"], obj_nov["zip_filename"], csv_nov)
        p2 = tmp_path / obj_nov["zip_filename"]
        p2.write_bytes(zb2)
        _, rows2 = cli_mod.decode_verified_kline_zip(client, p2, checksum_text=cs2, archive_obj=obj_nov)

        klines_by_sym[sym] = merge_kline_archives(sym, [(obj_oct31, rows1), (obj_nov, rows2)])

        raw_f = json.dumps(
            [
                {"symbol": sym, "fundingTime": d_form + 8 * HOUR_MS + 1, "fundingRate": "0.0003", "markPrice": "100", "rateType": "Regular"},
            ]
        ).encode("utf-8")
        funding_by_sym[sym] = parse_funding_records(raw_f, symbol=sym, start_ms=d_form, end_ms=d_obs)

    panel = build_daily_panel(klines_by_sym, funding_by_sym, protocol=DEFAULT_PROTOCOL, coverage={})
    assert panel["common_dates"] == ["2025-11-01"]
    assert panel["rows"][0]["F"] == pytest.approx(3.0, abs=1e-12)
    assert panel["rows"][0]["y_price_bps"] == pytest.approx(500.0, abs=1e-12)
    assert panel["rows"][0]["path_status"] == "incomplete"
    assert panel["rows"][0]["cashflow_status"] == "unknown"


# =========================
# Task 3 End-to-End CLI Tests (test_t3_*)
# =========================

import math as _math  # noqa: E402
import socket as _socket  # noqa: E402

import numpy as _np  # noqa: E402

import research.perpetual_funding_conditional_price_diagnostic as core_mod  # noqa: E402

_P_MAT = _np.array(
    [
        [1.0, 0.0, 0.0, 0.0],
        [-1.0, 1.0, 0.0, 0.0],
        [0.0, -1.0, 1.0, 0.0],
        [0.0, 0.0, -1.0, 1.0],
        [0.0, 0.0, 0.0, -1.0],
        [0.0, 0.0, 0.0, 0.0],
    ],
    dtype=_np.float64,
)

_PLAN_SHA = "00b2f3c588279cf21ae1f6618dda853246320d21d0f7c95b4967735675cc5f97"


def _build_p1_03_synthetic_url_map(
    *,
    zero_f: bool = False,
) -> dict[str, tuple[int, bytes]]:
    """Canonical raw payload generator for Plan §6 P1-03 (4 non-interfering dates in 2025-11)."""
    cat = build_fixed_catalog()
    obs_dates = ["2025-11-03", "2025-11-06", "2025-11-17", "2025-11-24"]
    t_vals = [1.0, -1.0, 2.0, 3.0]
    day_effects = [2.0, -1.0, 3.0, 4.0]
    header = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore"

    ex_payload = json.dumps(
        {
            "symbols": [
                {
                    "symbol": sym,
                    "status": "TRADING",
                    "contractType": "PERPETUAL",
                    "quoteAsset": "USDT",
                    "marginAsset": "USDT",
                    "underlyingType": "COIN",
                    "onboardDate": 1600000000000,
                }
                for sym in FIXED_SYMBOLS
            ]
        }
    ).encode("utf-8")
    fi_payload = json.dumps(
        [{"symbol": sym, "fundingIntervalHours": 8} for sym in FIXED_SYMBOLS]
    ).encode("utf-8")

    url_map: dict[str, tuple[int, bytes]] = {
        "https://fapi.binance.com/fapi/v1/exchangeInfo": (200, ex_payload),
        "https://fapi.binance.com/fapi/v1/fundingInfo": (200, fi_payload),
    }

    # Build 2025-11 kline CSV & funding JSON for each symbol per exact Plan §6 P1-03 recipe
    for i, sym in enumerate(FIXED_SYMBOLS):
        kline_rows_by_ts: dict[int, str] = {}
        funding_rows: list[dict] = []

        for d_idx, d_str in enumerate(obs_dates):
            d_ms = _ms(f"{d_str}T00:00:00Z")
            form_start = d_ms - 24 * HOUR_MS
            e_ms = d_ms + HOUR_MS
            u_ms = e_ms + 24 * HOUR_MS

            a = 1e-5 * t_vals[d_idx] * float(_P_MAT[i, 0])
            b = 1e-4 * (10.0 + t_vals[d_idx] * float(_P_MAT[i, 1]))
            z = 0.1 * t_vals[d_idx] * float(_P_MAT[i, 2])
            f_bps = 0.0 if zero_f else (t_vals[d_idx] * float(_P_MAT[i, 3]))

            # 24 formation 1h bars
            cur_o = 100.0
            q_hr = 10.0 * _math.exp(z)
            for h in range(24):
                ot = form_start + h * HOUR_MS
                g_h = a + b * ((-1.0) ** h)
                cur_c = cur_o * _math.exp(g_h)
                hi = max(cur_o, cur_c) * 1.001
                lo = min(cur_o, cur_c) * 0.999
                kline_rows_by_ts[ot] = (
                    f"{ot},{cur_o:.17g},{hi:.17g},{lo:.17g},{cur_c:.17g},"
                    f"1.0,{ot + HOUR_MS - 1},{q_hr:.17g},10,0.5,5.0,0"
                )
                cur_o = cur_c

            # Independent closed-form features & y per Plan §6 recipe
            r_val = 10000.0 * _math.expm1(24.0 * a)
            rv_val = 10000.0 * _math.sqrt(24.0 * (a * a + b * b))
            log_q_val = _math.log(240.0) + z
            y_val = (
                0.3 * r_val
                + 0.7 * rv_val
                - 0.2 * log_q_val
                - 2.0 * (t_vals[d_idx] * float(_P_MAT[i, 3]))
                + (i / 2.0)
                + day_effects[d_idx]
            )

            # Endpoints O(e)=100, O(u)=100*(1+y/10000)
            o_e = 100.0
            o_u = 100.0 * (1.0 + y_val / 10000.0)
            kline_rows_by_ts[e_ms] = (
                f"{e_ms},{o_e:.17g},{o_e * 1.001:.17g},{o_e * 0.999:.17g},{o_e:.17g},"
                f"1.0,{e_ms + HOUR_MS - 1},10.0,10,0.5,5.0,0"
            )
            kline_rows_by_ts[u_ms] = (
                f"{u_ms},{o_u:.17g},{o_u * 1.001:.17g},{o_u * 0.999:.17g},{o_u:.17g},"
                f"1.0,{u_ms + HOUR_MS - 1},10.0,10,0.5,5.0,0"
            )

            # 3 formation funding records at 00/08/16h + 1ms of formation day
            rate_each = f_bps / (3.0 * 10000.0)
            for fh in (0, 8, 16):
                funding_rows.append(
                    {
                        "symbol": sym,
                        "fundingTime": form_start + fh * HOUR_MS + 1,
                        "fundingRate": f"{rate_each:.17g}",
                        "markPrice": "100.0",
                        "rateType": "Regular",
                    }
                )

        funding_rows.sort(key=lambda x: x["fundingTime"])
        nov_k = next(k for k in cat["klines"] if k["symbol"] == sym and k["period"] == "2025-11")
        csv_lines = [header] + [kline_rows_by_ts[ts] for ts in sorted(kline_rows_by_ts)]
        zbytes, cs_text = _make_zip_and_checksum(
            nov_k["csv_filename"], nov_k["zip_filename"], "\n".join(csv_lines) + "\n"
        )
        url_map[nov_k["checksum_url"]] = (200, cs_text.encode("utf-8"))
        url_map[nov_k["zip_url"]] = (200, zbytes)

        nov_fw = next(w for w in cat["funding_windows"] if w["symbol"] == sym and w["period"] == "2025-11")
        fw_url = (
            f"https://fapi.binance.com/fapi/v1/fundingRate"
            f"?symbol={sym}&startTime={nov_fw['start_ms']}&endTime={nov_fw['api_end_ms_inclusive']}&limit=1000"
        )
        url_map[fw_url] = (200, json.dumps(funding_rows).encode("utf-8"))

    # All other scheduled kline objects explicitly return 404; other funding windows return []
    for k in cat["klines"]:
        url_map.setdefault(k["checksum_url"], (404, b"Not Found"))
        url_map.setdefault(k["zip_url"], (404, b"Not Found"))
    for w in cat["funding_windows"]:
        fw_url = (
            f"https://fapi.binance.com/fapi/v1/fundingRate"
            f"?symbol={w['symbol']}&startTime={w['start_ms']}&endTime={w['api_end_ms_inclusive']}&limit=1000"
        )
        url_map.setdefault(fw_url, (200, b"[]"))

    return url_map


def test_t3_cli_estimable_regression_wiring(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Plan §6 P1-03 full raw->CLI->catalog->parser->panel->fit->disk oracle + fault injections."""
    probe_mod = cli_mod.load_verified_preflight_probe()

    # Cut off real network socket completely
    def _no_socket(*args, **kwargs):
        raise AssertionError("Real network socket forbidden in synthetic CLI test")

    monkeypatch.setattr(_socket, "create_connection", _no_socket)
    # Allow test evidence parent inside tmp_path via monkeypatch (no production --test-mode flag!)
    monkeypatch.setattr(cli_mod, "EVIDENCE_PARENT", tmp_path / "evidence_parent")
    # Speed up synthetic test bootstrap without altering logic (still runs full RNG & refit path)
    monkeypatch.setattr(
        core_mod,
        "_generate_bootstrap_week_indices",
        lambda k_weeks, b_reps, seed: _np.random.Generator(_np.random.PCG64(seed)).integers(
            0, k_weeks, size=(20, k_weeks), dtype=_np.int64
        ),
    )

    run_root = tmp_path / "evidence_parent" / "20261129T000001Z"
    binding_path = tmp_path / "source_binding.json"
    rc_prep = cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root), "--output", str(binding_path)]
    )
    assert rc_prep == 0
    assert binding_path.is_file()
    assert not run_root.exists()

    binding_sha = hashlib.sha256(binding_path.read_bytes()).hexdigest()
    approval_path = tmp_path / "approval.txt"
    approval_path.write_text("SYNTHETIC_TEST_APPROVAL\n", encoding="utf-8")

    url_map = _build_p1_03_synthetic_url_map(zero_f=False)

    def _fake_transport(method: str, url: str, timeout: float):
        status, body = url_map[url]
        return _make_raw_resp(probe_mod, status, body, {"content-length": str(len(body))})

    rc_run = cli_mod.execute_bound_run(
        binding_path=binding_path,
        binding_sha=binding_sha,
        approval_path=approval_path,
        transport=_fake_transport,
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    assert rc_run == 0
    assert (run_root / "SHA256SUMS").is_file()

    fit_doc = json.loads((run_root / "fit.json").read_text(encoding="utf-8"))
    summary_doc = json.loads((run_root / "summary.json").read_text(encoding="utf-8"))
    cov_doc = json.loads((run_root / "coverage.json").read_text(encoding="utf-8"))

    expected_dates = ["2025-11-03", "2025-11-06", "2025-11-17", "2025-11-24"]
    assert cov_doc["common_dates"] == expected_dates
    assert fit_doc["estimable"] is True
    assert fit_doc["m0"]["rank"] == 3
    assert fit_doc["m1"]["rank"] == 4
    assert fit_doc["m0"]["sample_keys"] == fit_doc["m1"]["sample_keys"]
    assert len(fit_doc["m1"]["sample_keys"]) == 24
    expected_keys = [[sym, d] for d in expected_dates for sym in FIXED_SYMBOLS]
    assert fit_doc["m1"]["sample_keys"] == expected_keys
    assert fit_doc["beta_F"] == pytest.approx(-2.0, rel=0.0, abs=1e-7)

    # All 4 dates are in first half -> second half is empty -> auxiliary not_estimable -> second branch!
    assert summary_doc["observation_label"] == "no_robust_negative_conditional_association_observed"
    assert summary_doc["diagnostic_status"] == "not_estimable"
    assert summary_doc["alpha_research_status"] == "evidence_insufficient"
    assert summary_doc["execution_feasibility"] == "not_evaluated"
    assert summary_doc["minimum_economically_meaningful_gain"] is None
    assert all(v is False for v in summary_doc["authority_flags"].values())

    # Negative fault injection 1: zeroing F makes main model rank-deficient -> NOT estimable (fails beta_F ≈ -2)
    run_root_z = tmp_path / "evidence_parent" / "20261129T000002Z"
    binding_z = tmp_path / "source_binding_z.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root_z), "--output", str(binding_z)]
    ) == 0
    url_map_z = _build_p1_03_synthetic_url_map(zero_f=True)
    rc_z = cli_mod.execute_bound_run(
        binding_path=binding_z,
        binding_sha=hashlib.sha256(binding_z.read_bytes()).hexdigest(),
        approval_path=approval_path,
        transport=lambda m, u, t: _make_raw_resp(probe_mod, url_map_z[u][0], url_map_z[u][1], {"content-length": str(len(url_map_z[u][1]))}),
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    assert rc_z == 0
    fit_z = json.loads((run_root_z / "fit.json").read_text(encoding="utf-8"))
    assert fit_z["estimable"] is False
    assert fit_z["beta_F"] is None

    # Negative fault injection 2: inject unique DiagnosticStopError inside fit_twfe -> RC=2, STOP, NO completion marker
    run_root_err = tmp_path / "evidence_parent" / "20261129T000003Z"
    binding_err = tmp_path / "source_binding_err.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root_err), "--output", str(binding_err)]
    ) == 0

    def _boom_fit(*args, **kwargs):
        raise DiagnosticStopError("injected_fit_sentinel_9f3a", "wiring sentinel")

    monkeypatch.setattr(cli_mod, "fit_twfe", _boom_fit)
    monkeypatch.setattr(core_mod, "fit_twfe", _boom_fit)
    rc_err = cli_mod.execute_bound_run(
        binding_path=binding_err,
        binding_sha=hashlib.sha256(binding_err.read_bytes()).hexdigest(),
        approval_path=approval_path,
        transport=_fake_transport,
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    assert rc_err == 2
    stop_log = json.loads((run_root_err / "logs" / "stop_error.json").read_text(encoding="utf-8"))
    assert stop_log["reason"] == "injected_fit_sentinel_9f3a"
    assert not (run_root_err / "SHA256SUMS").exists()


def test_t3_cli_path_symlink_binding_mismatch_and_tamper_stops(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli_mod, "EVIDENCE_PARENT", tmp_path / "evidence_parent")

    # 1) Wrong plan SHA in prepare -> STOP=plan_authority_mismatch (RC=2)
    rc_bad_plan = cli_mod.main(
        [
            "prepare",
            "--plan-sha",
            "0" * 64,
            "--run-root",
            str(tmp_path / "evidence_parent" / "20261129T000010Z"),
            "--output",
            str(tmp_path / "bad_binding.json"),
        ]
    )
    assert rc_bad_plan == 2
    assert not (tmp_path / "bad_binding.json").exists()

    # 2) Run root outside fixed evidence parent -> STOP=input_path_violation (RC=2)
    rc_bad_root = cli_mod.main(
        [
            "prepare",
            "--plan-sha",
            _PLAN_SHA,
            "--run-root",
            str(tmp_path / "wrong_parent" / "20261129T000011Z"),
            "--output",
            str(tmp_path / "bad_root.json"),
        ]
    )
    assert rc_bad_root == 2

    # 3) Symlink ancestor in output path -> STOP=input_path_violation (RC=2)
    real_dir = tmp_path / "real_out"
    real_dir.mkdir()
    link_dir = tmp_path / "link_out"
    link_dir.symlink_to(real_dir)
    rc_sym = cli_mod.main(
        [
            "prepare",
            "--plan-sha",
            _PLAN_SHA,
            "--run-root",
            str(tmp_path / "evidence_parent" / "20261129T000012Z"),
            "--output",
            str(link_dir / "binding.json"),
        ]
    )
    assert rc_sym == 2

    # 4) Tampered binding SHA on run -> STOP=source_binding_mismatch (RC=2)
    valid_root = tmp_path / "evidence_parent" / "20261129T000013Z"
    valid_binding = tmp_path / "valid_binding.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(valid_root), "--output", str(valid_binding)]
    ) == 0
    appr = tmp_path / "appr.txt"
    appr.write_text("OK\n", encoding="utf-8")
    rc_bad_sha = cli_mod.main(
        ["run", "--source-binding", str(valid_binding), "--binding-sha", "f" * 64, "--approval", str(appr)]
    )
    assert rc_bad_sha == 2
    assert not valid_root.exists()


def test_t3_cli_post_read_directory_swap_and_pre_publish_tamper(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Plan §6: replacing run_root with symlink to identical-bytes copy mid-run MUST STOP pre-publish."""
    import shutil

    probe_mod = cli_mod.load_verified_preflight_probe()
    monkeypatch.setattr(cli_mod, "EVIDENCE_PARENT", tmp_path / "evidence_parent")
    monkeypatch.setattr(
        core_mod,
        "_generate_bootstrap_week_indices",
        lambda k_weeks, b_reps, seed: _np.random.Generator(_np.random.PCG64(seed)).integers(
            0, k_weeks, size=(5, k_weeks), dtype=_np.int64
        ),
    )

    run_root = tmp_path / "evidence_parent" / "20261129T000020Z"
    binding_path = tmp_path / "swap_binding.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root), "--output", str(binding_path)]
    ) == 0
    appr = tmp_path / "appr_swap.txt"
    appr.write_text("SWAP_TEST\n", encoding="utf-8")

    url_map = _build_p1_03_synthetic_url_map(zero_f=False)
    orig_summarize = cli_mod.summarize_diagnostic

    def _swap_dir_after_read(panel, *, protocol):
        res = orig_summarize(panel, protocol=protocol)
        # Swap run_root with a symlink pointing to an exact byte-identical moved copy!
        moved = tmp_path / "moved_identical_copy"
        shutil.move(str(run_root), str(moved))
        run_root.symlink_to(moved)
        return res

    monkeypatch.setattr(cli_mod, "summarize_diagnostic", _swap_dir_after_read)
    rc = cli_mod.execute_bound_run(
        binding_path=binding_path,
        binding_sha=hashlib.sha256(binding_path.read_bytes()).hexdigest(),
        approval_path=appr,
        transport=lambda m, u, t: _make_raw_resp(probe_mod, url_map[u][0], url_map[u][1], {"content-length": str(len(url_map[u][1]))}),
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    assert rc == 2
    assert not (run_root / "SHA256SUMS").exists()
    stop_log = json.loads((run_root / "logs" / "stop_error.json").read_text(encoding="utf-8"))
    assert stop_log["reason"] == "input_path_violation"


# =========================
# Remediation Regression Tests (P1-01 & P2-01)
# =========================


def _stage_temp_repo_copy(tmp_path: Path) -> tuple[Path, Path, Path]:
    """Copy bound repo files and PRE helpers into tmp_path so symlink tests never touch real repo."""
    import shutil

    fake_repo = tmp_path / "fake_repo"
    relpaths = (
        (cli_mod.DESIGN_RELPATH, cli_mod.PLAN_RELPATH)
        + cli_mod.CODE_FILE_RELPATHS
        + cli_mod.RULES_AND_CONFIG_RELPATHS
    )
    for rel in relpaths:
        dst = fake_repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / rel, dst)

    fake_pre = tmp_path / "fake_pre" / "helper"
    fake_pre.mkdir(parents=True, exist_ok=True)
    fake_helper = fake_pre / "preflight_probe.py"
    fake_selftest = fake_pre / "verify_helper_synthetic.py"
    shutil.copy2(cli_mod.PRE_HELPER_PATH, fake_helper)
    shutil.copy2(cli_mod.PRE_SELFTEST_PATH, fake_selftest)
    return fake_repo, fake_helper, fake_selftest


def test_t3_remed_p1_01_bound_doc_and_dependency_symlink_dir_swap_stops(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """P1-01: moving bound docs/ or helper dir and symlinking back with IDENTICAL bytes must STOP."""
    import shutil

    probe_mod = cli_mod.load_verified_preflight_probe()
    fake_repo, fake_helper, fake_selftest = _stage_temp_repo_copy(tmp_path)

    monkeypatch.setattr(cli_mod, "REPO_ROOT", fake_repo)
    monkeypatch.setattr(cli_mod, "PRE_HELPER_PATH", fake_helper)
    monkeypatch.setattr(cli_mod, "PRE_SELFTEST_PATH", fake_selftest)
    monkeypatch.setattr(cli_mod, "_git_head_sha", lambda: cli_mod.EXPECTED_BASE_SHA)
    monkeypatch.setattr(cli_mod, "EVIDENCE_PARENT", tmp_path / "evidence_parent")
    monkeypatch.setattr(
        core_mod,
        "_generate_bootstrap_week_indices",
        lambda k_weeks, b_reps, seed: _np.random.Generator(_np.random.PCG64(seed)).integers(
            0, k_weeks, size=(5, k_weeks), dtype=_np.int64
        ),
    )

    # Prepare valid binding while fake_repo/docs and fake_pre/helper are real directories
    run_root_pre = tmp_path / "evidence_parent" / "20261129T000101Z"
    binding_pre = tmp_path / "binding_pre.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root_pre), "--output", str(binding_pre)]
    ) == 0
    appr = tmp_path / "appr_p1.txt"
    appr.write_text("P1_01_TEST\n", encoding="utf-8")

    url_map = _build_p1_03_synthetic_url_map(zero_f=False)

    def _fake_transport(m, u, t):
        status, body = url_map[u]
        return _make_raw_resp(probe_mod, status, body, {"content-length": str(len(body))})

    # (a) Pre-run attack: move fake_repo/docs -> docs_moved and symlink back (identical SHA-256!)
    docs_dir = fake_repo / "docs"
    docs_moved = tmp_path / "docs_moved_pre"
    shutil.move(str(docs_dir), str(docs_moved))
    docs_dir.symlink_to(docs_moved)
    capsys.readouterr()

    rc_pre = cli_mod.execute_bound_run(
        binding_path=binding_pre,
        binding_sha=hashlib.sha256(binding_pre.read_bytes()).hexdigest(),
        approval_path=appr,
        transport=_fake_transport,
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    out_pre = capsys.readouterr()
    assert rc_pre == 2
    assert "STOP=input_path_violation" in out_pre.err
    assert "EXECUTION_FINISHED" not in out_pre.out
    assert not run_root_pre.exists()

    # Restore real docs directory for mid-run attack
    docs_dir.unlink()
    shutil.move(str(docs_moved), str(docs_dir))

    # (b) Mid-run / pre-publish attack: swap fake_repo/docs to symlink right before publish
    run_root_mid = tmp_path / "evidence_parent" / "20261129T000102Z"
    binding_mid = tmp_path / "binding_mid.json"
    assert cli_mod.main(
        ["prepare", "--plan-sha", _PLAN_SHA, "--run-root", str(run_root_mid), "--output", str(binding_mid)]
    ) == 0

    orig_summarize = cli_mod.summarize_diagnostic
    docs_moved_mid = tmp_path / "docs_moved_mid"

    def _swap_docs_mid_run(panel, *, protocol):
        res = orig_summarize(panel, protocol=protocol)
        shutil.move(str(docs_dir), str(docs_moved_mid))
        docs_dir.symlink_to(docs_moved_mid)
        return res

    monkeypatch.setattr(cli_mod, "summarize_diagnostic", _swap_docs_mid_run)
    capsys.readouterr()

    rc_mid = cli_mod.execute_bound_run(
        binding_path=binding_mid,
        binding_sha=hashlib.sha256(binding_mid.read_bytes()).hexdigest(),
        approval_path=appr,
        transport=_fake_transport,
        clock=lambda: 0.0,
        sleeper=lambda _: None,
    )
    out_mid = capsys.readouterr()
    assert rc_mid == 2
    assert "STOP=input_path_violation" in out_mid.err
    assert "EXECUTION_FINISHED" not in out_mid.out
    assert not (run_root_mid / "SHA256SUMS").exists()
    stop_log = json.loads((run_root_mid / "logs" / "stop_error.json").read_text(encoding="utf-8"))
    assert stop_log["reason"] == "input_path_violation"

    # Restore real docs directory and test (c) dependency helper dir symlink swap
    docs_dir.unlink()
    shutil.move(str(docs_moved_mid), str(docs_dir))
    helper_dir = fake_helper.parent
    helper_moved = tmp_path / "helper_moved"
    shutil.move(str(helper_dir), str(helper_moved))
    helper_dir.symlink_to(helper_moved)

    with pytest.raises(DiagnosticStopError, match="STOP=input_path_violation"):
        cli_mod._verify_binding_semantics(binding_mid, hashlib.sha256(binding_mid.read_bytes()).hexdigest())


def test_t3_remed_p2_01_report_interval_wording_distinguishes_degenerate_vs_complete() -> None:
    """P2-01: V<B must be labeled conditional on valid reps only, NOT full nominal 95% interval."""
    base_binding = {
        "run_root": "/example/run",
        "operation": cli_mod.OPERATION_NAME,
        "design": {"sha256": "d" * 64},
        "plan": {"sha256": "p" * 64},
    }
    base_res_usage = {
        "attempts_used": 10,
        "kline_zips_used": 6,
        "dir_listings_used": 0,
        "total_bytes_read": 1000,
        "total_unzipped_bytes_read": 2000,
    }

    def _make_diag(boot: dict) -> dict:
        return {
            "fit": {
                "estimable": True,
                "not_estimable_reason": None,
                "beta_F": -1.5,
                "m0": {"rank": 3},
                "m1": {"rank": 4},
                "f_resid_iqr": 2.0,
                "conditional_iqr_effect_bps": -3.0,
            },
            "bootstrap": boot,
            "summary": {
                "claim_level": "historical_scenario_only / conditional_association_only / no_alpha_claim",
                "observation_label": "no_robust_negative_conditional_association_observed",
                "phenomenon_status": "not_supported_in_fixed_candidate",
                "diagnostic_status": "estimable",
                "resource_decision": "stop_fixed_candidate",
                "alpha_research_status": "evidence_insufficient",
                "execution_feasibility": "not_evaluated",
                "all_auxiliary_estimable": True,
                "all_auxiliary_negative": False,
                "unmeasured_costs": ["slippage"],
                "path_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24},
                "cashflow_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24},
                "coverage_counts": {
                    "scheduled_dates": 365,
                    "scheduled_calendar_weeks": 53,
                    "total_rows": 2190,
                    "common_dates_count": 4,
                    "main_eligible_rows": 24,
                    "non_empty_weeks_count": 4,
                },
            },
        }

    # Case 1: V < B (9,287 valid, 713 degenerate) -> MUST NOT claim full nominal 95% interval
    md_deg = cli_mod._render_report_md(
        binding=base_binding,
        binding_sha="b" * 64,
        diag=_make_diag(
            {
                "status": "completed",
                "reason": None,
                "replications_executed": 10000,
                "valid_count": 9287,
                "degenerate_count": 713,
                "ci_2_5_bps": -4.0,
                "ci_97_5_bps": 1.0,
            }
        ),
        resource_usage=base_res_usage,
    )
    assert "有效重复条件下的 2.5%/97.5% 分位描述" in md_deg
    assert "不可作为完整名义 95% 区间" in md_deg
    assert "名义 95% 区间 `[" not in md_deg

    # Case 2: V == B (10,000 valid, 0 degenerate) -> nominal 95% interval allowed
    md_full = cli_mod._render_report_md(
        binding=base_binding,
        binding_sha="b" * 64,
        diag=_make_diag(
            {
                "status": "completed",
                "reason": None,
                "replications_executed": 10000,
                "valid_count": 10000,
                "degenerate_count": 0,
                "ci_2_5_bps": -3.0,
                "ci_97_5_bps": -1.0,
            }
        ),
        resource_usage=base_res_usage,
    )
    assert "名义 95% 区间（2.5%/97.5% 分位，`V = B = 10000`，无退化抽样）" in md_full

    # Case 3: V == 0 -> null interval, NOT nominal 95% interval
    md_zero = cli_mod._render_report_md(
        binding=base_binding,
        binding_sha="b" * 64,
        diag=_make_diag(
            {
                "status": "completed",
                "reason": None,
                "replications_executed": 10,
                "valid_count": 0,
                "degenerate_count": 10,
                "ci_2_5_bps": None,
                "ci_97_5_bps": None,
            }
        ),
        resource_usage=base_res_usage,
    )
    assert "无有效重复" in md_zero
    assert "名义 95% 区间" not in md_zero

    # Case 4: not_run -> interval not run, NOT nominal 95% interval
    md_nr = cli_mod._render_report_md(
        binding=base_binding,
        binding_sha="b" * 64,
        diag=_make_diag(
            {
                "status": "not_run",
                "reason": "m1_rank_deficient_or_f_collinear",
                "replications_executed": 0,
                "valid_count": 0,
                "degenerate_count": 0,
                "ci_2_5_bps": None,
                "ci_97_5_bps": None,
            }
        ),
        resource_usage=base_res_usage,
    )
    assert "区间未运行" in md_nr
    assert "名义 95% 区间" not in md_nr

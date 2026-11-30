"""Bounded conditional price-information diagnostic for ordinary USDT-M perpetual funding.

Implements Design SHA-256 1c3d596ad28cbc81e496aefeb453789ee438ca9bccfee94c9d216f6f813cf920.
Pure domain logic only: zero network I/O, zero file I/O, zero trading/execution imports.
"""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timezone
from typing import Any

FIXED_SYMBOLS: tuple[str, ...] = (
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
    "XRPUSDT",
    "DOGEUSDT",
    "ADAUSDT",
)

OBSERVATION_START_DATE = "2025-11-01"
OBSERVATION_END_DATE = "2026-11-01"
FORMATION_BOUNDARY_DATE = "2025-10-31"
OUTCOME_BOUNDARY_DATE = "2026-11-01"

MONTHLY_PERIODS: tuple[str, ...] = (
    "2025-11",
    "2025-12",
    "2026-01",
    "2026-02",
    "2026-03",
    "2026-04",
    "2026-05",
    "2026-06",
    "2026-07",
    "2026-08",
    "2026-09",
    "2026-10",
)

HOUR_MS = 3_600_000
DAY_MS = 86_400_000

EXPECTED_KLINE_HEADER: tuple[str, ...] = (
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_volume",
    "count",
    "taker_buy_volume",
    "taker_buy_quote_volume",
    "ignore",
)

DEFAULT_PROTOCOL: dict[str, Any] = {
    "symbols": list(FIXED_SYMBOLS),
    "observation_start_date": OBSERVATION_START_DATE,
    "observation_end_date_exclusive": OBSERVATION_END_DATE,
    "observation_days": 365,
    "formation_window_hours": 24,
    "outcome_window_hours": 24,
    "entry_offset_hours": 1,
    "controls": ["r24", "rv24", "log_q24"],
    "treatment": "F",
    "expected_sign": "negative",
    "lstsq_rcond": None,
    "bootstrap_replications": 10000,
    "bootstrap_seed": 20261128,
    "bootstrap_rng": "numpy.random.Generator(numpy.random.PCG64(20261128))",
    "quantile_method": "linear",
    "first_half_utc": ["2025-11-01", "2026-05-01"],
    "second_half_utc": ["2026-05-01", "2026-11-01"],
    "http_limits": {
        "max_attempts": 400,
        "max_kline_zips": 84,
        "max_dir_listings": 0,
        "max_total_bytes": 128 * 1024 * 1024,
        "max_single_bytes": 16 * 1024 * 1024,
        "max_unzipped_bytes": 256 * 1024 * 1024,
        "min_interval_sec": 4.0,
        "timeout_sec": 20.0,
        "funding_max_pages_per_window": 2,
    },
}


class DiagnosticStopError(RuntimeError):
    """Fail-closed domain stop error exposing structured reason and STOP=<reason> message."""

    def __init__(self, reason: str, detail: str = "") -> None:
        self.reason = reason
        self.detail = detail
        msg = f"STOP={reason}: {detail}" if detail else f"STOP={reason}"
        super().__init__(msg)


def _utc_date_ms(date_str: str, hour: int = 0) -> int:
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(hour=hour, tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def _month_bounds_ms(period: str) -> tuple[int, int]:
    year_s, month_s = period.split("-")
    year = int(year_s)
    month = int(month_s)
    start_dt = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end_dt = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end_dt = datetime(year, month + 1, 1, tzinfo=timezone.utc)
    return int(start_dt.timestamp() * 1000), int(end_dt.timestamp() * 1000)


def build_fixed_catalog() -> dict[str, Any]:
    """Build the deterministic fixed catalog for 6 symbols x (12 monthly + 2 daily boundary)."""
    metadata = [
        {
            "object_id": "fapi_exchangeInfo",
            "url": "https://fapi.binance.com/fapi/v1/exchangeInfo",
            "relpath": "raw/metadata/fapi_exchangeInfo.json",
        },
        {
            "object_id": "fapi_fundingInfo",
            "url": "https://fapi.binance.com/fapi/v1/fundingInfo",
            "relpath": "raw/metadata/fapi_fundingInfo.json",
        },
    ]

    klines: list[dict[str, Any]] = []
    funding_windows: list[dict[str, Any]] = []

    b0_start = _utc_date_ms(FORMATION_BOUNDARY_DATE)
    b0_end = b0_start + DAY_MS
    b1_start = _utc_date_ms(OUTCOME_BOUNDARY_DATE)
    b1_end = b1_start + DAY_MS
    # Last funding window ends inclusively at 2026-11-01T01:00:00.000Z (u of last day 2026-10-31)
    b1_funding_api_end_inc = _utc_date_ms(OUTCOME_BOUNDARY_DATE, hour=1)
    b1_funding_parser_end = b1_funding_api_end_inc + 1

    for sym in FIXED_SYMBOLS:
        # 1) Pre-boundary daily archive (2025-10-31)
        period_entries: list[tuple[str, str, int, int, int, int]] = [
            ("daily", FORMATION_BOUNDARY_DATE, b0_start, b0_end, b0_start, b0_end),
        ]
        # 2) 12 monthly archives (2025-11 .. 2026-10)
        for p in MONTHLY_PERIODS:
            ms_start, ms_end = _month_bounds_ms(p)
            period_entries.append(("monthly", p, ms_start, ms_end, ms_start, ms_end))
        # 3) Post-boundary daily archive (2026-11-01)
        period_entries.append(
            ("daily", OUTCOME_BOUNDARY_DATE, b1_start, b1_end, b1_start, b1_funding_parser_end)
        )

        for granularity, period, k_start, k_end, f_start, f_end in period_entries:
            zip_filename = f"{sym}-1h-{period}.zip"
            csv_filename = f"{sym}-1h-{period}.csv"
            zip_url = f"https://data.binance.vision/data/futures/um/{granularity}/klines/{sym}/1h/{zip_filename}"
            checksum_url = f"{zip_url}.CHECKSUM"
            klines.append(
                {
                    "object_id": f"kline_{sym}_{period}",
                    "symbol": sym,
                    "granularity": granularity,
                    "period": period,
                    "archive_start_ms": k_start,
                    "archive_end_ms": k_end,
                    "zip_filename": zip_filename,
                    "csv_filename": csv_filename,
                    "zip_url": zip_url,
                    "checksum_url": checksum_url,
                    "zip_relpath": f"raw/klines/{sym}/{zip_filename}",
                    "checksum_relpath": f"raw/klines/{sym}/{zip_filename}.CHECKSUM",
                }
            )
            api_end_inc = (
                b1_funding_api_end_inc
                if period == OUTCOME_BOUNDARY_DATE
                else f_end - 1
            )
            funding_windows.append(
                {
                    "window_id": f"funding_{sym}_{period}",
                    "symbol": sym,
                    "granularity": granularity,
                    "period": period,
                    "start_ms": f_start,
                    "end_ms": f_end,
                    "api_end_ms_inclusive": api_end_inc,
                    "max_pages": 2,
                    "relpath_prefix": f"raw/funding/{sym}/{sym}_{period}",
                }
            )

    return {
        "symbols": list(FIXED_SYMBOLS),
        "metadata": metadata,
        "klines": klines,
        "funding_windows": funding_windows,
        "dir_listings": [],
    }


def _parse_finite_float(val: Any, *, field_name: str, stop_reason: str) -> float:
    if isinstance(val, bool) or val is None:
        raise DiagnosticStopError(stop_reason, f"{field_name} invalid value: {val!r}")
    if isinstance(val, (int, float)):
        fval = float(val)
    elif isinstance(val, str):
        s = val.strip()
        if not s:
            raise DiagnosticStopError(stop_reason, f"{field_name} empty string")
        try:
            fval = float(s)
        except ValueError as exc:
            raise DiagnosticStopError(stop_reason, f"{field_name} non-numeric: {val!r}") from exc
    else:
        raise DiagnosticStopError(stop_reason, f"{field_name} unsupported type: {type(val).__name__}")
    if not math.isfinite(fval):
        raise DiagnosticStopError(stop_reason, f"{field_name} non-finite: {val!r}")
    return fval


def parse_funding_records(
    payload: bytes,
    *,
    symbol: str,
    start_ms: int,
    end_ms: int,
) -> list[dict[str, Any]]:
    """Strictly parse Binance fundingRate JSON array for [start_ms, end_ms)."""
    if start_ms >= end_ms:
        raise DiagnosticStopError("funding_schema_invalid", f"invalid window [{start_ms}, {end_ms})")
    try:
        decoded = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiagnosticStopError("funding_schema_invalid", f"invalid JSON payload: {exc}") from exc

    if not isinstance(decoded, list):
        raise DiagnosticStopError(
            "funding_schema_invalid", f"expected JSON list, got {type(decoded).__name__}"
        )

    out: list[dict[str, Any]] = []
    prev_ft: int | None = None

    for idx, item in enumerate(decoded):
        if not isinstance(item, dict):
            raise DiagnosticStopError("funding_schema_invalid", f"row {idx} is not an object")

        if "rateType" not in item:
            raise DiagnosticStopError("funding_rate_type_invalid", f"row {idx} missing rateType")
        rt = item["rateType"]
        if not isinstance(rt, str) or rt != "Regular":
            raise DiagnosticStopError(
                "funding_rate_type_invalid", f"row {idx} rateType={rt!r} != 'Regular'"
            )

        if "symbol" not in item or not isinstance(item["symbol"], str) or item["symbol"] != symbol:
            raise DiagnosticStopError(
                "funding_schema_invalid", f"row {idx} symbol={item.get('symbol')!r} != {symbol!r}"
            )

        if "fundingTime" not in item:
            raise DiagnosticStopError("funding_schema_invalid", f"row {idx} missing fundingTime")
        ft = item["fundingTime"]
        if not isinstance(ft, int) or isinstance(ft, bool):
            raise DiagnosticStopError("funding_schema_invalid", f"row {idx} non-int fundingTime={ft!r}")

        if not (start_ms <= ft < end_ms):
            raise DiagnosticStopError(
                "funding_time_out_of_range",
                f"row {idx} fundingTime={ft} outside [{start_ms}, {end_ms})",
            )

        if prev_ft is not None and ft <= prev_ft:
            raise DiagnosticStopError(
                "funding_sequence_invalid",
                f"row {idx} fundingTime={ft} <= prev={prev_ft}",
            )
        prev_ft = ft

        if "fundingRate" not in item:
            raise DiagnosticStopError("funding_schema_invalid", f"row {idx} missing fundingRate")
        fr = _parse_finite_float(
            item["fundingRate"], field_name="fundingRate", stop_reason="funding_schema_invalid"
        )

        # Optional markPrice: missing, null, or empty string -> None; if present must be finite > 0
        mp: float | None
        if "markPrice" not in item or item["markPrice"] is None:
            mp = None
        elif isinstance(item["markPrice"], str) and item["markPrice"].strip() == "":
            mp = None
        else:
            mp = _parse_finite_float(
                item["markPrice"], field_name="markPrice", stop_reason="funding_mark_price_invalid"
            )
            if mp <= 0.0:
                raise DiagnosticStopError(
                    "funding_mark_price_invalid", f"row {idx} non-positive markPrice={mp}"
                )

        out.append(
            {
                "symbol": symbol,
                "funding_time_ms": ft,
                "funding_rate": fr,
                "mark_price": mp,
                "rate_type": "Regular",
            }
        )

    return out


def merge_funding_windows(
    symbol: str,
    window_records: list[tuple[dict[str, Any], list[dict[str, Any]]]],
) -> list[dict[str, Any]]:
    """Order windows by catalog start_ms and verify global strictly ascending funding_time_ms."""
    ordered = sorted(window_records, key=lambda pair: int(pair[0]["start_ms"]))
    merged: list[dict[str, Any]] = []
    prev_ft: int | None = None
    for _, recs in ordered:
        for r in recs:
            if r["symbol"] != symbol:
                raise DiagnosticStopError(
                    "funding_schema_invalid", f"symbol mismatch in merge: {r['symbol']} != {symbol}"
                )
            ft = int(r["funding_time_ms"])
            if prev_ft is not None and ft <= prev_ft:
                raise DiagnosticStopError(
                    "funding_sequence_invalid",
                    f"global duplicate/out-of-order funding_time_ms={ft} <= {prev_ft}",
                )
            prev_ft = ft
            merged.append(r)
    return merged


def parse_kline_csv_lines(
    lines: list[str],
    *,
    symbol: str,
    archive_start_ms: int,
    archive_end_ms: int,
) -> list[dict[str, Any]]:
    """Strictly parse UM 1h kline CSV lines and enforce [archive_start_ms, archive_end_ms)."""
    if archive_start_ms >= archive_end_ms:
        raise DiagnosticStopError(
            "kline_schema_invalid", f"invalid archive bounds [{archive_start_ms}, {archive_end_ms})"
        )

    rows: list[dict[str, Any]] = []
    header_checked = False
    prev_ot: int | None = None

    for line_no, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        cols = next(csv.reader([stripped]))
        if not header_checked:
            header_checked = True
            if not cols[0].strip().isdigit():
                cleaned = tuple(c.strip() for c in cols)
                if cleaned != EXPECTED_KLINE_HEADER:
                    raise DiagnosticStopError(
                        "kline_schema_invalid",
                        f"unexpected kline CSV header: {cleaned}",
                    )
                continue

        if len(cols) != 12:
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} expected 12 columns, got {len(cols)}"
            )

        try:
            ot = int(cols[0].strip())
            ct = int(cols[6].strip())
        except ValueError as exc:
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} non-integer timestamps"
            ) from exc

        if not (10**12 <= ot < 10**14):
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} open_time not ms: {ot}"
            )
        if ot % HOUR_MS != 0:
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} open_time not on 1h grid: {ot}"
            )
        if ct != ot + HOUR_MS - 1:
            raise DiagnosticStopError(
                "kline_schema_invalid",
                f"line {line_no} close_time={ct} != open_time+3599999 ({ot + HOUR_MS - 1})",
            )

        if not (archive_start_ms <= ot < archive_end_ms):
            raise DiagnosticStopError(
                "kline_object_time_out_of_range",
                f"line {line_no} open_time={ot} outside archive [{archive_start_ms}, {archive_end_ms})",
            )

        if prev_ot is not None and ot <= prev_ot:
            raise DiagnosticStopError(
                "kline_schema_invalid",
                f"line {line_no} non-ascending open_time={ot} <= prev={prev_ot}",
            )
        prev_ot = ot

        o_val = _parse_finite_float(cols[1], field_name="open", stop_reason="kline_schema_invalid")
        h_val = _parse_finite_float(cols[2], field_name="high", stop_reason="kline_schema_invalid")
        l_val = _parse_finite_float(cols[3], field_name="low", stop_reason="kline_schema_invalid")
        c_val = _parse_finite_float(cols[4], field_name="close", stop_reason="kline_schema_invalid")
        v_val = _parse_finite_float(cols[5], field_name="volume", stop_reason="kline_schema_invalid")
        q_val = _parse_finite_float(cols[7], field_name="quote_volume", stop_reason="kline_schema_invalid")

        if min(o_val, h_val, l_val, c_val) <= 0.0:
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} non-positive OHLC"
            )
        if l_val > min(o_val, c_val) or h_val < max(o_val, c_val) or l_val > h_val:
            raise DiagnosticStopError(
                "kline_schema_invalid",
                f"line {line_no} invalid OHLC ordering: O={o_val} H={h_val} L={l_val} C={c_val}",
            )
        if v_val < 0.0 or q_val < 0.0:
            raise DiagnosticStopError(
                "kline_schema_invalid", f"line {line_no} negative volume/quote_volume"
            )

        rows.append(
            {
                "symbol": symbol,
                "open_time_ms": ot,
                "close_time_ms": ct,
                "open": o_val,
                "high": h_val,
                "low": l_val,
                "close": c_val,
                "volume": v_val,
                "quote_volume": q_val,
            }
        )

    return rows


def merge_kline_archives(
    symbol: str,
    archive_records: list[tuple[dict[str, Any], list[dict[str, Any]]]],
) -> list[dict[str, Any]]:
    """Order verified archives by catalog archive_start_ms and enforce global unique ascending open_time_ms."""
    ordered = sorted(archive_records, key=lambda pair: int(pair[0]["archive_start_ms"]))
    merged: list[dict[str, Any]] = []
    prev_ot: int | None = None
    for _, recs in ordered:
        for r in recs:
            if r["symbol"] != symbol:
                raise DiagnosticStopError(
                    "kline_schema_invalid", f"symbol mismatch in merge: {r['symbol']} != {symbol}"
                )
            ot = int(r["open_time_ms"])
            if prev_ot is not None and ot <= prev_ot:
                raise DiagnosticStopError(
                    "kline_global_sequence_invalid",
                    f"global duplicate/regression open_time_ms={ot} <= {prev_ot}",
                )
            prev_ot = ot
            merged.append(r)
    return merged


def validate_exchange_and_funding_metadata(
    exchange_payload: bytes,
    funding_info_payload: bytes,
    *,
    symbols: tuple[str, ...] = FIXED_SYMBOLS,
) -> dict[str, Any]:
    """Verify 6 fixed symbols have ordinary USDT-M crypto perpetual identity in snapshots."""
    try:
        ex_obj = json.loads(exchange_payload.decode("utf-8"))
        fi_obj = json.loads(funding_info_payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiagnosticStopError("metadata_identity_conflict", f"metadata JSON parse failed: {exc}") from exc

    if not isinstance(ex_obj, dict) or not isinstance(ex_obj.get("symbols"), list):
        raise DiagnosticStopError("metadata_identity_conflict", "exchangeInfo missing symbols list")
    if not isinstance(fi_obj, list):
        raise DiagnosticStopError("metadata_identity_conflict", "fundingInfo is not a list")

    ex_map: dict[str, dict[str, Any]] = {}
    for entry in ex_obj["symbols"]:
        if isinstance(entry, dict) and isinstance(entry.get("symbol"), str):
            ex_map[entry["symbol"]] = entry

    fi_map: dict[str, dict[str, Any]] = {}
    for entry in fi_obj:
        if isinstance(entry, dict) and isinstance(entry.get("symbol"), str):
            fi_map[entry["symbol"]] = entry

    verified: dict[str, dict[str, Any]] = {}
    for sym in symbols:
        e = ex_map.get(sym)
        if e is None:
            raise DiagnosticStopError("metadata_identity_conflict", f"{sym} absent from exchangeInfo")
        if (
            e.get("contractType") != "PERPETUAL"
            or e.get("quoteAsset") != "USDT"
            or e.get("marginAsset") != "USDT"
            or e.get("underlyingType") != "COIN"
        ):
            raise DiagnosticStopError(
                "metadata_identity_conflict",
                (
                    f"{sym} is not ordinary USDT-M crypto perpetual: "
                    f"contractType={e.get('contractType')!r}, underlyingType={e.get('underlyingType')!r}, "
                    f"quoteAsset={e.get('quoteAsset')!r}, marginAsset={e.get('marginAsset')!r}"
                ),
            )
        f = fi_map.get(sym)
        verified[sym] = {
            "status": e.get("status"),
            "contractType": e.get("contractType"),
            "underlyingType": e.get("underlyingType"),
            "quoteAsset": e.get("quoteAsset"),
            "marginAsset": e.get("marginAsset"),
            "onboardDate": e.get("onboardDate"),
            "current_fundingIntervalHours_snapshot": f.get("fundingIntervalHours") if f else None,
        }

    return {
        "all_ordinary_usdtm_crypto_perpetual": True,
        "historical_continuous_tradability": "unknown",
        "historical_interval_proven": False,
        "symbols": verified,
    }


def _iter_observation_dates(start_date: str, end_date_exclusive: str) -> list[str]:
    from datetime import date, timedelta

    cur = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date_exclusive)
    out: list[str] = []
    while cur < end:
        out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


def _week_start_monday_utc(date_str: str) -> str:
    from datetime import date, timedelta

    d = date.fromisoformat(date_str)
    return (d - timedelta(days=d.weekday())).isoformat()


def _kline_object_id_for_ms(symbol: str, ts_ms: int) -> str:
    dt = datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)
    ymd = dt.strftime("%Y-%m-%d")
    if ymd in (FORMATION_BOUNDARY_DATE, OUTCOME_BOUNDARY_DATE):
        return f"kline_{symbol}_{ymd}"
    return f"kline_{symbol}_{dt.strftime('%Y-%m')}"


def _funding_window_id_for_ms(symbol: str, ts_ms: int) -> str:
    dt = datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc)
    ymd = dt.strftime("%Y-%m-%d")
    if ymd in (FORMATION_BOUNDARY_DATE, OUTCOME_BOUNDARY_DATE):
        return f"funding_{symbol}_{ymd}"
    return f"funding_{symbol}_{dt.strftime('%Y-%m')}"


def build_daily_panel(
    klines: dict[str, list[dict[str, Any]]],
    funding: dict[str, list[dict[str, Any]]],
    *,
    protocol: dict[str, Any],
    coverage: dict[str, Any],
) -> dict[str, Any]:
    """Construct the 2,190-row daily ledger with independent main/path/cashflow valid sets."""
    from bisect import bisect_left, bisect_right
    from collections import Counter

    symbols = tuple(protocol["symbols"])
    obs_dates = _iter_observation_dates(
        str(protocol["observation_start_date"]),
        str(protocol["observation_end_date_exclusive"]),
    )
    entry_offset_ms = int(protocol["entry_offset_hours"]) * HOUR_MS
    form_window_ms = int(protocol["formation_window_hours"]) * HOUR_MS
    outcome_window_ms = int(protocol["outcome_window_hours"]) * HOUR_MS
    form_bars_required = int(protocol["formation_window_hours"])
    outcome_bars_required = int(protocol["outcome_window_hours"])

    # Index klines and funding per symbol with strict invariant verification
    kline_index: dict[str, dict[int, dict[str, Any]]] = {}
    for sym in symbols:
        idx_map: dict[int, dict[str, Any]] = {}
        prev_ot: int | None = None
        for bar in klines.get(sym, []):
            ot = int(bar["open_time_ms"])
            if prev_ot is not None and ot <= prev_ot:
                raise DiagnosticStopError(
                    "kline_global_sequence_invalid",
                    f"{sym} non-ascending/duplicate open_time_ms={ot} <= {prev_ot}",
                )
            prev_ot = ot
            idx_map[ot] = bar
        kline_index[sym] = idx_map

    funding_sorted: dict[str, list[dict[str, Any]]] = {}
    funding_times: dict[str, list[int]] = {}
    for sym in symbols:
        recs = funding.get(sym, [])
        times: list[int] = []
        prev_ft: int | None = None
        for r in recs:
            if r.get("rate_type") != "Regular":
                raise DiagnosticStopError(
                    "funding_rate_type_invalid",
                    f"{sym} record rate_type={r.get('rate_type')!r} != 'Regular'",
                )
            ft = int(r["funding_time_ms"])
            if prev_ft is not None and ft <= prev_ft:
                raise DiagnosticStopError(
                    "funding_sequence_invalid",
                    f"{sym} non-ascending/duplicate funding_time_ms={ft} <= {prev_ft}",
                )
            prev_ft = ft
            times.append(ft)
        funding_sorted[sym] = recs
        funding_times[sym] = times

    funding_gaps_by_sym: dict[str, list[tuple[int, int]]] = coverage.get("funding_coverage_gaps", {})

    def _has_funding_gap(sym: str, win_start: int, win_end: int, *, inclusive_end: bool) -> bool:
        for g_st, g_en in funding_gaps_by_sym.get(sym, []):
            if inclusive_end:
                if g_st <= win_end and g_en >= win_start:
                    return True
            else:
                if g_st < win_end and g_en > win_start:
                    return True
        return False

    scheduled_weeks = sorted({_week_start_monday_utc(d) for d in obs_dates})
    all_rows: list[dict[str, Any]] = []
    common_dates: list[str] = []
    main_exclusion_reason_counts: Counter[str] = Counter()
    per_symbol_own_gap_counts: dict[str, Counter[str]] = {sym: Counter() for sym in symbols}
    linked_exclusions = 0

    for date_str in obs_dates:
        d_ms = _utc_date_ms(date_str, hour=0)
        e_ms = d_ms + entry_offset_ms
        u_ms = e_ms + outcome_window_ms
        form_start_ms = d_ms - form_window_ms
        week_start = _week_start_monday_utc(date_str)

        day_rows: list[dict[str, Any]] = []
        day_own_ready: list[bool] = []

        for sym in symbols:
            kmap = kline_index[sym]
            f_recs = funding_sorted[sym]
            f_ts = funding_times[sym]

            own_reasons: list[str] = []

            # 1) Formation klines strictly in [D - 24h, D)
            form_bars: list[dict[str, Any]] = []
            for h in range(form_bars_required):
                bar = kmap.get(form_start_ms + h * HOUR_MS)
                if bar is not None:
                    form_bars.append(bar)
            form_kline_count = len(form_bars)

            r24: float | None = None
            rv24: float | None = None
            log_q24: float | None = None
            if form_kline_count < form_bars_required:
                own_reasons.append("formation_klines_incomplete")
            else:
                q_sum = sum(float(b["quote_volume"]) for b in form_bars)
                if not (math.isfinite(q_sum) and q_sum > 0.0):
                    own_reasons.append("formation_quote_volume_nonpositive")
                else:
                    first_open = float(form_bars[0]["open"])
                    last_close = float(form_bars[-1]["close"])
                    r24 = 10000.0 * (last_close / first_open - 1.0)
                    rv24 = 10000.0 * math.sqrt(
                        sum(math.log(float(b["close"]) / float(b["open"])) ** 2 for b in form_bars)
                    )
                    log_q24 = math.log(q_sum)
                    if not (math.isfinite(r24) and math.isfinite(rv24) and math.isfinite(log_q24)):
                        r24 = rv24 = log_q24 = None
                        own_reasons.append("formation_features_nonfinite")

            # 2) Formation funding strictly in [D - 24h, D) (raw ms; markPrice optional)
            lo_f = bisect_left(f_ts, form_start_ms)
            hi_f = bisect_left(f_ts, d_ms)
            form_funding = f_recs[lo_f:hi_f]
            f_val: float | None = None
            if _has_funding_gap(sym, form_start_ms, d_ms, inclusive_end=False):
                own_reasons.append("formation_funding_coverage_unknown")
            elif len(form_funding) == 0:
                own_reasons.append("formation_funding_missing")
            else:
                f_sum = 10000.0 * sum(float(r["funding_rate"]) for r in form_funding)
                if math.isfinite(f_sum):
                    f_val = f_sum
                else:
                    own_reasons.append("formation_funding_nonfinite")

            # 3) Reference price endpoints O(e) and O(u)
            entry_bar = kmap.get(e_ms)
            exit_bar = kmap.get(u_ms)
            entry_open: float | None = float(entry_bar["open"]) if entry_bar is not None else None
            exit_open: float | None = float(exit_bar["open"]) if exit_bar is not None else None
            if entry_open is None:
                own_reasons.append("entry_endpoint_missing")
            if exit_open is None:
                own_reasons.append("exit_endpoint_missing")

            y_price_bps: float | None = None
            if entry_open is not None and exit_open is not None:
                y_val = 10000.0 * (exit_open / entry_open - 1.0)
                if math.isfinite(y_val):
                    y_price_bps = y_val
                else:
                    own_reasons.append("outcome_return_nonfinite")

            own_ready = len(own_reasons) == 0

            # 4) Independent outcome path valid set on [e, u) (24 full 1h bars)
            outcome_bars: list[dict[str, Any]] = []
            for h in range(outcome_bars_required):
                bar = kmap.get(e_ms + h * HOUR_MS)
                if bar is not None:
                    outcome_bars.append(bar)
            path_gap_reasons: list[str] = []
            if entry_open is None:
                path_gap_reasons.append("entry_endpoint_missing")
            if len(outcome_bars) < outcome_bars_required:
                path_gap_reasons.append("outcome_path_incomplete")

            mae_bps: float | None = None
            mfe_bps: float | None = None
            if not path_gap_reasons and entry_open is not None:
                min_low = min(float(b["low"]) for b in outcome_bars)
                max_high = max(float(b["high"]) for b in outcome_bars)
                mae_bps = 10000.0 * (min_low / entry_open - 1.0)
                mfe_bps = 10000.0 * (max_high / entry_open - 1.0)
                path_status = "valid"
            else:
                path_status = "incomplete"

            # 5) Independent future cashflow valid set on (e, u) with boundary checks at e and u
            lo_cf = bisect_left(f_ts, e_ms)
            hi_cf = bisect_right(f_ts, u_ms)
            window_cf_recs = f_recs[lo_cf:hi_cf]
            boundary_recs = [r for r in window_cf_recs if int(r["funding_time_ms"]) in (e_ms, u_ms)]
            interior_recs = [r for r in window_cf_recs if e_ms < int(r["funding_time_ms"]) < u_ms]

            cashflow_gap_reasons: list[str] = []
            if _has_funding_gap(sym, e_ms, u_ms, inclusive_end=True):
                cashflow_gap_reasons.append("funding_coverage_unknown")
            if boundary_recs:
                cashflow_gap_reasons.append("settlement_boundary_order_unknown")
            if not interior_recs and not boundary_recs and "funding_coverage_unknown" not in cashflow_gap_reasons:
                cashflow_gap_reasons.append("funding_coverage_unknown")
            if any(r["mark_price"] is None for r in interior_recs):
                cashflow_gap_reasons.append("funding_mark_price_missing")
            if entry_open is None:
                cashflow_gap_reasons.append("entry_endpoint_missing")

            c_funding_bps: float | None = None
            price_minus_funding_bps: float | None = None
            if not cashflow_gap_reasons and entry_open is not None and interior_recs:
                c_val = 10000.0 * sum(
                    float(r["funding_rate"]) * float(r["mark_price"]) / entry_open
                    for r in interior_recs
                )
                if math.isfinite(c_val):
                    c_funding_bps = c_val
                    if y_price_bps is not None:
                        price_minus_funding_bps = y_price_bps - c_funding_bps
                        cashflow_status = "valid"
                    else:
                        cashflow_status = "price_endpoint_missing"
                else:
                    cashflow_gap_reasons.append("cashflow_nonfinite")
                    cashflow_status = "unknown"
            else:
                cashflow_status = "unknown"

            # Source lineage links (actual catalog object IDs + timestamps only, never fabricated SHA)
            kline_obj_ids = sorted(
                {
                    _kline_object_id_for_ms(sym, form_start_ms),
                    _kline_object_id_for_ms(sym, e_ms),
                    _kline_object_id_for_ms(sym, u_ms),
                }
            )
            funding_win_ids = sorted(
                {
                    _funding_window_id_for_ms(sym, form_start_ms),
                    _funding_window_id_for_ms(sym, e_ms),
                    _funding_window_id_for_ms(sym, u_ms),
                }
            )

            row: dict[str, Any] = {
                "observation_date": date_str,
                "week_start_utc": week_start,
                "symbol": sym,
                "d_ms": d_ms,
                "e_ms": e_ms,
                "u_ms": u_ms,
                "formation_kline_count": form_kline_count,
                "formation_funding_count": len(form_funding),
                "F": f_val,
                "r24": r24,
                "rv24": rv24,
                "log_q24": log_q24,
                "entry_open": entry_open,
                "exit_open": exit_open,
                "y_price_bps": y_price_bps,
                "main_eligible": False,
                "main_exclusion_reasons": list(own_reasons),
                "outcome_kline_count": len(outcome_bars),
                "mae_bps": mae_bps,
                "mfe_bps": mfe_bps,
                "path_status": path_status,
                "path_gap_reasons": path_gap_reasons,
                "future_funding_interior_count": len(interior_recs),
                "future_funding_boundary_count": len(boundary_recs),
                "c_funding_bps": c_funding_bps,
                "reference_price_minus_funding_bps": price_minus_funding_bps,
                "cashflow_status": cashflow_status,
                "cashflow_gap_reasons": cashflow_gap_reasons,
                "source_links": {
                    "kline_object_ids": kline_obj_ids,
                    "funding_window_ids": funding_win_ids,
                    "formation_funding_timestamps_ms": [int(r["funding_time_ms"]) for r in form_funding],
                    "future_funding_timestamps_ms": [int(r["funding_time_ms"]) for r in window_cf_recs],
                },
            }
            for reason in own_reasons:
                per_symbol_own_gap_counts[sym][reason] += 1
            day_rows.append(row)
            day_own_ready.append(own_ready)

        if all(day_own_ready):
            common_dates.append(date_str)
            for row in day_rows:
                row["main_eligible"] = True
        else:
            for row, own_ok in zip(day_rows, day_own_ready):
                if own_ok:
                    row["main_exclusion_reasons"].append("peer_symbol_ineligible_on_date")
                    linked_exclusions += 1
                for reason in row["main_exclusion_reasons"]:
                    main_exclusion_reason_counts[reason] += 1

        all_rows.extend(day_rows)

    # Compute independent path & cashflow valid-set counts ON the main common-date set
    main_rows = [r for r in all_rows if r["main_eligible"]]
    non_empty_weeks = sorted({r["week_start_utc"] for r in main_rows})
    empty_weeks = [w for w in scheduled_weeks if w not in set(non_empty_weeks)]

    path_valid = sum(1 for r in main_rows if r["path_status"] == "valid")
    path_gap = len(main_rows) - path_valid
    path_reason_counts: Counter[str] = Counter()
    for r in main_rows:
        for reason in r["path_gap_reasons"]:
            path_reason_counts[reason] += 1

    cf_valid = sum(1 for r in main_rows if r["cashflow_status"] == "valid")
    cf_gap = len(main_rows) - cf_valid
    cf_reason_counts: Counter[str] = Counter()
    for r in main_rows:
        for reason in r["cashflow_gap_reasons"]:
            cf_reason_counts[reason] += 1

    return {
        "rows": all_rows,
        "common_dates": common_dates,
        "non_empty_weeks": non_empty_weeks,
        "path_counts": {
            "main_rows": len(main_rows),
            "valid_rows": path_valid,
            "gap_rows": path_gap,
            "gap_reason_counts": dict(sorted(path_reason_counts.items())),
        },
        "cashflow_counts": {
            "main_rows": len(main_rows),
            "valid_rows": cf_valid,
            "gap_rows": cf_gap,
            "gap_reason_counts": dict(sorted(cf_reason_counts.items())),
        },
        "coverage_counts": {
            "scheduled_dates": len(obs_dates),
            "scheduled_calendar_weeks": len(scheduled_weeks),
            "non_empty_weeks_count": len(non_empty_weeks),
            "empty_weeks": empty_weeks,
            "total_rows": len(all_rows),
            "common_dates_count": len(common_dates),
            "excluded_dates_count": len(obs_dates) - len(common_dates),
            "main_eligible_rows": len(main_rows),
            "main_excluded_rows": len(all_rows) - len(main_rows),
            "linked_exclusions": linked_exclusions,
            "main_exclusion_reason_counts": dict(sorted(main_exclusion_reason_counts.items())),
            "per_symbol_own_gap_counts": {
                sym: dict(sorted(cnt.items())) for sym, cnt in per_symbol_own_gap_counts.items()
            },
            "complete_case_selection_bias_disclosed": True,
            "convenience_cohort_selection_exposed": True,
        },
    }


def serialize_panel_jsonl(rows: list[dict[str, Any]]) -> str:
    """Canonical JSONL serializer forbidding NaN/Infinity."""
    lines = [json.dumps(r, ensure_ascii=False, allow_nan=False) for r in rows]
    return "\n".join(lines) + ("\n" if lines else "")


def _generate_bootstrap_week_indices(k_weeks: int, b_reps: int, seed: int) -> Any:
    """Generate (B, K) weekly cluster draw indices using fixed PCG64 RNG."""
    import numpy as np

    rng = np.random.Generator(np.random.PCG64(seed))
    return rng.integers(0, k_weeks, size=(b_reps, k_weeks), dtype=np.int64)


def _summarize_bootstrap_betas(betas: list[float | None]) -> dict[str, Any]:
    """Compute valid/degenerate counts, sign counts/proportions, and linear 2.5%/97.5% quantiles."""
    import numpy as np

    total_b = len(betas)
    valid = [float(x) for x in betas if x is not None and math.isfinite(x)]
    v_cnt = len(valid)
    deg_cnt = total_b - v_cnt

    n_minus = sum(1 for x in valid if x < 0.0)
    n_zero = sum(1 for x in valid if x == 0.0)
    n_plus = sum(1 for x in valid if x > 0.0)

    if v_cnt == 0:
        return {
            "total_replications": total_b,
            "valid_count": 0,
            "degenerate_count": deg_cnt,
            "degenerate_rate": (deg_cnt / total_b) if total_b > 0 else None,
            "n_minus": 0,
            "n_zero": 0,
            "n_plus": 0,
            "p_minus": None,
            "p_zero": None,
            "p_plus": None,
            "ci_2_5_bps": None,
            "ci_97_5_bps": None,
            "median_bps": None,
            "mean_bps": None,
        }

    arr = np.asarray(valid, dtype=np.float64)
    return {
        "total_replications": total_b,
        "valid_count": v_cnt,
        "degenerate_count": deg_cnt,
        "degenerate_rate": deg_cnt / total_b,
        "n_minus": n_minus,
        "n_zero": n_zero,
        "n_plus": n_plus,
        "p_minus": n_minus / v_cnt,
        "p_zero": n_zero / v_cnt,
        "p_plus": n_plus / v_cnt,
        "ci_2_5_bps": float(np.quantile(arr, 0.025, method="linear")),
        "ci_97_5_bps": float(np.quantile(arr, 0.975, method="linear")),
        "median_bps": float(np.quantile(arr, 0.50, method="linear")),
        "mean_bps": float(np.mean(arr)),
    }


def _distribution_stats(values: list[float]) -> dict[str, Any]:
    import numpy as np

    if not values:
        return {
            "count": 0,
            "mean": None,
            "median": None,
            "p05": None,
            "p95": None,
            "min": None,
            "max": None,
        }
    arr = np.asarray(values, dtype=np.float64)
    return {
        "count": len(values),
        "mean": float(np.mean(arr)),
        "median": float(np.quantile(arr, 0.50, method="linear")),
        "p05": float(np.quantile(arr, 0.05, method="linear")),
        "p95": float(np.quantile(arr, 0.95, method="linear")),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def _fit_twfe_balanced_array(
    arr: Any,
    *,
    rcond: float | None,
) -> dict[str, Any]:
    """Fit M0 (3 controls) and M1 (3 controls + F) on balanced (n_days, n_syms, 5) float64 array."""
    import numpy as np

    n_days, n_syms, n_cols = arr.shape
    if n_cols != 5:
        raise DiagnosticStopError("twfe_schema_invalid", f"expected 5 columns, got {n_cols}")
    n_rows = n_days * n_syms
    if n_days < 2 or n_syms < 2 or n_rows < 4:
        return {
            "estimable": False,
            "not_estimable_reason": "insufficient_dates_or_symbols",
            "n_rows": n_rows,
            "n_days": n_days,
            "n_symbols": n_syms,
            "beta_F": None,
            "m0_rank": 0,
            "m1_rank": 0,
            "m0_singular_values": [],
            "m1_singular_values": [],
            "m0_cond": None,
            "m1_cond": None,
            "m0_rss": None,
            "m1_rss": None,
            "m0_coef": None,
            "m1_coef": None,
            "f_resid_iqr": None,
            "f_resid_std": None,
            "conditional_iqr_effect_bps": None,
        }

    # Exact two-way demeaning across day slots (axis=0) and contracts (axis=1)
    arr_tilde = (
        arr
        - arr.mean(axis=0, keepdims=True)
        - arr.mean(axis=1, keepdims=True)
        + arr.mean(axis=(0, 1), keepdims=True)
    )
    flat = arr_tilde.reshape(n_rows, 5)
    x0 = flat[:, :3]
    x1 = flat[:, :4]
    y = flat[:, 4]
    f_tilde = flat[:, 3]

    c0, _, rank0_raw, s0 = np.linalg.lstsq(x0, y, rcond=rcond)
    c1, _, rank1_raw, s1 = np.linalg.lstsq(x1, y, rcond=rcond)
    rank0 = int(rank0_raw)
    rank1 = int(rank1_raw)

    r0_vec = y - x0 @ c0
    r1_vec = y - x1 @ c1
    rss0 = float(np.dot(r0_vec, r0_vec))
    rss1 = float(np.dot(r1_vec, r1_vec))

    s0_list = [float(v) for v in s0]
    s1_list = [float(v) for v in s1]
    cond0 = (float(s0[0] / s0[-1]) if (len(s0) > 0 and s0[-1] > 0.0) else None)
    cond1 = (float(s1[0] / s1[-1]) if (len(s1) > 0 and s1[-1] > 0.0) else None)

    # Residualized F after M0 controls + TWFE (Plan §6)
    gamma, _, _, _ = np.linalg.lstsq(x0, f_tilde, rcond=rcond)
    f_resid = f_tilde - x0 @ gamma
    f_resid_iqr = float(
        np.quantile(f_resid, 0.75, method="linear") - np.quantile(f_resid, 0.25, method="linear")
    )
    f_resid_std = float(np.std(f_resid, ddof=0))

    m0_finite = bool(np.all(np.isfinite(c0)))
    m1_finite = bool(np.all(np.isfinite(c1)))
    m0_ok = (rank0 == 3) and m0_finite
    m1_ok = (rank1 == 4) and m1_finite

    if not m0_ok:
        reason: str | None = "m0_rank_deficient" if rank0 < 3 else "m0_nonfinite_coefficients"
    elif not m1_ok:
        reason = "m1_rank_deficient_or_f_collinear" if rank1 < 4 else "m1_nonfinite_coefficients"
    else:
        reason = None

    estimable = m0_ok and m1_ok
    beta_f = float(c1[3]) if estimable else None
    cond_iqr_eff = (float(f_resid_iqr * beta_f) if (estimable and beta_f is not None) else None)

    return {
        "estimable": estimable,
        "not_estimable_reason": reason,
        "n_rows": n_rows,
        "n_days": n_days,
        "n_symbols": n_syms,
        "beta_F": beta_f,
        "m0_rank": rank0,
        "m1_rank": rank1,
        "m0_singular_values": s0_list,
        "m1_singular_values": s1_list,
        "m0_cond": cond0,
        "m1_cond": cond1,
        "m0_rss": rss0,
        "m1_rss": rss1,
        "m0_coef": [float(v) for v in c0] if m0_finite else None,
        "m1_coef": [float(v) for v in c1] if m1_finite else None,
        "f_resid_iqr": f_resid_iqr,
        "f_resid_std": f_resid_std,
        "conditional_iqr_effect_bps": cond_iqr_eff,
    }


def fit_twfe(rows: list[dict[str, Any]], *, rcond: float | None = None) -> dict[str, Any]:
    """Fit M0 and M1 two-way fixed effects on balanced contract-day rows using NumPy lstsq."""
    import numpy as np

    rcond_rule = (
        "numpy.linalg.lstsq(rcond=None): max(M, N) * eps * s_max"
        if rcond is None
        else f"explicit rcond={rcond}"
    )

    if not rows:
        return {
            "estimable": False,
            "not_estimable_reason": "empty_sample",
            "numpy_version": np.__version__,
            "rcond": rcond,
            "rcond_rule": rcond_rule,
            "n_rows": 0,
            "n_dates": 0,
            "n_symbols": 0,
            "beta_F": None,
            "f_resid_iqr": None,
            "f_resid_std": None,
            "f_raw_cross_sectional_std_mean": None,
            "conditional_iqr_effect_bps": None,
            "m0": {"rank": 0, "singular_values": [], "condition_number": None, "rss": None, "coefficients": None, "sample_keys": []},
            "m1": {"rank": 0, "singular_values": [], "condition_number": None, "rss": None, "coefficients": None, "sample_keys": []},
        }

    # Group by observation_date in sorted order and verify balanced contract set
    by_date: dict[str, dict[str, dict[str, Any]]] = {}
    all_syms_ordered: list[str] = []
    seen_syms: set[str] = set()
    for r in rows:
        sym = r["symbol"]
        d_str = r["observation_date"]
        if sym not in seen_syms:
            seen_syms.add(sym)
            all_syms_ordered.append(sym)
        if d_str not in by_date:
            by_date[d_str] = {}
        day_map = by_date[d_str]
        if sym in day_map:
            raise DiagnosticStopError(
                "twfe_duplicate_key", f"duplicate (symbol, observation_date)=({sym}, {d_str})"
            )
        day_map[sym] = r

    # Preserve Design symbol order when subset of FIXED_SYMBOLS, else sorted
    if set(all_syms_ordered).issubset(set(FIXED_SYMBOLS)):
        syms = [s for s in FIXED_SYMBOLS if s in seen_syms]
    else:
        syms = sorted(seen_syms)
    dates = sorted(by_date.keys())

    for d_str in dates:
        if set(by_date[d_str].keys()) != set(syms):
            raise DiagnosticStopError(
                "twfe_unbalanced_panel",
                f"date {d_str} has symbols {sorted(by_date[d_str].keys())} != expected {syms}",
            )

    arr = np.empty((len(dates), len(syms), 5), dtype=np.float64)
    sample_keys: list[list[str]] = []
    for d_idx, d_str in enumerate(dates):
        day_map = by_date[d_str]
        for s_idx, sym in enumerate(syms):
            r = day_map[sym]
            vals = (r["r24"], r["rv24"], r["log_q24"], r["F"], r["y_price_bps"])
            if any(v is None or not math.isfinite(float(v)) for v in vals):
                raise DiagnosticStopError(
                    "twfe_nonfinite_input",
                    f"non-finite or null regression input at ({sym}, {d_str})",
                )
            arr[d_idx, s_idx, :] = [float(v) for v in vals]
            sample_keys.append([sym, d_str])

    f_cs_std = float(np.mean(np.std(arr[:, :, 3], axis=1, ddof=0)))
    core_fit = _fit_twfe_balanced_array(arr, rcond=rcond)

    m0_coefs = (
        {
            "r24": core_fit["m0_coef"][0],
            "rv24": core_fit["m0_coef"][1],
            "log_q24": core_fit["m0_coef"][2],
        }
        if core_fit["m0_coef"] is not None
        else None
    )
    m1_coefs = (
        {
            "r24": core_fit["m1_coef"][0],
            "rv24": core_fit["m1_coef"][1],
            "log_q24": core_fit["m1_coef"][2],
            "F": core_fit["m1_coef"][3],
        }
        if core_fit["m1_coef"] is not None
        else None
    )

    return {
        "estimable": core_fit["estimable"],
        "not_estimable_reason": core_fit["not_estimable_reason"],
        "numpy_version": np.__version__,
        "rcond": rcond,
        "rcond_rule": rcond_rule,
        "n_rows": len(sample_keys),
        "n_dates": len(dates),
        "n_symbols": len(syms),
        "beta_F": core_fit["beta_F"],
        "f_resid_iqr": core_fit["f_resid_iqr"],
        "f_resid_std": core_fit["f_resid_std"],
        "f_raw_cross_sectional_std_mean": f_cs_std,
        "conditional_iqr_effect_bps": core_fit["conditional_iqr_effect_bps"],
        "m0": {
            "rank": core_fit["m0_rank"],
            "singular_values": core_fit["m0_singular_values"],
            "condition_number": core_fit["m0_cond"],
            "rss": core_fit["m0_rss"],
            "coefficients": m0_coefs,
            "sample_keys": sample_keys,
        },
        "m1": {
            "rank": core_fit["m1_rank"],
            "singular_values": core_fit["m1_singular_values"],
            "condition_number": core_fit["m1_cond"],
            "rss": core_fit["m1_rss"],
            "coefficients": m1_coefs,
            "sample_keys": sample_keys,
        },
    }


def summarize_diagnostic(
    panel: dict[str, Any],
    *,
    protocol: dict[str, Any],
) -> dict[str, Any]:
    """Run main TWFE, weekly cluster bootstrap, fixed stability checks, distributions, and Design routing."""
    import hashlib

    import numpy as np

    rcond = protocol["lstsq_rcond"]
    b_reps = int(protocol["bootstrap_replications"])
    seed = int(protocol["bootstrap_seed"])
    symbols = tuple(protocol["symbols"])
    h1_start, h1_end = protocol["first_half_utc"]
    h2_start, h2_end = protocol["second_half_utc"]

    main_rows = [r for r in panel["rows"] if r["main_eligible"]]
    non_empty_weeks = sorted(panel["non_empty_weeks"])
    k_weeks = len(non_empty_weeks)

    main_fit = fit_twfe(main_rows, rcond=rcond)

    # Stability checks (always run on subsets of main_rows without re-admitting excluded dates)
    first_half_rows = [r for r in main_rows if h1_start <= r["observation_date"] < h1_end]
    second_half_rows = [r for r in main_rows if h2_start <= r["observation_date"] < h2_end]
    first_half_fit = fit_twfe(first_half_rows, rcond=rcond)
    second_half_fit = fit_twfe(second_half_rows, rcond=rcond)

    leave_one_symbol_out: dict[str, dict[str, Any]] = {}
    for sym in symbols:
        sub_rows = [r for r in main_rows if r["symbol"] != sym]
        leave_one_symbol_out[sym] = fit_twfe(sub_rows, rcond=rcond)

    leave_one_week_out: dict[str, dict[str, Any]] = {}
    for wk in non_empty_weeks:
        sub_rows = [r for r in main_rows if r["week_start_utc"] != wk]
        leave_one_week_out[wk] = fit_twfe(sub_rows, rcond=rcond)

    stability = {
        "first_half": first_half_fit,
        "second_half": second_half_fit,
        "leave_one_symbol_out": leave_one_symbol_out,
        "leave_one_week_out": leave_one_week_out,
    }

    # Weekly cluster bootstrap (ONLY if main model is estimable and K > 0; Plan §7 item 5)
    if not main_fit["estimable"] or k_weeks == 0:
        bootstrap: dict[str, Any] = {
            "status": "not_run",
            "reason": main_fit["not_estimable_reason"] or "no_non_empty_weeks",
            "S": non_empty_weeks,
            "K": k_weeks,
            "replications_configured": b_reps,
            "replications_executed": 0,
            "seed": seed,
            "rng": protocol["bootstrap_rng"],
            "quantile_method": protocol["quantile_method"],
            "draw_indices_sha256": None,
            "valid_count": 0,
            "degenerate_count": 0,
            "degenerate_rate": None,
            "n_minus": 0,
            "n_zero": 0,
            "n_plus": 0,
            "p_minus": None,
            "p_zero": None,
            "p_plus": None,
            "ci_2_5_bps": None,
            "ci_97_5_bps": None,
            "median_bps": None,
            "mean_bps": None,
            "replications": [],
        }
    else:
        # Build per-week (n_days_w, n_syms, 5) arrays in exact symbol order
        by_week_date: dict[str, dict[str, dict[str, dict[str, Any]]]] = {}
        for r in main_rows:
            wk_key = r["week_start_utc"]
            d_key = r["observation_date"]
            if wk_key not in by_week_date:
                by_week_date[wk_key] = {}
            if d_key not in by_week_date[wk_key]:
                by_week_date[wk_key][d_key] = {}
            by_week_date[wk_key][d_key][r["symbol"]] = r

        week_arrays: list[Any] = []
        for wk in non_empty_weeks:
            w_dates = sorted(by_week_date[wk].keys())
            w_arr = np.empty((len(w_dates), len(symbols), 5), dtype=np.float64)
            for d_i, d_s in enumerate(w_dates):
                d_map = by_week_date[wk][d_s]
                for s_i, sym in enumerate(symbols):
                    row = d_map[sym]
                    w_arr[d_i, s_i, :] = [
                        float(row["r24"]),
                        float(row["rv24"]),
                        float(row["log_q24"]),
                        float(row["F"]),
                        float(row["y_price_bps"]),
                    ]
            week_arrays.append(w_arr)

        draws = np.asarray(
            _generate_bootstrap_week_indices(k_weeks, b_reps, seed), dtype=np.int64
        )
        draws_sha = hashlib.sha256(draws.tobytes()).hexdigest()
        actual_b = int(draws.shape[0])

        betas: list[float | None] = []
        rep_records: list[dict[str, Any]] = []
        for rep_i in range(actual_b):
            chosen = draws[rep_i]
            # Exact multiplicity weights per week in S (and full row replication via concatenate!)
            weights_vec = np.bincount(chosen, minlength=k_weeks)
            rep_arr = np.concatenate([week_arrays[int(idx)] for idx in chosen], axis=0)
            rep_fit = _fit_twfe_balanced_array(rep_arr, rcond=rcond)
            beta_val = rep_fit["beta_F"] if rep_fit["estimable"] else None
            deg_reason = None if rep_fit["estimable"] else rep_fit["not_estimable_reason"]
            betas.append(beta_val)
            rep_records.append(
                {
                    "rep": rep_i,
                    "week_weights": [int(w) for w in weights_vec],
                    "row_count": int(rep_fit["n_rows"]),
                    "beta_F": beta_val,
                    "degenerate_reason": deg_reason,
                }
            )

        b_stats = _summarize_bootstrap_betas(betas)
        bootstrap = {
            "status": "completed",
            "reason": None,
            "S": non_empty_weeks,
            "K": k_weeks,
            "replications_configured": b_reps,
            "replications_executed": actual_b,
            "seed": seed,
            "rng": protocol["bootstrap_rng"],
            "quantile_method": protocol["quantile_method"],
            "draw_indices_sha256": draws_sha,
            **b_stats,
            "replications": rep_records,
        }

    # Outcome & auxiliary distributions on main_rows
    y_all = [float(r["y_price_bps"]) for r in main_rows]
    y_by_symbol = {
        sym: _distribution_stats([float(r["y_price_bps"]) for r in main_rows if r["symbol"] == sym])
        for sym in symbols
    }
    dates_in_main = sorted({r["observation_date"] for r in main_rows})
    y_by_day_means = [
        float(np.mean([float(r["y_price_bps"]) for r in main_rows if r["observation_date"] == d]))
        for d in dates_in_main
    ]

    mae_vals = [float(r["mae_bps"]) for r in main_rows if r["path_status"] == "valid" and r["mae_bps"] is not None]
    mfe_vals = [float(r["mfe_bps"]) for r in main_rows if r["path_status"] == "valid" and r["mfe_bps"] is not None]
    cf_vals = [float(r["c_funding_bps"]) for r in main_rows if r["cashflow_status"] == "valid" and r["c_funding_bps"] is not None]
    diff_vals = [
        float(r["reference_price_minus_funding_bps"])
        for r in main_rows
        if r["cashflow_status"] == "valid" and r["reference_price_minus_funding_bps"] is not None
    ]

    distributions = {
        "y_price_bps_all": _distribution_stats(y_all),
        "y_price_bps_by_symbol": y_by_symbol,
        "y_price_bps_daily_cross_section_mean": _distribution_stats(y_by_day_means),
        "path_valid_mae_bps": _distribution_stats(mae_vals),
        "path_valid_mfe_bps": _distribution_stats(mfe_vals),
        "cashflow_valid_c_funding_bps": _distribution_stats(cf_vals),
        "cashflow_valid_price_minus_funding_bps": _distribution_stats(diff_vals),
    }

    # Exact Design §5 three-way routing
    aux_fits = [first_half_fit, second_half_fit] + list(leave_one_symbol_out.values()) + list(leave_one_week_out.values())
    all_aux_estimable = all(f["estimable"] for f in aux_fits)
    all_aux_negative = all(f["estimable"] and f["beta_F"] is not None and f["beta_F"] < 0.0 for f in aux_fits)

    if not main_fit["estimable"]:
        observation_label = "evidence_insufficient"
        phenomenon_status = "evidence_insufficient"
        diagnostic_status = "not_estimable"
        resource_decision = "pause_due_to_data_or_cost"
    else:
        positive_clue = (
            main_fit["beta_F"] is not None
            and main_fit["beta_F"] < 0.0
            and bootstrap["status"] == "completed"
            and bootstrap["valid_count"] == bootstrap["replications_executed"]
            and bootstrap["replications_executed"] > 0
            and bootstrap["ci_97_5_bps"] is not None
            and bootstrap["ci_97_5_bps"] < 0.0
            and all_aux_estimable
            and all_aux_negative
        )
        if positive_clue:
            observation_label = "negative_conditional_association_observed"
            phenomenon_status = "phenomenon_supported"
            diagnostic_status = "estimable_all_checks_passed"
            resource_decision = "propose_independent_validation_design"
        else:
            observation_label = "no_robust_negative_conditional_association_observed"
            phenomenon_status = "not_supported_in_fixed_candidate"
            diagnostic_status = (
                "not_estimable"
                if (not all_aux_estimable or bootstrap["valid_count"] == 0)
                else "estimable"
            )
            resource_decision = "stop_fixed_candidate"

    authority_flags = {
        "trade_signal_allowed": False,
        "paper_trading_allowed": False,
        "live_trading_allowed": False,
        "execution_engine_allowed": False,
        "execution_feasibility_claim_allowed": False,
        "strategy_development_allowed": False,
        "universe_expansion_allowed": False,
        "commit_allowed": False,
        "push_allowed": False,
        "deployment_allowed": False,
        "ssh_allowed": False,
        "runtime_allowed": False,
        "producer_enablement_allowed": False,
    }

    summary = {
        "claim_level": "historical_scenario_only / conditional_association_only / no_alpha_claim",
        "observation_label": observation_label,
        "phenomenon_status": phenomenon_status,
        "diagnostic_status": diagnostic_status,
        "resource_decision": resource_decision,
        "alpha_research_status": "evidence_insufficient",
        "minimum_economically_meaningful_gain": None,
        "execution_feasibility": "not_evaluated",
        "unmeasured_costs": [
            "actual_account_fees",
            "bid_ask_spread",
            "slippage",
            "market_impact",
            "capacity",
            "margin_and_adl_liquidation_risk",
        ],
        "main_beta_F_bps": main_fit["beta_F"],
        "main_estimable": main_fit["estimable"],
        "bootstrap_ci_2_5_bps": bootstrap["ci_2_5_bps"],
        "bootstrap_ci_97_5_bps": bootstrap["ci_97_5_bps"],
        "bootstrap_valid_count": bootstrap["valid_count"],
        "bootstrap_degenerate_count": bootstrap["degenerate_count"],
        "all_auxiliary_estimable": all_aux_estimable,
        "all_auxiliary_negative": all_aux_negative,
        "path_counts": panel["path_counts"],
        "cashflow_counts": panel["cashflow_counts"],
        "coverage_counts": panel["coverage_counts"],
        "authority_flags": authority_flags,
    }

    return {
        "fit": main_fit,
        "bootstrap": bootstrap,
        "stability": stability,
        "distributions": distributions,
        "summary": summary,
    }

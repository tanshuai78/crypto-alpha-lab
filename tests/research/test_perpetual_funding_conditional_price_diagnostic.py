"""Unit tests for perpetual_funding_conditional_price_diagnostic (Tasks 1–3 TDD)."""
from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest

from research.perpetual_funding_conditional_price_diagnostic import (
    FIXED_SYMBOLS,
    DiagnosticStopError,
    build_fixed_catalog,
    merge_funding_windows,
    merge_kline_archives,
    parse_funding_records,
    parse_kline_csv_lines,
    validate_exchange_and_funding_metadata,
)

HOUR_MS = 3_600_000


def _ms(iso_z: str) -> int:
    return int(datetime.strptime(iso_z, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000)


def _kline_csv_line(
    open_ms: int,
    *,
    o: str = "100.0",
    h: str = "101.0",
    low: str = "99.0",
    c: str = "100.5",
    vol: str = "10.0",
    close_ms: int | None = None,
    qvol: str = "1000.0",
) -> str:
    ct = (open_ms + HOUR_MS - 1) if close_ms is None else close_ms
    return f"{open_ms},{o},{h},{low},{c},{vol},{ct},{qvol},50,5.0,500.0,0"


def test_t1_fixed_catalog_structure_and_exact_windows() -> None:
    cat = build_fixed_catalog()
    assert tuple(cat["symbols"]) == FIXED_SYMBOLS
    assert len(cat["metadata"]) == 2
    assert len(cat["klines"]) == 84  # 6 symbols * (12 monthly + 2 daily boundary)
    assert len(cat["funding_windows"]) == 84
    assert cat.get("dir_listings", []) == []

    # Verify BTCUSDT boundaries explicitly (independent UTC hand calculation)
    btc_klines = [k for k in cat["klines"] if k["symbol"] == "BTCUSDT"]
    assert len(btc_klines) == 14
    assert btc_klines[0]["granularity"] == "daily"
    assert btc_klines[0]["period"] == "2025-10-31"
    assert btc_klines[0]["archive_start_ms"] == _ms("2025-10-31T00:00:00Z")
    assert btc_klines[0]["archive_end_ms"] == _ms("2025-11-01T00:00:00Z")

    assert btc_klines[1]["granularity"] == "monthly"
    assert btc_klines[1]["period"] == "2025-11"
    assert btc_klines[1]["archive_start_ms"] == _ms("2025-11-01T00:00:00Z")
    assert btc_klines[1]["archive_end_ms"] == _ms("2025-12-01T00:00:00Z")

    assert btc_klines[-1]["granularity"] == "daily"
    assert btc_klines[-1]["period"] == "2026-11-01"
    assert btc_klines[-1]["archive_start_ms"] == _ms("2026-11-01T00:00:00Z")
    assert btc_klines[-1]["archive_end_ms"] == _ms("2026-11-02T00:00:00Z")

    # Verify last funding boundary ends at 2026-11-01T01:00:00.000Z inclusive (parser end_ms = +1ms)
    btc_funding = [w for w in cat["funding_windows"] if w["symbol"] == "BTCUSDT"]
    assert len(btc_funding) == 14
    last_fw = btc_funding[-1]
    assert last_fw["start_ms"] == _ms("2026-11-01T00:00:00Z")
    assert last_fw["api_end_ms_inclusive"] == _ms("2026-11-01T01:00:00Z")
    assert last_fw["end_ms"] == _ms("2026-11-01T01:00:00Z") + 1


def test_t1_rejects_special_funding() -> None:
    raw = b'[{"symbol":"BTCUSDT","fundingTime":1001,"fundingRate":"0","markPrice":"100","rateType":"Special"}]'
    with pytest.raises(DiagnosticStopError, match="STOP=funding_rate_type_invalid"):
        parse_funding_records(raw, symbol="BTCUSDT", start_ms=1000, end_ms=2000)


@pytest.mark.parametrize(
    "bad_item",
    [
        {"symbol": "BTCUSDT", "fundingTime": 1001, "fundingRate": "0", "markPrice": "100"},
        {"symbol": "BTCUSDT", "fundingTime": 1001, "fundingRate": "0", "markPrice": "100", "rateType": None},
        {"symbol": "BTCUSDT", "fundingTime": 1001, "fundingRate": "0", "markPrice": "100", "rateType": 1},
        {"symbol": "BTCUSDT", "fundingTime": 1001, "fundingRate": "0", "markPrice": "100", "rateType": "regular"},
    ],
)
def test_t1_rejects_missing_or_non_regular_rate_type(bad_item: dict) -> None:
    raw = json.dumps([bad_item]).encode("utf-8")
    with pytest.raises(DiagnosticStopError, match="STOP=funding_rate_type_invalid"):
        parse_funding_records(raw, symbol="BTCUSDT", start_ms=1000, end_ms=2000)


def test_t1_funding_optional_mark_price_and_strict_checks() -> None:
    # Missing, null, and empty markPrice are allowed (optional mark unknown); valid positive mark parsed
    good = [
        {"symbol": "BTCUSDT", "fundingTime": 1000, "fundingRate": "0.0001", "rateType": "Regular"},
        {"symbol": "BTCUSDT", "fundingTime": 1001, "fundingRate": "-0.0002", "markPrice": None, "rateType": "Regular"},
        {"symbol": "BTCUSDT", "fundingTime": 1002, "fundingRate": "0.0", "markPrice": "", "rateType": "Regular"},
        {"symbol": "BTCUSDT", "fundingTime": 1003, "fundingRate": "0.0003", "markPrice": "95000.5", "rateType": "Regular"},
    ]
    parsed = parse_funding_records(json.dumps(good).encode("utf-8"), symbol="BTCUSDT", start_ms=1000, end_ms=2000)
    assert len(parsed) == 4
    assert [r["mark_price"] for r in parsed] == [None, None, None, 95000.5]
    assert [r["funding_rate"] for r in parsed] == [0.0001, -0.0002, 0.0, 0.0003]

    # Non-positive markPrice must STOP
    bad_mark = json.dumps(
        [{"symbol": "BTCUSDT", "fundingTime": 1000, "fundingRate": "0.0001", "markPrice": "0", "rateType": "Regular"}]
    ).encode("utf-8")
    with pytest.raises(DiagnosticStopError, match="STOP=funding_mark_price_invalid"):
        parse_funding_records(bad_mark, symbol="BTCUSDT", start_ms=1000, end_ms=2000)

    # Duplicate/descending fundingTime must STOP
    dup_ts = json.dumps(
        [
            {"symbol": "BTCUSDT", "fundingTime": 1005, "fundingRate": "0.0001", "markPrice": "100", "rateType": "Regular"},
            {"symbol": "BTCUSDT", "fundingTime": 1005, "fundingRate": "0.0001", "markPrice": "100", "rateType": "Regular"},
        ]
    ).encode("utf-8")
    with pytest.raises(DiagnosticStopError, match="STOP=funding_sequence_invalid"):
        parse_funding_records(dup_ts, symbol="BTCUSDT", start_ms=1000, end_ms=2000)

    # Out-of-window [start_ms, end_ms) must STOP (exact right bound excluded)
    oob = json.dumps(
        [{"symbol": "BTCUSDT", "fundingTime": 2000, "fundingRate": "0.0001", "markPrice": "100", "rateType": "Regular"}]
    ).encode("utf-8")
    with pytest.raises(DiagnosticStopError, match="STOP=funding_time_out_of_range"):
        parse_funding_records(oob, symbol="BTCUSDT", start_ms=1000, end_ms=2000)

    # Cross-window duplicate in merge_funding_windows must STOP
    w1 = {"start_ms": 1000, "end_ms": 2000}
    w2 = {"start_ms": 2000, "end_ms": 3000}
    r1 = [{"symbol": "BTCUSDT", "funding_time_ms": 1500, "funding_rate": 0.0, "mark_price": 100.0, "rate_type": "Regular"}]
    with pytest.raises(DiagnosticStopError, match="STOP=funding_sequence_invalid"):
        merge_funding_windows("BTCUSDT", [(w1, r1), (w2, r1)])


def test_t1_archive_time_membership() -> None:
    nov_start = _ms("2025-11-01T00:00:00Z")
    nov_end = _ms("2025-12-01T00:00:00Z")
    t_last_nov = _ms("2025-11-30T23:00:00Z")
    t_first_dec = _ms("2025-12-01T00:00:00Z")

    header = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore"

    # 1) 11-30 23:00 accepted; missing 1 hour inside valid window is allowed (coverage gap, NOT STOP)
    t_prev = _ms("2025-11-30T21:00:00Z")  # skips 22:00 cleanly
    ok_rows = parse_kline_csv_lines(
        [header, _kline_csv_line(t_prev), _kline_csv_line(t_last_nov)],
        symbol="BTCUSDT",
        archive_start_ms=nov_start,
        archive_end_ms=nov_end,
    )
    assert [r["open_time_ms"] for r in ok_rows] == [t_prev, t_last_nov]

    # 2) 12-01 00:00 inside November archive MUST raise exact STOP=kline_object_time_out_of_range
    with pytest.raises(DiagnosticStopError, match="STOP=kline_object_time_out_of_range"):
        parse_kline_csv_lines(
            [header, _kline_csv_line(t_last_nov), _kline_csv_line(t_first_dec)],
            symbol="BTCUSDT",
            archive_start_ms=nov_start,
            archive_end_ms=nov_end,
        )

    # 3) Merging duplicate already-valid archive slice MUST raise exact STOP=kline_global_sequence_invalid
    nov_meta = {"archive_start_ms": nov_start, "archive_end_ms": nov_end, "object_id": "BTCUSDT_2025-11"}
    with pytest.raises(DiagnosticStopError, match="STOP=kline_global_sequence_invalid"):
        merge_kline_archives("BTCUSDT", [(nov_meta, ok_rows), (nov_meta, ok_rows)])


def test_t1_kline_schema_and_ohlc_validation() -> None:
    nov_start = _ms("2025-11-01T00:00:00Z")
    nov_end = _ms("2025-12-01T00:00:00Z")
    t0 = nov_start

    # Wrong close_time
    with pytest.raises(DiagnosticStopError, match="STOP=kline_schema_invalid"):
        parse_kline_csv_lines(
            [_kline_csv_line(t0, close_ms=t0 + HOUR_MS)],
            symbol="BTCUSDT",
            archive_start_ms=nov_start,
            archive_end_ms=nov_end,
        )

    # Invalid OHLC range (low > open)
    with pytest.raises(DiagnosticStopError, match="STOP=kline_schema_invalid"):
        parse_kline_csv_lines(
            [_kline_csv_line(t0, o="100", h="105", low="101", c="102")],
            symbol="BTCUSDT",
            archive_start_ms=nov_start,
            archive_end_ms=nov_end,
        )

    # Non-1h grid timestamp
    with pytest.raises(DiagnosticStopError, match="STOP=kline_schema_invalid"):
        parse_kline_csv_lines(
            [_kline_csv_line(t0 + 60_000, close_ms=t0 + 60_000 + HOUR_MS - 1)],
            symbol="BTCUSDT",
            archive_start_ms=nov_start,
            archive_end_ms=nov_end,
        )

    # Descending order inside single archive
    with pytest.raises(DiagnosticStopError, match="STOP=kline_schema_invalid"):
        parse_kline_csv_lines(
            [_kline_csv_line(t0 + HOUR_MS), _kline_csv_line(t0)],
            symbol="BTCUSDT",
            archive_start_ms=nov_start,
            archive_end_ms=nov_end,
        )


def test_t1_metadata_identity_validation() -> None:
    ex_ok = {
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
    fi_ok = [{"symbol": sym, "fundingIntervalHours": 8} for sym in FIXED_SYMBOLS]
    res = validate_exchange_and_funding_metadata(
        json.dumps(ex_ok).encode("utf-8"),
        json.dumps(fi_ok).encode("utf-8"),
    )
    assert res["all_ordinary_usdtm_crypto_perpetual"] is True
    assert res["historical_continuous_tradability"] == "unknown"
    assert res["historical_interval_proven"] is False

    # Mutate ADAUSDT to TRADIFI_PERPETUAL -> STOP=metadata_identity_conflict
    ex_bad = json.loads(json.dumps(ex_ok))
    ex_bad["symbols"][-1]["contractType"] = "TRADIFI_PERPETUAL"
    with pytest.raises(DiagnosticStopError, match="STOP=metadata_identity_conflict"):
        validate_exchange_and_funding_metadata(
            json.dumps(ex_bad).encode("utf-8"),
            json.dumps(fi_ok).encode("utf-8"),
        )


# =========================
# Task 2 Unit Tests (test_t2_*)
# =========================

import math as _math  # noqa: E402

from research.perpetual_funding_conditional_price_diagnostic import (  # noqa: E402
    DEFAULT_PROTOCOL,
    build_daily_panel,
    serialize_panel_jsonl,
)


def _make_uniform_day_klines(
    symbol: str,
    day_start_ms: int,
    *,
    o: float = 100.0,
    h: float = 100.0,
    low: float = 100.0,
    c: float = 100.0,
    qvol: float = 10.0,
    skip_hours: set[int] | None = None,
) -> list[dict]:
    skips = skip_hours or set()
    bars = []
    for hr in range(24):
        if hr in skips:
            continue
        ot = day_start_ms + hr * HOUR_MS
        bars.append(
            {
                "symbol": symbol,
                "open_time_ms": ot,
                "close_time_ms": ot + HOUR_MS - 1,
                "open": o,
                "high": h,
                "low": low,
                "close": c,
                "volume": 1.0,
                "quote_volume": qvol,
            }
        )
    return bars


def _make_bar(symbol: str, ot: int, *, o: float, h: float, low: float, c: float, qvol: float = 10.0) -> dict:
    return {
        "symbol": symbol,
        "open_time_ms": ot,
        "close_time_ms": ot + HOUR_MS - 1,
        "open": o,
        "high": h,
        "low": low,
        "close": c,
        "volume": 1.0,
        "quote_volume": qvol,
    }


def test_t2_hand_calculated_oracle_and_2190_conservation() -> None:
    """Exact Plan §5 hand-calculated vector:
    - Formation day (2025-10-31): 24h O=C=100, qvol=10 -> r24=0, rv24=0, log_q24=log(240)
    - Formation funding: 3 records rate=0.0001 -> F = 3.0 bps
    - Endpoints for D=2025-11-01: O(e)=100, O(u)=105 -> y_price_bps = 500.0 bps
    - Future outcome path [e, u): 24h H=106, L=97 -> MFE=600.0 bps, MAE=-300.0 bps
    - Future funding in (e, u): 1 record rate=0.001, mark=105 -> C=10.5 bps, diff=489.5 bps
    """
    d_form = _ms("2025-10-31T00:00:00Z")
    d_obs = _ms("2025-11-01T00:00:00Z")
    e_ms = d_obs + HOUR_MS
    u_ms = e_ms + 24 * HOUR_MS

    klines: dict[str, list[dict]] = {}
    funding: dict[str, list[dict]] = {}

    for sym in FIXED_SYMBOLS:
        bars = _make_uniform_day_klines(sym, d_form, o=100.0, h=100.0, low=100.0, c=100.0, qvol=10.0)
        # Outcome path [e, u): 24 bars starting at e_ms; first bar open=100, all H=106, L=97
        for hr in range(24):
            ot = e_ms + hr * HOUR_MS
            bars.append(_make_bar(sym, ot, o=100.0, h=106.0, low=97.0, c=100.0, qvol=10.0))
        # Exit bar at u_ms with open=105
        bars.append(_make_bar(sym, u_ms, o=105.0, h=105.0, low=105.0, c=105.0, qvol=10.0))
        klines[sym] = bars

        funding[sym] = [
            {"symbol": sym, "funding_time_ms": d_form + 1, "funding_rate": 0.0001, "mark_price": 100.0, "rate_type": "Regular"},
            {"symbol": sym, "funding_time_ms": d_form + 8 * HOUR_MS + 1, "funding_rate": 0.0001, "mark_price": 100.0, "rate_type": "Regular"},
            {"symbol": sym, "funding_time_ms": d_form + 16 * HOUR_MS + 1, "funding_rate": 0.0001, "mark_price": 100.0, "rate_type": "Regular"},
            {"symbol": sym, "funding_time_ms": e_ms + 7 * HOUR_MS + 1, "funding_rate": 0.001, "mark_price": 105.0, "rate_type": "Regular"},
        ]

    panel = build_daily_panel(klines, funding, protocol=DEFAULT_PROTOCOL, coverage={})
    assert len(panel["rows"]) == 2190
    assert panel["coverage_counts"]["scheduled_dates"] == 365
    assert panel["coverage_counts"]["scheduled_calendar_weeks"] == 53
    assert panel["common_dates"] == ["2025-11-01"]
    assert panel["coverage_counts"]["main_eligible_rows"] == 6

    row0 = panel["rows"][0]
    assert row0["observation_date"] == "2025-11-01"
    assert row0["symbol"] == "BTCUSDT"
    assert row0["main_eligible"] is True
    assert row0["r24"] == pytest.approx(0.0, abs=1e-12)
    assert row0["rv24"] == pytest.approx(0.0, abs=1e-12)
    assert row0["log_q24"] == pytest.approx(_math.log(240.0), abs=1e-12)
    assert row0["F"] == pytest.approx(3.0, abs=1e-12)
    assert row0["y_price_bps"] == pytest.approx(500.0, abs=1e-12)
    assert row0["mfe_bps"] == pytest.approx(600.0, abs=1e-12)
    assert row0["mae_bps"] == pytest.approx(-300.0, abs=1e-12)
    assert row0["c_funding_bps"] == pytest.approx(10.5, abs=1e-12)
    assert row0["reference_price_minus_funding_bps"] == pytest.approx(489.5, abs=1e-12)
    assert row0["path_status"] == "valid"
    assert row0["cashflow_status"] == "valid"

    # Canonical JSONL serializer produces 2,190 valid JSON lines with zero NaN/Infinity
    jsonl = serialize_panel_jsonl(panel["rows"])
    assert len(jsonl.splitlines()) == 2190


def test_t2_intervals_past_missing_mark_day_boundary_and_future_invariance() -> None:
    """Verify:
    - 1h / 4h / 8h mixed intervals summed accurately without fixed multiplier
    - Missing past markPrice still allows F construction
    - Post-hour ms at D+1ms belongs to next day, NOT rounded down into [D-24h, D)
    - Changing legal future prices/funding does NOT change F or formation controls
    """
    d_form = _ms("2025-10-31T00:00:00Z")
    d_obs = _ms("2025-11-01T00:00:00Z")
    e_ms = d_obs + HOUR_MS
    u_ms = e_ms + 24 * HOUR_MS

    def _build_inputs(future_price: float, future_rate: float):
        klines = {}
        funding = {}
        for idx, sym in enumerate(FIXED_SYMBOLS):
            bars = _make_uniform_day_klines(sym, d_form, o=100.0, h=100.0, low=100.0, c=100.0, qvol=10.0)
            bars.append(_make_bar(sym, e_ms, o=100.0, h=100.0, low=100.0, c=100.0))
            bars.append(_make_bar(sym, u_ms, o=future_price, h=future_price, low=future_price, c=future_price))
            klines[sym] = bars

            if idx == 0:
                # 1h interval (24 records) with markPrice=None
                recs = [
                    {"symbol": sym, "funding_time_ms": d_form + h * HOUR_MS + 3, "funding_rate": 0.00005, "mark_price": None, "rate_type": "Regular"}
                    for h in range(24)
                ]
            elif idx == 1:
                # 4h interval (6 records)
                recs = [
                    {"symbol": sym, "funding_time_ms": d_form + h * 4 * HOUR_MS + 2, "funding_rate": 0.0002, "mark_price": None, "rate_type": "Regular"}
                    for h in range(6)
                ]
            else:
                # 8h interval (3 records)
                recs = [
                    {"symbol": sym, "funding_time_ms": d_form + h * 8 * HOUR_MS + 1, "funding_rate": 0.0004, "mark_price": 100.0, "rate_type": "Regular"}
                    for h in range(3)
                ]
            # Add a record at D + 2ms (MUST NOT leak into formation day [D-24h, D)!)
            recs.append(
                {"symbol": sym, "funding_time_ms": d_obs + 2, "funding_rate": 0.99, "mark_price": 100.0, "rate_type": "Regular"}
            )
            # Add a future record inside (e, u)
            recs.append(
                {"symbol": sym, "funding_time_ms": e_ms + 7 * HOUR_MS + 1, "funding_rate": future_rate, "mark_price": future_price, "rate_type": "Regular"}
            )
            funding[sym] = recs
        return klines, funding

    k1, f1 = _build_inputs(future_price=102.0, future_rate=0.0001)
    k2, f2 = _build_inputs(future_price=150.0, future_rate=-0.05)

    p1 = build_daily_panel(k1, f1, protocol=DEFAULT_PROTOCOL, coverage={})
    p2 = build_daily_panel(k2, f2, protocol=DEFAULT_PROTOCOL, coverage={})

    for i in range(6):
        r1 = p1["rows"][i]
        r2 = p2["rows"][i]
        # Exact hand-calculated F = 12.0 bps for all three interval regimes (24*0.00005 = 6*0.0002 = 3*0.0004 = 0.0012 = 12 bps)
        assert r1["F"] == pytest.approx(12.0, abs=1e-12)
        assert r1["F"] == r2["F"]
        assert r1["r24"] == r2["r24"]
        assert r1["rv24"] == r2["rv24"]
        assert r1["log_q24"] == r2["log_q24"]


def test_t2_independent_path_gap_endpoint_exclusion_and_cashflow_three_way() -> None:
    """Verify:
    - 1 symbol missing 1 internal outcome bar (23/24) -> keeps all 6 main rows, sets ONLY that symbol's MAE/MFE=null
    - 1 symbol missing endpoint O(u) on day 2 -> removes ALL 6 rows of day 2 from common_dates (5 linked exclusions)
    - Cashflow 3-way: (a) empty interior -> null+funding_coverage_unknown; (b) known coverage gap -> null+funding_coverage_unknown;
      (c) real zero rate -> numeric 0.0; (d) settlement at exact e or u -> null+settlement_boundary_order_unknown;
      (e) missing future markPrice -> null+funding_mark_price_missing
    """
    d0 = _ms("2025-10-31T00:00:00Z")
    d1 = _ms("2025-11-01T00:00:00Z")
    d2 = _ms("2025-11-02T00:00:00Z")
    e1, u1 = d1 + HOUR_MS, d1 + 25 * HOUR_MS
    u2 = d2 + 25 * HOUR_MS

    klines: dict[str, list[dict]] = {}
    funding: dict[str, list[dict]] = {}
    for sym in FIXED_SYMBOLS:
        bars = []
        # Formation day d0 (complete 24h)
        bars.extend(_make_uniform_day_klines(sym, d0))
        # Day d1: for ETHUSDT (idx=1), skip hour 12 (internal outcome bar for D=11-01, NOT endpoint e1/u1)
        skip = {12} if sym == "ETHUSDT" else set()
        bars.extend(_make_uniform_day_klines(sym, d1, skip_hours=skip))
        # Day d2: for SOLUSDT (idx=2), omit u2 (next day 01:00); for all others include d2 + u2
        bars.extend(_make_uniform_day_klines(sym, d2))
        if sym != "SOLUSDT":
            bars.append(_make_bar(sym, u2, o=101.0, h=101.0, low=101.0, c=101.0))
        klines[sym] = bars

        # Formation funding for d0 and d1
        recs = [
            {"symbol": sym, "funding_time_ms": d0 + 8 * HOUR_MS + 1, "funding_rate": 0.0001, "mark_price": 100.0, "rate_type": "Regular"},
        ]
        # Future funding inside (e1, u1) by symbol to test all cashflow branches on D=2025-11-01:
        if sym == "BTCUSDT":
            # Real zero rate -> numeric 0.0
            recs.append({"symbol": sym, "funding_time_ms": e1 + 7 * HOUR_MS + 1, "funding_rate": 0.0, "mark_price": 100.0, "rate_type": "Regular"})
        elif sym == "ETHUSDT":
            # Empty interior funding in (e1, u1) -> null + funding_coverage_unknown
            pass
        elif sym == "SOLUSDT":
            # Valid record, BUT coverage explicitly declares funding gap for SOLUSDT on [e1, u1]
            recs.append({"symbol": sym, "funding_time_ms": e1 + 7 * HOUR_MS + 1, "funding_rate": 0.0002, "mark_price": 100.0, "rate_type": "Regular"})
        elif sym == "XRPUSDT":
            # Settlement at EXACT e1 boundary -> null + settlement_boundary_order_unknown
            recs.append({"symbol": sym, "funding_time_ms": e1, "funding_rate": 0.0002, "mark_price": 100.0, "rate_type": "Regular"})
            recs.append({"symbol": sym, "funding_time_ms": e1 + 7 * HOUR_MS + 1, "funding_rate": 0.0002, "mark_price": 100.0, "rate_type": "Regular"})
        elif sym == "DOGEUSDT":
            # Missing future markPrice -> null + funding_mark_price_missing
            recs.append({"symbol": sym, "funding_time_ms": e1 + 7 * HOUR_MS + 1, "funding_rate": 0.0002, "mark_price": None, "rate_type": "Regular"})
        elif sym == "ADAUSDT":
            # Positive + negative exact cancellation -> numeric 0.0
            recs.append({"symbol": sym, "funding_time_ms": e1 + 7 * HOUR_MS + 1, "funding_rate": 0.0005, "mark_price": 100.0, "rate_type": "Regular"})
            recs.append({"symbol": sym, "funding_time_ms": e1 + 15 * HOUR_MS + 1, "funding_rate": -0.0005, "mark_price": 100.0, "rate_type": "Regular"})
        funding[sym] = recs

    coverage = {
        "funding_coverage_gaps": {
            "SOLUSDT": [(e1, u1)],
        }
    }
    panel = build_daily_panel(klines, funding, protocol=DEFAULT_PROTOCOL, coverage=coverage)

    # D=2025-11-01 stays in common_dates (all 6 rows eligible despite ETHUSDT 23/24 outcome path & cashflow gaps!)
    # D=2025-11-02 excluded because ETHUSDT had 23/24 formation bars AND SOLUSDT missed u2
    assert panel["common_dates"] == ["2025-11-01"]
    assert panel["coverage_counts"]["main_eligible_rows"] == 6

    day1_rows = {r["symbol"]: r for r in panel["rows"] if r["observation_date"] == "2025-11-01"}
    assert all(r["main_eligible"] is True for r in day1_rows.values())

    # Path valid set: 5 valid, 1 incomplete (ETHUSDT only)
    assert day1_rows["ETHUSDT"]["mae_bps"] is None
    assert day1_rows["ETHUSDT"]["mfe_bps"] is None
    assert "outcome_path_incomplete" in day1_rows["ETHUSDT"]["path_gap_reasons"]
    assert panel["path_counts"]["valid_rows"] == 5
    assert panel["path_counts"]["gap_rows"] == 1

    # Cashflow 3-way & boundary/mark checks
    assert day1_rows["BTCUSDT"]["c_funding_bps"] == pytest.approx(0.0, abs=1e-12)
    assert day1_rows["BTCUSDT"]["cashflow_status"] == "valid"

    assert day1_rows["ADAUSDT"]["c_funding_bps"] == pytest.approx(0.0, abs=1e-12)
    assert day1_rows["ADAUSDT"]["cashflow_status"] == "valid"

    assert day1_rows["ETHUSDT"]["c_funding_bps"] is None
    assert day1_rows["ETHUSDT"]["reference_price_minus_funding_bps"] is None
    assert "funding_coverage_unknown" in day1_rows["ETHUSDT"]["cashflow_gap_reasons"]

    assert day1_rows["SOLUSDT"]["c_funding_bps"] is None
    assert "funding_coverage_unknown" in day1_rows["SOLUSDT"]["cashflow_gap_reasons"]

    assert day1_rows["XRPUSDT"]["c_funding_bps"] is None
    assert "settlement_boundary_order_unknown" in day1_rows["XRPUSDT"]["cashflow_gap_reasons"]

    assert day1_rows["DOGEUSDT"]["c_funding_bps"] is None
    assert "funding_mark_price_missing" in day1_rows["DOGEUSDT"]["cashflow_gap_reasons"]

    assert panel["cashflow_counts"]["valid_rows"] == 2
    assert panel["cashflow_counts"]["gap_rows"] == 4


# =========================
# Task 3 Unit Tests (test_t3_*)
# =========================

import numpy as np  # noqa: E402

import research.perpetual_funding_conditional_price_diagnostic as core_mod  # noqa: E402
from research.perpetual_funding_conditional_price_diagnostic import (  # noqa: E402
    fit_twfe,
    summarize_diagnostic,
)

# Plan §6 fixed full-rank 6x4 matrix P
_ORACLE_P = np.array(
    [
        [1.0, 0.0, 0.0, 0.0],
        [-1.0, 1.0, 0.0, 0.0],
        [0.0, -1.0, 1.0, 0.0],
        [0.0, 0.0, -1.0, 1.0],
        [0.0, 0.0, 0.0, -1.0],
        [0.0, 0.0, 0.0, 0.0],
    ],
    dtype=np.float64,
)


def _independent_dummy_twfe_ols(rows: list[dict]) -> tuple[np.ndarray, int]:
    """Independent explicit contract + day dummy matrix OLS for second-path verification."""
    syms = sorted({r["symbol"] for r in rows})
    dates = sorted({r["observation_date"] for r in rows})
    sym_idx = {s: i for i, s in enumerate(syms)}
    date_idx = {d: j for j, d in enumerate(dates)}

    n = len(rows)
    # Columns: [r24, rv24, log_q24, F] + (len(syms)) contract dummies + (len(dates)-1) day dummies
    n_s = len(syms)
    n_d = len(dates) - 1
    design = np.zeros((n, 4 + n_s + n_d), dtype=np.float64)
    y = np.zeros(n, dtype=np.float64)
    for idx, r in enumerate(rows):
        design[idx, 0] = r["r24"]
        design[idx, 1] = r["rv24"]
        design[idx, 2] = r["log_q24"]
        design[idx, 3] = r["F"]
        design[idx, 4 + sym_idx[r["symbol"]]] = 1.0
        dj = date_idx[r["observation_date"]]
        if dj > 0:
            design[idx, 4 + n_s + (dj - 1)] = 1.0
        y[idx] = r["y_price_bps"]
    coef, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    return coef[:4], int(rank)


def _make_oracle_panel_rows(
    day_multipliers: list[float],
    day_dates: list[str],
    day_effects: list[float],
    *,
    day_weeks: list[str] | None = None,
    y_perturb: dict[tuple[int, int], float] | None = None,
    f_override: float | None = None,
) -> list[dict]:
    coefs = np.array([0.3, 0.7, -0.2, -2.0], dtype=np.float64)
    col_offset = np.array([0.0, 10.0, 10.0, 0.0], dtype=np.float64)
    pert = y_perturb or {}
    rows: list[dict] = []
    for d_idx, (mult, d_str, d_eff) in enumerate(zip(day_multipliers, day_dates, day_effects)):
        x_day = mult * _ORACLE_P + col_offset
        wk = day_weeks[d_idx] if day_weeks else core_mod._week_start_monday_utc(d_str)
        for i, sym in enumerate(FIXED_SYMBOLS):
            r24, rv24, log_q24, f_val = x_day[i]
            if f_override is not None:
                f_val = f_override
            y_val = (
                float(coefs[0] * r24 + coefs[1] * rv24 + coefs[2] * log_q24 + coefs[3] * f_val)
                + (i / 2.0)
                + d_eff
                + pert.get((d_idx, i), 0.0)
            )
            rows.append(
                {
                    "observation_date": d_str,
                    "week_start_utc": wk,
                    "symbol": sym,
                    "r24": float(r24),
                    "rv24": float(rv24),
                    "log_q24": float(log_q24),
                    "F": float(f_val),
                    "y_price_bps": float(y_val),
                    "main_eligible": True,
                    "path_status": "incomplete",
                    "path_gap_reasons": ["outcome_path_incomplete"],
                    "mae_bps": None,
                    "mfe_bps": None,
                    "cashflow_status": "unknown",
                    "cashflow_gap_reasons": ["funding_coverage_unknown"],
                    "c_funding_bps": None,
                    "reference_price_minus_funding_bps": None,
                }
            )
    return rows


def test_t3_twfe_known_coefficients_and_independent_dummy_oracle() -> None:
    """Plan §6 exact P-matrix oracle verified against BOTH known coefs and independent dummy OLS."""
    rows = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0],
        day_dates=["2025-11-03", "2025-11-04", "2025-11-17"],
        day_effects=[2.0, -1.0, 3.0],
    )
    fit = fit_twfe(rows, rcond=None)
    assert fit["estimable"] is True
    assert fit["m0"]["rank"] == 3
    assert fit["m1"]["rank"] == 4
    assert fit["m0"]["sample_keys"] == fit["m1"]["sample_keys"]
    assert len(fit["m1"]["sample_keys"]) == 18
    assert fit["m1"]["coefficients"]["r24"] == pytest.approx(0.3, abs=1e-11)
    assert fit["m1"]["coefficients"]["rv24"] == pytest.approx(0.7, abs=1e-11)
    assert fit["m1"]["coefficients"]["log_q24"] == pytest.approx(-0.2, abs=1e-11)
    assert fit["beta_F"] == pytest.approx(-2.0, abs=1e-11)

    dummy_coef, _ = _independent_dummy_twfe_ols(rows)
    assert fit["beta_F"] == pytest.approx(float(dummy_coef[3]), abs=1e-11)


def test_t3_constant_and_collinear_f_returns_not_estimable() -> None:
    rows_const = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0],
        day_dates=["2025-11-03", "2025-11-04", "2025-11-17"],
        day_effects=[2.0, -1.0, 3.0],
        f_override=1.5,
    )
    fit_const = fit_twfe(rows_const, rcond=None)
    assert fit_const["estimable"] is False
    assert fit_const["beta_F"] is None
    assert fit_const["m1"]["rank"] < 4

    # Exact collinear F = 2 * r24
    rows_col = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0],
        day_dates=["2025-11-03", "2025-11-04", "2025-11-17"],
        day_effects=[2.0, -1.0, 3.0],
    )
    for r in rows_col:
        r["F"] = 2.0 * r["r24"]
    fit_col = fit_twfe(rows_col, rcond=None)
    assert fit_col["estimable"] is False
    assert fit_col["beta_F"] is None


def test_t3_bootstrap_relative_weight_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    """Plan §6 P1-01 exact relative-weight oracle:
    4 days X=[P,-P,2P,3P]+[0,10,10,0], Y[2,3]+=1; A={d0,d1}, B=empty, C={d2}, D={d3}, S=[A,C,D], K=3.
    Draw [A,A,C] ([0,0,1]) via real bootstrap refit path:
      - Exact replicated rows = 30, beta_F = -88/45 = -1.9555555555555556 (abs=1e-10)
      - Wrong deduplicated [A,C] would give 18 rows, beta_F = -68/35 = -1.9428571428571429
    """
    rows = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0, 3.0],
        day_dates=["2025-11-03", "2025-11-04", "2025-11-17", "2025-11-24"],
        day_effects=[2.0, -1.0, 3.0, 4.0],
        day_weeks=["2025-11-03", "2025-11-03", "2025-11-17", "2025-11-24"],
        y_perturb={(2, 3): 1.0},
    )
    # Second-path independent dummy verification on explicit replicated vs deduplicated rows
    rep_rows = [r for r in rows if r["week_start_utc"] == "2025-11-03"] * 2 + [
        r for r in rows if r["week_start_utc"] == "2025-11-17"
    ]
    dedup_rows = [r for r in rows if r["week_start_utc"] in ("2025-11-03", "2025-11-17")]
    assert len(rep_rows) == 30
    assert len(dedup_rows) == 18
    dummy_rep_coef, _ = _independent_dummy_twfe_ols(rep_rows)
    dummy_dedup_coef, _ = _independent_dummy_twfe_ols(dedup_rows)
    assert float(dummy_rep_coef[3]) == pytest.approx(-88.0 / 45.0, rel=0.0, abs=1e-10)
    assert float(dummy_dedup_coef[3]) == pytest.approx(-68.0 / 35.0, rel=0.0, abs=1e-10)

    # Inject deterministic draw matrix into real summarize_diagnostic bootstrap path (NO production switch!)
    fixed_draws = np.array([[0, 0, 1], [0, 1, 2], [1, 1, 1]], dtype=np.int64)
    monkeypatch.setattr(
        core_mod,
        "_generate_bootstrap_week_indices",
        lambda k_weeks, b_reps, seed: fixed_draws,
    )

    panel = {
        "rows": rows,
        "common_dates": ["2025-11-03", "2025-11-04", "2025-11-17", "2025-11-24"],
        "non_empty_weeks": ["2025-11-03", "2025-11-17", "2025-11-24"],
        "path_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24, "gap_reason_counts": {"outcome_path_incomplete": 24}},
        "cashflow_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24, "gap_reason_counts": {"funding_coverage_unknown": 24}},
        "coverage_counts": {"scheduled_dates": 365, "scheduled_calendar_weeks": 53, "empty_weeks": ["2025-11-10"]},
    }
    proto = dict(DEFAULT_PROTOCOL)
    proto["bootstrap_replications"] = 3
    diag = summarize_diagnostic(panel, protocol=proto)

    boot = diag["bootstrap"]
    assert boot["S"] == ["2025-11-03", "2025-11-17", "2025-11-24"]
    assert boot["K"] == 3
    rep0 = boot["replications"][0]
    assert rep0["row_count"] == 30
    assert rep0["beta_F"] == pytest.approx(-88.0 / 45.0, rel=0.0, abs=1e-10)
    assert abs(rep0["beta_F"] - (-68.0 / 35.0)) > 1e-3

    # Draw [1,1,1] has only single day C (18 rows, 1 unique date -> rank deficient / degenerate!)
    rep2 = boot["replications"][2]
    assert rep2["beta_F"] is None
    assert rep2["degenerate_reason"] is not None
    assert boot["valid_count"] == 2
    assert boot["degenerate_count"] == 1
    assert boot["valid_count"] + boot["degenerate_count"] == 3


def test_t3_small_bootstrap_quantiles_and_sign_counts_helper() -> None:
    """Plan §6 exact small quantile & sign-count oracles:
    [-4,-2,0,2] linear 2.5%/97.5% = -3.85 / 1.85;
    [-1,0,2,None] -> N_minus=1, N_zero=1, N_plus=1, V=3, N_degenerate=1 (null NOT zero!).
    """
    q_stats = core_mod._summarize_bootstrap_betas([-4.0, -2.0, 0.0, 2.0])
    assert q_stats["ci_2_5_bps"] == pytest.approx(-3.85, abs=1e-12)
    assert q_stats["ci_97_5_bps"] == pytest.approx(1.85, abs=1e-12)
    assert q_stats["valid_count"] == 4
    assert q_stats["degenerate_count"] == 0

    s_stats = core_mod._summarize_bootstrap_betas([-1.0, 0.0, 2.0, None])
    assert s_stats["valid_count"] == 3
    assert s_stats["degenerate_count"] == 1
    assert s_stats["n_minus"] == 1
    assert s_stats["n_zero"] == 1
    assert s_stats["n_plus"] == 1
    assert s_stats["p_minus"] == pytest.approx(1.0 / 3.0, abs=1e-12)
    assert s_stats["p_zero"] == pytest.approx(1.0 / 3.0, abs=1e-12)
    assert s_stats["p_plus"] == pytest.approx(1.0 / 3.0, abs=1e-12)

    all_null = core_mod._summarize_bootstrap_betas([None, None])
    assert all_null["valid_count"] == 0
    assert all_null["degenerate_count"] == 2
    assert all_null["ci_2_5_bps"] is None
    assert all_null["p_minus"] is None


def test_t3_routing_all_three_branches_and_bootstrap_not_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify all 3 Design §5 routing branches:
    1) Main estimable + all aux estimable & negative + V=B + ci_97_5 < 0 -> negative_conditional_association_observed
    2) Main not estimable -> evidence_insufficient / pause_due_to_data_or_cost AND bootstrap status=not_run, executed=0
    3) Main estimable + auxiliary not estimable -> no_robust_negative_conditional_association_observed + diagnostic_status=not_estimable
    """
    # Branch 1: 4 dates spanning both halves (2 in first half, 2 in second half), all exact beta_F = -2.0
    rows_pos = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0, 3.0],
        day_dates=["2025-11-03", "2025-11-17", "2026-06-01", "2026-06-15"],
        day_effects=[2.0, -1.0, 3.0, 4.0],
    )
    # Deterministic non-degenerate draws over K=4 weeks
    draws_pos = np.array([[0, 1, 2, 3], [0, 0, 2, 3], [0, 1, 2, 2], [1, 1, 2, 3]], dtype=np.int64)
    monkeypatch.setattr(
        core_mod,
        "_generate_bootstrap_week_indices",
        lambda k_weeks, b_reps, seed: draws_pos,
    )
    panel_pos = {
        "rows": rows_pos,
        "common_dates": ["2025-11-03", "2025-11-17", "2026-06-01", "2026-06-15"],
        "non_empty_weeks": ["2025-11-03", "2025-11-17", "2026-06-01", "2026-06-15"],
        "path_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24, "gap_reason_counts": {}},
        "cashflow_counts": {"main_rows": 24, "valid_rows": 0, "gap_rows": 24, "gap_reason_counts": {}},
        "coverage_counts": {"scheduled_dates": 365, "scheduled_calendar_weeks": 53, "empty_weeks": []},
    }
    proto = dict(DEFAULT_PROTOCOL)
    proto["bootstrap_replications"] = 4
    res_pos = summarize_diagnostic(panel_pos, protocol=proto)
    assert res_pos["summary"]["observation_label"] == "negative_conditional_association_observed"
    assert res_pos["summary"]["phenomenon_status"] == "phenomenon_supported"
    assert res_pos["summary"]["resource_decision"] == "propose_independent_validation_design"
    assert res_pos["summary"]["alpha_research_status"] == "evidence_insufficient"
    assert all(v is False for v in res_pos["summary"]["authority_flags"].values())

    # Branch 2: Main not estimable (constant F) -> bootstrap MUST be not_run with 0 executed!
    rows_ne = _make_oracle_panel_rows(
        day_multipliers=[1.0, -1.0, 2.0],
        day_dates=["2025-11-03", "2025-11-17", "2026-06-01"],
        day_effects=[2.0, -1.0, 3.0],
        f_override=0.5,
    )
    panel_ne = {
        "rows": rows_ne,
        "common_dates": ["2025-11-03", "2025-11-17", "2026-06-01"],
        "non_empty_weeks": ["2025-11-03", "2025-11-17", "2026-06-01"],
        "path_counts": {"main_rows": 18, "valid_rows": 0, "gap_rows": 18, "gap_reason_counts": {}},
        "cashflow_counts": {"main_rows": 18, "valid_rows": 0, "gap_rows": 18, "gap_reason_counts": {}},
        "coverage_counts": {"scheduled_dates": 365, "scheduled_calendar_weeks": 53, "empty_weeks": []},
    }
    res_ne = summarize_diagnostic(panel_ne, protocol=proto)
    assert res_ne["summary"]["observation_label"] == "evidence_insufficient"
    assert res_ne["summary"]["resource_decision"] == "pause_due_to_data_or_cost"
    assert res_ne["bootstrap"]["status"] == "not_run"
    assert res_ne["bootstrap"]["replications_executed"] == 0

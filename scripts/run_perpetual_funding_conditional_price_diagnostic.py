#!/usr/bin/env python3
"""Controlled CLI for perpetual funding conditional price-information diagnostic.

Provides ONLY `prepare` and `run` subcommands. Adapts PRE/helper/preflight_probe.py
via a narrow FundingHttpClient subclass without copying HTTP transport logic.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.parse
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from configs import base as configs_base  # noqa: E402
from research.perpetual_funding_conditional_price_diagnostic import (  # noqa: E402
    DEFAULT_PROTOCOL,
    DiagnosticStopError,
    build_daily_panel,
    build_fixed_catalog,
    fit_twfe,  # noqa: F401
    merge_funding_windows,
    merge_kline_archives,
    parse_funding_records,
    parse_kline_csv_lines,
    serialize_panel_jsonl,
    summarize_diagnostic,
    validate_exchange_and_funding_metadata,
)
from risk.limits import RiskLimits  # noqa: E402

EXPECTED_BASE_SHA = "1ccde532716d8b00de55e54b8cdc9efb49e0d2b4"
DESIGN_RELPATH = "docs/designs/2026-11-28-perpetual-funding-conditional-price-information-exploratory-design_CN.md"
DESIGN_SHA256 = "1c3d596ad28cbc81e496aefeb453789ee438ca9bccfee94c9d216f6f813cf920"
PLAN_RELPATH = "docs/plans/2026-11-28-perpetual-funding-conditional-price-information-implementation-plan_CN.md"
OPERATION_NAME = "perpetual_funding_conditional_price_once"
BINDING_SCHEMA_VERSION = "2026-11-28-perpetual-funding-conditional-price-binding-v1"

EVIDENCE_PARENT = Path(
    "/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-conditional-price"
)
PRE_ROOT = Path(
    "/Users/tanshuai/crypto-alpha-lab-evidence/2026-11-28-perpetual-funding-data-readiness/20261128T021834Z"
)
PRE_HELPER_PATH = PRE_ROOT / "helper" / "preflight_probe.py"
PRE_HELPER_SHA256 = "dc75ff47e620bafe0d9d567820ef5337a26e9efc696afe574a74d7d7ff4d16a1"
PRE_SELFTEST_PATH = PRE_ROOT / "helper" / "verify_helper_synthetic.py"
PRE_SELFTEST_SHA256 = "f60bf29fafb1f6f11a7fed0f85326b18af13363cdad584d8112178f502731f7a"

CODE_FILE_RELPATHS: tuple[str, ...] = (
    "src/research/perpetual_funding_conditional_price_diagnostic.py",
    "scripts/run_perpetual_funding_conditional_price_diagnostic.py",
    "tests/research/test_perpetual_funding_conditional_price_diagnostic.py",
    "tests/scripts/test_run_perpetual_funding_conditional_price_diagnostic.py",
)

RULES_AND_CONFIG_RELPATHS: tuple[str, ...] = (
    "AGENTS.md",
    ".agent/rules/L0_Financial_Safety.md",
    ".agent/rules/L1_Engineering_Process.md",
    ".agent/rules/L2_Alpha_Research_Methodology.md",
    "configs/base.py",
    "src/risk/limits.py",
)

EXPECTED_PYTHON_VERSION = "3.11.14"
EXPECTED_NUMPY_VERSION = "2.4.6"
EXPECTED_PYTHON_EXE = "/Users/tanshuai/Desktop/AI-test/crypto-alpha-lab/.venv/bin/python"
EXPECTED_PYTHON_REALPATH = (
    "/Users/tanshuai/.local/share/uv/python/cpython-3.11.14-macos-aarch64-none/bin/python3.11"
)

HTTP_MAX_ATTEMPTS = 400
HTTP_MAX_KLINE_ZIPS = 84
HTTP_MAX_DIR_LISTINGS = 0
HTTP_MAX_TOTAL_BYTES = 128 * 1024 * 1024
HTTP_MAX_SINGLE_BYTES = 16 * 1024 * 1024
HTTP_MAX_UNZIPPED_BYTES = 256 * 1024 * 1024
HTTP_MIN_INTERVAL_SEC = 4.0
HTTP_TIMEOUT_SEC = 20.0
STREAM_CHUNK_BYTES = 65536

_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_CACHED_PROBE_MOD: Any = None


def _utc_now() -> str:
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(STREAM_CHUNK_BYTES)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _git_head_sha() -> str:
    proc = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "rev-parse", "HEAD"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise DiagnosticStopError("source_binding_mismatch", f"git rev-parse HEAD failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def verify_no_symlink_ancestors(path: Path, *, allow_missing_leaf: bool = False) -> Path:
    """Verify path and every unresolved ancestor contain no symlinks, then confirm resolved match."""
    if not path.is_absolute():
        raise DiagnosticStopError("input_path_violation", f"non-absolute path rejected: {path}")
    if ".." in path.parts:
        raise DiagnosticStopError("input_path_violation", f"path traversal rejected: {path}")

    current = path
    ancestors: list[Path] = []
    while True:
        ancestors.append(current)
        if current.parent == current:
            break
        current = current.parent

    for p in reversed(ancestors):
        if os.path.islink(p):
            raise DiagnosticStopError("input_path_violation", f"symlink ancestor rejected: {p}")

    if not allow_missing_leaf and not path.exists():
        raise DiagnosticStopError("input_path_violation", f"path missing: {path}")

    resolved = path.resolve(strict=False)
    if resolved != path:
        raise DiagnosticStopError(
            "input_path_violation", f"resolved path mismatch: raw={path} resolved={resolved}"
        )
    return resolved


def verify_safety_config() -> None:
    if (
        configs_base.RISK_LIVE_TRADING_ENABLED is not False
        or configs_base.EXTERNAL_SIGNAL_STAGE1_5D_SCHEDULE_REVISION_PRODUCER_ENABLED is not False
        or RiskLimits().live_trading_enabled is not False
    ):
        raise DiagnosticStopError(
            "safety_config_mismatch",
            "live trading or Stage 1.5D producer flag is not False",
        )


def verify_runtime_environment() -> dict[str, str]:
    py_exe = sys.executable
    py_real = os.path.realpath(sys.executable)
    py_ver = sys.version.split()[0]
    np_ver = np.__version__
    if (
        py_exe != EXPECTED_PYTHON_EXE
        or py_real != EXPECTED_PYTHON_REALPATH
        or py_ver != EXPECTED_PYTHON_VERSION
        or np_ver != EXPECTED_NUMPY_VERSION
    ):
        raise DiagnosticStopError(
            "source_binding_mismatch",
            (
                f"environment mismatch: exe={py_exe}, real={py_real}, py={py_ver}, np={np_ver}"
            ),
        )
    return {
        "python_executable": py_exe,
        "python_realpath": py_real,
        "python_version": py_ver,
        "numpy_version": np_ver,
    }


def validate_run_root_path(run_root_str: str, *, must_not_exist: bool = True) -> Path:
    run_root = Path(run_root_str)
    verify_no_symlink_ancestors(run_root, allow_missing_leaf=True)
    verify_no_symlink_ancestors(EVIDENCE_PARENT, allow_missing_leaf=True)
    if run_root.parent != EVIDENCE_PARENT:
        raise DiagnosticStopError(
            "input_path_violation",
            f"run_root must be single-level child of {EVIDENCE_PARENT}, got {run_root}",
        )
    if not _RUN_ID_RE.match(run_root.name):
        raise DiagnosticStopError(
            "input_path_violation", f"invalid RUN_ID directory name: {run_root.name!r}"
        )
    if must_not_exist and run_root.exists():
        raise DiagnosticStopError(
            "input_path_violation", f"run_root already exists: {run_root}"
        )
    return run_root


def load_verified_preflight_probe() -> Any:
    """Load PRE/helper/preflight_probe.py strictly by path, non-symlink ancestry, and SHA-256."""
    global _CACHED_PROBE_MOD
    verify_no_symlink_ancestors(PRE_HELPER_PATH)
    if not PRE_HELPER_PATH.is_file():
        raise DiagnosticStopError("source_binding_mismatch", f"helper is not a regular file: {PRE_HELPER_PATH}")
    actual_sha = sha256_file(PRE_HELPER_PATH)
    if actual_sha != PRE_HELPER_SHA256:
        raise DiagnosticStopError(
            "source_binding_mismatch",
            f"preflight_probe.py SHA mismatch: actual={actual_sha} expected={PRE_HELPER_SHA256}",
        )
    if _CACHED_PROBE_MOD is not None:
        return _CACHED_PROBE_MOD

    mod_name = "_verified_preflight_probe_adapter_mod"
    spec = importlib.util.spec_from_file_location(mod_name, str(PRE_HELPER_PATH))
    if spec is None or spec.loader is None:
        raise DiagnosticStopError("source_binding_mismatch", f"cannot load spec from {PRE_HELPER_PATH}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    _CACHED_PROBE_MOD = mod
    return mod


def create_funding_http_client(
    ledger_path: Path,
    catalog: dict[str, Any],
    *,
    transport: Any = None,
    clock: Any = None,
    sleeper: Any = None,
) -> Any:
    """Construct narrow FundingHttpClient subclass adapting PRE BudgetedHttpClient."""
    probe_mod = load_verified_preflight_probe()

    allowed_metadata_urls = {m["url"] for m in catalog["metadata"]}
    locked_kline_urls: set[str] = set()
    for k in catalog["klines"]:
        locked_kline_urls.add(k["zip_url"])
        locked_kline_urls.add(k["checksum_url"])

    locked_funding_windows: dict[str, list[tuple[int, int]]] = {}
    for fw in catalog["funding_windows"]:
        sym_k = fw["symbol"]
        if sym_k not in locked_funding_windows:
            locked_funding_windows[sym_k] = []
        locked_funding_windows[sym_k].append(
            (int(fw["start_ms"]), int(fw["api_end_ms_inclusive"]))
        )

    allowed_categories = {"metadata", "kline_checksum", "kline_zip", "funding_api"}

    class FundingHttpClient(probe_mod.BudgetedHttpClient):
        """Narrow adapter overriding ONLY _pre_send_checks; delegates fetch/read/retry/ledger to base."""

        def _pre_send_checks(
            self,
            url: str,
            method: str,
            category: str,
            funding_page_no: int | None,
        ) -> None:
            def _reject(detail: str) -> None:
                self._append_ledger(
                    {
                        "event": "blocked_pre_send",
                        "utc": _utc_now(),
                        "url": url,
                        "method": method,
                        "category": category,
                        "attempts_used": self.attempts_used,
                        "total_bytes_read": self.total_bytes_read,
                        "reason": "unauthorized_url",
                        "detail": detail,
                    }
                )
                raise probe_mod.BudgetStopError("unauthorized_url", detail)

            if method != "GET":
                _reject(f"only GET permitted, got {method}")

            if category not in allowed_categories:
                _reject(f"category not allowed in this diagnostic: {category}")

            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port is not None:
                _reject(f"invalid URL scheme/authority: {url}")

            host = parsed.hostname or ""
            path = parsed.path or "/"
            qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            for k, vals in qs.items():
                if len(vals) != 1:
                    _reject(f"duplicate/empty query param {k!r} rejected: {url}")

            if category == "metadata":
                if url not in allowed_metadata_urls or parsed.query:
                    _reject(f"metadata URL not in fixed catalog: {url}")
            elif category in ("kline_zip", "kline_checksum"):
                if host != "data.binance.vision" or url not in locked_kline_urls or parsed.query:
                    _reject(f"kline URL not in fixed catalog: {url}")
            elif category == "funding_api":
                if host != "fapi.binance.com" or path != "/fapi/v1/fundingRate":
                    _reject(f"funding_api must target fapi/v1/fundingRate: {url}")
                if set(qs.keys()) != {"symbol", "startTime", "endTime", "limit"}:
                    _reject(f"funding_api query keys invalid: {url}")
                if qs["limit"] != ["1000"]:
                    _reject(f"funding_api limit must be 1000: {url}")
                if funding_page_no is None or funding_page_no not in (1, 2):
                    _reject(f"funding_page_no must be 1 or 2, got {funding_page_no!r}")
                sym = qs["symbol"][0]
                try:
                    st_ms = int(qs["startTime"][0])
                    et_ms = int(qs["endTime"][0])
                except ValueError:
                    _reject(f"non-integer funding timestamps: {url}")
                wins = locked_funding_windows.get(sym, [])
                if not any(w_st <= st_ms <= et_ms <= w_en for (w_st, w_en) in wins):
                    _reject(f"funding window {sym} [{st_ms}, {et_ms}] outside fixed catalog")
            else:
                _reject(f"unhandled category: {category}")

            super()._pre_send_checks(url, method, category, funding_page_no)

    kwargs: dict[str, Any] = {
        "ledger_path": ledger_path,
        "max_attempts": HTTP_MAX_ATTEMPTS,
        "max_kline_zips": HTTP_MAX_KLINE_ZIPS,
        "max_dir_listings": HTTP_MAX_DIR_LISTINGS,
        "max_total_bytes": HTTP_MAX_TOTAL_BYTES,
        "max_single_bytes": HTTP_MAX_SINGLE_BYTES,
        "max_unzipped_bytes": HTTP_MAX_UNZIPPED_BYTES,
        "min_interval_sec": HTTP_MIN_INTERVAL_SEC,
        "timeout_sec": HTTP_TIMEOUT_SEC,
        "allowed_cms_article_codes": set(),
        "locked_kline_urls": locked_kline_urls,
        "locked_funding_windows": locked_funding_windows,
    }
    if transport is not None:
        kwargs["transport"] = transport
    if clock is not None:
        kwargs["clock"] = clock
    if sleeper is not None:
        kwargs["sleeper"] = sleeper

    return FundingHttpClient(**kwargs)


def decode_verified_kline_zip(
    client: Any,
    zip_path: Path,
    *,
    checksum_text: str,
    archive_obj: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Verify ZIP via PRE inspector + bounded second-pass CSV decode sharing client unzip cap."""
    probe_mod = load_verified_preflight_probe()
    verify_no_symlink_ancestors(zip_path)
    if not zip_path.is_file():
        raise DiagnosticStopError("input_path_violation", f"zip_path is not a regular file: {zip_path}")

    expected_zip = archive_obj["zip_filename"]
    expected_csv = archive_obj["csv_filename"]

    inspect_res = client.inspect_kline_zip_streaming(
        zip_path,
        checksum_text=checksum_text,
        expected_zip_filename=expected_zip,
    )
    if (
        not inspect_res["monotonic_strict"]
        or int(inspect_res["duplicate_ts_count"]) > 0
        or int(inspect_res["unparseable_ohlcv_rows"]) > 0
    ):
        raise DiagnosticStopError(
            "kline_schema_invalid",
            f"PRE inspector flagged structural defect in {expected_zip}: {inspect_res}",
        )

    lines: list[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) != 1 or infos[0].filename != expected_csv:
            raise DiagnosticStopError(
                "kline_schema_invalid",
                f"expected single CSV member {expected_csv!r}, got {[i.filename for i in infos]}",
            )
        info = infos[0]
        if "/" in info.filename or "\\" in info.filename or ".." in info.filename:
            raise DiagnosticStopError("input_path_violation", f"unsafe ZIP member path: {info.filename!r}")
        if ((info.external_attr >> 16) & 0o170000) == 0o120000:
            raise DiagnosticStopError("input_path_violation", f"symlink ZIP member rejected: {info.filename!r}")

        declared_size = int(info.file_size)
        if client.total_unzipped_bytes_read + declared_size > client.max_unzipped_bytes:
            raise probe_mod.BudgetStopError(
                "unzip_byte_budget_exhausted",
                (
                    f"second-pass decode of {expected_csv} (declared={declared_size} B) exceeds "
                    f"cap={client.max_unzipped_bytes} B (used={client.total_unzipped_bytes_read} B)"
                ),
            )

        bytes_read_this = 0
        remainder = b""
        with zf.open(info, "r") as raw_fh:
            while True:
                remaining = client.max_unzipped_bytes - client.total_unzipped_bytes_read
                if remaining <= 0:
                    if bytes_read_this == declared_size:
                        break
                    raise probe_mod.BudgetStopError(
                        "unzip_byte_budget_exhausted",
                        f"reached cap={client.max_unzipped_bytes} B before EOF on {expected_csv}",
                    )
                chunk = raw_fh.read(min(STREAM_CHUNK_BYTES, remaining))
                if not chunk:
                    break
                bytes_read_this += len(chunk)
                client.total_unzipped_bytes_read += len(chunk)
                data = remainder + chunk
                split_lines = data.splitlines(keepends=False)
                if not data.endswith((b"\n", b"\r")):
                    remainder = split_lines.pop() if split_lines else data
                else:
                    remainder = b""
                for raw_ln in split_lines:
                    try:
                        lines.append(raw_ln.decode("utf-8"))
                    except UnicodeDecodeError as exc:
                        raise DiagnosticStopError("kline_schema_invalid", f"UTF-8 error in {expected_csv}") from exc

            if remainder:
                try:
                    lines.append(remainder.decode("utf-8"))
                except UnicodeDecodeError as exc:
                    raise DiagnosticStopError(
                        "kline_schema_invalid", f"UTF-8 error in trailing line of {expected_csv}"
                    ) from exc

    rows = parse_kline_csv_lines(
        lines,
        symbol=archive_obj["symbol"],
        archive_start_ms=int(archive_obj["archive_start_ms"]),
        archive_end_ms=int(archive_obj["archive_end_ms"]),
    )
    return inspect_res, rows


def fetch_funding_window(
    client: Any,
    window_obj: dict[str, Any],
    *,
    raw_dir: Path | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Fetch a single fixed funding window (max 2 pages, limit=1000, follow_redirects=False)."""
    sym = window_obj["symbol"]
    w_start = int(window_obj["start_ms"])
    w_end = int(window_obj["end_ms"])
    api_end_inc = int(window_obj["api_end_ms_inclusive"])
    max_pages = int(window_obj["max_pages"])

    next_start = w_start
    pages_meta: list[dict[str, Any]] = []
    page_batches: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    stop_reason = "not_started"
    complete = False

    for page_no in range(1, max_pages + 1):
        url = (
            f"https://fapi.binance.com/fapi/v1/fundingRate"
            f"?symbol={sym}&startTime={next_start}&endTime={api_end_inc}&limit=1000"
        )
        res = client.fetch(url, method="GET", category="funding_api", follow_redirects=False, funding_page_no=page_no)
        saved_rel: str | None = None
        if res.status != 200:
            raise DiagnosticStopError(
                "funding_api_error",
                f"{window_obj['window_id']} page {page_no} returned HTTP {res.status}",
            )
        if raw_dir is not None:
            rel = f"{window_obj['relpath_prefix']}_page{page_no}.json"
            page_path = raw_dir / rel
            page_path.parent.mkdir(parents=True, exist_ok=True)
            page_path.write_bytes(res.body)
            saved_rel = rel

        parsed = parse_funding_records(res.body, symbol=sym, start_ms=next_start, end_ms=w_end)
        pages_meta.append(
            {
                "page_no": page_no,
                "url": url,
                "attempt_id": res.attempt_id,
                "status": res.status,
                "bytes_read": res.bytes_read,
                "sha256": res.sha256,
                "fetched_utc": res.fetched_utc,
                "row_count": len(parsed),
                "saved_relpath": saved_rel,
            }
        )
        page_batches.append(({"start_ms": next_start}, parsed))

        if len(parsed) < 1000:
            complete = True
            stop_reason = "short_page_complete"
            break

        last_ft = int(parsed[-1]["funding_time_ms"])
        cand_next = last_ft + 1
        if cand_next <= next_start:
            raise DiagnosticStopError(
                "funding_sequence_invalid",
                f"{window_obj['window_id']} page {page_no} non-advancing pagination",
            )
        if cand_next > api_end_inc:
            complete = True
            stop_reason = "reached_window_end"
            break
        if page_no == max_pages:
            raise DiagnosticStopError(
                "funding_pagination_truncated",
                f"{window_obj['window_id']} hit max_pages={max_pages} with full 1000-row page before end",
            )
        next_start = cand_next

    merged = merge_funding_windows(sym, page_batches)
    status_info = {
        "window_id": window_obj["window_id"],
        "symbol": sym,
        "period": window_obj["period"],
        "pagination_complete": complete,
        "stop_reason": stop_reason,
        "pages_fetched": len(pages_meta),
        "row_count": len(merged),
    }
    return pages_meta, merged, status_info


def _collect_repo_file_hashes(relpaths: tuple[str, ...]) -> dict[str, str]:
    out: dict[str, str] = {}
    for rel in relpaths:
        full = REPO_ROOT / rel
        verify_no_symlink_ancestors(full)
        if not full.is_file():
            raise DiagnosticStopError("source_binding_mismatch", f"required repo file missing: {rel}")
        out[rel] = sha256_file(full)
    return out


def prepare_source_binding(*, plan_sha: str, run_root_str: str, output_str: str) -> Path:
    """Offline `prepare`: verify authorities & code, write source_binding.json without creating RUN_ROOT."""
    verify_safety_config()
    env_info = verify_runtime_environment()

    head_sha = _git_head_sha()
    if head_sha != EXPECTED_BASE_SHA:
        raise DiagnosticStopError(
            "source_binding_mismatch", f"HEAD={head_sha} != EXPECTED_BASE_SHA={EXPECTED_BASE_SHA}"
        )

    design_path = REPO_ROOT / DESIGN_RELPATH
    verify_no_symlink_ancestors(design_path)
    actual_design_sha = sha256_file(design_path)
    if actual_design_sha != DESIGN_SHA256:
        raise DiagnosticStopError(
            "design_authority_mismatch",
            f"design SHA mismatch: actual={actual_design_sha} expected={DESIGN_SHA256}",
        )

    plan_path = REPO_ROOT / PLAN_RELPATH
    verify_no_symlink_ancestors(plan_path)
    actual_plan_sha = sha256_file(plan_path)
    if actual_plan_sha != plan_sha:
        raise DiagnosticStopError(
            "plan_authority_mismatch",
            f"plan SHA mismatch: actual={actual_plan_sha} provided={plan_sha}",
        )

    verify_no_symlink_ancestors(PRE_HELPER_PATH)
    actual_helper_sha = sha256_file(PRE_HELPER_PATH)
    if actual_helper_sha != PRE_HELPER_SHA256:
        raise DiagnosticStopError("source_binding_mismatch", f"helper SHA mismatch: {actual_helper_sha}")

    verify_no_symlink_ancestors(PRE_SELFTEST_PATH)
    actual_selftest_sha = sha256_file(PRE_SELFTEST_PATH)
    if actual_selftest_sha != PRE_SELFTEST_SHA256:
        raise DiagnosticStopError("source_binding_mismatch", f"selftest SHA mismatch: {actual_selftest_sha}")

    run_root = validate_run_root_path(run_root_str, must_not_exist=True)
    out_path = Path(output_str)
    verify_no_symlink_ancestors(out_path, allow_missing_leaf=True)
    if out_path.exists():
        raise DiagnosticStopError("input_path_violation", f"binding output already exists: {out_path}")

    code_hashes = _collect_repo_file_hashes(CODE_FILE_RELPATHS)
    rules_hashes = _collect_repo_file_hashes(RULES_AND_CONFIG_RELPATHS)

    binding = {
        "schema_version": BINDING_SCHEMA_VERSION,
        "operation": OPERATION_NAME,
        "created_utc": _utc_now(),
        "base_sha": head_sha,
        "repo_root": str(REPO_ROOT),
        "design": {"path": DESIGN_RELPATH, "sha256": actual_design_sha},
        "plan": {"path": PLAN_RELPATH, "sha256": actual_plan_sha},
        "code_files": code_hashes,
        "rules_and_configs": rules_hashes,
        "dependencies": {
            "preflight_probe": {"path": str(PRE_HELPER_PATH), "sha256": actual_helper_sha},
            "verify_helper_synthetic": {"path": str(PRE_SELFTEST_PATH), "sha256": actual_selftest_sha},
            **env_info,
        },
        "protocol": DEFAULT_PROTOCOL,
        "objects": build_fixed_catalog(),
        "run_root": str(run_root),
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(binding, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return out_path


def _verify_binding_semantics(binding_path: Path, binding_sha: str) -> dict[str, Any]:
    verify_no_symlink_ancestors(binding_path)
    if not binding_path.is_file():
        raise DiagnosticStopError("source_binding_mismatch", f"binding is not a file: {binding_path}")
    actual_sha = sha256_file(binding_path)
    if actual_sha != binding_sha:
        raise DiagnosticStopError(
            "source_binding_mismatch", f"binding SHA mismatch: actual={actual_sha} expected={binding_sha}"
        )

    try:
        binding = json.loads(binding_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiagnosticStopError("source_binding_mismatch", f"invalid binding JSON: {exc}") from exc

    required_keys = {
        "schema_version",
        "operation",
        "base_sha",
        "repo_root",
        "design",
        "plan",
        "code_files",
        "rules_and_configs",
        "dependencies",
        "protocol",
        "objects",
        "run_root",
    }
    if not isinstance(binding, dict) or not required_keys.issubset(binding.keys()):
        raise DiagnosticStopError("source_binding_mismatch", "binding missing required top-level fields")

    if binding["schema_version"] != BINDING_SCHEMA_VERSION or binding["operation"] != OPERATION_NAME:
        raise DiagnosticStopError("source_binding_mismatch", "binding schema_version or operation mismatch")
    if binding["repo_root"] != str(REPO_ROOT):
        raise DiagnosticStopError("source_binding_mismatch", "binding repo_root mismatch")

    head_sha = _git_head_sha()
    if binding["base_sha"] != EXPECTED_BASE_SHA or head_sha != EXPECTED_BASE_SHA:
        raise DiagnosticStopError("source_binding_mismatch", f"HEAD/base_sha mismatch: {head_sha}")

    verify_safety_config()
    env_info = verify_runtime_environment()

    # Design & Plan verification (full non-symlink ancestor chain + regular file + SHA)
    design_path = REPO_ROOT / DESIGN_RELPATH
    verify_no_symlink_ancestors(design_path)
    if not design_path.is_file():
        raise DiagnosticStopError("design_authority_mismatch", f"design is not a regular file: {design_path}")
    if binding["design"]["path"] != DESIGN_RELPATH or binding["design"]["sha256"] != DESIGN_SHA256:
        raise DiagnosticStopError("design_authority_mismatch", "binding design authority mismatch")
    if sha256_file(design_path) != DESIGN_SHA256:
        raise DiagnosticStopError("design_authority_mismatch", "disk design SHA mismatch")

    plan_path = REPO_ROOT / PLAN_RELPATH
    verify_no_symlink_ancestors(plan_path)
    if not plan_path.is_file():
        raise DiagnosticStopError("plan_authority_mismatch", f"plan is not a regular file: {plan_path}")
    if binding["plan"]["path"] != PLAN_RELPATH:
        raise DiagnosticStopError("plan_authority_mismatch", "binding plan path mismatch")
    if sha256_file(plan_path) != binding["plan"]["sha256"]:
        raise DiagnosticStopError("plan_authority_mismatch", "disk plan SHA mismatch")

    # Code & rules/config verification
    if binding["code_files"] != _collect_repo_file_hashes(CODE_FILE_RELPATHS):
        raise DiagnosticStopError("source_binding_mismatch", "code_files SHA mismatch")
    if binding["rules_and_configs"] != _collect_repo_file_hashes(RULES_AND_CONFIG_RELPATHS):
        raise DiagnosticStopError("source_binding_mismatch", "rules_and_configs SHA mismatch")

    # Dependencies verification (full non-symlink ancestor chain + regular file + SHA)
    verify_no_symlink_ancestors(PRE_HELPER_PATH)
    verify_no_symlink_ancestors(PRE_SELFTEST_PATH)
    if not PRE_HELPER_PATH.is_file() or not PRE_SELFTEST_PATH.is_file():
        raise DiagnosticStopError("source_binding_mismatch", "helper or selftest is not a regular file")
    deps = binding["dependencies"]
    if (
        deps["preflight_probe"]["path"] != str(PRE_HELPER_PATH)
        or deps["preflight_probe"]["sha256"] != PRE_HELPER_SHA256
        or sha256_file(PRE_HELPER_PATH) != PRE_HELPER_SHA256
        or deps["verify_helper_synthetic"]["path"] != str(PRE_SELFTEST_PATH)
        or deps["verify_helper_synthetic"]["sha256"] != PRE_SELFTEST_SHA256
        or sha256_file(PRE_SELFTEST_PATH) != PRE_SELFTEST_SHA256
    ):
        raise DiagnosticStopError("source_binding_mismatch", "helper/selftest dependency mismatch")
    for k, v in env_info.items():
        if deps.get(k) != v:
            raise DiagnosticStopError("source_binding_mismatch", f"dependency {k} mismatch")

    if binding["protocol"] != DEFAULT_PROTOCOL:
        raise DiagnosticStopError("source_binding_mismatch", "protocol mismatch vs frozen DEFAULT_PROTOCOL")
    if binding["objects"] != build_fixed_catalog():
        raise DiagnosticStopError("source_binding_mismatch", "objects catalog mismatch vs fixed catalog")

    return binding


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def _render_report_md(
    *,
    binding: dict[str, Any],
    binding_sha: str,
    diag: dict[str, Any],
    resource_usage: dict[str, Any],
) -> str:
    s = diag["summary"]
    f = diag["fit"]
    b = diag["bootstrap"]
    cov = s["coverage_counts"]

    if b["status"] != "completed" or int(b["replications_executed"]) == 0:
        ci_desc = f"区间未运行（`[ null, null ]`，原因：`{b['reason']}`）"
    elif int(b["valid_count"]) == 0:
        ci_desc = "无有效重复（`V = 0`，2.5%/97.5% 分位区间为 `[ null, null ]`）"
    elif int(b["valid_count"]) < int(b["replications_executed"]):
        ci_desc = (
            f"有效重复条件下的 2.5%/97.5% 分位描述（仅基于有效重复 `V = {b['valid_count']} < B = {b['replications_executed']}`，"
            f"存在退化抽样，不可作为完整名义 95% 区间）：`[ {b['ci_2_5_bps']}, {b['ci_97_5_bps']} ]` bps"
        )
    else:
        ci_desc = (
            f"名义 95% 区间（2.5%/97.5% 分位，`V = B = {b['valid_count']}`，无退化抽样）："
            f"`[ {b['ci_2_5_bps']}, {b['ci_97_5_bps']} ]` bps"
        )

    return (
        "# 普通永续已结算资金费与后续相对价格收益：有界条件关联诊断报告\n\n"
        f"- **运行目录 (`RUN_ROOT`)**：`{binding['run_root']}`\n"
        f"- **操作 (`operation`)**：`{binding['operation']}`\n"
        f"- **Binding SHA-256**：`{binding_sha}`\n"
        f"- **Design SHA-256**：`{binding['design']['sha256']}`\n"
        f"- **Plan SHA-256**：`{binding['plan']['sha256']}`\n"
        f"- **声明上限**：`{s['claim_level']}`\n"
        f"- **观测标签 (`observation_label`)**：`{s['observation_label']}`\n"
        f"- **现象状态 (`phenomenon_status`)**：`{s['phenomenon_status']}`\n"
        f"- **诊断状态 (`diagnostic_status`)**：`{s['diagnostic_status']}`\n"
        f"- **资源分流 (`resource_decision`)**：`{s['resource_decision']}`\n"
        f"- **Alpha 研究状态 (`alpha_research_status`)**：`{s['alpha_research_status']}`\n"
        f"- **执行可行性 (`execution_feasibility`)**：`{s['execution_feasibility']}`\n\n"
        "## 1. 样本守恒与覆盖\n\n"
        f"- 预定日历：`{cov['scheduled_dates']}` 日 / `{cov['scheduled_calendar_weeks']}` 自然周 / `{cov['total_rows']}` 行\n"
        f"- 主共同日期：`{cov['common_dates_count']}` 日（`{cov['main_eligible_rows']}` 行），非空自然周 `K = {cov['non_empty_weeks_count']}`\n"
        f"- 路径有效集：`{s['path_counts']['valid_rows']}` / `{s['path_counts']['main_rows']}`（缺口 `{s['path_counts']['gap_rows']}`）\n"
        f"- 现金流有效集：`{s['cashflow_counts']['valid_rows']}` / `{s['cashflow_counts']['main_rows']}`（缺口 `{s['cashflow_counts']['gap_rows']}`）\n\n"
        "## 2. 主回归与周簇 Bootstrap 摘要\n\n"
        f"- 主模型可估计：`{f['estimable']}`（原因：`{f['not_estimable_reason']}`）\n"
        f"- `beta_F`：`{f['beta_F']}` bps（M0 秩 `{f['m0']['rank']}`，M1 秩 `{f['m1']['rank']}`）\n"
        f"- 残差化 `F` IQR：`{f['f_resid_iqr']}`，条件幅度（`IQR × beta_F`）：`{f['conditional_iqr_effect_bps']}` bps\n"
        f"- Bootstrap 状态：`{b['status']}`，执行 `{b['replications_executed']}` 次，有效 `V = {b['valid_count']}`，退化 `{b['degenerate_count']}`，{ci_desc}\n"
        f"- 全部辅助稳定性（两半 + 留一币 + 留一周）可估计：`{s['all_auxiliary_estimable']}`，全负：`{s['all_auxiliary_negative']}`\n\n"
        "## 3. 成本、权限与资源消耗\n\n"
        f"- 未测成本（均未填零）：`{', '.join(s['unmeasured_costs'])}`\n"
        f"- HTTP 尝试：`{resource_usage['attempts_used']}` / `{HTTP_MAX_ATTEMPTS}`；K 线 ZIP：`{resource_usage['kline_zips_used']}` / `{HTTP_MAX_KLINE_ZIPS}`；"
        f"目录列表：`{resource_usage['dir_listings_used']}` / `{HTTP_MAX_DIR_LISTINGS}`；实读响应体：`{resource_usage['total_bytes_read']}` B；"
        f"累计解压实读：`{resource_usage['total_unzipped_bytes_read']}` B\n"
        "- 所有交易/执行/提交/部署/runtime/Producer 权限标志均为 `false`；`RISK_LIVE_TRADING_ENABLED = False`。\n"
    )


def execute_bound_run(
    *,
    binding_path: Path,
    binding_sha: str,
    approval_path: Path,
    transport: Any = None,
    clock: Any = None,
    sleeper: Any = None,
) -> int:
    """Execute one bound diagnostic run with pre-read & pre-publish invariance checks."""
    probe_mod = load_verified_preflight_probe()
    run_root: Path | None = None
    start_utc = _utc_now()

    try:
        binding = _verify_binding_semantics(binding_path, binding_sha)
        verify_no_symlink_ancestors(approval_path)
        if not approval_path.is_file():
            raise DiagnosticStopError("input_path_violation", f"approval file missing: {approval_path}")
        approval_bytes = approval_path.read_bytes()
        if not approval_bytes.strip():
            raise DiagnosticStopError("input_path_violation", "approval verbatim file is empty")

        run_root = validate_run_root_path(binding["run_root"], must_not_exist=True)
        run_root.mkdir(parents=True, exist_ok=False)
        (run_root / "logs").mkdir(parents=True, exist_ok=True)
        (run_root / "approval_verbatim.txt").write_bytes(approval_bytes)
        (run_root / "source_binding.json").write_bytes(binding_path.read_bytes())

        catalog = binding["objects"]
        client = create_funding_http_client(
            run_root / "logs" / "http_ledger.jsonl",
            catalog,
            transport=transport,
            clock=clock,
            sleeper=sleeper,
        )

        saved_raw_hashes: dict[str, str] = {}

        # 1) Metadata snapshots & 6-symbol identity verification
        meta_manifest: list[dict[str, Any]] = []
        meta_bytes_by_id: dict[str, bytes] = {}
        for m in catalog["metadata"]:
            res = client.fetch(m["url"], method="GET", category="metadata", follow_redirects=False)
            if res.status != 200:
                raise DiagnosticStopError(
                    "metadata_fetch_failed", f"{m['object_id']} returned HTTP {res.status}"
                )
            dest = run_root / m["relpath"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(res.body)
            saved_raw_hashes[m["relpath"]] = str(res.sha256)
            meta_bytes_by_id[m["object_id"]] = res.body
            meta_manifest.append(
                {
                    "object_id": m["object_id"],
                    "url": m["url"],
                    "relpath": m["relpath"],
                    "status": res.status,
                    "bytes_read": res.bytes_read,
                    "sha256": res.sha256,
                    "fetched_utc": res.fetched_utc,
                }
            )

        metadata_check = validate_exchange_and_funding_metadata(
            meta_bytes_by_id["fapi_exchangeInfo"],
            meta_bytes_by_id["fapi_fundingInfo"],
            symbols=tuple(binding["protocol"]["symbols"]),
        )

        # 2) Fixed 84 kline CHECKSUM + ZIP objects
        kline_manifest: list[dict[str, Any]] = []
        kline_archives_by_sym: dict[str, list[tuple[dict[str, Any], list[dict[str, Any]]]]] = {
            sym: [] for sym in binding["protocol"]["symbols"]
        }
        for k_obj in catalog["klines"]:
            cs_res = client.fetch(
                k_obj["checksum_url"], method="GET", category="kline_checksum", follow_redirects=False
            )
            zip_res = client.fetch(
                k_obj["zip_url"], method="GET", category="kline_zip", follow_redirects=False
            )

            entry: dict[str, Any] = {
                "object_id": k_obj["object_id"],
                "symbol": k_obj["symbol"],
                "period": k_obj["period"],
                "granularity": k_obj["granularity"],
                "archive_start_ms": k_obj["archive_start_ms"],
                "archive_end_ms": k_obj["archive_end_ms"],
                "checksum_url": k_obj["checksum_url"],
                "checksum_status": cs_res.status,
                "checksum_fetched_utc": cs_res.fetched_utc,
                "checksum_sha256": cs_res.sha256 if cs_res.status == 200 else None,
                "zip_url": k_obj["zip_url"],
                "zip_status": zip_res.status,
                "zip_fetched_utc": zip_res.fetched_utc,
                "zip_sha256": zip_res.sha256 if zip_res.status == 200 else None,
                "zip_bytes": zip_res.bytes_read,
            }

            if zip_res.status == 404:
                entry["state"] = "object_not_found_404"
                kline_manifest.append(entry)
                continue
            if zip_res.status != 200:
                raise DiagnosticStopError(
                    "kline_fetch_failed", f"{k_obj['object_id']} ZIP returned HTTP {zip_res.status}"
                )
            if cs_res.status != 200:
                raise DiagnosticStopError(
                    "checksum_missing_for_zip",
                    f"{k_obj['object_id']} ZIP=200 but CHECKSUM returned HTTP {cs_res.status}",
                )

            cs_path = run_root / k_obj["checksum_relpath"]
            zip_path = run_root / k_obj["zip_relpath"]
            cs_path.parent.mkdir(parents=True, exist_ok=True)
            cs_path.write_bytes(cs_res.body)
            zip_path.write_bytes(zip_res.body)
            saved_raw_hashes[k_obj["checksum_relpath"]] = str(cs_res.sha256)
            saved_raw_hashes[k_obj["zip_relpath"]] = str(zip_res.sha256)

            verify_no_symlink_ancestors(zip_path)
            if sha256_file(zip_path) != zip_res.sha256:
                raise DiagnosticStopError("checksum_mismatch", f"saved ZIP mutated before decode: {zip_path}")

            inspect_res, decoded_rows = decode_verified_kline_zip(
                client,
                zip_path,
                checksum_text=cs_res.body.decode("utf-8", errors="replace"),
                archive_obj=k_obj,
            )
            entry["state"] = "verified_and_decoded"
            entry["row_count"] = len(decoded_rows)
            entry["inspect_summary"] = inspect_res
            kline_manifest.append(entry)
            kline_archives_by_sym[k_obj["symbol"]].append((k_obj, decoded_rows))

        klines_merged: dict[str, list[dict[str, Any]]] = {}
        for sym in binding["protocol"]["symbols"]:
            klines_merged[sym] = merge_kline_archives(sym, kline_archives_by_sym[sym])

        # 3) Fixed 84 funding windows
        funding_manifest: list[dict[str, Any]] = []
        funding_windows_by_sym: dict[str, list[tuple[dict[str, Any], list[dict[str, Any]]]]] = {
            sym: [] for sym in binding["protocol"]["symbols"]
        }
        for fw in catalog["funding_windows"]:
            pages_meta, merged_win_rows, win_status = fetch_funding_window(
                client, fw, raw_dir=run_root
            )
            for pm in pages_meta:
                if pm["saved_relpath"] is not None:
                    saved_raw_hashes[pm["saved_relpath"]] = str(pm["sha256"])
            funding_manifest.append({"status": win_status, "pages": pages_meta})
            funding_windows_by_sym[fw["symbol"]].append((fw, merged_win_rows))

        funding_merged: dict[str, list[dict[str, Any]]] = {}
        for sym in binding["protocol"]["symbols"]:
            funding_merged[sym] = merge_funding_windows(sym, funding_windows_by_sym[sym])

        # 4) Panel & diagnostic computation
        panel = build_daily_panel(
            klines_merged,
            funding_merged,
            protocol=binding["protocol"],
            coverage={"funding_coverage_gaps": {}},
        )
        diag = summarize_diagnostic(panel, protocol=binding["protocol"])

        # 5) Pre-publication re-verification (detects post-read directory swap, raw/code/config tamper)
        verify_no_symlink_ancestors(run_root)
        verify_no_symlink_ancestors(approval_path)
        _verify_binding_semantics(binding_path, binding_sha)
        for rel, expected_sha in saved_raw_hashes.items():
            fp = run_root / rel
            verify_no_symlink_ancestors(fp)
            if not fp.is_file() or sha256_file(fp) != expected_sha:
                raise DiagnosticStopError(
                    "pre_publish_invariance_violation",
                    f"saved raw artifact altered before publish: {rel}",
                )

        # 6) Publish all Plan §7.1 artifacts
        resource_usage = {
            "start_utc": start_utc,
            "completed_utc": _utc_now(),
            "attempts_used": client.attempts_used,
            "max_attempts": client.max_attempts,
            "kline_zips_used": client.kline_zips_used,
            "max_kline_zips": client.max_kline_zips,
            "dir_listings_used": client.dir_listings_used,
            "max_dir_listings": client.max_dir_listings,
            "total_bytes_read": client.total_bytes_read,
            "max_total_bytes": client.max_total_bytes,
            "total_unzipped_bytes_read": client.total_unzipped_bytes_read,
            "max_unzipped_bytes": client.max_unzipped_bytes,
            "failed_attempts": client.failed_attempts,
            "network_halted_reason": client.network_halted_reason,
        }

        _write_json(
            run_root / "source_manifest.json",
            {
                "metadata": meta_manifest,
                "metadata_identity_check": metadata_check,
                "klines": kline_manifest,
                "funding": funding_manifest,
            },
        )
        _write_json(
            run_root / "coverage.json",
            {
                "common_dates": panel["common_dates"],
                "non_empty_weeks": panel["non_empty_weeks"],
                "path_counts": panel["path_counts"],
                "cashflow_counts": panel["cashflow_counts"],
                "coverage_counts": panel["coverage_counts"],
            },
        )
        (run_root / "panel.jsonl").write_text(
            serialize_panel_jsonl(panel["rows"]), encoding="utf-8"
        )
        _write_json(
            run_root / "exposure.json",
            {
                "cohort_classification": "convenience_cohort / selection_exposed",
                "blind_validation_period_available": False,
                "prior_exposures_disclosed": [
                    "2026-05 Extreme Funding (DOGE/XRP historical rates)",
                    "2026-06 Stage 1.4B-Lite (5 coins, 6 days)",
                    "2026-11 Launch OI/Basis (2025-10..2026-09, PREDICT 2026-10-25, CT 2026-10-01)",
                    "2026-11 Stage 1.3 5-coin spot (BTC/ETH/SOL/XRP/DOGE 2026-06-15..2026-11-23)",
                    "2026-11-28 Data Readiness Preflight (BTCUSDT 2025-11 & 2026-10 technical probe)",
                    "Other historical windows: exposure_unknown",
                ],
                "complete_case_selection_bias_disclosed": True,
            },
        )
        _write_json(run_root / "fit.json", diag["fit"])
        _write_json(run_root / "bootstrap.json", diag["bootstrap"])
        _write_json(run_root / "stability.json", diag["stability"])
        _write_json(
            run_root / "summary.json",
            {
                **diag["summary"],
                "distributions": diag["distributions"],
                "binding_sha256": binding_sha,
            },
        )
        _write_json(run_root / "resource_usage.json", resource_usage)
        (run_root / "report_CN.md").write_text(
            _render_report_md(
                binding=binding,
                binding_sha=binding_sha,
                diag=diag,
                resource_usage=resource_usage,
            ),
            encoding="utf-8",
        )

        # Generate SHA256SUMS across all published files in run_root
        all_files = sorted(
            p.relative_to(run_root).as_posix()
            for p in run_root.rglob("*")
            if p.is_file() and p.name != "SHA256SUMS"
        )
        checksum_lines = [f"{sha256_file(run_root / rel)}  {rel}" for rel in all_files]
        (run_root / "SHA256SUMS").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

        print("EXECUTION_FINISHED")
        return 0
    except (DiagnosticStopError, probe_mod.BudgetStopError) as exc:
        reason = getattr(exc, "reason", "unknown_stop")
        detail = getattr(exc, "detail", str(exc))
        if run_root is not None and run_root.exists():
            try:
                _write_json(
                    run_root / "logs" / "stop_error.json",
                    {"utc": _utc_now(), "reason": reason, "detail": detail},
                )
            except OSError:
                pass
        print(f"STOP={reason}: {detail}", file=sys.stderr)
        return 2


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_perpetual_funding_conditional_price_diagnostic",
        description="Controlled prepare/run CLI for perpetual funding conditional price diagnostic.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_prep = sub.add_parser("prepare", help="Generate offline source_binding.json")
    p_prep.add_argument("--plan-sha", required=True)
    p_prep.add_argument("--run-root", required=True)
    p_prep.add_argument("--output", required=True)

    p_run = sub.add_parser("run", help="Execute one bound diagnostic run")
    p_run.add_argument("--source-binding", required=True)
    p_run.add_argument("--binding-sha", required=True)
    p_run.add_argument("--approval", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    probe_mod = load_verified_preflight_probe()
    try:
        if args.command == "prepare":
            out = prepare_source_binding(
                plan_sha=args.plan_sha,
                run_root_str=args.run_root,
                output_str=args.output,
            )
            print(f"SOURCE_BINDING_WRITTEN={out}")
            return 0
        if args.command == "run":
            return execute_bound_run(
                binding_path=Path(args.source_binding),
                binding_sha=args.binding_sha,
                approval_path=Path(args.approval),
            )
    except (DiagnosticStopError, probe_mod.BudgetStopError) as exc:
        reason = getattr(exc, "reason", "unknown_stop")
        detail = getattr(exc, "detail", str(exc))
        print(f"STOP={reason}: {detail}", file=sys.stderr)
        return 2
    raise DiagnosticStopError("invalid_command", f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

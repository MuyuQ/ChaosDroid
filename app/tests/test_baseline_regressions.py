"""基线缺陷回归防护：包级导入扫描与关键符号存在性（R1/R7/R13 类损伤的永久哨兵）。

历史背景：清理导入的 PR（657a955）曾致 31 个模块导入失败（服务无法启动），
且隔离端点调用了不存在的方法。本文件以两条廉价断言把这类损伤挡在 CI 里。
"""

import importlib
import pkgutil

import pytest


def test_package_imports_cleanly():
    """app 包及其全部子模块必须可导入（R1 类损伤的永久哨兵）。"""
    import app

    failures = []
    for modinfo in pkgutil.iter_modules(app.__path__, prefix="app."):
        try:
            importlib.import_module(modinfo.name)
        except Exception as exc:  # noqa: BLE001 - 任何导入失败都要上报
            failures.append(f"{modinfo.name}: {type(exc).__name__}: {exc}")
    assert failures == [], f"以下模块导入失败：{failures}"


def test_quarantine_service_has_check_and_quarantine():
    """check_and_quarantine 属于 QuarantineService（R7 误引的哨兵）。"""
    from app.scheduling import DeviceSyncService, QuarantineService

    assert hasattr(QuarantineService, "check_and_quarantine")
    # 反向哨兵：DeviceSyncService 不得再有同名误导方法（当前就没有）
    assert not hasattr(DeviceSyncService, "check_and_quarantine")


def test_worker_module_uses_async_session_context():
    """worker CLI 必须以 async with 消费异步会话（R5 的哨兵）。"""
    from pathlib import Path

    source = Path(__file__).parent.parent.joinpath("cli/worker.py").read_text(
        encoding="utf-8"
    )
    # _run_once 内不得出现同步 with 消费 get_session_context
    body = source[source.index("async def _run_once"):]
    assert "with get_session_context()" not in body.split("async def _run_loop")[0]

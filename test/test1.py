"""Mini test runner for IsYatirim client with reporting."""

import asyncio
import pandas as pd
from datetime import date
from pathlib import Path
from typing import List
import traceback
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
import pandas as pd
from src.client.session import IsYatirimSession
from src.client.api import DataApiClient
from src.core.downloader import HistoricalDownloader
from src.core.validator import DataValidator
from src.core.storage import DataStorage


CONFIG = {
    "api": {
        "base_url": "https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/",
        "bootstrap_url": "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/Tarihsel-Fiyat-Bilgileri.aspx",
        "timeout": 10.0,
        "rate_limit_delay": 1.0,
    },
    "storage": {"output_dir": "tests/tmp_mini_runner", "format": "parquet"},
}


class TestResult:
    def __init__(self, name: str, success: bool, error: str = ""):
        self.name = name
        self.success = success
        self.error = error


async def run_async_test(func, *args, **kwargs):
    try:
        await func(*args, **kwargs)
        return TestResult(func.__name__, True)
    except Exception as e:
        return TestResult(func.__name__, False, traceback.format_exc())


def run_sync_test(func, *args, **kwargs):
    try:
        func(*args, **kwargs)
        return TestResult(func.__name__, True)
    except Exception as e:
        return TestResult(func.__name__, False, traceback.format_exc())


# ----------------- TESTS -------------------


async def test_api_client():
    async with IsYatirimSession(CONFIG) as session:
        assert session._is_bootstrapped is True

        client = DataApiClient(session)
        response = await client.get_historical("THYAO", "01-04-2024", "01-04-2024")
        assert response.ok is True
        assert len(response.value) > 0
        assert response.value[0].HGDG_KAPANIS > 0

        try:
            await client.get_historical("INVALID", "01-01-2024", "01-01-2024")
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid ticker test failed")


async def test_downloader(api_client=None):
    downloader = HistoricalDownloader(api_client, chunk_days=30)
    chunks = downloader._date_chunks(date(2024, 1, 1), date(2024, 2, 1))
    assert len(chunks) == 2

    if api_client:
        df = await downloader.download_ticker(
            "THYAO", date(2024, 4, 1), date(2024, 4, 1)
        )
        assert not df.empty
        assert "close" in df.columns


def test_validator():
    df = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=5),
            "open": [100, 101, 102, 103, 104],
            "high": [105, 106, 107, 108, 109],
            "low": [99, 100, 101, 102, 103],
            "close": [102, 103, 104, 105, 106],
            "volume": [1000, 1100, 1200, 1300, 1400],
        }
    )
    result = DataValidator.validate_ohlcv(df, "2024-01-01", "2024-01-05")
    assert result["valid"] is True

    df_invalid = pd.DataFrame(
        {
            "date": [pd.Timestamp("2024-01-01")],
            "open": [-1],
            "high": [100],
            "low": [50],
            "close": [90],
            "volume": [1000],
        }
    )
    result = DataValidator.validate_ohlcv(df_invalid, "2024-01-01", "2024-01-01")
    assert result["valid"] is False


def test_storage():
    tmp_dir = Path(CONFIG["storage"]["output_dir"])
    tmp_dir.mkdir(parents=True, exist_ok=True)
    storage = DataStorage(str(tmp_dir), "parquet")

    df = pd.DataFrame(
        {"date": pd.date_range("2024-01-01", periods=3), "close": [100, 101, 102]}
    )
    path = storage.save_ticker(df, "TEST")
    assert path.exists()
    df_read = pd.read_parquet(path)
    pd.testing.assert_frame_equal(df[["date", "close"]], df_read)


# ----------------- RUNNER -------------------


async def main():
    results: List[TestResult] = []

    # Run async API tests
    results.append(await run_async_test(test_api_client))

    # Downloader needs a client session
    async with IsYatirimSession(CONFIG) as session:
        client = DataApiClient(session)
        results.append(await run_async_test(test_downloader, api_client=client))

    # Run sync tests
    for func in [test_validator, test_storage]:
        results.append(run_sync_test(func))

    # Print report
    print("\n======= TEST REPORT =======")
    for r in results:
        status = "PASS" if r.success else "FAIL"
        print(f"{r.name}: {status}")
        if not r.success:
            print(r.error)
    print("============================\n")

    # Save report to file
    report_file = Path("tests/test_report.txt")
    with report_file.open("w") as f:
        for r in results:
            status = "PASS" if r.success else "FAIL"
            f.write(f"{r.name}: {status}\n")
            if not r.success:
                f.write(r.error + "\n")
    print(f"Report saved to {report_file}")


if __name__ == "__main__":
    asyncio.run(main())

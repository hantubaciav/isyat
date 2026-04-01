"""Manual unit tests for IsYatirim client without pytest."""

import asyncio
import pandas as pd
from datetime import date
from pathlib import Path
from typing import Optional, List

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
    "storage": {"output_dir": "tests/tmp_manual", "format": "parquet"},
}


async def test_api_client():
    async with IsYatirimSession(CONFIG) as session:
        # Bootstrap test
        assert session._is_bootstrapped is True
        print("Bootstrap test passed")

        client = DataApiClient(session)

        # Tekil hisse testi
        response = await client.get_historical("THYAO", "01-04-2024", "01-04-2024")
        assert response.ok is True
        assert len(response.value) > 0
        assert response.value[0].HGDG_KAPANIS > 0
        print("Single ticker historical data test passed")

        # Hatalı ticker testi
        try:
            await client.get_historical("INVALID", "01-01-2024", "01-01-2024")
        except ValueError:
            print("Invalid ticker test passed")
        else:
            raise AssertionError("Invalid ticker test failed")


async def test_downloader(api_client=None):
    downloader = HistoricalDownloader(api_client, chunk_days=30)
    chunks = downloader._date_chunks(date(2024, 1, 1), date(2024, 2, 1))
    assert len(chunks) == 2
    print("Date chunking test passed")

    if api_client:
        df = await downloader.download_ticker("THYAO", date(2024, 4, 1), date(2024, 4, 1))
        assert not df.empty
        assert "close" in df.columns
        assert len(df) > 0
        print("Full ticker download test passed")


def test_validator():
    # Valid OHLCV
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
    print("Validator valid OHLCV test passed")

    # Invalid OHLCV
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
    print("Validator invalid OHLCV test passed")


def test_storage():
    tmp_dir = Path(CONFIG["storage"]["output_dir"])
    tmp_dir.mkdir(parents=True, exist_ok=True)
    storage = DataStorage(str(tmp_dir), "parquet")

    df = pd.DataFrame({"date": pd.date_range("2024-01-01", periods=3), "close": [100, 101, 102]})
    path = storage.save_ticker(df, "TEST")
    assert path.exists()
    df_read = pd.read_parquet(path)
    pd.testing.assert_frame_equal(df[["date", "close"]], df_read)
    print("Storage parquet roundtrip test passed")


async def main():
    # Run API tests
    await test_api_client()
    
    # For downloader, we need a client
    async with IsYatirimSession(CONFIG) as session:
        client = DataApiClient(session)
        await test_downloader(api_client=client)
    
    # Run synchronous tests
    test_validator()
    test_storage()


if __name__ == "__main__":
    asyncio.run(main())
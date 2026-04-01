"""Production orchestrator."""
import asyncio
import yaml
import structlog
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
from datetime import date

from .client.session import IsYatirimSession
from .client.api import DataApiClient
from .core.downloader import HistoricalDownloader
from .core.validator import DataValidator
from .core.storage import DataStorage

std_config = """
api:
  base_url: "https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/"
  bootstrap_url: "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/Tarihsel-Fiyat-Bilgileri.aspx"
  max_retries: 5
  backoff_factor: 2.0
  timeout: 30.0
  chunk_days: 730
  rate_limit_delay: 0.5

storage:
  output_dir: "data/raw"
  format: "parquet"

system:
  max_workers: 4
  resume_enabled: true
"""

async def main():
    parser = argparse.ArgumentParser(description="BIST Historical Data Collector")
    parser.add_argument("--tickers-file", help="File with tickers (one per line)")
    parser.add_argument("--start", default="2000-01-01", help="Start date YYYY-MM-DD")
    parser.add_argument("--end", default=date.today().strftime("%Y-%m-%d"))
    parser.add_argument("--output", default="data/raw")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--config", default="config/settings.yaml")
    parser.add_argument("--resume", action="store_true")
    
    args = parser.parse_args()
    
    # Load config
    config_path = Path(args.config)
    if config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f)
    else:
        config = yaml.safe_load(std_config)
        config['storage']['output_dir'] = args.output
    
    # Initialize components
    async with IsYatirimSession(config) as session:
        client = DataApiClient(session)
        downloader = HistoricalDownloader(client)
        storage = DataStorage(config['storage']['output_dir'])
        validator = DataValidator()
        
        # Load tickers
        if args.tickers_file:
            with open(args.tickers_file) as f:
                tickers = [line.strip().upper() for line in f if line.strip()]
        else:
            tickers = ["THYAO", "ASELS"]  # Default test set
        
        start_date = date.fromisoformat(args.start)
        end_date = date.fromisoformat(args.end)
        
        # Process tickers
        for ticker in tickers:
            resume_date = None
            if args.resume or config['system']['resume_enabled']:
                resume_date = storage.get_resume_date(ticker)
                if resume_date:
                    resume_date = date.fromisoformat(resume_date)
            
            try:
                df = await downloader.download_ticker(ticker, start_date, end_date, resume_date)
                validation = validator.validate_ohlcv(df, args.start, args.end)
                
                if validation["valid"]:
                    storage.save_ticker(df, ticker)
                else:
                    logger.error("Validation failed - skipping save", ticker=ticker)
                    
            except Exception as e:
                logger.error("Ticker failed", ticker=ticker, error=str(e))

if __name__ == "__main__":
    asyncio.run(main())
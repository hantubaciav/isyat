"""Chunked historical downloader with resume capability."""
import asyncio
from datetime import date, timedelta
from typing import List, Tuple, Optional
import pandas as pd
from pathlib import Path

from ..client.api import DataApiClient
from ..client.models import OhlcvRecord
import structlog

logger = structlog.get_logger()

class HistoricalDownloader:
    """Production chunked downloader."""
    
    def __init__(self, client: DataApiClient, chunk_days: int = 730):
        self.client = client
        self.chunk_days = chunk_days
        
    def _date_chunks(self, start_date: date, end_date: date) -> List[Tuple[str, str]]:
        """Generate non-overlapping date chunks."""
        chunks = []
        current = start_date
        
        while current <= end_date:
            chunk_end = min(current + timedelta(days=self.chunk_days - 1), end_date)
            chunks.append((
                current.strftime('%d-%m-%Y'),
                chunk_end.strftime('%d-%m-%Y')
            ))
            current = chunk_end + timedelta(days=1)
        
        return chunks
    
    async def download_ticker(self, ticker: str, start_date: date, end_date: date, 
                            resume_date: Optional[date] = None) -> pd.DataFrame:
        """Download complete ticker history with resume."""
        chunks = self._date_chunks(start_date, end_date)
        
        all_records = []
        for i, (chunk_start, chunk_end) in enumerate(chunks):
            if resume_date and date.fromisoformat(chunk_start) < resume_date:
                logger.info("Skipping chunk (resume)", ticker=ticker, chunk=f"{chunk_start}→{chunk_end}")
                continue
                
            try:
                response = await self.client.get_historical(ticker, chunk_start, chunk_end)
                all_records.extend(response.value)
                logger.info("Chunk complete", ticker=ticker, chunk=i+1, records=len(response.value))
                
            except Exception as e:
                logger.error("Chunk failed", ticker=ticker, chunk=f"{chunk_start}→{chunk_end}", error=str(e))
                raise
        
        # Normalize to DataFrame
        df = pd.DataFrame([r.model_dump() for r in all_records])
        df['date'] = pd.to_datetime(df['HGDG_TARIH'])
        df = df.rename(columns={
            'HGDG_AOF': 'open',
            'HGDG_MIN': 'low',
            'HGDG_MAX': 'high', 
            'HGDG_KAPANIS': 'close',
            'HGDG_HACIM': 'volume'
        })
        
        return df[['date', 'open', 'high', 'low', 'close', 'volume']].drop_duplicates()
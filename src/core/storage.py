"""Production storage layer."""
import pandas as pd
from pathlib import Path
from typing import Literal
import pyarrow.parquet as pq
import structlog
from typing import Optional
logger = structlog.get_logger()

class DataStorage:
    """Multi-format storage with partitioning."""
    
    def __init__(self, output_dir: str, format: Literal["parquet", "csv"] = "parquet"):
        self.output_dir = Path(output_dir)
        self.format = format
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_ticker(self, df: pd.DataFrame, ticker: str) -> Path:
        """Save single ticker dataset."""
        df.name = ticker
        filepath = self.output_dir / f"{ticker}.{self.format}"
        
        if self.format == "parquet":
            table = pa.Table.from_pandas(df)
            pq.write_table(table, filepath)
        else:  # csv
            df.to_csv(filepath, index=False)
        
        logger.info("Data saved", ticker=ticker, path=filepath, records=len(df))
        return filepath
    
    def get_resume_date(self, ticker: str) -> Optional[str]:
        """Detect last downloaded date for resume."""
        filepath = self.output_dir / f"{ticker}.parquet"
        if filepath.exists():
            df = pd.read_parquet(filepath)
            return df['date'].max().strftime('%Y-%m-%d')
        return None
"""Data integrity validation."""
import pandas as pd
from typing import Optional
import structlog

logger = structlog.get_logger()

class DataValidator:
    """Production data quality checks."""
    
    @staticmethod
    def validate_ohlcv(df: pd.DataFrame, expected_start: str, expected_end: str) -> dict:
        """Comprehensive OHLCV validation."""
        issues = []
        
        # Basic checks
        if df.empty:
            return {"valid": False, "issues": ["Empty dataset"]}
        
        # Chronological order
        if not df['date'].is_monotonic_increasing:
            issues.append("Non-chronological dates")
        
        # No duplicates
        if df['date'].duplicated().any():
            issues.append(f"{df['date'].duplicated().sum()} duplicate dates")
        
        # Price logic
        invalid_prices = df[(df['open'] <= 0) | (df['high'] <= 0) | 
                           (df['low'] <= 0) | (df['close'] <= 0)]
        if not invalid_prices.empty:
            issues.append(f"{len(invalid_prices)} invalid prices")
        
        # High >= Low
        invalid_hl = df[df['high'] < df['low']]
        if not invalid_hl.empty:
            issues.append(f"{len(invalid_hl)} high<low violations")
        
        result = {
            "valid": len(issues) == 0,
            "issues": issues,
            "records": len(df),
            "date_range": f"{df['date'].min()} → {df['date'].max()}",
            "trading_days": len(df)
        }
        
        if not result["valid"]:
            logger.warning("Validation failed", ticker=df.name if hasattr(df, 'name') else "unknown", **result)
        else:
            logger.info("Validation passed", **result)
            
        return result
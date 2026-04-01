"""API client with retry logic."""
import asyncio
from typing import List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import aiohttp
from asyncio_throttle import Throttler
from .session import IsYatirimSession
from .models import ApiResponse
import structlog

logger = structlog.get_logger()

class DataApiClient:
    """Fault-tolerant API client."""
    
    def __init__(self, session: IsYatirimSession):
        self.session = session
        self.throttler = Throttler(self.session.config['api']['rate_limit_delay'])
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError))
    )
    async def get_historical(self, ticker: str, start: str, end: str) -> ApiResponse:
        """Fetch single date range with retries."""
        async with self.throttler:
            url = f"{self.session.config['api']['base_url']}HisseTekil"
            
            params = {
                'hisse': ticker.upper(),
                'startdate': start,  # DD-MM-YYYY
                'enddate': end       # DD-MM-YYYY
            }
            
            async with self.session.session.get(url, params=params) as resp:
                content = await resp.text()
                
                if resp.status == 200:
                    data = ApiResponse.model_validate_json(content)
                    if data.ok and data.value:
                        logger.info("Data fetched", ticker=ticker, records=len(data.value))
                        return data
                    else:
                        raise ValueError(f"API error: {data.errorDescription}")
                else:
                    logger.warning("API failed", status=resp.status, ticker=ticker)
                    raise aiohttp.ClientResponseError(resp.request_info, resp.history[-1] if resp.history else resp)
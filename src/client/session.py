"""Session management with SharePoint bootstrap."""
import aiohttp
import asyncio
from typing import AsyncGenerator, Dict, Any
from urllib.parse import urljoin
import structlog

from .models import ApiResponse

logger = structlog.get_logger()

class IsYatirimSession:
    """Production-grade session manager."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.session: aiohttp.ClientSession | None = None
        self._is_bootstrapped = False
        
    async def __aenter__(self) -> 'IsYatirimSession':
        connector = aiohttp.TCPConnector(
            limit=100,
            limit_per_host=20,
            ttl_dns_cache=300,
            use_dns_cache=True
        )
        timeout = aiohttp.ClientTimeout(
            total=self.config['api']['timeout'],
            connect=10
        )
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers=self._default_headers()
        )
        await self.bootstrap()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def _default_headers(self) -> Dict[str, str]:
        return {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            ),
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'tr-TR,tr;q=0.9,en;q=0.8',
            'Referer': self.config['api']['bootstrap_url'],
            'X-Requested-With': 'XMLHttpRequest',
            'Connection': 'keep-alive'
        }
    
    async def bootstrap(self) -> bool:
        """Establish SharePoint session cookies."""
        try:
            async with self.session.get(self.config['api']['bootstrap_url']) as resp:
                logger.info("Session bootstrap", status=resp.status)
                self._is_bootstrapped = resp.status == 200
                return self._is_bootstrapped
        except Exception as e:
            logger.error("Bootstrap failed", error=str(e))
            return False
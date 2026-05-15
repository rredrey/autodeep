"""
Base collector interface and utilities.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio


class BaseCollector(ABC):
    """Abstract base class for all data collectors."""
    
    def __init__(self, name: str):
        self.name = name
        self.is_running = False
        self._task: Optional[asyncio.Task] = None
    
    @abstractmethod
    async def fetch_new_tokens(self) -> List[Dict[str, Any]]:
        """Fetch new tokens from the source."""
        pass
    
    @abstractmethod
    async def fetch_token_data(self, token_address: str) -> Optional[Dict[str, Any]]:
        """Fetch detailed data for a specific token."""
        pass
    
    @abstractmethod
    async def fetch_token_snapshot(self, token_address: str) -> Optional[Dict[str, Any]]:
        """Fetch current snapshot of token metrics."""
        pass
    
    async def start(self):
        """Start the collector."""
        self.is_running = True
        return self
    
    async def stop(self):
        """Stop the collector."""
        self.is_running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        return self
    
    def normalize_token_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize raw token data to standard format."""
        return {
            "id": raw_data.get("address") or raw_data.get("token_address"),
            "name": raw_data.get("name", ""),
            "ticker": raw_data.get("symbol") or raw_data.get("ticker", ""),
            "created_at": self._parse_timestamp(raw_data.get("created_at")),
            "migrated_at": self._parse_timestamp(raw_data.get("migrated_at")),
            "dex_paid": raw_data.get("dex_paid", False),
            "socials": raw_data.get("socials"),
            "cashback": float(raw_data.get("cashback", 0)),
            "bonding_curve_percent": float(raw_data.get("bonding_curve_percent", 0)),
            "initial_liquidity": float(raw_data.get("initial_liquidity", 0)),
            "initial_market_cap": float(raw_data.get("initial_market_cap", 0)),
            "ath": float(raw_data.get("ath", 0)),
            "drop_from_ath": float(raw_data.get("drop_from_ath", 0)),
            "dex_tax": float(raw_data.get("dex_tax", 0)),
            "global_fees": float(raw_data.get("global_fees", 0)),
        }
    
    def normalize_snapshot_data(self, raw_data: Dict[str, Any], token_id: str) -> Dict[str, Any]:
        """Normalize raw snapshot data to standard format."""
        return {
            "token_id": token_id,
            "timestamp": datetime.utcnow(),
            "age_minutes": raw_data.get("age_minutes", 0),
            
            # Volume 1m
            "volume_1m": float(raw_data.get("volume_1m", 0)),
            "buy_volume_1m": float(raw_data.get("buy_volume_1m", 0)),
            "sell_volume_1m": float(raw_data.get("sell_volume_1m", 0)),
            "buy_bot_fee_1m": float(raw_data.get("buy_bot_fee_1m", 0)),
            "sell_bot_fee_1m": float(raw_data.get("sell_bot_fee_1m", 0)),
            "buys_1m": int(raw_data.get("buys_1m", 0)),
            "sells_1m": int(raw_data.get("sells_1m", 0)),
            "makers_1m": int(raw_data.get("makers_1m", 0)),
            
            # Volume 3m
            "volume_3m": float(raw_data.get("volume_3m", 0)),
            "buy_volume_3m": float(raw_data.get("buy_volume_3m", 0)),
            "sell_volume_3m": float(raw_data.get("sell_volume_3m", 0)),
            "buy_bot_fee_3m": float(raw_data.get("buy_bot_fee_3m", 0)),
            "sell_bot_fee_3m": float(raw_data.get("sell_bot_fee_3m", 0)),
            "buys_3m": int(raw_data.get("buys_3m", 0)),
            "sells_3m": int(raw_data.get("sells_3m", 0)),
            "makers_3m": int(raw_data.get("makers_3m", 0)),
            
            # Total
            "total_volume": float(raw_data.get("total_volume", 0)),
            "total_bot_fee": float(raw_data.get("total_bot_fee", 0)),
            "total_txs": int(raw_data.get("total_txs", 0)),
            "total_buys": int(raw_data.get("total_buys", 0)),
            "total_sells": int(raw_data.get("total_sells", 0)),
            
            # Holders
            "holders": int(raw_data.get("holders", 0)),
            "top_10_hold_percent": float(raw_data.get("top_10_hold_percent", 0)),
            "bot_traders": int(raw_data.get("bot_traders", 0)),
            "bot_traders_percent": float(raw_data.get("bot_traders_percent", 0)),
            "fresh_wallets": int(raw_data.get("fresh_wallets", 0)),
            "fresh_wallets_percent": float(raw_data.get("fresh_wallets_percent", 0)),
            "dev_hold_percent": float(raw_data.get("dev_hold_percent", 0)),
            "bundle_hold_percent": float(raw_data.get("bundle_hold_percent", 0)),
            "snipers_hold_percent": float(raw_data.get("snipers_hold_percent", 0)),
            
            # Current state
            "liquidity": float(raw_data.get("liquidity", 0)),
            "market_cap": float(raw_data.get("market_cap", 0)),
        }
    
    def _parse_timestamp(self, value) -> Optional[datetime]:
        """Parse timestamp from various formats."""
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value)
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value.replace('Z', '+00:00'))
            except ValueError:
                return datetime.fromtimestamp(float(value))
        return None

"""
Mock collector for development and testing.
Simulates token data without real API connections.
"""
import random
import string
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from src.collectors.base import BaseCollector


class MockCollector(BaseCollector):
    """Mock data collector for testing purposes."""
    
    def __init__(self):
        super().__init__("mock")
        self._tokens: Dict[str, Dict] = {}
        self._snapshots: Dict[str, List[Dict]] = {}
    
    def _generate_token_address(self) -> str:
        """Generate random Solana-like address."""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=44))
    
    def _generate_mock_token(self) -> Dict[str, Any]:
        """Generate mock token data."""
        address = self._generate_token_address()
        now = datetime.utcnow()
        
        # Random success type
        success_type = random.choices(
            ['moonshot', 'strong', 'medium', 'weak', 'rug'],
            weights=[5, 15, 30, 30, 20]
        )[0]
        
        # Base metrics based on success type
        multipliers = {
            'moonshot': (10, 50),
            'strong': (3, 10),
            'medium': (1.5, 3),
            'weak': (1.1, 1.5),
            'rug': (0.01, 0.5)
        }
        ath_mult_min, ath_mult_max = multipliers[success_type]
        ath_multiplier = random.uniform(ath_mult_min, ath_mult_max)
        
        initial_mc = random.uniform(20000, 150000)
        
        token = {
            "address": address,
            "name": f"Mock Coin {random.randint(1, 9999)}",
            "symbol": ''.join(random.choices(string.ascii_uppercase, k=random.randint(3, 6))),
            "created_at": now - timedelta(minutes=random.randint(0, 5)),
            "migrated_at": None if success_type == 'rug' else now - timedelta(minutes=random.randint(5, 60)),
            "dex_paid": random.choice([True, False]),
            "socials": {"twitter": "mock", "telegram": "mock"} if random.random() > 0.3 else None,
            "cashback": 0,
            "bonding_curve_percent": random.uniform(0, 100),
            "initial_liquidity": initial_mc * 0.3,
            "initial_market_cap": initial_mc,
            "ath": initial_mc * ath_multiplier,
            "drop_from_ath": random.uniform(0, 95) if success_type == 'rug' else random.uniform(0, 50),
            "dex_tax": 0,
            "global_fees": 0,
            "_success_type": success_type  # Internal marker
        }
        
        return token
    
    def _generate_mock_snapshot(self, token: Dict, age_minutes: int) -> Dict[str, Any]:
        """Generate mock snapshot data based on token type and age."""
        success_type = token.get("_success_type", "medium")
        initial_mc = token["initial_market_cap"]
        
        # Success types have different characteristics
        if success_type in ['moonshot', 'strong']:
            fresh_wallets_pct = random.uniform(15, 35)
            dev_hold = random.uniform(0, 3)
            snipers_hold = random.uniform(0, 10)
            makers = random.randint(40, 200)
            buy_sell_ratio = random.uniform(1.5, 3)
            volume_growth = random.uniform(1.5, 4)
        elif success_type == 'medium':
            fresh_wallets_pct = random.uniform(10, 25)
            dev_hold = random.uniform(0, 8)
            snipers_hold = random.uniform(5, 15)
            makers = random.randint(20, 80)
            buy_sell_ratio = random.uniform(1, 2)
            volume_growth = random.uniform(1, 2)
        elif success_type == 'weak':
            fresh_wallets_pct = random.uniform(5, 15)
            dev_hold = random.uniform(5, 15)
            snipers_hold = random.uniform(10, 25)
            makers = random.randint(10, 40)
            buy_sell_ratio = random.uniform(0.8, 1.5)
            volume_growth = random.uniform(0.5, 1.5)
        else:  # rug
            fresh_wallets_pct = random.uniform(0, 10)
            dev_hold = random.uniform(20, 50)
            snipers_hold = random.uniform(30, 60)
            makers = random.randint(5, 30)
            buy_sell_ratio = random.uniform(0.3, 1)
            volume_growth = random.uniform(0.1, 0.8)
        
        base_volume = initial_mc * random.uniform(0.5, 2)
        current_mc = initial_mc * random.uniform(0.5, 3) * (volume_growth ** (age_minutes / 30))
        
        buys = int(makers * random.uniform(1.5, 3))
        sells = int(buys / buy_sell_ratio)
        
        return {
            "age_minutes": age_minutes,
            "volume_1m": base_volume * random.uniform(0.8, 1.2) / 60,
            "buy_volume_1m": base_volume * random.uniform(0.5, 0.7) / 60,
            "sell_volume_1m": base_volume * random.uniform(0.3, 0.5) / 60,
            "buy_bot_fee_1m": 0,
            "sell_bot_fee_1m": 0,
            "buys_1m": max(1, int(buys / 60)),
            "sells_1m": max(1, int(sells / 60)),
            "makers_1m": max(1, int(makers / 60)),
            
            "volume_3m": base_volume * random.uniform(0.8, 1.2) / 20,
            "buy_volume_3m": base_volume * random.uniform(0.5, 0.7) / 20,
            "sell_volume_3m": base_volume * random.uniform(0.3, 0.5) / 20,
            "buy_bot_fee_3m": 0,
            "sell_bot_fee_3m": 0,
            "buys_3m": max(1, int(buys / 20)),
            "sells_3m": max(1, int(sells / 20)),
            "makers_3m": max(1, int(makers / 20)),
            
            "total_volume": base_volume * age_minutes / 30,
            "total_bot_fee": 0,
            "total_txs": buys + sells,
            "total_buys": buys,
            "total_sells": sells,
            
            "holders": int(makers * random.uniform(1.5, 2.5)),
            "top_10_hold_percent": random.uniform(20, 50),
            "bot_traders": int(makers * random.uniform(0.1, 0.3)),
            "bot_traders_percent": random.uniform(10, 30),
            "fresh_wallets": int(makers * fresh_wallets_pct / 100),
            "fresh_wallets_percent": fresh_wallets_pct,
            "dev_hold_percent": dev_hold,
            "bundle_hold_percent": random.uniform(0, 10),
            "snipers_hold_percent": snipers_hold,
            
            "liquidity": current_mc * 0.3,
            "market_cap": current_mc,
        }
    
    async def fetch_new_tokens(self) -> List[Dict[str, Any]]:
        """Fetch new tokens (simulated)."""
        # Generate 1-3 new tokens
        num_new = random.randint(1, 3)
        new_tokens = []
        
        for _ in range(num_new):
            token = self._generate_mock_token()
            self._tokens[token["address"]] = token
            self._snapshots[token["address"]] = []
            new_tokens.append(self.normalize_token_data(token))
        
        return new_tokens
    
    async def fetch_token_data(self, token_address: str) -> Optional[Dict[str, Any]]:
        """Fetch token data by address."""
        token = self._tokens.get(token_address)
        if token:
            return self.normalize_token_data(token)
        return None
    
    async def fetch_token_snapshot(self, token_address: str) -> Optional[Dict[str, Any]]:
        """Fetch current snapshot for token."""
        token = self._tokens.get(token_address)
        if not token:
            return None
        
        # Calculate age
        created = token["created_at"]
        age_minutes = int((datetime.utcnow() - created).total_seconds() / 60)
        
        snapshot = self._generate_mock_snapshot(token, age_minutes)
        snapshot["token_id"] = token_address
        snapshot["timestamp"] = datetime.utcnow()
        
        # Store snapshot
        self._snapshots[token_address].append(snapshot)
        
        return self.normalize_snapshot_data(snapshot, token_address)
    
    def get_all_tokens(self) -> List[Dict]:
        """Get all tracked tokens."""
        return list(self._tokens.values())
    
    def get_token_history(self, token_address: str) -> List[Dict]:
        """Get snapshot history for a token."""
        return self._snapshots.get(token_address, [])

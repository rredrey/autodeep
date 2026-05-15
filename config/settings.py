"""
Configuration settings for Solana Memecoin Analyzer.
"""
from pydantic_settings import BaseSettings
from typing import Optional, List
import os


class DatabaseSettings(BaseSettings):
    """Database configuration."""
    host: str = "localhost"
    port: int = 5432
    name: str = "memecoin_analyzer"
    user: str = "postgres"
    password: str = "postgres"
    
    @property
    def url(self) -> str:
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class CollectorSettings(BaseSettings):
    """Data collector configuration."""
    # Update intervals in seconds
    new_tokens_check_interval: int = 10  # 5-15 seconds
    active_tokens_first_interval: int = 30  # First 30 minutes
    active_tokens_later_interval: int = 300  # After 30 minutes (5 minutes)
    
    # Sources
    pumpfun_enabled: bool = True
    raydium_enabled: bool = True
    fasol_enabled: bool = True
    
    # WebSocket endpoints (to be configured)
    pumpfun_ws_url: Optional[str] = None
    raydium_ws_url: Optional[str] = None


class AnalyticsSettings(BaseSettings):
    """Analytics configuration."""
    # Lifecycle checkpoints in minutes
    lifecycle_checkpoints: List[int] = [1, 3, 5, 10, 30, 60, 360, 1440]
    
    # Classification thresholds
    rug_drop_threshold: float = 90.0  # >90% drop
    weak_ath_threshold: float = 1.5   # <x1.5
    medium_ath_min: float = 1.5
    medium_ath_max: float = 3.0
    strong_ath_min: float = 3.0
    strong_ath_max: float = 10.0
    moonshot_ath_min: float = 10.0
    
    # Anti-scam thresholds
    suspicious_volume_ratio: float = 5.0  # Volume/Makers ratio
    max_sniper_hold_percent: float = 30.0
    max_dev_hold_percent: float = 20.0
    min_makers_per_volume: float = 0.01  # Min makers per $1000 volume


class AlertGeneratorSettings(BaseSettings):
    """Alert generator configuration."""
    min_success_rate: float = 0.7  # Minimum 70% success rate for patterns
    min_sample_size: int = 10  # Minimum tokens to consider a pattern
    confidence_level: float = 0.95  # Statistical confidence


class APISettings(BaseSettings):
    """API configuration."""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False


class Settings(BaseSettings):
    """Main application settings."""
    database: DatabaseSettings = DatabaseSettings()
    collector: CollectorSettings = CollectorSettings()
    analytics: AnalyticsSettings = AnalyticsSettings()
    alert_generator: AlertGeneratorSettings = AlertGeneratorSettings()
    api: APISettings = APISettings()
    
    # Application
    app_name: str = "Solana Memecoin Analyzer"
    environment: str = "development"
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_prefix = "MEMECOIN_"


# Global settings instance
settings = Settings()

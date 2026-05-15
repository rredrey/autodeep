"""
Data models for Solana Memecoin Analyzer.
"""
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, ForeignKey, Text, Numeric
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from enum import Enum
import uuid

Base = declarative_base()


class TokenClassification(Enum):
    """Token success classification."""
    RUG = "rug"
    WEAK = "weak"
    MEDIUM = "medium"
    STRONG = "strong"
    MOONSHOT = "moonshot"


class Token(Base):
    """Main token information."""
    __tablename__ = "tokens"
    
    id = Column(String(64), primary_key=True)  # Token address
    name = Column(String(256))
    ticker = Column(String(32))
    created_at = Column(DateTime, default=datetime.utcnow)
    migrated_at = Column(DateTime, nullable=True)
    
    # Metadata
    dex_paid = Column(Boolean, default=False)
    socials = Column(Text, nullable=True)  # JSON string with social links
    cashback = Column(Float, default=0.0)
    
    # Initial metrics
    bonding_curve_percent = Column(Float)
    initial_liquidity = Column(Numeric(20, 8))
    initial_market_cap = Column(Numeric(20, 8))
    ath = Column(Numeric(20, 8))
    drop_from_ath = Column(Float)
    
    # Fees
    dex_tax = Column(Float, default=0.0)
    global_fees = Column(Float, default=0.0)
    
    # Classification
    classification = Column(String(32), nullable=True)
    classified_at = Column(DateTime, nullable=True)
    
    # Relationships
    snapshots = relationship("Snapshot", back_populates="token", cascade="all, delete-orphan")
    lifecycle_events = relationship("LifecycleEvent", back_populates="token", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Token {self.ticker} ({self.id})>"


class Snapshot(Base):
    """Snapshot of token state at a specific time."""
    __tablename__ = "snapshots"
    
    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    token_id = Column(String(64), ForeignKey("tokens.id"), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    age_minutes = Column(Integer)  # Minutes since token creation
    
    # Volume Metrics - 1 minute
    volume_1m = Column(Numeric(20, 8), default=0)
    buy_volume_1m = Column(Numeric(20, 8), default=0)
    sell_volume_1m = Column(Numeric(20, 8), default=0)
    buy_bot_fee_1m = Column(Numeric(20, 8), default=0)
    sell_bot_fee_1m = Column(Numeric(20, 8), default=0)
    buys_1m = Column(Integer, default=0)
    sells_1m = Column(Integer, default=0)
    makers_1m = Column(Integer, default=0)
    
    # Volume Metrics - 3 minutes
    volume_3m = Column(Numeric(20, 8), default=0)
    buy_volume_3m = Column(Numeric(20, 8), default=0)
    sell_volume_3m = Column(Numeric(20, 8), default=0)
    buy_bot_fee_3m = Column(Numeric(20, 8), default=0)
    sell_bot_fee_3m = Column(Numeric(20, 8), default=0)
    buys_3m = Column(Integer, default=0)
    sells_3m = Column(Integer, default=0)
    makers_3m = Column(Integer, default=0)
    
    # Volume Metrics - Total
    total_volume = Column(Numeric(20, 8), default=0)
    total_bot_fee = Column(Numeric(20, 8), default=0)
    total_txs = Column(Integer, default=0)
    total_buys = Column(Integer, default=0)
    total_sells = Column(Integer, default=0)
    
    # Holders Metrics
    holders = Column(Integer, default=0)
    top_10_hold_percent = Column(Float, default=0)
    bot_traders = Column(Integer, default=0)
    bot_traders_percent = Column(Float, default=0)
    fresh_wallets = Column(Integer, default=0)
    fresh_wallets_percent = Column(Float, default=0)
    dev_hold_percent = Column(Float, default=0)
    bundle_hold_percent = Column(Float, default=0)
    snipers_hold_percent = Column(Float, default=0)
    
    # Current state
    liquidity = Column(Numeric(20, 8))
    market_cap = Column(Numeric(20, 8))
    
    # Relationships
    token = relationship("Token", back_populates="snapshots")
    
    def __repr__(self):
        return f"<Snapshot {self.token_id} at {self.timestamp}>"


class LifecycleEvent(Base):
    """Lifecycle events and checkpoint data."""
    __tablename__ = "lifecycle_events"
    
    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    token_id = Column(String(64), ForeignKey("tokens.id"), index=True)
    event_type = Column(String(64))  # checkpoint, milestone, classification_change
    timestamp = Column(DateTime, default=datetime.utcnow)
    age_minutes = Column(Integer)
    
    # Data at this point
    data = Column(Text)  # JSON string with all metrics at this point
    
    # Milestone markers
    is_checkpoint = Column(Boolean, default=False)
    checkpoint_name = Column(String(32), nullable=True)  # 1min, 3min, 5min, etc.
    
    # Relationships
    token = relationship("Token", back_populates="lifecycle_events")
    
    def __repr__(self):
        return f"<LifecycleEvent {self.token_id} - {self.event_type}>"


class DevHistory(Base):
    """Developer history tracking."""
    __tablename__ = "dev_history"
    
    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    dev_address = Column(String(64), index=True)
    
    # Total stats
    total_launched = Column(Integer, default=0)
    total_migrated = Column(Integer, default=0)
    total_migrated_percent = Column(Float, default=0)
    
    # Pumpfun & Bonk specific
    pf_bonk_launched = Column(Integer, default=0)
    pf_bonk_migrated = Column(Integer, default=0)
    pf_bonk_migrated_percent = Column(Float, default=0)
    
    # Recent tokens averages (last 3)
    recent_3_ath_avg = Column(Float, default=0)
    recent_3_bot_fee_avg = Column(Float, default=0)
    
    # Recent tokens averages (last 5)
    recent_5_ath_avg = Column(Float, default=0)
    recent_5_bot_fee_avg = Column(Float, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<DevHistory {self.dev_address}>"


class AlertFilter(Base):
    """Generated alert filters."""
    __tablename__ = "alert_filters"
    
    id = Column(String(64), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(256))
    description = Column(Text, nullable=True)
    
    # Filter conditions stored as JSON
    conditions = Column(Text)  # JSON string with filter conditions
    
    # Performance metrics
    success_rate = Column(Float, nullable=True)
    total_signals = Column(Integer, default=0)
    successful_signals = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    generated_by = Column(String(64))  # Algorithm that generated this
    
    def __repr__(self):
        return f"<AlertFilter {self.name}>"

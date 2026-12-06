from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class TopOfBook(BaseModel):
    exchange: str
    symbol: str
    bid: Decimal
    bid_size: Decimal
    ask: Decimal
    ask_size: Decimal
    observed_at: datetime
    source_ts_ms: int | None = None


class Opportunity(BaseModel):
    symbol: str
    buy_exchange: str
    sell_exchange: str
    buy_price: Decimal
    sell_price: Decimal
    max_base_size: Decimal
    gross_edge_bps: Decimal
    estimated_cost_bps: Decimal
    net_edge_bps: Decimal
    detected_at: datetime
    metadata: dict = Field(default_factory=dict)

from datetime import datetime, timezone
from decimal import Decimal
from execution.simulator import PaperAccount
from market_data.models import Opportunity


def test_68_challenge_compounds_only_net_positive_opportunities():
    account = PaperAccount(Decimal("68"))
    op = Opportunity(
        symbol="BTC/USD",
        buy_exchange="binance",
        sell_exchange="kraken",
        buy_price=Decimal("100000"),
        sell_price=Decimal("100200"),
        max_base_size=Decimal("1"),
        gross_edge_bps=Decimal("20"),
        estimated_cost_bps=Decimal("10"),
        net_edge_bps=Decimal("10"),
        detected_at=datetime.now(timezone.utc),
    )
    pnl = account.apply(op)
    assert pnl == Decimal("0.068")
    assert account.cash_usd == Decimal("68.068")

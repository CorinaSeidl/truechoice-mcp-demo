from dataclasses import dataclass
from decimal import Decimal
from market_data.models import Opportunity


@dataclass
class PaperAccount:
    cash_usd: Decimal
    realized_pnl_usd: Decimal = Decimal("0")
    trades: int = 0

    def apply(self, opportunity: Opportunity) -> Decimal:
        if opportunity.net_edge_bps <= 0 or self.cash_usd <= 0:
            return Decimal("0")
        max_notional = opportunity.max_base_size * opportunity.buy_price
        notional = min(self.cash_usd, max_notional)
        pnl = notional * (opportunity.net_edge_bps / Decimal("10000"))
        self.cash_usd += pnl
        self.realized_pnl_usd += pnl
        self.trades += 1
        return pnl

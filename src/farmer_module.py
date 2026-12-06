"""Farmer net-return calculations. All results are estimates, never guaranteed profit."""
from dataclasses import dataclass, replace

DISCLAIMER = "Estimate only. Future prices are uncertain and no return is guaranteed."


@dataclass(frozen=True)
class FarmerInputs:
    quantity_qtl: float
    current_price: float
    storage_days: int
    storage_per_qtl_month: float = 0.0
    transport_now_per_qtl: float = 0.0
    transport_later_per_qtl: float = 0.0
    handling_now_per_qtl: float = 0.0
    handling_later_per_qtl: float = 0.0
    weight_loss_pct_month: float = 0.0       # moisture shrinkage, pests
    quality_discount_pct: float = 0.0        # price cut for lower quality at later sale
    interest_pct_year: float = 0.0           # loan interest avoided or return forgone
    other_later_total: float = 0.0           # other costs of waiting, total Rs (drying, pest control, guarding)

    def __post_init__(self):
        if self.quantity_qtl <= 0 or self.current_price <= 0 or self.storage_days < 0:
            raise ValueError("Quantity and current price must be positive; days cannot be negative.")
        if any(v < 0 for v in vars(self).values()):
            raise ValueError("Costs and percentages cannot be negative.")
        if self.weight_loss_pct_month >= 100 or self.quality_discount_pct >= 100:
            raise ValueError("Loss percentages must be below 100.")


def immediate(x: FarmerInputs) -> dict:
    gross = x.quantity_qtl * x.current_price
    costs = x.quantity_qtl * (x.transport_now_per_qtl + x.handling_now_per_qtl)
    return {"gross_revenue": gross, "costs": costs, "net_revenue": gross - costs}


def _fixed_later_costs(x):
    q, days = x.quantity_qtl, x.storage_days
    parts = {"storage": q * x.storage_per_qtl_month * days / 30,
             "transport": q * x.transport_later_per_qtl,
             "handling": q * x.handling_later_per_qtl,
             "interest": max(immediate(x)["net_revenue"], 0) * x.interest_pct_year / 100 * days / 365}
    if x.other_later_total:              # key added only when used, so older outputs keep their shape
        parts["other"] = x.other_later_total
    sellable = q * (1 - x.weight_loss_pct_month / 100) ** (days / 30)
    return parts, sellable


def delayed(x: FarmerInputs, future_price: float) -> dict:
    parts, sellable = _fixed_later_costs(x)
    realised = future_price * (1 - x.quality_discount_pct / 100)
    gross_no_loss = x.quantity_qtl * future_price
    gross = sellable * realised
    net = gross - sum(parts.values())
    return {"future_price": future_price, "gross_revenue_before_losses": gross_no_loss,
            "quality_and_weight_loss": gross_no_loss - gross, **parts,
            "sellable_quantity": sellable, "net_revenue": net,
            "difference_vs_sell_now": net - immediate(x)["net_revenue"]}


def break_even_price(x: FarmerInputs) -> float:
    """Future quoted price at which waiting equals selling today."""
    parts, sellable = _fixed_later_costs(x)
    return (immediate(x)["net_revenue"] + sum(parts.values())) / (sellable * (1 - x.quality_discount_pct / 100))


def recommend(x, scenarios=None, storage_feasible=True, needs_cash_now=False):
    """scenarios: None, or dict(low=, mid=, high=) future prices (user assumption or forecast)."""
    be = break_even_price(x)
    base = (f"Waiting {x.storage_days} days only matches selling now if the price reaches "
            f"Rs {be:,.0f}/qtl (today: Rs {x.current_price:,.0f}). ")
    if not storage_feasible:
        return "SELL NOW", base + "You indicated safe storage is not available."
    if needs_cash_now:
        return "SELL NOW", base + "You indicated you need the cash now."
    if x.storage_days == 0:
        return "SELL NOW", "No storage period was chosen."
    if not scenarios or scenarios.get("mid") is None:
        return "NO PRICE VIEW", base + ("There is no reliable forecast for this period, so the app cannot "
                                        "advise waiting. Compare the break-even price with your own view.")
    low, mid = scenarios.get("low", scenarios["mid"]), scenarios["mid"]
    if mid <= be:
        return "SELL NOW", base + f"The central price scenario (Rs {mid:,.0f}) does not exceed break-even."
    if low > be:
        return "WAITING MAY PAY (still risky)", base + (
            f"Even the lower scenario (Rs {low:,.0f}) is above break-even. Prices can still fall further.")
    return "UNCERTAIN: no clear advantage", base + (
        f"The central scenario (Rs {mid:,.0f}) is above break-even but the lower one (Rs {low:,.0f}) is not. "
        "Selling now, or selling part now, limits the downside.")


def waiting_cost(x: FarmerInputs) -> float:
    """Money lost by waiting if the price stays exactly at today's offer (storage, interest, losses, extra costs)."""
    return immediate(x)["net_revenue"] - delayed(x, x.current_price)["net_revenue"]


def situation(x: FarmerInputs, expected_price=None, storage_feasible=True, needs_cash_now=False) -> str:
    """Language-free code describing the farmer's position. It states facts from the user's own inputs;
    it is not a price prediction.
      no_storage / needs_cash / no_wait   -> the farmer's own situation points to selling now
      no_price_view                        -> no expected later price given; only break-even can be shown
      below_break_even                     -> the farmer's own expected price does not cover the cost of waiting
      above_break_even                     -> the farmer's own expected price would cover it (if it really comes)
    """
    if not storage_feasible:
        return "no_storage"
    if needs_cash_now:
        return "needs_cash"
    if x.storage_days == 0:
        return "no_wait"
    if expected_price is None:
        return "no_price_view"
    return "above_break_even" if expected_price > break_even_price(x) else "below_break_even"


def compare_dates(x: FarmerInputs, price_by_days: dict) -> list:
    """Net return for several selling dates, given a price assumption for each."""
    rows = []
    for days, price in sorted(price_by_days.items()):
        case = replace(x, storage_days=int(days))
        net = immediate(case)["net_revenue"] if days == 0 else delayed(case, price)["net_revenue"]
        rows.append({"sell_after_days": days, "assumed_price": price,
                     "break_even_price": round(x.current_price if days == 0 else break_even_price(case), 2),
                     "estimated_net_revenue": round(net, 2)})
    return rows


def msp_alternative(quantity_qtl, msp, transport_per_qtl=0.0, handling_per_qtl=0.0,
                    payment_delay_days=0, interest_pct_year=0.0) -> float:
    """Net value today of selling to government procurement, if the farmer and lot qualify."""
    gross = quantity_qtl * msp
    waiting_cost = gross * interest_pct_year / 100 * payment_delay_days / 365
    return gross - quantity_qtl * (transport_per_qtl + handling_per_qtl) - waiting_cost

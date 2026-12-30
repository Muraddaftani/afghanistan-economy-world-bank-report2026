"""Scenario arithmetic for the November 2026 Afghanistan Development Update.

Water, wheat, retail price and GDP sensitivities are illustrative. Reported
observations and annual projections retain their respective periods.
"""
from dataclasses import dataclass

REPORT = ("https://thedocs.worldbank.org/en/doc/"
          "f2bc573d321cea645142da37660c6d78-0280012026/original/"
          "Fall-ADU-November-2026-Full-Final.pdf")
DARI_SUMMARY = REPORT.rsplit("/original/", 1)[0] + "/related/EXECUTIVE-SUMMARY-Dari.pdf"

@dataclass(frozen=True)
class Scenario:
    days: float = 1.97
    wage: int = 300
    earners: int = 1
    other_income: int = 0
    flour_base: float = 29.55  # AFN 591 weekly earnings / 20 kg, an implied price.
    sales_kg: int = 0
    farm_price: int = 22  # Assumed AFN/kg. Only applies when sales_kg > 0.
    water: int = 0
    water_response: float = 0.5
    wheat_price_response: float = 0.25
    wheat_exposure: int = 25
    growth: float = 3.0
    population: float = 6.6
    fx: int = 0
    freight: int = 0
    import_share: int = 50
    exports: float = 1.8
    imports: float = 16.6

@dataclass(frozen=True)
class Result:
    irrigated_mt: float
    wheat_mt: float
    wheat_change_pct: float
    gdp_growth_pct: float
    gdp_per_person_pct: float
    import_cost_change_pct: float
    flour_price_afn_kg: float
    labor_afn_week: float
    wheat_receipts_afn_week: float
    weekly_cash_afn: float
    flour_kg_week: float
    trade_deficit_usd_bn: float

def calculate(s: Scenario) -> Result:
    irrigated = 4.52 * (1 + s.water / 100 * s.water_response)
    wheat = irrigated + 0.63
    wheat_change = wheat / 5.15 - 1
    # The report puts agriculture's growth near 8% and its GDP contribution
    # at 2.6 percentage points. This approximates the prior-year GDP weight.
    agriculture_weight = 2.6 / 8
    agriculture_growth_shift = 1.08 * wheat_change * s.wheat_exposure / 100
    growth = s.growth + 100 * agriculture_weight * agriculture_growth_shift
    per_person = 100 * ((1 + growth / 100) / (1 + s.population / 100) - 1)
    landed_index = (1 + s.fx / 100) * (1 + s.freight / 100)
    flour_price = (s.flour_base * (1 + s.import_share / 100 * (landed_index - 1))
                   * (1 - s.wheat_price_response * wheat_change))
    wages = s.days * s.wage * s.earners
    farm = s.sales_kg * (1 + wheat_change) * s.farm_price
    cash = wages + farm + s.other_income
    return Result(
        irrigated_mt=irrigated, wheat_mt=wheat, wheat_change_pct=100*wheat_change,
        gdp_growth_pct=growth, gdp_per_person_pct=per_person,
        import_cost_change_pct=100*(landed_index-1), flour_price_afn_kg=flour_price,
        labor_afn_week=wages, wheat_receipts_afn_week=farm, weekly_cash_afn=cash,
        flour_kg_week=cash/flour_price, trade_deficit_usd_bn=s.imports-s.exports,
    )

PRESETS = {
    "baseline": {},
    "work": {"days": 2.97},
    "dry": {"water": -20},
    "trade": {"fx": 10, "freight": 15},
    "farm": {"days": 1.0, "sales_kg": 25, "water": -20}
}

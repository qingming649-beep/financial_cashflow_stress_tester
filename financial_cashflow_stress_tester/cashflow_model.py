from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class ScenarioType(Enum):
    BASELINE = "baseline"
    DELAYED_COLLECTION = "delayed_collection"
    REVENUE_DECLINE = "revenue_decline"
    COST_INCREASE = "cost_increase"
    LOAN_PREPAYMENT = "loan_prepayment"
    BAD_DEBT = "bad_debt"


@dataclass
class MonthlyCashFlow:
    month: int
    month_name: str
    beginning_cash: float
    cash_inflows: float
    cash_outflows: float
    net_cash_flow: float
    ending_cash: float
    cash_inflow_details: Dict[str, float] = field(default_factory=dict)
    cash_outflow_details: Dict[str, float] = field(default_factory=dict)


@dataclass
class CashFlowResult:
    scenario_name: str
    scenario_type: ScenarioType
    monthly_cash_flows: List[MonthlyCashFlow]
    min_cash_balance: float
    months_with_negative_cash: List[int]
    total_funding_gap: float
    cumulative_funding_gap: float
    recommended_funding: float
    break_even_month: Optional[int]


class CashFlowModel:
    def __init__(
        self,
        initial_cash: float,
        revenue_plan: List[float],
        collection_cycle_months: int,
        fixed_costs: List[float],
        salaries: List[float],
        loan_payments: List[float],
        inventory_purchases: List[float],
        taxes: List[float],
        unexpected_expenses: List[float],
        safety_margin: float = 0.1,
        minimum_cash_threshold: float = 0.0,
    ):
        self.initial_cash = initial_cash
        self.revenue_plan = revenue_plan
        self.collection_cycle_months = collection_cycle_months
        self.fixed_costs = fixed_costs
        self.salaries = salaries
        self.loan_payments = loan_payments
        self.inventory_purchases = inventory_purchases
        self.taxes = taxes
        self.unexpected_expenses = unexpected_expenses
        self.safety_margin = safety_margin
        self.minimum_cash_threshold = minimum_cash_threshold

    def calculate_cash_inflows(self, month: int) -> Tuple[float, Dict[str, float]]:
        details = {}
        
        collections = self._calculate_collections(month)
        details["accounts_receivable_collections"] = collections
        
        total_inflows = sum(details.values())
        return total_inflows, details

    def _calculate_collections(self, month: int) -> float:
        total_collections = 0.0
        
        for prior_month in range(max(0, month - self.collection_cycle_months), month):
            if prior_month < len(self.revenue_plan):
                revenue = self.revenue_plan[prior_month]
                if self.collection_cycle_months > 0:
                    collection_percentage = 1.0 / self.collection_cycle_months
                else:
                    collection_percentage = 1.0
                total_collections += revenue * collection_percentage
        
        if month < len(self.revenue_plan) and self.collection_cycle_months == 0:
            total_collections += self.revenue_plan[month]
        
        return total_collections

    def calculate_cash_outflows(self, month: int) -> Tuple[float, Dict[str, float]]:
        details = {}
        
        if month < len(self.fixed_costs):
            details["fixed_costs"] = self.fixed_costs[month]
        else:
            details["fixed_costs"] = 0.0
        
        if month < len(self.salaries):
            details["salaries"] = self.salaries[month]
        else:
            details["salaries"] = 0.0
        
        if month < len(self.loan_payments):
            details["loan_payments"] = self.loan_payments[month]
        else:
            details["loan_payments"] = 0.0
        
        if month < len(self.inventory_purchases):
            details["inventory_purchases"] = self.inventory_purchases[month]
        else:
            details["inventory_purchases"] = 0.0
        
        if month < len(self.taxes):
            details["taxes"] = self.taxes[month]
        else:
            details["taxes"] = 0.0
        
        if month < len(self.unexpected_expenses):
            details["unexpected_expenses"] = self.unexpected_expenses[month]
        else:
            details["unexpected_expenses"] = 0.0
        
        total_outflows = sum(details.values())
        return total_outflows, details

    def simulate_cash_flow(
        self,
        scenario_name: str = "Baseline",
        scenario_type: ScenarioType = ScenarioType.BASELINE,
    ) -> CashFlowResult:
        monthly_cash_flows = []
        beginning_cash = self.initial_cash
        
        for month in range(12):
            month_name = self._get_month_name(month)
            
            cash_inflows, inflow_details = self.calculate_cash_inflows(month)
            cash_outflows, outflow_details = self.calculate_cash_outflows(month)
            
            net_cash_flow = cash_inflows - cash_outflows
            ending_cash = beginning_cash + net_cash_flow
            
            monthly_cash_flow = MonthlyCashFlow(
                month=month + 1,
                month_name=month_name,
                beginning_cash=beginning_cash,
                cash_inflows=cash_inflows,
                cash_outflows=cash_outflows,
                net_cash_flow=net_cash_flow,
                ending_cash=ending_cash,
                cash_inflow_details=inflow_details,
                cash_outflow_details=outflow_details,
            )
            
            monthly_cash_flows.append(monthly_cash_flow)
            beginning_cash = ending_cash
        
        return self._analyze_results(monthly_cash_flows, scenario_name, scenario_type)

    def _analyze_results(
        self,
        monthly_cash_flows: List[MonthlyCashFlow],
        scenario_name: str,
        scenario_type: ScenarioType,
    ) -> CashFlowResult:
        min_cash_balance = min(mcf.ending_cash for mcf in monthly_cash_flows)
        
        months_with_negative_cash = [
            mcf.month
            for mcf in monthly_cash_flows
            if mcf.ending_cash < self.minimum_cash_threshold
        ]
        
        total_funding_gap = max(
            self.minimum_cash_threshold - min_cash_balance,
            0.0
        )
        
        cumulative_funding_gap = sum(
            max(self.minimum_cash_threshold - mcf.ending_cash, 0)
            for mcf in monthly_cash_flows
        )
        
        recommended_funding = total_funding_gap * (1 + self.safety_margin)
        
        break_even_month = None
        for i, mcf in enumerate(monthly_cash_flows):
            if mcf.ending_cash >= self.minimum_cash_threshold:
                all_positive_after = all(
                    monthly_cash_flows[j].ending_cash >= self.minimum_cash_threshold
                    for j in range(i, len(monthly_cash_flows))
                )
                if all_positive_after:
                    break_even_month = mcf.month
                    break
        
        return CashFlowResult(
            scenario_name=scenario_name,
            scenario_type=scenario_type,
            monthly_cash_flows=monthly_cash_flows,
            min_cash_balance=min_cash_balance,
            months_with_negative_cash=months_with_negative_cash,
            total_funding_gap=total_funding_gap,
            cumulative_funding_gap=cumulative_funding_gap,
            recommended_funding=recommended_funding,
            break_even_month=break_even_month,
        )

    def _get_month_name(self, month_index: int) -> str:
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        return months[month_index]

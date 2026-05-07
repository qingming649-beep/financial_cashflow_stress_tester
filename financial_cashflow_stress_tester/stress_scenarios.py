from copy import deepcopy
from typing import Dict, List, Optional, Tuple
from cashflow_model import (
    CashFlowModel,
    CashFlowResult,
    MonthlyCashFlow,
    ScenarioType,
)


class StressScenarioSimulator:
    def __init__(self, base_model: CashFlowModel):
        self.base_model = base_model

    def run_all_scenarios(self) -> Dict[str, CashFlowResult]:
        scenarios = {
            "Baseline": self.run_baseline_scenario(),
            "Delayed Collection": self.run_delayed_collection_scenario(),
            "Revenue Decline": self.run_revenue_decline_scenario(),
            "Cost Increase": self.run_cost_increase_scenario(),
            "Loan Prepayment": self.run_loan_prepayment_scenario(),
            "Bad Debt": self.run_bad_debt_scenario(),
        }
        return scenarios

    def run_baseline_scenario(self) -> CashFlowResult:
        return self.base_model.simulate_cash_flow(
            scenario_name="Baseline Scenario",
            scenario_type=ScenarioType.BASELINE,
        )

    def run_delayed_collection_scenario(
        self,
        delay_months: int = 2,
        affected_months: Optional[List[int]] = None,
    ) -> CashFlowResult:
        if affected_months is None:
            affected_months = list(range(12))
        
        model = deepcopy(self.base_model)
        original_collection_cycle = model.collection_cycle_months
        
        class DelayedCollectionModel(CashFlowModel):
            def __init__(self, base_model, delay_months, affected_months):
                super().__init__(
                    initial_cash=base_model.initial_cash,
                    revenue_plan=base_model.revenue_plan,
                    collection_cycle_months=base_model.collection_cycle_months,
                    fixed_costs=base_model.fixed_costs,
                    salaries=base_model.salaries,
                    loan_payments=base_model.loan_payments,
                    inventory_purchases=base_model.inventory_purchases,
                    taxes=base_model.taxes,
                    unexpected_expenses=base_model.unexpected_expenses,
                    safety_margin=base_model.safety_margin,
                    minimum_cash_threshold=base_model.minimum_cash_threshold,
                )
                self.delay_months = delay_months
                self.affected_months = affected_months
                self.original_collection_cycle = base_model.collection_cycle_months
            
            def _calculate_collections(self, month: int) -> float:
                if month in self.affected_months:
                    effective_cycle = self.original_collection_cycle + self.delay_months
                else:
                    effective_cycle = self.original_collection_cycle
                
                total_collections = 0.0
                
                for prior_month in range(max(0, month - effective_cycle), month):
                    if prior_month < len(self.revenue_plan):
                        revenue = self.revenue_plan[prior_month]
                        if effective_cycle > 0:
                            collection_percentage = 1.0 / effective_cycle
                        else:
                            collection_percentage = 1.0
                        total_collections += revenue * collection_percentage
                
                if month < len(self.revenue_plan) and effective_cycle == 0:
                    total_collections += self.revenue_plan[month]
                
                return total_collections
        
        delayed_model = DelayedCollectionModel(model, delay_months, affected_months)
        
        return delayed_model.simulate_cash_flow(
            scenario_name=f"Delayed Collection ({delay_months} months delay)",
            scenario_type=ScenarioType.DELAYED_COLLECTION,
        )

    def run_revenue_decline_scenario(
        self,
        decline_percentage: float = 0.2,
        start_month: int = 0,
        duration_months: int = 12,
    ) -> CashFlowResult:
        model = deepcopy(self.base_model)
        
        declined_revenue = []
        for month, revenue in enumerate(model.revenue_plan):
            if start_month <= month < start_month + duration_months:
                declined_revenue.append(revenue * (1 - decline_percentage))
            else:
                declined_revenue.append(revenue)
        
        model.revenue_plan = declined_revenue
        
        return model.simulate_cash_flow(
            scenario_name=f"Revenue Decline ({decline_percentage*100:.0f}% decline)",
            scenario_type=ScenarioType.REVENUE_DECLINE,
        )

    def run_cost_increase_scenario(
        self,
        increase_percentage: float = 0.15,
        cost_types: Optional[List[str]] = None,
    ) -> CashFlowResult:
        if cost_types is None:
            cost_types = ["fixed_costs", "inventory_purchases"]
        
        model = deepcopy(self.base_model)
        
        if "fixed_costs" in cost_types:
            model.fixed_costs = [
                cost * (1 + increase_percentage) for cost in model.fixed_costs
            ]
        
        if "salaries" in cost_types:
            model.salaries = [
                salary * (1 + increase_percentage) for salary in model.salaries
            ]
        
        if "inventory_purchases" in cost_types:
            model.inventory_purchases = [
                purchase * (1 + increase_percentage) for purchase in model.inventory_purchases
            ]
        
        return model.simulate_cash_flow(
            scenario_name=f"Cost Increase ({increase_percentage*100:.0f}% increase)",
            scenario_type=ScenarioType.COST_INCREASE,
        )

    def run_loan_prepayment_scenario(
        self,
        prepayment_amount: float = 50000.0,
        prepayment_month: int = 3,
    ) -> CashFlowResult:
        model = deepcopy(self.base_model)
        
        if prepayment_month < len(model.loan_payments):
            model.loan_payments[prepayment_month] += prepayment_amount
        else:
            while len(model.loan_payments) <= prepayment_month:
                model.loan_payments.append(0.0)
            model.loan_payments[prepayment_month] = prepayment_amount
        
        return model.simulate_cash_flow(
            scenario_name=f"Loan Prepayment (${prepayment_amount:,.0f} in month {prepayment_month+1})",
            scenario_type=ScenarioType.LOAN_PREPAYMENT,
        )

    def run_bad_debt_scenario(
        self,
        bad_debt_percentage: float = 0.1,
        bad_debt_month: int = 6,
    ) -> CashFlowResult:
        model = deepcopy(self.base_model)
        
        class BadDebtModel(CashFlowModel):
            def __init__(self, base_model, bad_debt_percentage, bad_debt_month):
                super().__init__(
                    initial_cash=base_model.initial_cash,
                    revenue_plan=base_model.revenue_plan,
                    collection_cycle_months=base_model.collection_cycle_months,
                    fixed_costs=base_model.fixed_costs,
                    salaries=base_model.salaries,
                    loan_payments=base_model.loan_payments,
                    inventory_purchases=base_model.inventory_purchases,
                    taxes=base_model.taxes,
                    unexpected_expenses=base_model.unexpected_expenses,
                    safety_margin=base_model.safety_margin,
                    minimum_cash_threshold=base_model.minimum_cash_threshold,
                )
                self.bad_debt_percentage = bad_debt_percentage
                self.bad_debt_month = bad_debt_month
            
            def _calculate_collections(self, month: int) -> float:
                total_collections = 0.0
                
                for prior_month in range(max(0, month - self.collection_cycle_months), month):
                    if prior_month < len(self.revenue_plan):
                        revenue = self.revenue_plan[prior_month]
                        
                        if prior_month == self.bad_debt_month:
                            revenue *= (1 - self.bad_debt_percentage)
                        
                        if self.collection_cycle_months > 0:
                            collection_percentage = 1.0 / self.collection_cycle_months
                        else:
                            collection_percentage = 1.0
                        total_collections += revenue * collection_percentage
                
                if month < len(self.revenue_plan) and self.collection_cycle_months == 0:
                    revenue = self.revenue_plan[month]
                    if month == self.bad_debt_month:
                        revenue *= (1 - self.bad_debt_percentage)
                    total_collections += revenue
                
                return total_collections
        
        bad_debt_model = BadDebtModel(model, bad_debt_percentage, bad_debt_month)
        
        return bad_debt_model.simulate_cash_flow(
            scenario_name=f"Bad Debt ({bad_debt_percentage*100:.0f}% in month {bad_debt_month+1})",
            scenario_type=ScenarioType.BAD_DEBT,
        )

    def compare_scenarios(
        self,
        scenarios: Dict[str, CashFlowResult],
    ) -> Dict[str, Dict]:
        comparison = {}
        
        for scenario_name, result in scenarios.items():
            comparison[scenario_name] = {
                "min_cash_balance": result.min_cash_balance,
                "months_with_negative_cash": result.months_with_negative_cash,
                "total_funding_gap": result.total_funding_gap,
                "recommended_funding": result.recommended_funding,
                "break_even_month": result.break_even_month,
            }
        
        return comparison

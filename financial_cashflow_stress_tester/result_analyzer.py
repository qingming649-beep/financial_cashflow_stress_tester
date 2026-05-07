from typing import Dict, List, Optional, Tuple
from cashflow_model import (
    CashFlowResult,
    MonthlyCashFlow,
    ScenarioType,
)


class ResultAnalyzer:
    def __init__(self):
        pass

    def generate_detailed_report(
        self,
        result: CashFlowResult,
    ) -> str:
        report_parts = []
        
        report_parts.append("=" * 80)
        report_parts.append(f"SCENARIO: {result.scenario_name}")
        report_parts.append("=" * 80)
        report_parts.append("")
        
        report_parts.append("-" * 80)
        report_parts.append("KEY METRICS")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        report_parts.append(f"Minimum Cash Balance: ${result.min_cash_balance:,.2f}")
        report_parts.append(f"Maximum Funding Gap: ${result.total_funding_gap:,.2f}")
        report_parts.append(f"  (Note: This is the one-time financing needed, calculated as: max(threshold - min_cash, 0))")
        report_parts.append(f"Cumulative Funding Gap: ${result.cumulative_funding_gap:,.2f}")
        report_parts.append(f"  (Note: This is the sum of monthly gaps, for risk exposure reference only, NOT one-time financing)")
        report_parts.append(f"Recommended One-Time Funding: ${result.recommended_funding:,.2f}")
        report_parts.append(f"  (Formula: Maximum Funding Gap × (1 + Safety Margin))")
        
        if result.break_even_month:
            report_parts.append(f"Break-even Month: Month {result.break_even_month}")
        else:
            report_parts.append("Break-even Month: Not achieved within 12 months")
        
        if result.months_with_negative_cash:
            month_names = [self._get_month_name(m - 1) for m in result.months_with_negative_cash]
            report_parts.append(f"Months with Negative Cash Flow: {', '.join(month_names)}")
        else:
            report_parts.append("Months with Negative Cash Flow: None")
        
        report_parts.append("")
        report_parts.append("-" * 80)
        report_parts.append("MONTHLY CASH FLOW DETAILS")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        for mcf in result.monthly_cash_flows:
            report_parts.append(f"Month {mcf.month}: {mcf.month_name}")
            report_parts.append(f"  Beginning Cash: ${mcf.beginning_cash:,.2f}")
            report_parts.append(f"  Cash Inflows: ${mcf.cash_inflows:,.2f}")
            
            if mcf.cash_inflow_details:
                for detail, amount in mcf.cash_inflow_details.items():
                    report_parts.append(f"    - {self._format_detail_name(detail)}: ${amount:,.2f}")
            
            report_parts.append(f"  Cash Outflows: ${mcf.cash_outflows:,.2f}")
            
            if mcf.cash_outflow_details:
                for detail, amount in mcf.cash_outflow_details.items():
                    report_parts.append(f"    - {self._format_detail_name(detail)}: ${amount:,.2f}")
            
            report_parts.append(f"  Net Cash Flow: ${mcf.net_cash_flow:,.2f}")
            report_parts.append(f"  Ending Cash: ${mcf.ending_cash:,.2f}")
            
            if mcf.ending_cash < 0:
                report_parts.append(f"  ⚠️  WARNING: Negative cash balance!")
            
            report_parts.append("")
        
        report_parts.append("")
        report_parts.append("-" * 80)
        report_parts.append("ANALYSIS AND RECOMMENDATIONS")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        recommendations = self._generate_recommendations(result)
        for rec in recommendations:
            report_parts.append(f"• {rec}")
        
        report_parts.append("")
        
        return "\n".join(report_parts)

    def generate_comparison_report(
        self,
        scenarios: Dict[str, CashFlowResult],
    ) -> str:
        report_parts = []
        
        report_parts.append("=" * 80)
        report_parts.append("SCENARIO COMPARISON REPORT")
        report_parts.append("=" * 80)
        report_parts.append("")
        
        report_parts.append("-" * 80)
        report_parts.append("COMPARISON TABLE")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        headers = [
            "Scenario",
            "Min Cash Balance",
            "Max Funding Gap",
            "Cumulative Gap",
            "Recommended Funding",
            "Negative Months",
            "Break-even Month"
        ]
        
        format_string = "{:<25} {:>18} {:>18} {:>18} {:>20} {:>15} {:>15}"
        report_parts.append(format_string.format(*headers))
        report_parts.append("-" * 140)
        report_parts.append("Note: Max Funding Gap = one-time financing needed. Cumulative Gap = sum of monthly gaps (for reference only).")
        report_parts.append("-" * 140)
        
        for scenario_name, result in scenarios.items():
            negative_months = len(result.months_with_negative_cash)
            break_even = f"Month {result.break_even_month}" if result.break_even_month else "N/A"
            
            row = [
                scenario_name[:23],
                f"${result.min_cash_balance:,.2f}",
                f"${result.total_funding_gap:,.2f}",
                f"${result.cumulative_funding_gap:,.2f}",
                f"${result.recommended_funding:,.2f}",
                str(negative_months),
                break_even
            ]
            report_parts.append(format_string.format(*row))
        
        report_parts.append("")
        report_parts.append("-" * 80)
        report_parts.append("SCENARIO ANALYSIS")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        baseline_result = scenarios.get("Baseline")
        if baseline_result:
            report_parts.append("BASELINE SCENARIO ANALYSIS:")
            baseline_recs = self._generate_recommendations(baseline_result)
            for rec in baseline_recs:
                report_parts.append(f"  • {rec}")
            report_parts.append("")
            
            for scenario_name, result in scenarios.items():
                if scenario_name == "Baseline":
                    continue
                
                report_parts.append(f"{scenario_name.upper()} VS BASELINE:")
                
                impact_analysis = self._analyze_scenario_impact(baseline_result, result)
                for analysis in impact_analysis:
                    report_parts.append(f"  • {analysis}")
                
                report_parts.append("")
        
        report_parts.append("-" * 80)
        report_parts.append("RISK ASSESSMENT")
        report_parts.append("-" * 80)
        report_parts.append("")
        
        risk_assessment = self._assess_risk(scenarios)
        for risk in risk_assessment:
            report_parts.append(f"• {risk}")
        
        report_parts.append("")
        
        return "\n".join(report_parts)

    def _generate_recommendations(self, result: CashFlowResult) -> List[str]:
        recommendations = []
        
        if result.min_cash_balance < 0:
            recommendations.append(
                "Critical: Negative cash balance detected. Immediate action required."
            )
            recommendations.append(
                f"Consider securing ${result.recommended_funding:,.2f} in financing to cover the funding gap."
            )
        
        if result.months_with_negative_cash:
            if len(result.months_with_negative_cash) == 1:
                month_name = self._get_month_name(result.months_with_negative_cash[0] - 1)
                recommendations.append(
                    f"Cash flow pressure concentrated in {month_name}. Plan for seasonal variations."
                )
            else:
                month_names = [self._get_month_name(m - 1) for m in result.months_with_negative_cash]
                recommendations.append(
                    f"Multiple months ({', '.join(month_names)}) show negative cash flow. Consider longer-term financing."
                )
        
        if not result.break_even_month:
            recommendations.append(
                "Warning: Break-even not achieved within 12 months. Review business model or consider additional financing."
            )
        elif result.break_even_month > 6:
            recommendations.append(
                f"Break-even achieved in month {result.break_even_month}. Consider short-term financing to bridge the initial period."
            )
        
        if result.total_funding_gap > 0 and result.total_funding_gap < 10000:
            recommendations.append(
                "Small funding gap. Consider optimizing working capital (e.g., faster collections, slower payments)."
            )
        elif result.total_funding_gap > 100000:
            recommendations.append(
                "Large funding gap. Explore multiple financing options: term loans, line of credit, or equity investment."
            )
        
        if not recommendations:
            recommendations.append(
                "Cash flow position is strong. No immediate financing needed. Consider building cash reserves."
            )
        
        return recommendations

    def _analyze_scenario_impact(
        self,
        baseline: CashFlowResult,
        scenario: CashFlowResult,
    ) -> List[str]:
        analysis = []
        
        min_cash_diff = scenario.min_cash_balance - baseline.min_cash_balance
        if min_cash_diff < 0:
            analysis.append(
                f"Minimum cash balance decreased by ${abs(min_cash_diff):,.2f} compared to baseline."
            )
        elif min_cash_diff > 0:
            analysis.append(
                f"Minimum cash balance increased by ${min_cash_diff:,.2f} compared to baseline."
            )
        
        funding_gap_diff = scenario.total_funding_gap - baseline.total_funding_gap
        if funding_gap_diff > 0:
            analysis.append(
                f"Funding gap increased by ${funding_gap_diff:,.2f} compared to baseline."
            )
        elif funding_gap_diff < 0:
            analysis.append(
                f"Funding gap decreased by ${abs(funding_gap_diff):,.2f} compared to baseline."
            )
        
        negative_months_diff = len(scenario.months_with_negative_cash) - len(baseline.months_with_negative_cash)
        if negative_months_diff > 0:
            analysis.append(
                f"Number of negative cash flow months increased by {negative_months_diff}."
            )
        elif negative_months_diff < 0:
            analysis.append(
                f"Number of negative cash flow months decreased by {abs(negative_months_diff)}."
            )
        
        if scenario.break_even_month and not baseline.break_even_month:
            analysis.append("Break-even now achievable within 12 months.")
        elif not scenario.break_even_month and baseline.break_even_month:
            analysis.append("Break-even no longer achievable within 12 months.")
        elif scenario.break_even_month and baseline.break_even_month:
            if scenario.break_even_month > baseline.break_even_month:
                analysis.append(
                    f"Break-even delayed by {scenario.break_even_month - baseline.break_even_month} months."
                )
            elif scenario.break_even_month < baseline.break_even_month:
                analysis.append(
                    f"Break-even achieved {baseline.break_even_month - scenario.break_even_month} months earlier."
                )
        
        return analysis

    def _assess_risk(self, scenarios: Dict[str, CashFlowResult]) -> List[str]:
        risk_assessment = []
        
        baseline = scenarios.get("Baseline")
        if not baseline:
            return ["Insufficient data for risk assessment."]
        
        max_funding_gap = max(result.total_funding_gap for result in scenarios.values())
        min_cash_balance = min(result.min_cash_balance for result in scenarios.values())
        
        if max_funding_gap > 100000:
            risk_assessment.append(
                "High Risk: Extreme funding gaps detected in stress scenarios. Consider contingency financing."
            )
        elif max_funding_gap > 50000:
            risk_assessment.append(
                "Medium Risk: Significant funding gaps possible. Maintain adequate credit facilities."
            )
        else:
            risk_assessment.append(
                "Low Risk: Funding gaps manageable in most scenarios. Focus on working capital optimization."
            )
        
        if min_cash_balance < -50000:
            risk_assessment.append(
                "Critical Warning: Severe negative cash balances possible in stress scenarios."
            )
        elif min_cash_balance < 0:
            risk_assessment.append(
                "Warning: Negative cash balances possible in some stress scenarios."
            )
        
        worst_case_scenario = None
        worst_funding_gap = 0
        for scenario_name, result in scenarios.items():
            if result.total_funding_gap > worst_funding_gap:
                worst_funding_gap = result.total_funding_gap
                worst_case_scenario = scenario_name
        
        if worst_case_scenario and worst_funding_gap > 0:
            risk_assessment.append(
                f"Most Vulnerable Scenario: {worst_case_scenario} with ${worst_funding_gap:,.2f} funding gap."
            )
        
        return risk_assessment

    def _format_detail_name(self, detail_name: str) -> str:
        name_map = {
            "accounts_receivable_collections": "Accounts Receivable Collections",
            "fixed_costs": "Fixed Costs",
            "salaries": "Salaries & Wages",
            "loan_payments": "Loan Payments",
            "inventory_purchases": "Inventory Purchases",
            "taxes": "Taxes",
            "unexpected_expenses": "Unexpected Expenses",
        }
        return name_map.get(detail_name, detail_name.replace("_", " ").title())

    def _get_month_name(self, month_index: int) -> str:
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        if 0 <= month_index < 12:
            return months[month_index]
        return f"Month {month_index + 1}"

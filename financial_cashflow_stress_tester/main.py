#!/usr/bin/env python3
"""
企业现金流压力测试工具
Enterprise Cash Flow Stress Testing Tool

Usage:
  python main.py          # Interactive mode
  python main.py --demo   # Demo mode with sample data (non-interactive)
"""

import sys
import argparse
from typing import List, Dict, Optional
from cashflow_model import CashFlowModel, CashFlowResult
from stress_scenarios import StressScenarioSimulator
from result_analyzer import ResultAnalyzer


class CashFlowStressTesterCLI:
    def __init__(self):
        self.analyzer = ResultAnalyzer()

    def display_welcome(self):
        print("=" * 80)
        print("         企业现金流压力测试工具")
        print("         Enterprise Cash Flow Stress Testing Tool")
        print("=" * 80)
        print()
        print("本工具帮助您模拟和分析企业在不同压力情景下的现金流状况。")
        print("This tool helps you simulate and analyze cash flow under various stress scenarios.")
        print()

    def get_user_input(self) -> Dict:
        print("请输入以下参数（默认值显示在括号中）：")
        print("Please enter the following parameters (default values shown in parentheses):")
        print()
        
        inputs = {}
        
        print("-" * 80)
        print("基本信息 Basic Information")
        print("-" * 80)
        print()
        
        inputs["initial_cash"] = self._get_float_input(
            "初始现金余额 (Initial cash balance) [$100,000]: ",
            default=100000.0
        )
        
        inputs["safety_margin"] = self._get_float_input(
            "安全边际比例（建议融资金额的额外缓冲）(Safety margin for recommended funding) [0.1]: ",
            default=0.1,
            min_value=0.0,
            max_value=1.0
        )
        
        inputs["minimum_cash_threshold"] = self._get_float_input(
            "最低现金阈值（低于此值视为资金紧张）(Minimum cash threshold) [$0]: ",
            default=0.0
        )
        
        print()
        print("-" * 80)
        print("收入计划 Revenue Plan (未来12个月的月度收入)")
        print("-" * 80)
        print()
        
        inputs["revenue_plan"] = self._get_monthly_values(
            "月度收入 (Monthly revenue)",
            default_value=50000.0,
            months=12
        )
        
        inputs["collection_cycle_months"] = self._get_int_input(
            "应收账款回款周期（月）(Accounts receivable collection cycle in months) [2]: ",
            default=2,
            min_value=0,
            max_value=12
        )
        
        print()
        print("-" * 80)
        print("支出计划 Expense Plan (未来12个月的月度支出)")
        print("-" * 80)
        print()
        
        print("固定成本 Fixed Costs:")
        inputs["fixed_costs"] = self._get_monthly_values(
            "月度固定成本 (Monthly fixed cost)",
            default_value=15000.0,
            months=12
        )
        
        print("工资及福利 Salaries & Benefits:")
        inputs["salaries"] = self._get_monthly_values(
            "月度工资 (Monthly salaries)",
            default_value=20000.0,
            months=12
        )
        
        print("贷款还款 Loan Payments:")
        inputs["loan_payments"] = self._get_monthly_values(
            "月度贷款还款 (Monthly loan payment)",
            default_value=5000.0,
            months=12
        )
        
        print("库存采购 Inventory Purchases:")
        inputs["inventory_purchases"] = self._get_monthly_values(
            "月度库存采购 (Monthly inventory purchase)",
            default_value=10000.0,
            months=12
        )
        
        print("税费 Taxes:")
        inputs["taxes"] = self._get_monthly_values(
            "月度税费 (Monthly taxes)",
            default_value=2500.0,
            months=12
        )
        
        print("突发/应急支出 Unexpected/Contingency Expenses:")
        inputs["unexpected_expenses"] = self._get_monthly_values(
            "月度突发支出 (Monthly unexpected expense)",
            default_value=0.0,
            months=12
        )
        
        return inputs

    def run_interactive_mode(self):
        self.display_welcome()
        
        use_sample = self._get_yes_no_input(
            "是否使用示例数据进行演示？(Use sample data for demo?) [Y/n]: ",
            default=True
        )
        
        if use_sample:
            inputs = self._get_sample_inputs()
            print("\n已加载示例数据。(Sample data loaded.)\n")
        else:
            inputs = self.get_user_input()
        
        model = CashFlowModel(
            initial_cash=inputs["initial_cash"],
            revenue_plan=inputs["revenue_plan"],
            collection_cycle_months=inputs["collection_cycle_months"],
            fixed_costs=inputs["fixed_costs"],
            salaries=inputs["salaries"],
            loan_payments=inputs["loan_payments"],
            inventory_purchases=inputs["inventory_purchases"],
            taxes=inputs["taxes"],
            unexpected_expenses=inputs["unexpected_expenses"],
            safety_margin=inputs["safety_margin"],
            minimum_cash_threshold=inputs["minimum_cash_threshold"],
        )
        
        simulator = StressScenarioSimulator(model)
        
        print("\n" + "=" * 80)
        print("运行压力情景模拟... (Running stress scenario simulations...)")
        print("=" * 80 + "\n")
        
        scenarios = simulator.run_all_scenarios()
        
        print("\n" + "=" * 80)
        print("情景比较报告 (Scenario Comparison Report)")
        print("=" * 80 + "\n")
        
        comparison_report = self.analyzer.generate_comparison_report(scenarios)
        print(comparison_report)
        
        print("\n" + "=" * 80)
        print("详细情景分析 (Detailed Scenario Analysis)")
        print("=" * 80 + "\n")
        
        for scenario_name, result in scenarios.items():
            detailed_report = self.analyzer.generate_detailed_report(result)
            print(detailed_report)
            print("\n" + "-" * 80 + "\n")
        
        print("\n" + "=" * 80)
        print("分析完成 (Analysis Complete)")
        print("=" * 80 + "\n")

    def _get_float_input(
        self,
        prompt: str,
        default: float = 0.0,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
    ) -> float:
        while True:
            try:
                user_input = input(prompt).strip()
                if not user_input:
                    return default
                
                value = float(user_input.replace(',', '').replace('$', ''))
                
                if min_value is not None and value < min_value:
                    print(f"值必须大于等于 {min_value}。请重试。")
                    continue
                
                if max_value is not None and value > max_value:
                    print(f"值必须小于等于 {max_value}。请重试。")
                    continue
                
                return value
            except ValueError:
                print(f"无效输入。请输入数字（默认值: {default}）。")

    def _get_int_input(
        self,
        prompt: str,
        default: int = 0,
        min_value: Optional[int] = None,
        max_value: Optional[int] = None,
    ) -> int:
        while True:
            try:
                user_input = input(prompt).strip()
                if not user_input:
                    return default
                
                value = int(user_input)
                
                if min_value is not None and value < min_value:
                    print(f"值必须大于等于 {min_value}。请重试。")
                    continue
                
                if max_value is not None and value > max_value:
                    print(f"值必须小于等于 {max_value}。请重试。")
                    continue
                
                return value
            except ValueError:
                print(f"无效输入。请输入整数（默认值: {default}）。")

    def _get_yes_no_input(self, prompt: str, default: bool = True) -> bool:
        while True:
            user_input = input(prompt).strip().lower()
            if not user_input:
                return default
            
            if user_input in ['y', 'yes', '是']:
                return True
            elif user_input in ['n', 'no', '否']:
                return False
            else:
                print("无效输入。请输入 Y 或 N。")

    def _get_monthly_values(
        self,
        description: str,
        default_value: float,
        months: int = 12,
    ) -> List[float]:
        print(f"\n{description}")
        print("选项:")
        print("  1. 所有月份使用相同值 (Use same value for all months)")
        print("  2. 逐个月份输入 (Enter values month by month)")
        print("  3. 使用默认值 (Use default values)")
        
        choice = self._get_int_input(
            "请选择 (Please choose) [1]: ",
            default=1,
            min_value=1,
            max_value=3
        )
        
        if choice == 1:
            value = self._get_float_input(
                f"输入值 (Enter value) [${default_value:,.2f}]: ",
                default=default_value
            )
            return [value] * months
        
        elif choice == 2:
            values = []
            for i in range(months):
                month_name = self._get_month_name(i)
                value = self._get_float_input(
                    f"{month_name} [${default_value:,.2f}]: ",
                    default=default_value
                )
                values.append(value)
            return values
        
        else:
            return [default_value] * months

    def _get_sample_inputs(self) -> Dict:
        return {
            "initial_cash": 100000.0,
            "safety_margin": 0.1,
            "minimum_cash_threshold": 0.0,
            "revenue_plan": [
                50000.0, 55000.0, 60000.0, 55000.0, 50000.0, 45000.0,
                48000.0, 52000.0, 58000.0, 62000.0, 65000.0, 70000.0
            ],
            "collection_cycle_months": 2,
            "fixed_costs": [15000.0] * 12,
            "salaries": [20000.0] * 12,
            "loan_payments": [5000.0] * 12,
            "inventory_purchases": [
                10000.0, 12000.0, 15000.0, 12000.0, 10000.0, 8000.0,
                9000.0, 11000.0, 13000.0, 14000.0, 15000.0, 16000.0
            ],
            "taxes": [
                2500.0, 2750.0, 3000.0, 2750.0, 2500.0, 2250.0,
                2400.0, 2600.0, 2900.0, 3100.0, 3250.0, 3500.0
            ],
            "unexpected_expenses": [
                0.0, 0.0, 5000.0, 0.0, 0.0, 0.0,
                0.0, 0.0, 0.0, 10000.0, 0.0, 0.0
            ],
        }

    def _get_month_name(self, month_index: int) -> str:
        months = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        if 0 <= month_index < 12:
            return months[month_index]
        return f"Month {month_index + 1}"


    def run_demo_mode(self):
        print("=" * 80)
        print("         企业现金流压力测试工具 - 演示模式")
        print("         Enterprise Cash Flow Stress Testing Tool - Demo Mode")
        print("=" * 80)
        print()
        
        inputs = self._get_sample_inputs()
        
        print("【示例数据说明】")
        print(f"  初始现金: ${inputs['initial_cash']:,.2f}")
        print(f"  安全边际: {inputs['safety_margin']*100:.0f}%")
        print(f"  最低现金阈值: ${inputs['minimum_cash_threshold']:,.2f}")
        print(f"  回款周期: {inputs['collection_cycle_months']} 个月")
        print()
        
        model = CashFlowModel(
            initial_cash=inputs["initial_cash"],
            revenue_plan=inputs["revenue_plan"],
            collection_cycle_months=inputs["collection_cycle_months"],
            fixed_costs=inputs["fixed_costs"],
            salaries=inputs["salaries"],
            loan_payments=inputs["loan_payments"],
            inventory_purchases=inputs["inventory_purchases"],
            taxes=inputs["taxes"],
            unexpected_expenses=inputs["unexpected_expenses"],
            safety_margin=inputs["safety_margin"],
            minimum_cash_threshold=inputs["minimum_cash_threshold"],
        )
        
        simulator = StressScenarioSimulator(model)
        
        print("\n" + "=" * 80)
        print("运行压力情景模拟... (Running stress scenario simulations...)")
        print("=" * 80 + "\n")
        
        scenarios = simulator.run_all_scenarios()
        
        print("\n" + "=" * 80)
        print("情景比较报告 (Scenario Comparison Report)")
        print("=" * 80 + "\n")
        
        comparison_report = self.analyzer.generate_comparison_report(scenarios)
        print(comparison_report)
        
        print("\n" + "=" * 80)
        print("详细情景分析 (Detailed Scenario Analysis)")
        print("=" * 80 + "\n")
        
        for scenario_name, result in scenarios.items():
            detailed_report = self.analyzer.generate_detailed_report(result)
            print(detailed_report)
            print("\n" + "-" * 80 + "\n")
        
        print("\n" + "=" * 80)
        print("分析完成 (Analysis Complete)")
        print("=" * 80 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="企业现金流压力测试工具 / Enterprise Cash Flow Stress Testing Tool"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="运行演示模式（使用示例数据，非交互式）/ Run demo mode (with sample data, non-interactive)"
    )
    
    args = parser.parse_args()
    
    cli = CashFlowStressTesterCLI()
    
    if args.demo:
        cli.run_demo_mode()
    else:
        cli.run_interactive_mode()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
测试脚本 - 验证现金流压力测试工具核心计算逻辑
Test script - Verify core calculation logic of cash flow stress testing tool

包含:
1. 应收账款回款逻辑专项验证
2. 12个月月度现金流详细表
3. 资金缺口公式验证
4. 建议融资金额公式验证
5. 5个压力情景对比
"""

from cashflow_model import CashFlowModel, CashFlowResult, ScenarioType
from stress_scenarios import StressScenarioSimulator
from result_analyzer import ResultAnalyzer


def get_validation_data():
    """
    获取验证用的固定小数据
    使用简化数据以便于手动验证
    """
    return {
        "initial_cash": 50000.0,
        "safety_margin": 0.1,
        "minimum_cash_threshold": 10000.0,
        "revenue_plan": [
            120000.0, 90000.0, 60000.0, 30000.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        "collection_cycle_months": 3,
        "fixed_costs": [10000.0] * 12,
        "salaries": [15000.0] * 12,
        "loan_payments": [5000.0] * 12,
        "inventory_purchases": [
            8000.0, 6000.0, 4000.0, 2000.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        "taxes": [
            6000.0, 4500.0, 3000.0, 1500.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
        "unexpected_expenses": [
            0.0, 0.0, 0.0, 20000.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ],
    }


def print_monthly_table(result: CashFlowResult, revenue_plan: list, title: str = "月度现金流详细表"):
    """
    打印详细的月度现金流表
    包含：月份、期初现金、当月确认收入、当月实际回款、
    固定成本、工资、贷款还款、库存采购、税费、突发支出、
    净现金流、期末现金余额
    """
    print("\n" + "=" * 180)
    print(f"{title:^180}")
    print("=" * 180)
    
    header = (
        f"{'月份':<6} {'期初现金':<15} {'当月收入':<15} {'实际回款':<15} "
        f"{'固定成本':<12} {'工资':<12} {'贷款还款':<12} {'库存采购':<12} "
        f"{'税费':<12} {'突发支出':<12} {'净现金流':<15} {'期末现金':<15}"
    )
    print(header)
    print("-" * 180)
    
    for i, mcf in enumerate(result.monthly_cash_flows):
        month_revenue = revenue_plan[i] if i < len(revenue_plan) else 0.0
        
        actual_collection = mcf.cash_inflows
        
        fixed_costs = mcf.cash_outflow_details.get("fixed_costs", 0.0)
        salaries = mcf.cash_outflow_details.get("salaries", 0.0)
        loan_payments = mcf.cash_outflow_details.get("loan_payments", 0.0)
        inventory = mcf.cash_outflow_details.get("inventory_purchases", 0.0)
        taxes = mcf.cash_outflow_details.get("taxes", 0.0)
        unexpected = mcf.cash_outflow_details.get("unexpected_expenses", 0.0)
        
        row = (
            f"{mcf.month:<6} "
            f"${mcf.beginning_cash:,.2f}".ljust(15) + " "
            f"${month_revenue:,.2f}".ljust(15) + " "
            f"${actual_collection:,.2f}".ljust(15) + " "
            f"${fixed_costs:,.2f}".ljust(12) + " "
            f"${salaries:,.2f}".ljust(12) + " "
            f"${loan_payments:,.2f}".ljust(12) + " "
            f"${inventory:,.2f}".ljust(12) + " "
            f"${taxes:,.2f}".ljust(12) + " "
            f"${unexpected:,.2f}".ljust(12) + " "
            f"${mcf.net_cash_flow:,.2f}".ljust(15) + " "
            f"${mcf.ending_cash:,.2f}".ljust(15)
        )
        print(row)
    
    print("=" * 180)


def validate_accounts_receivable_logic():
    """
    专门验证应收账款回款逻辑
    例子：1月收入120000、回款周期3个月
    说明每个月实际回款怎么分摊
    """
    print("\n" + "=" * 100)
    print(f"{'【第一部分】应收账款回款逻辑专项验证':^100}")
    print("=" * 100)
    
    print("\n【测试案例】")
    print("  - 1月确认收入: $120,000")
    print("  - 2月确认收入: $90,000")
    print("  - 3月确认收入: $60,000")
    print("  - 4月确认收入: $30,000")
    print("  - 回款周期: 3个月（即每月回款前3个月收入的各1/3）")
    
    print("\n【期望的回款分摊规则】")
    print("  根据3个月回款周期，当月确认的收入会在接下来的3个月内平均分摊回款：")
    print("  - 1月收入$120,000 → 在2月、3月、4月各回款$40,000 (120,000 ÷ 3)")
    print("  - 2月收入$90,000 → 在3月、4月、5月各回款$30,000 (90,000 ÷ 3)")
    print("  - 3月收入$60,000 → 在4月、5月、6月各回款$20,000 (60,000 ÷ 3)")
    print("  - 4月收入$30,000 → 在5月、6月、7月各回款$10,000 (30,000 ÷ 3)")
    
    print("\n【期望的月度回款明细】")
    print("  1月(Month 1): 无回款（无之前月份的收入）")
    print("  2月(Month 2): $40,000（来自1月收入的1/3）")
    print("  3月(Month 3): $40,000（1月） + $30,000（2月） = $70,000")
    print("  4月(Month 4): $40,000（1月） + $30,000（2月） + $20,000（3月） = $90,000")
    print("  5月(Month 5): $30,000（2月） + $20,000（3月） + $10,000（4月） = $60,000")
    print("  6月(Month 6): $20,000（3月） + $10,000（4月） = $30,000（5、6月无收入）")
    print("  7月(Month 7): $10,000（4月） = $10,000")
    print("  8月及以后: 无回款")
    
    model = CashFlowModel(
        initial_cash=0.0,
        revenue_plan=[120000.0, 90000.0, 60000.0, 30000.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        collection_cycle_months=3,
        fixed_costs=[0.0] * 12,
        salaries=[0.0] * 12,
        loan_payments=[0.0] * 12,
        inventory_purchases=[0.0] * 12,
        taxes=[0.0] * 12,
        unexpected_expenses=[0.0] * 12,
    )
    
    result = model.simulate_cash_flow()
    
    print("\n【实际计算结果验证】")
    print("-" * 100)
    print(f"{'月份':<8} {'确认收入':<15} {'实际回款':<15} {'期望值':<15} {'状态':<10}")
    print("-" * 100)
    
    expected_collections = [
        0.0,      # Month 1
        40000.0,  # Month 2
        70000.0,  # Month 3
        90000.0,  # Month 4
        60000.0,  # Month 5
        30000.0,  # Month 6
        10000.0,  # Month 7
        0.0,      # Month 8
        0.0,      # Month 9
        0.0,      # Month 10
        0.0,      # Month 11
        0.0,      # Month 12
    ]
    
    all_match = True
    for i, mcf in enumerate(result.monthly_cash_flows):
        month_revenue = model.revenue_plan[i] if i < len(model.revenue_plan) else 0.0
        actual = mcf.cash_inflows
        expected = expected_collections[i]
        
        is_match = "✓ 匹配" if abs(actual - expected) < 0.01 else "✗ 不匹配"
        if abs(actual - expected) >= 0.01:
            all_match = False
        
        print(
            f"{mcf.month:<8} "
            f"${month_revenue:,.2f}".ljust(15) + " "
            f"${actual:,.2f}".ljust(15) + " "
            f"${expected:,.2f}".ljust(15) + " "
            f"{is_match}"
        )
    
    print("-" * 100)
    if all_match:
        print("✓ 应收账款回款逻辑验证通过！所有月份的回款计算正确。")
    else:
        print("✗ 应收账款回款逻辑验证失败！请检查计算逻辑。")
    
    return all_match


def validate_funding_calculations():
    """
    验证资金缺口、现金断裂月份、建议融资金额的计算
    区分最大资金缺口和累计缺口
    """
    print("\n" + "=" * 120)
    print(f"{'【第三部分】资金计算逻辑验证':^120}")
    print("=" * 120)
    
    data = get_validation_data()
    
    model = CashFlowModel(
        initial_cash=data["initial_cash"],
        revenue_plan=data["revenue_plan"],
        collection_cycle_months=data["collection_cycle_months"],
        fixed_costs=data["fixed_costs"],
        salaries=data["salaries"],
        loan_payments=data["loan_payments"],
        inventory_purchases=data["inventory_purchases"],
        taxes=data["taxes"],
        unexpected_expenses=data["unexpected_expenses"],
        safety_margin=data["safety_margin"],
        minimum_cash_threshold=data["minimum_cash_threshold"],
    )
    
    result = model.simulate_cash_flow()
    
    print("\n【参数设置】")
    print(f"  初始现金: ${data['initial_cash']:,.2f}")
    print(f"  最低现金阈值: ${data['minimum_cash_threshold']:,.2f}")
    print(f"  安全边际比例: {data['safety_margin']*100:.0f}%")
    
    print("\n【计算逻辑说明】")
    print("  1. 最低现金余额 = 所有月份期末现金余额的最小值")
    print("  2. 现金断裂月份 = 期末现金余额 < 最低现金阈值的月份")
    print("  3. 最大资金缺口（一次性融资需要）= max(最低现金阈值 - 最低现金余额, 0)")
    print("     - 说明：融资是一次性注入期初的，只需覆盖最差月份的缺口")
    print("  4. 累计缺口（风险暴露参考）= Σ max(最低现金阈值 - 期末现金余额, 0)")
    print("     - 说明：这是所有月份缺口的累加，仅用于风险暴露分析，不代表一次性融资金额")
    print("  5. 建议融资金额 = 最大资金缺口 × (1 + 安全边际比例)")
    print("     或 = 最大资金缺口 + 最大资金缺口 × 安全边际比例")
    
    print("\n【月度现金余额分析】")
    print("-" * 100)
    print(f"{'月份':<8} {'期末现金':<15} {'是否低于阈值':<20} {'单月缺口':<15}")
    print("-" * 100)
    
    min_cash = float('inf')
    cumulative_gap = 0.0
    for mcf in result.monthly_cash_flows:
        below_threshold = mcf.ending_cash < data["minimum_cash_threshold"]
        monthly_gap = max(data["minimum_cash_threshold"] - mcf.ending_cash, 0)
        min_cash = min(min_cash, mcf.ending_cash)
        cumulative_gap += monthly_gap
        
        status = "✓ 正常" if not below_threshold else "✗ 低于阈值"
        gap_str = f"${monthly_gap:,.2f}" if monthly_gap > 0 else "-"
        
        print(
            f"{mcf.month:<8} "
            f"${mcf.ending_cash:,.2f}".ljust(15) + " "
            f"{status:<20} "
            f"{gap_str}"
        )
    
    print("-" * 100)
    
    print("\n【关键指标计算验证】")
    
    print("\n  1. 最低现金余额:")
    actual_min_cash = result.min_cash_balance
    expected_min_cash = min_cash
    print(f"    计算值: ${actual_min_cash:,.2f}")
    print(f"    验证值: ${expected_min_cash:,.2f}")
    min_cash_match = abs(actual_min_cash - expected_min_cash) < 0.01
    print(f"    状态: {'✓ 匹配' if min_cash_match else '✗ 不匹配'}")
    
    print("\n  2. 现金断裂月份:")
    actual_neg_months = result.months_with_negative_cash
    expected_neg_months = [
        mcf.month for mcf in result.monthly_cash_flows 
        if mcf.ending_cash < data["minimum_cash_threshold"]
    ]
    print(f"    计算值: {actual_neg_months}")
    print(f"    验证值: {expected_neg_months}")
    neg_months_match = actual_neg_months == expected_neg_months
    print(f"    状态: {'✓ 匹配' if neg_months_match else '✗ 不匹配'}")
    
    print("\n  3. 最大资金缺口（一次性融资需要）:")
    print(f"    公式: max(最低现金阈值 - 最低现金余额, 0)")
    print(f"         = max(${data['minimum_cash_threshold']:,.2f} - (${min_cash:,.2f}), 0)")
    print(f"         = max(${data['minimum_cash_threshold'] - min_cash:,.2f}, 0)")
    actual_gap = result.total_funding_gap
    expected_gap = max(data["minimum_cash_threshold"] - min_cash, 0.0)
    print(f"         = ${expected_gap:,.2f}")
    print(f"    计算值: ${actual_gap:,.2f}")
    print(f"    验证值: ${expected_gap:,.2f}")
    gap_match = abs(actual_gap - expected_gap) < 0.01
    print(f"    状态: {'✓ 匹配' if gap_match else '✗ 不匹配'}")
    
    print("\n  4. 累计缺口（风险暴露参考）:")
    print(f"    公式: Σ max(最低现金阈值 - 期末现金余额, 0)  （所有月份）")
    print(f"         = ${cumulative_gap:,.2f}")
    actual_cumulative = result.cumulative_funding_gap
    print(f"    计算值: ${actual_cumulative:,.2f}")
    print(f"    验证值: ${cumulative_gap:,.2f}")
    cumulative_match = abs(actual_cumulative - cumulative_gap) < 0.01
    print(f"    状态: {'✓ 匹配' if cumulative_match else '✗ 不匹配'}")
    
    print("\n  5. 建议融资金额:")
    print(f"    公式: 最大资金缺口 × (1 + 安全边际比例)")
    print(f"         = ${expected_gap:,.2f} × (1 + {data['safety_margin']})")
    print(f"         = ${expected_gap:,.2f} × {1 + data['safety_margin']}")
    actual_funding = result.recommended_funding
    expected_funding = expected_gap * (1 + data["safety_margin"])
    print(f"         = ${expected_funding:,.2f}")
    print(f"    或公式: 最大资金缺口 + 最大资金缺口 × 安全边际比例")
    print(f"         = ${expected_gap:,.2f} + ${expected_gap:,.2f} × {data['safety_margin']}")
    print(f"         = ${expected_gap:,.2f} + ${expected_gap * data['safety_margin']:,.2f}")
    print(f"         = ${expected_funding:,.2f}")
    print(f"    计算值: ${actual_funding:,.2f}")
    print(f"    验证值: ${expected_funding:,.2f}")
    funding_match = abs(actual_funding - expected_funding) < 0.01
    print(f"    状态: {'✓ 匹配' if funding_match else '✗ 不匹配'}")
    
    all_match = min_cash_match and neg_months_match and gap_match and cumulative_match and funding_match
    
    return all_match, result, data


def validate_stress_scenarios():
    """
    验证5个压力情景的关键结果
    并与基准情景对比
    """
    print("\n" + "=" * 140)
    print(f"{'【第四部分】压力情景验证与对比':^140}")
    print("=" * 140)
    
    data = get_validation_data()
    
    base_model = CashFlowModel(
        initial_cash=data["initial_cash"],
        revenue_plan=data["revenue_plan"],
        collection_cycle_months=data["collection_cycle_months"],
        fixed_costs=data["fixed_costs"],
        salaries=data["salaries"],
        loan_payments=data["loan_payments"],
        inventory_purchases=data["inventory_purchases"],
        taxes=data["taxes"],
        unexpected_expenses=data["unexpected_expenses"],
        safety_margin=data["safety_margin"],
        minimum_cash_threshold=data["minimum_cash_threshold"],
    )
    
    simulator = StressScenarioSimulator(base_model)
    
    scenarios = {
        "基准情景": simulator.run_baseline_scenario(),
        "回款延迟": simulator.run_delayed_collection_scenario(delay_months=2),
        "收入下降": simulator.run_revenue_decline_scenario(decline_percentage=0.3),
        "成本上涨": simulator.run_cost_increase_scenario(increase_percentage=0.2),
        "贷款提前还款": simulator.run_loan_prepayment_scenario(prepayment_amount=30000, prepayment_month=3),
        "客户坏账": simulator.run_bad_debt_scenario(bad_debt_percentage=0.25, bad_debt_month=1),
    }
    
    baseline = scenarios["基准情景"]
    
    print("\n【情景说明】")
    print("  1. 基准情景: 正常业务情况")
    print("  2. 回款延迟: 回款周期增加2个月（从3个月变为5个月）")
    print("  3. 收入下降: 所有月份收入下降30%")
    print("  4. 成本上涨: 固定成本和库存采购上涨20%")
    print("  5. 贷款提前还款: 第4月额外还款$30,000")
    print("  6. 客户坏账: 2月确认的收入有25%无法收回")
    
    print("\n【关键指标对比表】")
    print("=" * 140)
    header = (
        f"{'情景':<15} {'现金断裂月份':<25} {'最低现金余额':<18} "
        f"{'最大资金缺口':<18} {'累计缺口':<18} {'建议融资金额':<20} {'与基准差异':<18}"
    )
    print(header)
    print("-" * 140)
    print("说明: 最大资金缺口 = 一次性融资需要 | 累计缺口 = 风险暴露参考（非一次性融资）")
    print("-" * 140)
    
    for scenario_name, result in scenarios.items():
        neg_months_str = str(result.months_with_negative_cash) if result.months_with_negative_cash else "无"
        
        funding_diff = result.recommended_funding - baseline.recommended_funding
        diff_str = f"+${funding_diff:,.0f}" if funding_diff > 0 else f"${funding_diff:,.0f}"
        
        row = (
            f"{scenario_name:<15} "
            f"{neg_months_str:<25} "
            f"${result.min_cash_balance:,.0f}".ljust(18) + " "
            f"${result.total_funding_gap:,.0f}".ljust(18) + " "
            f"${result.cumulative_funding_gap:,.0f}".ljust(18) + " "
            f"${result.recommended_funding:,.0f}".ljust(20) + " "
            f"{diff_str}".ljust(18)
        )
        print(row)
    
    print("=" * 140)
    
    print("\n【情景影响深度分析】")
    print("-" * 100)
    
    for scenario_name, result in scenarios.items():
        if scenario_name == "基准情景":
            continue
        
        print(f"\n  ▶ {scenario_name} 相对于基准情景的影响:")
        
        min_cash_diff = result.min_cash_balance - baseline.min_cash_balance
        if min_cash_diff < 0:
            print(f"    - 最低现金余额恶化: ${abs(min_cash_diff):,.0f}")
        elif min_cash_diff > 0:
            print(f"    - 最低现金余额改善: ${min_cash_diff:,.0f}")
        else:
            print(f"    - 最低现金余额无变化")
        
        neg_month_diff = len(result.months_with_negative_cash) - len(baseline.months_with_negative_cash)
        if neg_month_diff > 0:
            print(f"    - 现金断裂月份增加: {neg_month_diff} 个月")
        elif neg_month_diff < 0:
            print(f"    - 现金断裂月份减少: {abs(neg_month_diff)} 个月")
        else:
            print(f"    - 现金断裂月份无变化")
        
        funding_diff = result.recommended_funding - baseline.recommended_funding
        if funding_diff > 0:
            print(f"    - 建议融资金额增加: ${funding_diff:,.0f}")
        elif funding_diff < 0:
            print(f"    - 建议融资金额减少: ${abs(funding_diff):,.0f}")
        else:
            print(f"    - 建议融资金额无变化")
    
    print("\n" + "-" * 100)
    
    worst_scenario = max(scenarios.items(), key=lambda x: x[1].total_funding_gap)
    print(f"\n  ⚠️  最脆弱情景: {worst_scenario[0]}")
    print(f"     最大资金缺口: ${worst_scenario[1].total_funding_gap:,.0f}")
    print(f"     累计缺口: ${worst_scenario[1].cumulative_funding_gap:,.0f}")
    print(f"     建议融资: ${worst_scenario[1].recommended_funding:,.0f}")
    
    return scenarios, baseline


def main():
    print("\n" + "=" * 120)
    print(f"{'企业现金流压力测试工具 - 核心计算逻辑验证报告':^120}")
    print("=" * 120)
    
    ar_valid = validate_accounts_receivable_logic()
    
    print("\n" + "=" * 120)
    print(f"{'【第二部分】12个月月度现金流详细表':^120}")
    print("=" * 120)
    
    data = get_validation_data()
    
    model = CashFlowModel(
        initial_cash=data["initial_cash"],
        revenue_plan=data["revenue_plan"],
        collection_cycle_months=data["collection_cycle_months"],
        fixed_costs=data["fixed_costs"],
        salaries=data["salaries"],
        loan_payments=data["loan_payments"],
        inventory_purchases=data["inventory_purchases"],
        taxes=data["taxes"],
        unexpected_expenses=data["unexpected_expenses"],
        safety_margin=data["safety_margin"],
        minimum_cash_threshold=data["minimum_cash_threshold"],
    )
    
    result = model.simulate_cash_flow()
    print_monthly_table(result, data["revenue_plan"])
    
    funding_valid, result, data = validate_funding_calculations()
    
    scenarios, baseline = validate_stress_scenarios()
    
    print("\n" + "=" * 120)
    print(f"{'验证总结':^120}")
    print("=" * 120)
    
    print(f"\n  应收账款回款逻辑: {'✓ 通过' if ar_valid else '✗ 失败'}")
    print(f"  资金计算逻辑: {'✓ 通过' if funding_valid else '✗ 失败'}")
    
    if ar_valid and funding_valid:
        print("\n  ✓ 所有核心计算验证通过！")
        print("\n  【关键公式确认】")
        print("    - 最大资金缺口（一次性融资）= max(最低现金阈值 - 最低现金余额, 0)")
        print("    - 累计缺口（风险参考）= Σ max(最低现金阈值 - 期末现金余额, 0)")
        print("    - 建议融资金额 = 最大资金缺口 × (1 + 安全边际比例)")
        return True
    else:
        print("\n  ✗ 部分验证失败，请检查上述问题。")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

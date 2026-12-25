# ADR-0001: 金额统一使用 Decimal 与 ROUND_HALF_UP

- 状态：已采纳（Accepted）
- 日期：2026-05-12
- 决策人：OrderHub 核心组

## 背景

订单、优惠券与发票都涉及十进制小数。早期原型使用 `float`，在对账时出现过 `0.1 + 0.2 = 0.30000000000000004` 以及折扣后合计与「小计 − 折扣」相差 0.01 元的问题。财务要求金额计算必须与人工核算完全一致。

## 决策

1. 所有金额使用 `decimal.Decimal`，禁止用 `float` 参与金额运算。
2. 每个金额结果都通过 `orderhub.utils.to_money()` 量化为两位小数，舍入方式为 `ROUND_HALF_UP`（四舍五入，0.005 → 0.01）。
3. 折扣金额**先舍入**到分，再从（已舍入的）小计中扣除，保证 `subtotal - discount == payable`。
4. 币种固定为 CNY；`currency` 字段保留用于未来扩展。

## 后果

- 正面：消除浮点误差；折扣、合计、发票金额三者永远自洽；对账差异为 0。
- 负面：每次运算需要显式量化，代码略繁琐；与外部系统交换数据时需序列化为字符串而不是浮点数。
- 相关实现：`orderhub/utils.py::to_money`、`PricingEngine.apply_coupon`（issue #1 修复）、`orderhub-billing` 的发票行金额计算。

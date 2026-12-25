# Runbook: 折扣金额与合计不一致（Discount Mismatch）

- 适用版本：0.9.x 及更早版本（1.0.0 已修复 issue #1）
- 严重级别：P3（对账差异） / 涉及批量活动时升为 P2
- 值班群：`#ops-orderhub`

## 症状

财务或客服反馈：订单报价里「折扣」显示为 `1.01`，但合计比「小计 − 折扣」多出或多出 0.01 元；或发票金额与订单 `total` 相差 0.001 的倍数。

## 排查步骤

1. 取订单的 `subtotal`、`discount`、`shipping`、`total`，验证 `subtotal - discount + shipping == total`。
2. 若 `discount` 含有三位以上小数（例如 `1.005`），说明命中了 issue #1：百分比折扣未按分舍入。
3. 抽样统计受影响订单：按优惠券码分组，重点检查 15%、10% 等会产生三位小数的折扣比例。
4. 若差异只出现在含运费订单，检查是否命中了 issue #12（`total` 未加 `shipping`）。

## 处置

1. 受影响订单的 `discount` 以 `ROUND_HALF_UP` 重新量化为两位小数，再重算 `total = subtotal - discount + shipping`。
2. 对已开票订单，在 `orderhub-billing` 走红字发票 / 调整单流程（详见该私有仓库 `docs/refund-policy.md`）。
3. 若当日差异订单超过 50 笔，升级为 P2 并通知财务负责人。

## 预防

- 1.0.0 起 `apply_coupon()` 在计算折扣后立即 `to_money()`，并新增回归测试 `tests/test_pricing_rounding.py`
- 发布前用 `python -m unittest discover -s tests -v` 确认 `test_pricing_rounding` 通过

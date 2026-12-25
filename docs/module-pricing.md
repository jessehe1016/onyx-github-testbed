# Pricing 模块

源码：`orderhub/pricing.py` ・ 测试：`tests/test_pricing.py` 及 `tests/test_pricing_*.py` 回归测试

Pricing 负责优惠券校验、折扣计算与订单报价。金额一律使用 `Decimal`（CNY，2 位小数），并在**每一步**金额结果上调用 `to_money()` 量化。

## 报价公式

```text
subtotal = Σ(unit_price × quantity)                # to_money()
discount = percent_off: to_money(subtotal × percent_off / 100)
           amount_off : to_money(min(amount_off, subtotal))
payable  = to_money(subtotal - discount)
total    = to_money(payable + shipping_fee)        # 1.0.0 起包含运费
```

`PricingEngine.quote()` 返回：

| 键 | 含义 |
| --- | --- |
| `subtotal` | 行项目小计 |
| `discount` | 折扣金额（无券时为 `0.00`） |
| `shipping` | 运费（默认 `0.00`，不得为负） |
| `total` | 应付合计 = `subtotal - discount + shipping` |

## 优惠券（`Coupon`）

- `percent_off` 与 `amount_off` **必须且只能**提供一个；百分比范围 `1–100`，固定金额必须 `> 0`
- `min_subtotal`：订单小计低于门槛时 `apply_coupon()` 抛出 `PricingError`（错误信息 `Order subtotal does not meet the coupon minimum`）
- `active=False` 的券不可用（`Coupon is not active`）
- `valid_from` / `valid_until` 为闭区间日期；`is_active_on(day)` 判断券在指定日期是否有效
- 优惠码查找**大小写不敏感**、忽略首尾空格（1.0.0 起）：注册 `SAVE15` 后可用 `save15` 或 `  Save15 ` 核销
- 未注册的优惠码抛 `PricingError("Unknown coupon: ...")`

## 舍入规则与示例

折扣先按 `ROUND_HALF_UP` 舍入到分，再参与合计计算，避免「展示的折扣 + 合计」对不上账：

| 场景 | 计算 | 结果 |
| --- | --- | --- |
| 小计 33.33，15% 折扣 | 33.33 × 15% = 4.9995 → 舍入 | discount = 5.00，payable = 28.33 |
| 小计 10.05，10% 折扣 | 10.05 × 10% = 1.005 → 舍入 | discount = 1.01，payable = 9.04 |
| 小计 80.00，减 20 元券 | min(20.00, 80.00) | discount = 20.00，payable = 60.00 |
| 小计 12.50，减 20 元券 | min(20.00, 12.50) | discount = 12.50，payable = 0.00 |
| 小计 199.00 + 运费 12.00，15% 券 | 199.00 − 29.85 + 12.00 | total = 181.15 |

## 多券叠加

v1.0 每个订单**只支持一张优惠券**（`quote()` 仅接受单个 `coupon_code`）。支持叠加的需求见 issue #3，设计方案与测试在开放中的 PR「feat(pricing): support stacking multiple coupons」分支上评审，尚未合入 `main`。

## 已知问题

- **issue #17（open）**：`apply_coupon()` 接受 `day` 参数但**未校验** `valid_from` / `valid_until`，过期或尚未生效的券仍可核销；`is_active_on()` 已实现但未被调用。修复前上层不得依赖该参数做有效期拦截。
- issue #1（已修复，1.0.0）：百分比折扣未四舍五入到分 → 现在折扣与合计均 `to_money()`。
- issue #9（已修复，1.0.0）：优惠码大小写敏感 → 现在统一 `strip().upper()` 归一化。
- issue #12（已修复，1.0.0）：`quote()["total"]` 未含运费 → 现在 `total = payable + shipping`。

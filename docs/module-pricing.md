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

## 多券叠加（提案，PR「feat(pricing): support stacking multiple coupons」评审中）

> 本节内容只存在于该开放 PR 的分支上，**尚未合入 `main`**；`main` 上的 `quote()` 仍只接受单张优惠券（issue #3 保持 open）。

新增方法：`PricingEngine.apply_coupons(subtotal, codes, day=None) -> (total_discount, payable)`。

规则：

1. 按传入顺序**逐张**核销：每张券以前一张券抵扣后的 `payable` 作为新的计算基数；
2. 单笔订单最多叠加 `MAX_STACKED_COUPONS = 3` 张券；
3. 同一优惠码（忽略大小写与空格后）不能重复出现；
4. 空列表、重复券、超过 3 张、任一券无效（未注册 / `active=False` / 未达 `min_subtotal`）均抛 `PricingError`；
5. 累计折扣不会超过小计：`total_discount <= subtotal`，`payable >= 0.00`；
6. 顺序敏感：先百分比后固定金额与先固定金额后百分比结果不同。

示例（小计 200.00）：

| 叠加顺序 | 计算过程 | 累计折扣 | 应付 |
| --- | --- | --- | --- |
| `SAVE15` → `MINUS20` | 先 15%：200.00 × 15% = 30.00，余 170.00；再减 20.00 | 50.00 | 150.00 |
| `MINUS20` → `SAVE15` | 先减 20.00，余 180.00；再 15%：27.00 | 47.00 | 153.00 |
| `MINUS20` → `SAVE15`（小计 110） | 110 − 20 = 90，低于 `SAVE15` 的 100 门槛 → `PricingError` | — | — |

测试：`tests/test_pricing_stacking.py`。后续工作：在 `quote()` 中增加 `coupon_codes` 参数（`quote_multi`），并评估与 `orderhub-billing` 折扣分摊逻辑的兼容性。

## 已知问题

- **issue #17（open）**：`apply_coupon()` 接受 `day` 参数但**未校验** `valid_from` / `valid_until`，过期或尚未生效的券仍可核销；`is_active_on()` 已实现但未被调用。修复前上层不得依赖该参数做有效期拦截。
- issue #1（已修复，1.0.0）：百分比折扣未四舍五入到分 → 现在折扣与合计均 `to_money()`。
- issue #9（已修复，1.0.0）：优惠码大小写敏感 → 现在统一 `strip().upper()` 归一化。
- issue #12（已修复，1.0.0）：`quote()["total"]` 未含运费 → 现在 `total = payable + shipping`。

# FAQ（常见问题）

### 1. 为什么金额全部用 `Decimal`，而不是 `float`？

浮点数无法精确表示 0.1、0.05 等十进制小数，累加后会出现 `0.30000000000000004` 之类的误差，导致对账差一分钱。OrderHub 所有金额使用 `Decimal` 并经 `to_money()` 以 `ROUND_HALF_UP` 保留两位小数，详见 `docs/adr/0001-use-decimal-for-money.md`。

### 2. 优惠码区分大小写吗？

不区分。1.0.0 起 `PricingEngine` 在注册与核销时都会对优惠码执行 `strip().upper()`，因此 `SAVE15`、`save15`、` Save15 ` 等价（由 issue #9 的修复引入）。

### 3. 百分比折扣怎么舍入？能举个例子吗？

先算折扣再四舍五入到分：小计 33.33 使用 15% 券，折扣 33.33 × 15% = 4.9995 → `5.00`，应付 `28.33`；小计 10.05 使用 10% 券，折扣 1.005 → `1.01`，应付 `9.04`。

### 4. 运费计入订单合计吗？

计入。1.0.0 起 `quote()["total"] = subtotal - discount + shipping_fee`（修复 issue #12 之前，`total` 漏加了运费）。

### 5. 低库存阈值默认是多少？可以配置吗？

默认 `5`（`available <= 5` 即进入 `low_stock()` 清单）。1.0.0 起可在构造时传入 `Inventory(catalog, low_stock_threshold=20)` 配置（issue #11）。

### 6. 已支付的订单可以直接取消吗？

不可以。状态机禁止 `paid → cancelled`，只有 `pending` 订单可以 `cancel()`；已支付订单必须走退款流程（`paid → refunded`，签收后则 `delivered → refunded`），退款规则位于私有仓库 `orderhub-billing` 的 `docs/refund-policy.md`。

### 7. 为什么在公开仓库里找不到 Billing / Analytics / Admin 的源码和文档？

这三个模块属于敏感域，按数据分级拆分到了独立的**私有仓库**：`orderhub-billing`（finance-billing 小组可见）、`orderhub-analytics`（analytics 小组可见）、`orderhub-admin`（仅仓库所有者）。公开仓库只保留核心四模块与公开文档，设计原因见 `docs/adr/0002-split-private-modules-into-separate-repositories.md`。

### 8. 订单长时间停留在 `pending` 怎么办？

先按 `docs/runbooks/order-stuck-in-pending.md` 排查：确认支付回调是否到达、库存预占是否卡住，再按决策树重放回调或释放预占；超过 30 分钟未恢复需升级到 `#ops-orderhub` 值班。

### 9. 优惠券为什么过了有效期还能用？

这是已知缺陷 **issue #17**：`apply_coupon()` 目前忽略 `valid_from` / `valid_until`，仅 `is_active_on()` 实现了有效期判断但未被调用。修复前请在上层业务代码自行校验有效期。

### 10. 审计日志里为什么会出现用户完整邮箱？

这是已知安全问题 **issue #8**（open）。`SECURITY.md` 要求脱敏为 `a***@example.com`，但 `Order.audit_entry()` 仍输出明文邮箱，修复前禁止直接落库到生产审计表。

### 11. 订单的 `created_at` 是本地时间还是 UTC？

目前是服务器本地时间且不带时区（issue #14，open），跨时区部署会出现偏差；UTC 修复正在 PR 评审中。`orderhub-analytics` 的所有指标日切按 UTC 零点计算，因此在下游聚合前必须确认上游时间基准。

### 12. 如何支持多币种？

v1.x 不支持，issue #15 已关闭为 not planned；所有金额固定为 CNY。

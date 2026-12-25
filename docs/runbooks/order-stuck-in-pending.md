# Runbook: 订单长时间停留在 `pending`

- 适用版本：1.0.0 及以上
- 严重级别：P2（单笔 / 少量）→ P1（超过 20 笔或影响支付高峰）
- 响应时限：告警后 15 分钟内响应，30 分钟内恢复或升级
- 值班群：`#ops-orderhub`；升级联系人见私有仓库 `orderhub-admin` 的 `docs/notes/oncall-escalation.txt`

## 告警条件

- 每日巡检（`docs/notes/ops-checklist.txt` 第 A.1 项）：`pending` 超过 15 分钟的订单数 > 5
- 监控告警：`orders_pending_age_p15m > 5` 持续 5 分钟

## 第一步：判断卡在哪个环节

正常情况下订单从 `pending` 到 `paid` 的链路是：

```text
创建订单(pending) → 预占库存(reserved+) → 拉起支付 → 支付回调 → transition("paid") → 出库 commit()
```

按以下顺序检查：

1. **支付回调是否到达**：查询支付回调日志中该 `order_id` 的记录（关键字 `payment_callback`）。
   - 没有回调 → 跳到第 2 步
   - 有回调但订单仍为 `pending` → 跳到第 3 步
2. **用户是否只是未支付**：核对支付网关订单状态。若网关显示「未支付」，属于正常放弃，超过 30 分钟按「超时取消」处理（见下）。
3. **回调处理是否失败**：查看应用日志中该 `order_id` 的异常堆栈。
   - `Illegal transition for order ...: paid -> paid` → 重复回调，可忽略（幂等）
   - `Insufficient stock` → 支付成功但库存不足，进入第 4 步
   - 其他异常 → 修复后重放回调
4. **库存预占是否卡住**：`Inventory.snapshot()` 中该 SKU 的 `reserved` 长期大于 0 且订单未支付。

## 第二步：处置决策树

| 场景 | 处置动作 |
| --- | --- |
| 网关未支付，且创建超过 30 分钟 | `order.cancel("payment timeout")`，随后 `inventory.release(sku, qty)` 释放预占 |
| 网关已支付，回调未到达 | 从支付网关控制台重放回调（幂等），确认订单变为 `paid` 后执行 `inventory.commit()` |
| 网关已支付，回调处理异常已修复 | 重放回调；若订单已 `cancelled`（超时取消），走退款流程而非强行改状态 |
| 支付成功但库存不足 | 不重试扣减；联系客服改派或取消并退款，退款流程见 `orderhub-billing/docs/refund-policy.md` |
| 重复回调导致状态冲突 | 忽略即可，状态机已保证 `paid` 不再接受 `paid` 迁移 |

> 禁止直接改库把订单状态从 `pending` 改为 `paid`：必须通过回调重放或退款流程，保证 `history` 与库存计数器一致。

## 第三步：验证恢复

1. 订单状态为 `paid`（或已取消并释放库存）
2. `Inventory.snapshot()` 中 `available >= 0` 且 `reserved` 与未出库订单数量一致
3. 审计日志中该订单的最终状态正确（注意：在 issue #8 修复前，审计导出必须开启邮箱脱敏）
4. 在事件通道回报处理结果，并更新 issue（若为新根因，请新建 Issue 并附时间线）

## 常见根因与关联记录

| 根因 | 关联 Issue / PR | 说明 |
| --- | --- | --- |
| 并发预占导致超卖，部分 `pending` 订单无法出库 | issue #2 / PR "fix(inventory): guard stock reservation with a lock" | 2026-10-03 闪购事故，见 `docs/notes/incident-2026-10-03.txt` |
| 时间戳使用本地时间导致日切统计异常 | issue #14（评审中） | 与 pending 超时判定相关，等待 UTC 修复合并 |
| 支付回调重复 | — | 状态机幂等，无需处理 |

## 升级路径

- 30 分钟内无法定位 → 升级至平台负责人（`jessehe1016`）
- 涉及资金 / 发票调整 → 同步 `#finance-ops`，按 `orderhub-billing` 的退款与红字发票规则处理
- 超过 100 笔订单受影响 → 按 P0 事故处理并拉群复盘

# 订单状态机（Order State Machine）

本文档回答 issue #7 中的问题：「已支付（paid）的订单能否直接取消？」——**不能**，只能通过退款流程流转到 `refunded`。

## 状态一览

| 状态 | 中文 | 是否终态 | 说明 |
| --- | --- | --- | --- |
| `pending` | 待支付 | 否 | 订单已创建、库存已预占，等待支付回调 |
| `paid` | 已支付 | 否 | 支付成功，等待发货；库存预留仍占用 |
| `shipped` | 已发货 | 否 | 已出库（`Inventory.commit()`），运输中 |
| `delivered` | 已签收 | 否 | 客户签收，进入售后窗口 |
| `cancelled` | 已取消 | **是** | 仅从 `pending` 进入；取消时须 `Inventory.release()` |
| `refunded` | 已退款 | **是** | 从 `paid`（发货前退款）或 `delivered`（签收后退款）进入 |

## 迁移图

```text
                paid ──────► shipped ──────► delivered
               ▲   │                            │
               │   └──────────► refunded ◄──────┘
               │                   ▲
  pending ─────┤                   │ (发货前退款)
     │         │
     └────► cancelled              
  （仅 pending 可直接取消）
```

## 迁移表（与 `orderhub.orders.TRANSITIONS` 一一对应）

| 当前 | 允许迁移到 | 业务约束 |
| --- | --- | --- |
| `pending` | `paid`, `cancelled` | 仅 `pending` 可 `add_line()`；支付超时 30 分钟自动取消并释放预留 |
| `paid` | `shipped`, `refunded` | **禁止** `paid → cancelled`；取消诉求必须走退款（`refunded`）或先发货再走售后退款 |
| `shipped` | `delivered` | 运输中不可取消、不可退款，只能等待签收后处理 |
| `delivered` | `refunded` | 签收后 14 天内可申请退款；超出 14 天须财务特批（规则详见私有仓库 `orderhub-billing` 的 `docs/refund-policy.md`） |
| `cancelled` | — | 终态，不可恢复 |
| `refunded` | — | 终态，不可恢复 |

任何不在表中的迁移都会抛出：

```text
OrderError: Illegal transition for order ORD-2026-0001: paid -> cancelled
```

## 取消与退款规则

1. **待支付订单（`pending`）**：调用 `order.cancel(reason)` 进入 `cancelled`，随后必须 `inventory.release(sku, qty)` 释放预占；超过 30 分钟未支付的回调超时也按此处理。
2. **已支付未发货（`paid`）**：不允许 `cancel()`。由客服或用户发起退款，`transition("refunded")` 并调用 `Inventory.release()`；如已预占未出库，库存回到可售。
3. **已发货（`shipped`）**：不能取消；等待签收后按售后政策处理。
4. **已签收（`delivered`）**：14 天内可 `transition("refunded")`；已出库库存不回补（除非质检可二次销售）。
5. **终态**：`cancelled` 与 `refunded` 不接受任何迁移，重复回调等操作必须幂等忽略。

## 代码示例

```python
from orderhub.orders import Order, OrderError

order = Order(order_id="ORD-2026-0007", customer_email="alice@example.com")
order.transition("paid")
try:
    order.cancel("customer request")
except OrderError as exc:
    print(exc)  # Only pending orders can be cancelled directly; paid orders must be refunded...

# 正确做法：已支付订单走退款
order.transition("refunded")
```

## 与其他主题的关联

- 卡在 `pending` 的排查与回调重放：`docs/runbooks/order-stuck-in-pending.md`
- 时间戳时区：状态迁移历史中的时间目前使用本地时间（issue #14），UTC 修复正在评审
- 审计日志：状态变化会写入 `history` 与 `audit_entry()`；邮箱脱敏问题见 issue #8
- 退款金额计算（含折扣分摊、发票红冲）在私有仓库 `orderhub-billing` 中维护，公开仓库不包含其规则细节

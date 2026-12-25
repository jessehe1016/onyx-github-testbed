# Orders 模块

源码：`orderhub/orders.py` ・ 测试：`tests/test_orders.py`

Orders 管理订单聚合根：行项目、金额汇总、状态机、历史轨迹与审计日志。

## 金额

```text
line.amount = to_money(unit_price × quantity)
subtotal    = to_money(Σ line.amount)
total       = to_money(subtotal - discount + shipping_fee)
```

`discount` 由 Pricing 引擎计算后写入订单；`shipping_fee` 默认为 `0.00`。

## 状态机

| 当前状态 | 允许迁移到 | 说明 |
| --- | --- | --- |
| `pending` | `paid`、`cancelled` | 仅 `pending` 状态允许 `add_line()` |
| `paid` | `shipped`、`refunded` | **不允许**直接 `paid → cancelled`，必须走退款流程 |
| `shipped` | `delivered` | 运输中不可取消 |
| `delivered` | `refunded` | 签收后 14 天内可申请退款（退款规则在 `orderhub-billing` 私有仓库） |
| `cancelled` | — | 终态 |
| `refunded` | — | 终态 |

非法迁移抛出 `OrderError("Illegal transition for order ...")`。完整状态图与业务规则见 `docs/order-state-machine.md`。

## 审计日志

`Order.audit_entry()` 当前输出：

```text
order=ORD-2026-0001 customer=alice@example.com status=pending total=427.90
```

**已知安全问题（issue #8，open）**：审计行包含完整明文邮箱，违反 `SECURITY.md` 的脱敏要求。目标格式为 `customer=a***@example.com`（首字符 + `***@` + 域名）；修复前生产环境禁止直接落库该输出。

## 时间戳

**已知缺陷（issue #14，open）**：`created_at` 默认使用 `datetime.now()`（服务器本地时间、无时区），`history` 中的时间也没有 UTC 标记。在跨时区部署或统计日切（例如 `orderhub-analytics` 按 UTC 零点切分）时会产生偏差。修复 PR「fix(orders): store created_at in UTC」正在评审中，方案是统一使用 `orderhub.utils.utc_now()` 生成带时区的 UTC 时间（`+00:00`），JSON 序列化保留偏移量。

## 不变量

- `order_id` 非空；`customer_email` 至少包含 `@`
- 行项目数量必须为正整数，单价为两位小数 `Decimal`
- 只有 `pending` 状态可以追加行项目
- 每次状态迁移都会在 `history` 追加一条记录

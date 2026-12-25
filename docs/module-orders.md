# Orders 模块

源码：`orderhub/orders.py` ・ 测试：`tests/test_orders.py`、`tests/test_orders_utc.py`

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

## 时间戳（UTC，本 PR 修复 issue #14）

本分支将订单时间统一为带时区的 UTC：

- `created_at` 默认由 `orderhub.utils.utc_now()` 生成，`tzinfo` 为 `timezone.utc`，偏移量 `+00:00`；
- `transition()` 追加的 `history` 记录同样使用 `utc_now()`；
- `to_dict()` 的 `created_at` 保留 `+00:00` 偏移，例如 `2026-12-01T08:30:00+00:00`；
- 调用方显式传入的 `created_at` 原样保留（兼容历史数据导入）。

修复前（`main` 当前行为）使用 `datetime.now()`（服务器本地时间、无时区），跨时区部署或按 UTC 零点日切（`orderhub-analytics` 指标口径）时会产生偏差。回归测试：`tests/test_orders_utc.py`。

## 不变量

- `order_id` 非空；`customer_email` 至少包含 `@`
- 行项目数量必须为正整数，单价为两位小数 `Decimal`
- 只有 `pending` 状态可以追加行项目
- 每次状态迁移都会在 `history` 追加一条记录

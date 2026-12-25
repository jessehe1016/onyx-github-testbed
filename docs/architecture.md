# Architecture

OrderHub Core 采用「薄领域内核 + 内存存储适配器」的架构：四个领域模块只依赖 Python 标准库，状态保存在进程内存中，便于嵌入 CLI、批处理任务或测试。

## 模块边界

```text
┌──────────────────────────────────────────────────────────────┐
│                        orderhub.cli                          │
│                     (demo / 运维入口)                         │
└───────────────┬──────────────────────────┬───────────────────┘
                │                          │
        ┌───────▼────────┐       ┌─────────▼─────────┐
        │    Pricing     │       │      Orders       │
        │  Coupon/Quote  │◄──────┤ 状态机 / 审计日志  │
        └───────┬────────┘       └─────────┬─────────┘
                │                          │
        ┌───────▼────────┐       ┌─────────▼─────────┐
        │   Inventory    │──────►│      Catalog      │
        │  现货/预留/可售  │       │  SKU / Product    │
        └────────────────┘       └───────────────────┘
```

| 模块 | 源码 | 职责 | 不负责 |
| --- | --- | --- | --- |
| Catalog | `orderhub/catalog.py` | 商品主数据、SKU 归一化、上下架、搜索、slug | 价格计算、库存 |
| Pricing | `orderhub/pricing.py` | 优惠券校验、折扣计算、报价单（小计/折扣/运费/合计） | 库存扣减、订单状态 |
| Inventory | `orderhub/inventory.py` | 现货（on_hand）、预留（reserved）、可售（available）、低库存清单 | 价格、订单状态 |
| Orders | `orderhub/orders.py` | 订单行、金额汇总、状态机、历史记录、审计日志 | 优惠券规则、库存写入 |

## 关键数据流

1. **报价**：`PricingEngine.subtotal()` 汇总行项目 → `apply_coupon()` 计算折扣 → `quote()` 加上 `shipping_fee` 得到 `total`。
2. **下单**：`Order` 在 `pending` 状态可追加 `OrderLine`；支付回调触发 `transition("paid")`，同时由 Inventory 将预留转为出库（`commit`）。
3. **取消**：仅 `pending` 订单可直接 `cancel()`；`paid` 及之后的状态必须走退款流程（见 `docs/order-state-machine.md`）。
4. **审计**：`Order.audit_entry()` 生成审计行；按照 `SECURITY.md`，邮箱必须脱敏后再落库。

## 金额与精度

- 所有金额使用 `Decimal`，统一经 `orderhub.utils.to_money()` 量化到 2 位小数，舍入方式为 `ROUND_HALF_UP`（见 `docs/adr/0001-use-decimal-for-money.md`）。
- 币种仅支持 CNY；多币种能力见 issue #15（已关闭为 not planned）。

## 仓库与访问边界

OrderHub 的代码与文档分布在四个仓库中：

| 仓库 | 可见性 | 内容 | 访问范围 |
| --- | --- | --- | --- |
| `onyx-github-testbed` | Public | 核心四模块源码、公开文档、Issue、PR | 所有人 |
| `orderhub-billing` | Private | Billing 模块（发票、退款、对账） | finance-billing 小组 |
| `orderhub-analytics` | Private | Analytics 模块（GMV、留存、报表） | analytics 小组 |
| `orderhub-admin` | Private | Admin 模块（特性开关、租户配置、运维） | 仅仓库所有者 |

拆分原因见 `docs/adr/0002-split-private-modules-into-separate-repositories.md`。

## 非目标（Non-goals）

- 不提供持久化数据库适配器（由上层服务负责）
- 不处理支付网关通信（订单只消费支付回调结果）
- 不做多租户隔离（租户配置在私有 `orderhub-admin` 仓库）

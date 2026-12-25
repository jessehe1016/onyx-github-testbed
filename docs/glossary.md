# Glossary（术语表）

| 术语 | 英文 | 含义 |
| --- | --- | --- |
| SKU | Stock Keeping Unit | 最小库存单位编码，Catalog 中唯一，写入时统一大写（如 `SKU-1001`） |
| slug | URL slug | 由商品名称生成的 URL 友好标识，小写、连字符分隔 |
| 小计 | subtotal | 所有订单行 `unit_price × quantity` 之和 |
| 折扣 | discount | 优惠券抵扣金额，经 `to_money()` 舍入到分 |
| 运费 | shipping fee | 配送费用，默认 0，不得为负 |
| 合计 | total | `subtotal - discount + shipping_fee` |
| 现货 | on_hand | 仓库中实际存在的库存数量 |
| 预留 | reserved | 已被待支付 / 待出库订单锁定、尚未出库的数量 |
| 可售 | available | `on_hand - reserved`，可被新订单预占的数量 |
| 超卖 | oversell | 并发预占导致 `reserved > on_hand`、可售数量为负的事故（见 issue #2） |
| 低库存阈值 | low_stock_threshold | `available` 不高于该值时进入低库存清单，默认 5 |
| 订单状态 | status | `pending`（待支付）、`paid`（已支付）、`shipped`（已发货）、`delivered`（已签收）、`cancelled`（已取消）、`refunded`（已退款） |
| 终态 | terminal state | 不可再迁移的状态：`cancelled`、`refunded` |
| GMV | Gross Merchandise Value | 成交总额：已支付订单金额之和，剔除 `cancelled` 与 `refunded` 订单（口径定义在私有仓库 `orderhub-analytics`） |
| 活跃客户 | active customer | 最近 30 天内有已支付订单的客户 |
| 留存 Cohort | cohort | 按首次下单周分组的客户群，第 N 周留存 = 该周仍下单的客户占比 |
| 对账 | reconciliation | 每日 02:00 UTC 核对支付流水、发票与总账，差异阈值 ¥0.01（规则在 `orderhub-billing`） |
| 审计日志 | audit log | 记录订单关键操作的行文本，邮箱必须脱敏（`a***@example.com`） |
| ACL | Access Control List | 访问控制列表；本项目通过仓库可见性 + 协作者权限控制模块访问范围 |
| ADR | Architecture Decision Record | 架构决策记录，位于 `docs/adr/` |

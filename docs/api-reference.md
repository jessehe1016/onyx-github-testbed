# API Reference

本文件列出 `orderhub` 包的公共类与方法。所有金额均为 `Decimal`（CNY，2 位小数）。

## `orderhub.utils`

| 函数 | 签名 | 说明 |
| --- | --- | --- |
| `to_money` | `to_money(value) -> Decimal` | 转为两位小数 `Decimal`，`ROUND_HALF_UP` |
| `utc_now` | `utc_now() -> datetime` | 当前 UTC 时间（带时区） |
| `format_dt` | `format_dt(value) -> str` | 格式化为 `YYYY-MM-DD HH:MM:SS` |

## `orderhub.catalog`

### `Product(sku, name, price, currency="CNY", category="general", active=True)`

- `Product.slug`（只读属性）：由 `name` 生成 URL slug。1.0.0 起对非 ASCII 名称使用 `item-<sha1 前 8 位>` 回退（见 `docs/module-catalog.md`、issue #5）。

### `Catalog(products=())`

| 方法 | 返回 | 异常 |
| --- | --- | --- |
| `add(product)` | `Product` | `CatalogError`（SKU 为空 / 重复、价格 ≤ 0） |
| `get(sku)` | `Product` | `KeyError` |
| `list_active(category=None)` | `List[Product]` | — |
| `search(keyword)` | `List[Product]` | — |
| `deactivate(sku)` | `Product` | `KeyError` |
| `len(catalog)` / `sku in catalog` | `int` / `bool` | — |

## `orderhub.pricing`

### `Coupon(code, percent_off=None, amount_off=None, min_subtotal=0, valid_from=None, valid_until=None, active=True)`

- 必须且只能提供 `percent_off`（1–100 的整数）或 `amount_off`（> 0）
- `is_active_on(day: date) -> bool`：判断券在 `day` 是否有效（闭区间）

### `PricingEngine(coupons=())`

| 方法 | 返回 | 说明 |
| --- | --- | --- |
| `register_coupon(coupon)` | `None` | 注册或替换优惠券；优惠码按 `strip().upper()` 归一化（1.0.0 起） |
| `coupons()` | `List[Coupon]` | 已注册的券 |
| `subtotal(items)` | `Decimal` | `items` 为 `(unit_price, quantity)` 可迭代对象 |
| `apply_coupon(subtotal, code, day=None)` | `(discount, payable)` | 折扣先 `to_money()` 再相减；`day` 目前未参与有效期校验（issue #17） |
| `quote(items, coupon_code=None, shipping_fee=0, day=None)` | `dict` | 返回 `subtotal / discount / shipping / total`；`total = subtotal - discount + shipping` |

## `orderhub.inventory`

### `Inventory(catalog, low_stock_threshold=5)`（1.0.0 起支持阈值参数，见 issue #11）

| 方法 | 返回 | 说明 |
| --- | --- | --- |
| `set_stock(sku, quantity)` | `StockItem` | 设置现货；`quantity < 0` 抛 `InventoryError` |
| `get_item(sku)` | `StockItem` | 无记录抛 `InventoryError` |
| `reserve(sku, quantity)` | `StockItem` | 原子预占（1.0.0 起加锁）；不足抛 `InventoryError` |
| `release(sku, quantity)` | `StockItem` | 释放预留 |
| `commit(sku, quantity)` | `StockItem` | 出库：同时扣减 `reserved` 与 `on_hand` |
| `low_stock()` | `List[StockItem]` | `available <= low_stock_threshold` |
| `snapshot()` | `dict` | 库存快照 |

## `orderhub.orders`

### `OrderLine(sku, unit_price, quantity)`

- `amount`：`to_money(unit_price × quantity)`

### `Order(order_id, customer_email, lines=[], shipping_fee=0, discount=0, status="pending", created_at=<now>, history=[])`

| 方法 / 属性 | 返回 | 说明 |
| --- | --- | --- |
| `subtotal` | `Decimal` | 行项目合计 |
| `total` | `Decimal` | `subtotal - discount + shipping_fee` |
| `add_line(line)` | `None` | 仅 `pending` 状态允许 |
| `transition(new_status)` | `None` | 按 `TRANSITIONS` 表校验，非法迁移抛 `OrderError` |
| `cancel(reason="")` | `None` | 仅 `pending` 可直接取消 |
| `audit_entry()` | `str` | 审计行（issue #8：当前含明文邮箱） |
| `to_dict()` | `dict` | JSON 友好字典 |

### 状态迁移表 `TRANSITIONS`

```python
{"pending": ("paid", "cancelled"), "paid": ("shipped", "refunded"),
 "shipped": ("delivered",), "delivered": ("refunded",),
 "cancelled": (), "refunded": ()}
```

## `orderhub.cli`

```bash
python -m orderhub.cli demo   # 输出示例目录、报价、库存快照与订单 JSON
```

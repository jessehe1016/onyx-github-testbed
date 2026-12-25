# Inventory 模块

源码：`orderhub/inventory.py` ・ 测试：`tests/test_inventory.py`、`tests/test_inventory_concurrency.py`、`tests/test_inventory_threshold.py`

Inventory 维护每个 SKU 的库存计数器：

| 计数器 | 含义 |
| --- | --- |
| `on_hand` | 仓库现货总数 |
| `reserved` | 已被待支付 / 待出库订单预留的数量 |
| `available` | 可售数量 = `on_hand - reserved` |

## 操作语义

| 方法 | 说明 | 失败条件 |
| --- | --- | --- |
| `set_stock(sku, quantity)` | 设置现货绝对值；SKU 必须存在于 Catalog | 未知 SKU 抛 `KeyError`；`quantity < 0` 抛 `InventoryError` |
| `reserve(sku, quantity)` | 为待支付订单预占库存，`reserved += quantity` | `quantity <= 0` 或无库存记录或 `available < quantity` |
| `release(sku, quantity)` | 订单取消时释放预留，`reserved -= quantity` | `reserved < quantity` |
| `commit(sku, quantity)` | 订单出库：`reserved -= quantity` 且 `on_hand -= quantity` | `reserved < quantity` 或 `on_hand < quantity` |
| `low_stock()` | 返回 `available <= low_stock_threshold` 的条目，按 SKU 排序 | — |
| `snapshot()` | 返回 `{sku: {on_hand, reserved, available}}` 纯字典快照 | — |

## 低库存阈值（1.0.0 起可配置）

```python
inventory = Inventory(catalog)                      # 默认阈值 5
inventory = Inventory(catalog, low_stock_threshold=20)  # 大促期间提前告警
```

- `low_stock_threshold` 必须是非负整数（`bool`、`float`、字符串均抛 `InventoryError`）
- `available <= low_stock_threshold` 即进入 `low_stock()` 清单
- 默认值 `DEFAULT_LOW_STOCK_THRESHOLD = 5`
- 该能力由 issue #11 的修复引入（`feat(inventory): configurable low-stock threshold`），回归测试为 `tests/test_inventory_threshold.py`

## 并发安全

`reserve()` 的「检查可用量 → 写入预留」必须是原子操作。1.0.0 起 `Inventory` 使用一把可重入锁（`threading.RLock`）保护 `set_stock / reserve / release / commit / low_stock / snapshot`，修复了 issue #2 的并发超卖问题（2026-10-03 闪购中 `SKU-1042` 超卖 37 件，事故复盘见 `docs/notes/incident-2026-10-03.txt`）。

回归测试 `tests/test_inventory_concurrency.py` 通过覆盖 `_post_check_hook()`（生产代码中为空操作，仅作测试缝隙）拉长竞态窗口：两个线程同时预占最后 1 件库存时恰好一个成功、另一个收到 `InventoryError`，`available` 永不为负。

## 不变量

- `on_hand >= 0`，`reserved >= 0`，`reserved <= on_hand`，因此 `available >= 0` 恒成立
- `commit` 是唯一同时减少 `on_hand` 与 `reserved` 的操作
- 所有写操作在锁内完成，读快照 `snapshot()` 返回副本，外部修改不影响内部状态

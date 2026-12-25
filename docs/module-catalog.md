# Catalog 模块

源码：`orderhub/catalog.py` ・ 测试：`tests/test_catalog.py`

Catalog 保存商品主数据。每个商品由唯一的 **SKU** 标识（写入时自动 `strip().upper()`），并带有名称、售价（`Decimal`，2 位小数）、币种、分类与上下架标记。

## 核心类型

### `Product`

| 字段 / 属性 | 说明 |
| --- | --- |
| `sku` | 唯一编码，自动转大写；例：`SKU-1001` |
| `name` | 展示名称，可包含中文、空格与符号 |
| `price` | 售价，`to_money()` 量化为 2 位小数，必须 > 0 |
| `currency` | 默认 `CNY`（v1.x 仅支持人民币） |
| `category` | 分类，默认 `general` |
| `active` | 是否上架，默认 `True` |
| `slug` | 由 `name` 派生的 URL 友好标识（见下） |

### `Catalog`

| 方法 | 行为 |
| --- | --- |
| `add(product)` | 校验 SKU 非空、价格 > 0、SKU 不重复；重复时抛 `CatalogError` |
| `get(sku)` | 按 SKU 查询（大小写不敏感），不存在抛 `KeyError` |
| `list_active(category=None)` | 返回上架商品，可按分类过滤，按 SKU 排序 |
| `search(keyword)` | 对 SKU 与名称做大小写不敏感子串匹配；空关键字返回 `[]` |
| `deactivate(sku)` | 下架商品（保留记录） |

## slug 生成规则

当前实现只保留 ASCII 字母与数字：将 `[^a-z0-9]+` 替换为 `-` 并去掉首尾 `-`。

| 名称 | slug |
| --- | --- |
| `Wireless Earbuds` | `wireless-earbuds` |
| `USB-C Cable 1m` | `usb-c-cable-1m` |

**已知缺陷（issue #5）**：名称中若不含 ASCII 字母或数字（例如纯中文名称「无线耳机」），`slug` 会得到空字符串。修复方案讨论见 issue #5 与关联 PR。

## 不变量

- 同一 SKU 在目录内唯一；SKU 查询对大小写与首尾空格不敏感
- 商品价格始终为正的两位小数 `Decimal`
- `slug` 是纯函数：不依赖外部状态，同一名称结果稳定

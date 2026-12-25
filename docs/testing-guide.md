# Testing Guide

## 运行测试

```bash
python -m unittest discover -s tests -v      # 全量
python -m unittest tests.test_pricing -v     # 单个模块
python -m unittest discover -s tests -p "test_pricing_*.py" -v   # 匹配模式
```

CI（`.github/workflows/ci.yml`）在 Python 3.10 / 3.11 / 3.12 三个版本上运行 `compileall`、全量单元测试与 `python -m orderhub.cli demo`。

## 测试约定

1. 使用标准库 `unittest`，不引入第三方测试框架
2. 测试文件放在 `tests/`，命名为 `test_<module>.py`（基线）或 `test_<module>_<topic>.py`（专项回归）
3. 每个缺陷修复 PR 必须新增**至少一个**回归测试文件，且测试在修复前失败、修复后通过
4. 测试数据中的金额一律用字符串构造 `Decimal("12.34")`，禁止用浮点字面量比较
5. 涉及时间、并发的测试必须可重复：时间注入固定日期；并发用 `_post_check_hook` + `threading` 控制交错

## 回归测试索引

| Issue | 主题 | 回归测试文件 | 状态 |
| --- | --- | --- | --- |
| #1 | 折扣金额舍入到分 | `tests/test_pricing_rounding.py` | 已合入（1.0.0） |
| #2 | 并发预占库存超卖 | `tests/test_inventory_concurrency.py` | 已合入（1.0.0） |
| #5 | 非 ASCII 名称 slug | `tests/test_catalog_slugs.py` | 已合入（1.0.0） |
| #9 | 优惠码大小写不敏感 | `tests/test_pricing_coupon_codes.py` | 已合入（1.0.0） |
| #11 | 低库存阈值可配置 | `tests/test_inventory_threshold.py` | 已合入（1.0.0） |
| #12 | 合计包含运费 | `tests/test_pricing_shipping.py` | 已合入（1.0.0） |
| #3 | 多券叠加 | `tests/test_pricing_stacking.py` | 开放 PR 中 |
| #6 | 订单导出 CSV | `tests/test_export.py` | 草稿 PR 中 |
| #14 | 订单时间戳 UTC | `tests/test_orders_utc.py` | 开放 PR 中 |

> 说明：上表中「已合入」的测试文件位于 `main`；「开放 PR 中 / 草稿 PR 中」的测试文件只存在于对应 PR 分支，尚未合并到 `main`。

## 已知测试缺口

- `apply_coupon()` 的有效期校验（issue #17）尚无测试覆盖
- `audit_entry()` 的邮箱脱敏（issue #8）尚无回归测试
- 未引入静态类型检查（mypy）与 lint（ruff），当前仅做 `compileall` 语法检查

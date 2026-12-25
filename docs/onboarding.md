# Onboarding：本地开发环境指南

欢迎加入 OrderHub！按本文档 10 分钟即可跑通本地环境。若遇到问题，请先在 `docs/faq.md` 查找，再到 Issue 区提问（标签 `question`）。

## 1. 前置条件

- Python **3.10 及以上**（推荐 3.11；CI 覆盖 3.10 / 3.11 / 3.12）
- Git
- 无需数据库、无需 Docker、无需安装任何第三方依赖（运行时零依赖）

## 2. 获取代码

```bash
git clone https://github.com/jessehe1016/onyx-github-testbed.git
cd onyx-github-testbed
git checkout main && git pull
```

> 私有模块（Billing / Analytics / Admin）位于独立仓库，新人默认**没有**访问权限；需要时由导师提交权限申请，由仓库所有者邀请。见 `docs/security-policy.md`。

## 3. 创建虚拟环境

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

## 4. 运行测试与演示

```bash
python -m unittest discover -s tests -v
python -m orderhub.cli demo
```

预期结果：

- 全部单元测试通过（基线 40 个，1.0.0 合并回归测试后超过 55 个）
- `demo` 输出一段 JSON，包含 `catalog`、`quote`、`inventory`、`order` 四个部分；`quote.total` = `subtotal - discount + shipping`

也可以使用 `Makefile`：`make test`、`make demo`、`make compile`。

## 5. 代码地图（从哪里读起）

| 顺序 | 文件 | 为什么先读它 |
| --- | --- | --- |
| 1 | `orderhub/utils.py` | 理解 `to_money()` 与 `ROUND_HALF_UP` 约定 |
| 2 | `orderhub/catalog.py` | 最简单的领域对象，理解 SKU 归一化与 slug |
| 3 | `orderhub/pricing.py` | 金额计算核心，注意折扣先舍入再相减 |
| 4 | `orderhub/inventory.py` | 理解 on_hand / reserved / available 与锁 |
| 5 | `orderhub/orders.py` | 状态机与审计日志 |
| 6 | `docs/architecture.md` | 把四个模块串起来 |

## 6. 第一个贡献（Good First Issue）

1. 在 Issues 中挑选带 `good first issue` 标签且未被认领的任务（例如文档类 issue）
2. 从 `main` 切出分支：`git checkout -b docs/issue-<编号>-<描述>`
3. 修改并本地跑通全部测试
4. 按 `.github/pull_request_template.md` 填写 PR 描述，使用 `Closes #<编号>` 关联 Issue
5. 等待 CI 通过与 CODEOWNERS 评审

## 7. 常见坑

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'orderhub'` | 不在仓库根目录执行 | `cd` 到仓库根目录后再运行 |
| 测试里金额比较失败 | 用了 `float` 字面量 | 改用 `Decimal("12.34")` |
| `Unknown coupon: save15` | 0.9.x 优惠码大小写敏感 | 升级到包含 issue #9 修复的版本 |
| `Illegal transition ... paid -> cancelled` | 状态机不允许已支付订单直接取消 | 走退款流程，见 `docs/order-state-machine.md` |

## 8. 求助渠道

- 文档：`docs/` 目录与 `docs/faq.md`
- 问题：GitHub Issues（模板：Bug report / Feature request）
- 值班：`#ops-orderhub`（仅生产故障）

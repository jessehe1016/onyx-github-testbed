# OrderHub Core (`onyx-github-testbed`)

OrderHub 是一个面向中小电商团队的轻量订单管理核心，覆盖四个领域模块：**Catalog（商品目录）**、**Pricing（定价与优惠券）**、**Inventory（库存）** 与 **Orders（订单生命周期）**。项目只依赖 Python 标准库，`python -m unittest` 即可运行全部测试。

> 本仓库同时是 **Onyx GitHub 连接器测试床** 的公开主仓库：包含可运行代码、文档素材、Issue / Pull Request 语料与多个分支，用于验证 Onyx 的文档索引、PR/Issue 检索、分支选择与权限同步能力。

## 功能概览

- 商品主数据管理：SKU 校验、分类检索、上下架、URL slug 生成
- 报价与优惠券：百分比折扣、固定金额抵扣、最低消费门槛、报价单（含运费）
- 库存：现货 / 预留 / 可售数量，预占、释放与出库扣减，低库存清单
- 订单：行项目、金额汇总、状态机（pending → paid → shipped → delivered / cancelled / refunded）与审计日志

## 仓库结构

```text
onyx-github-testbed/
├── README.md                  # 本文件
├── CHANGELOG.md               # 版本变更记录
├── CONTRIBUTING.md            # 贡献指南
├── CODEOWNERS                 # 模块负责人
├── SECURITY.md                # 安全策略与漏洞报告流程
├── LICENSE                    # MIT
├── pyproject.toml             # 项目元数据（仅元数据，无第三方依赖）
├── Makefile                   # 常用本地命令
├── orderhub/                  # 核心源码（Python 包）
├── tests/                     # 单元测试与回归测试
├── scripts/                   # 演示与运维脚本
├── docs/                      # 文档（Markdown / 文本 / RST / MDX）
└── .github/                   # CI 工作流与 Issue / PR 模板
```

## 快速开始

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m unittest discover -s tests -v
python -m orderhub.cli demo
```

`python -m orderhub.cli demo` 会创建一份示例商品目录、注册优惠券并输出一笔含运费的报价。

## 文档索引

| 文档 | 说明 |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | 总体架构、模块边界与数据流 |
| [docs/onboarding.md](docs/onboarding.md) | 本地开发入门（新人第一步） |
| [docs/module-catalog.md](docs/module-catalog.md) | Catalog 模块说明 |
| [docs/module-pricing.md](docs/module-pricing.md) | Pricing 模块说明 |
| [docs/module-inventory.md](docs/module-inventory.md) | Inventory 模块说明 |
| [docs/module-orders.md](docs/module-orders.md) | Orders 模块说明 |
| [docs/order-state-machine.md](docs/order-state-machine.md) | 订单状态机与取消 / 退款规则 |
| [docs/api-reference.md](docs/api-reference.md) | 公共 API 参考 |
| [docs/testing-guide.md](docs/testing-guide.md) | 测试规范与回归测试约定 |
| [docs/release-process.md](docs/release-process.md) | 发布流程（SemVer / 分支 / 标签） |
| [docs/faq.md](docs/faq.md) | 常见问题 |
| [docs/glossary.md](docs/glossary.md) | 术语表 |
| [docs/security-policy.md](docs/security-policy.md) | 数据分级与审计日志脱敏要求 |
| [docs/runbooks/order-stuck-in-pending.md](docs/runbooks/order-stuck-in-pending.md) | 运维手册：订单长时间停留在 pending |
| [docs/adr/0001-use-decimal-for-money.md](docs/adr/0001-use-decimal-for-money.md) | ADR-0001：金额统一使用 Decimal |
| [docs/adr/0002-split-private-modules-into-separate-repositories.md](docs/adr/0002-split-private-modules-into-separate-repositories.md) | ADR-0002：私有模块拆分为独立仓库的访问控制设计 |

## 关联的私有模块仓库

以下模块位于独立的私有仓库中，仅对获得授权的小组成员可见，**不在本公开仓库内**：

| 模块 | 仓库 | 可见范围 |
| --- | --- | --- |
| Billing（开票、退款、对账） | `jessehe1016/orderhub-billing` | finance-billing 小组 |
| Analytics（GMV、留存、报表） | `jessehe1016/orderhub-analytics` | analytics 小组 |
| Admin（特性开关、租户配置、运维） | `jessehe1016/orderhub-admin` | 仅仓库所有者 |

拆分原因与权限模型见 [docs/adr/0002-split-private-modules-into-separate-repositories.md](docs/adr/0002-split-private-modules-into-separate-repositories.md)。

## 许可证

[MIT](LICENSE)

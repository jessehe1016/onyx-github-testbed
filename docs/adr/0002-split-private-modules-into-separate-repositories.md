# ADR-0002: 私有模块拆分为独立仓库实现访问隔离

- 状态：已采纳（Accepted）
- 日期：2026-11-08
- 决策人：OrderHub 核心组、安全负责人

## 背景

OrderHub 的 Billing（发票、退款、对账）、Analytics（GMV、留存、报表）与 Admin（特性开关、租户配置、密钥处理）包含敏感业务规则。公司要求：

- 所有研发都可以阅读核心代码与公开文档；
- 只有 finance-billing 小组可以阅读 Billing 规则；
- 只有 analytics 小组可以阅读指标口径；
- 只有仓库所有者可以阅读 Admin 运维手册与密钥处理流程。

GitHub 的访问控制粒度是**仓库级**的：同一个仓库内无法对某个目录设置「仅部分协作者可读」。`CODEOWNERS` 只决定谁必须评审 PR，并不限制读取；分支保护也只限制写入。

## 决策

按数据分级把仓库拆为四个：

| 仓库 | 可见性 | 模块 | 协作者 |
| --- | --- | --- | --- |
| `onyx-github-testbed` | Public | Core（Catalog / Pricing / Inventory / Orders）与公开文档 | 所有人可读 |
| `orderhub-billing` | Private | Billing：`invoice.py`、`refund.py`、`ledger.py` 及规则文档 | 所有者 `451074008@qq.com`（jessehe1016）、`jessehe1016@gmail.com`（write） |
| `orderhub-analytics` | Private | Analytics：`metrics.py`、`cohorts.py`、`reports.py` 及口径文档 | 所有者、`cy@klryun.com`（协作者邀请，GitHub 个人仓库仅支持 write） |
| `orderhub-admin` | Private | Admin：`feature_flags.py`、`tenants.py`、`ops.py` 及运维手册 | 仅所有者 `451074008@qq.com` |

公开仓库只通过文档（本 ADR、`docs/architecture.md`、`docs/faq.md`）描述私有模块的**边界**，不复制其内部规则。

## 后果

- 正面：读权限与数据分级一一对应；每个仓库的 Issue / PR / 文档天然继承同一访问边界；便于外部知识系统（如 Onyx）按仓库同步权限——公开仓库内容对所有人可见，私有仓库内容仅对协作者可见。
- 负面：跨模块改动需要同时向多个仓库提交 PR（例如新增折扣规则需要改核心 Pricing 与 Billing 两个仓库）；依赖关系只能通过约定（接口 + 文档）维护，不能在同一工作区内直接 import。
- 缓解：`orderhub-billing` 等私有仓库的 README 中声明对核心包的兼容版本；公共接口保持向后兼容。

## 备注（用于权限测试）

- 个人 GitHub 账号下的私有仓库，协作者只有 `write`（push）一种可授予权限，无法授予只读；若需要区分只读 / 写权限或团队级权限，需要迁移到 GitHub Organization 并使用 Teams。
- 权限同步到外部系统时，以「仓库 → 协作者列表」为最小授权单元；协作者身份按 GitHub 公开邮箱匹配（详见 Onyx 权限同步说明）。

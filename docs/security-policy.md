# 数据安全与权限策略（Security & Access Policy）

本文件是根目录 `SECURITY.md` 的展开版，面向研发与运维，说明数据分级、仓库访问矩阵与日志脱敏要求。

## 1. 数据分级与仓库映射

| 级别 | 数据内容 | 所在仓库 | 可见人员 |
| --- | --- | --- | --- |
| Public | 核心四模块源码、公开文档、公开 Issue/PR | `onyx-github-testbed` | 所有人（包括未登录访问者） |
| Confidential | 发票、退款、对账规则与数据模型、PCI 范围说明 | `orderhub-billing`（私有） | `451074008@qq.com`（所有者）、`jessehe1016@gmail.com`（finance-billing 协作者） |
| Internal | GMV / 留存指标口径、报表目录、仓库表结构 | `orderhub-analytics`（私有） | `451074008@qq.com`（所有者）、`cy@klryun.com`（analytics 协作者） |
| Restricted | 特性开关、租户配置、密钥处理与应急联系 | `orderhub-admin`（私有） | 仅 `451074008@qq.com`（所有者） |

访问控制原则：**最小权限**、**按仓库隔离**、**私有仓库默认拒绝**。GitHub 不支持对单个仓库内的目录设置读权限，因此需要按模块隔离的内容必须拆分为独立仓库（见 `docs/adr/0002-split-private-modules-into-separate-repositories.md`）。

## 2. 协作与权限变更

- 新增协作者必须由仓库所有者（`jessehe1016`）邀请，并记录在 `docs/notes/ops-checklist.txt` 的访问复核项中
- 外部协作者离开项目后 24 小时内移除权限
- 私有仓库禁止开启公开 Fork、禁止改为 Public
- 禁止在私有仓库之外的任何位置（包括 Issue、PR 描述、公开文档）粘贴私有仓库的规则细节、指标数值或密钥

## 3. 审计日志脱敏规范

| 字段 | 允许形式 | 禁止形式 |
| --- | --- | --- |
| 邮箱 | `a***@example.com`（首字符 + `***@` + 域名） | `alice@example.com` |
| 手机号 | `138****0000` | 完整号码 |
| 支付凭证 | 仅保存 `payment_token` 的后 4 位 | 卡号、CVV、完整 token |
| 订单号 | 可保留完整值 | — |

`Order.audit_entry()` 目前尚未实现脱敏（issue #8），在修复合入前：

1. 不得将该方法的输出写入生产审计表或日志采集系统；
2. 如已落库，按 `SECURITY.md` 的联系方式上报，并在 24 小时内完成清洗。

## 4. 密钥管理

- 密钥统一存放在 Vault，由 `orderhub-admin` 的运维流程轮换（见私有仓库 `docs/secrets-handling.md`）
- 仓库中只允许出现 `.env.example` 形式的占位符；`.gitignore` 已忽略 `.env`、`.env.*`、`*.pem`
- 一旦发现密钥泄漏：立即轮换 → 撤销旧凭证 → 评估影响范围 → 在私有仓库记录事件复盘

## 5. 漏洞管理

- 漏洞报告流程见根目录 `SECURITY.md`
- 安全类 Issue 在公开仓库中只描述**影响与复现条件**，不公开利用代码；例如 issue #8 仅说明审计日志包含明文邮箱，未公开生产日志样本

# Security Policy

## 支持的版本

| 版本 | 是否接收安全修复 |
| --- | --- |
| 1.x | 是 |
| 0.9.x | 否（请升级到 1.x） |

## 报告漏洞

请不要在公开 Issue 中披露未修复的安全问题。请将细节发送至 `security@orderhub.example`，我们会在 2 个工作日内确认，并在修复发布后 90 天内公开致谢（如你同意）。

报告内容请包含：受影响的版本与模块、复现步骤、影响评估、可能的修复建议。

## 数据分级

| 级别 | 示例 | 存放位置 | 访问范围 |
| --- | --- | --- | --- |
| Public | 本仓库全部文档与核心代码 | `onyx-github-testbed`（公开） | 所有人 |
| Confidential | 发票、退款、对账数据模型与规则 | `orderhub-billing`（私有） | finance-billing 小组 |
| Internal | GMV、留存等经营指标口径 | `orderhub-analytics`（私有） | analytics 小组 |
| Restricted | 特性开关、租户配置、密钥轮换手册 | `orderhub-admin`（私有） | 仅仓库所有者 |

## 审计日志脱敏要求

1. 审计日志（`Order.audit_entry()` 及所有下游落库）**不得**记录完整邮箱、手机号、身份证号或支付凭证。
2. 邮箱必须脱敏为「首字符 + `***@` + 域名」的形式，例如 `alice@example.com` → `a***@example.com`。
3. 订单号可以保留，但不得与完整邮箱出现在同一条明文日志中。
4. 该要求与 issue #8（"审计日志包含明文邮箱"）对应；在修复合并前，生产环境禁止开启 `audit_entry()` 的明文输出（当前默认仍为明文，属于已知风险）。

## 密钥与凭证

- 任何 Token、Webhook Secret、数据库口令都不得提交到仓库（包括私有仓库 `orderhub-admin`）
- 运维手册见私有仓库 `orderhub-admin` 的 `docs/secrets-handling.md`

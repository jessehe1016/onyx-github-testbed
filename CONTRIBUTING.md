# Contributing to OrderHub

感谢你对 OrderHub 的关注！在提交 Issue 或 Pull Request 之前，请先阅读以下约定。

## 开发环境

- Python 3.10 及以上（CI 覆盖 3.10 / 3.11 / 3.12）
- 不引入第三方运行时依赖；测试使用标准库 `unittest`
- 详细步骤见 [docs/onboarding.md](docs/onboarding.md)

## 分支模型

- `main` 始终可发布，受保护，所有改动通过 Pull Request 合入
- 功能与修复使用短生命周期分支，命名格式：
  - `fix/issue-<编号>-<简短描述>`
  - `feat/issue-<编号>-<简短描述>`
  - `docs/issue-<编号>-<简短描述>`
  - `chore/issue-<编号>-<简短描述>`
- 分支合并后保留一周再删除，便于追溯

## 提交信息

采用 Conventional Commits：

```text
<type>(<scope>): <summary>

<body: 说明根因、方案与影响范围>

Fixes #<issue-number>
```

`type` 取值：`feat`、`fix`、`docs`、`test`、`refactor`、`chore`、`ci`。

## Pull Request 要求

1. 标题与提交信息保持一致的风格，例如 `fix(pricing): round coupon discounts to cents`
2. 描述中必须写明：**问题、根因、修改内容、测试方式**，并使用 `Fixes #N` / `Closes #N` 关联 Issue
3. 至少新增一个回归测试（回归测试文件命名见 [docs/testing-guide.md](docs/testing-guide.md)）
4. CI 全部通过且至少 1 名 CODEOWNERS 批准后才能合并
5. 涉及金额的计算必须使用 `Decimal` 并保留两位小数（见 ADR-0001）

## 文档

- 面向使用者或运维的说明放在 `docs/` 下，使用 Markdown（`.md`）；历史迁移说明可用 `.rst`，纯文本清单使用 `.txt`
- 修改行为时同步更新对应模块文档与 `CHANGELOG.md`
- 不要提交真实密钥、客户数据或生产环境截图

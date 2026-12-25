# Onyx 分支索引验证指南（Branch-Only Guide）

> 唯一标记（哨兵词）：**ONYX_BRANCH_SENTINEL_2026**
> 本文件只存在于分支 `docs/onyx-connector-branch-test`，**不在 `main` 上**。

## 目的

Onyx GitHub 连接器支持在连接器配置里指定 **Branch**（留空则读取每个仓库的默认分支）。本分支用于验证：

1. 连接器 `Branch` 留空时，索引的是 `main` 的文档，**不会**出现本文件；
2. 连接器 `Branch` 设为 `docs/onyx-connector-branch-test` 并执行 Full Re-index 后，本文件被索引，搜索哨兵词 `ONYX_BRANCH_SENTINEL_2026` 能命中本页；
3. 文档中的相对链接在分支版本下指向分支上的文件，而不是 `main` 上的同名路径。

## 分支专属内容

| 项目 | 说明 |
| --- | --- |
| 分支名 | `docs/onyx-connector-branch-test` |
| 基线 | `main`（含 v1.0.0 全部合并改动） |
| 新增文件 | `docs/branch-guide/README.md`（本文件）、`docs/branch-guide/branch-release-checklist.txt` |
| 哨兵词 | `ONYX_BRANCH_SENTINEL_2026`、`BRANCH_CHECKLIST_TOKEN_2026` |
| 预期索引行为 | 默认连接器（Branch 留空）：不出现；指定分支连接器：出现 |

## 分支发布检查清单（摘要）

完整纯文本版见同目录 `branch-release-checklist.txt`。要点：

1. 发布前在分支上运行 `python -m unittest discover -s tests -v`（应全部通过）；
2. 核对 `CHANGELOG.md` 已包含 v1.0.0 段落；
3. 发布经理 `jessehe1016` 在 `#ops-orderhub` 确认窗口；
4. 打附注标签 `vX.Y.Z` 并推送，随后在 GitHub 创建 Release；
5. 合并回 `main` 后删除该分支（本分支为 Onyx 测试保留，不删除）。

## 关联文档（位于 `main`，分支上同名存在）

- `docs/release-process.md` — 发布流程
- `docs/onboarding.md` — 新人入门
- `docs/testing-guide.md` — 测试约定

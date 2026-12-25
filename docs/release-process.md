# Release Process（发布流程）

- 适用范围：`onyx-github-testbed`（Core）及私有模块仓库 `orderhub-billing`、`orderhub-analytics`、`orderhub-admin`
- 发布经理（Release Manager）：`jessehe1016`（`451074008@qq.com`）
- 当前版本线：1.x

## 1. 版本号规则（SemVer）

`MAJOR.MINOR.PATCH`：

- **MAJOR**：不兼容的 API 或行为变更（例如移除 `orderhub.legacy_csv`）
- **MINOR**：向后兼容的新功能（例如可配置低库存阈值）
- **PATCH**：向后兼容的缺陷修复、文档与安全修补

## 2. 分支模型

- `main`：受保护的发布主干，始终可发布；所有改动通过 PR 合入（至少 1 名 CODEOWNERS 批准且 CI 全绿）
- 短生命周期分支：`fix/issue-<N>-*`、`feat/issue-<N>-*`、`docs/issue-<N>-*`、`chore/issue-<N>-*`，合并后 7 天内删除
- 发布分支：`release/vX.Y.Z`，仅在需要冻结代码（如回归测试、版本号与文档冻结）时从 `main` 切出；只接受 `fix` 类 PR
- 热修复：从对应发布标签切出 `hotfix/vX.Y.Z`，修复后同时合回 `main` 与发布分支

## 3. 发布前检查清单

1. `main` 上 CI（`.github/workflows/ci.yml`）在 Python 3.10 / 3.11 / 3.12 全部通过
2. `python -m unittest discover -s tests -v` 全量通过（含所有 `tests/test_*_regression` / 专项回归文件）
3. `CHANGELOG.md` 的 `[Unreleased]` 段落已整理为 `[X.Y.Z] - YYYY-MM-DD`，并补全 Added / Changed / Fixed / Security
4. `pyproject.toml` 中 `version` 与 tag 一致
5. 文档已更新：受影响的 `docs/module-*.md`、`docs/faq.md`、`docs/api-reference.md`
6. 无未关闭的 P0/P1 Issue；`security` 标签 Issue 已评估
7. 私有模块仓库（Billing / Analytics / Admin）如涉及接口变化，已同步版本并在各自 README 声明兼容的核心包版本

## 4. 打标签与发布

```bash
# 在发布分支通过验证后，于对应 commit 打附注标签
git tag -a v1.1.0 -m "OrderHub Core v1.1.0"
git push origin v1.1.0
```

1. 在 GitHub 上基于标签 `vX.Y.Z` 创建 Release，Release Notes 直接取自 `CHANGELOG.md` 对应段落
2. 发布后由发布经理在 `#ops-orderhub` 公告：版本号、标签链接、变更摘要、回滚方式
3. 发布分支在下一个 MINOR 版本发布后删除

## 5. 回滚

| 场景 | 动作 |
| --- | --- |
| 发布后发现严重缺陷 | 部署系统回退到上一个标签 `vX.Y.(Z-1)`；在 `main` 上新建 `hotfix` 分支修复，而不是删除已推送的标签 |
| 仅文档或配置问题 | 直接以新 PATCH 版本重新发布 |
| 私有模块单独回滚 | 在对应仓库按同样流程打 `hotfix` 标签，不影响 Core 版本号 |

## 6. 与旧流程的差异（v0.9 及以前）

旧流程为：手工改版本号 → `python setup.py sdist` → 内部文件服务器上传 → 邮件通知；不使用发布分支、git tag 与 GitHub Release，`CHANGELOG.md` 可选。自 1.0.0 起全部废弃，统一按本文执行（对应 issue #10）。

## 7. 发布记录

| 版本 | 日期 | 发布经理 | 说明 |
| --- | --- | --- | --- |
| 0.9.0 | 2026-09-30 | jessehe1016 | 首个公开预览（旧流程） |
| 1.0.0 | 2026-12-20 | jessehe1016 | 首个按本流程发布的版本，见 `CHANGELOG.md` |

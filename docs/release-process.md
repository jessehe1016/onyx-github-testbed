# Release Process（发布流程）

> 本文档最后更新于 v0.9 之前，描述的是手工发布流程。

## v0.9 手工发布步骤

1. 维护者本地修改 `pyproject.toml` 里的 `version` 字段
2. 在本地执行 `python setup.py sdist` 打出源码压缩包
3. 通过内部文件服务器手动上传 `orderhub-<version>.tar.gz`
4. 发送邮件通知全体研发与运维：附上压缩包路径与主要变更
5. 由运维手动解压并重启订单服务

## 注意事项

- 发布分支：无（直接在 `main` 上打压缩包）
- 标签：不打 git tag，也不创建 GitHub Release
- `CHANGELOG.md`：可选，通常由维护者凭记忆补充
- 回滚：重新上传上一个版本的压缩包并重启服务
- 发布窗口：每周五下午，无固定负责人

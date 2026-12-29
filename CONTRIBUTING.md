# 贡献指南

感谢你对本项目的关注。欢迎通过 Issue 和 Pull Request 参与改进。

## 提交 Issue

提交问题时，请尽量包含：

- 使用的脚本和运行命令
- Python 版本和操作系统
- 完整的错误信息（请先删除账号、Token 等敏感信息）
- 可以复现问题的最小示例

## 提交 Pull Request

1. Fork 本仓库并创建功能分支。
2. 保持改动聚焦，不要在同一个 PR 中混入无关修改。
3. 新增或修改因子逻辑时，请补充或更新测试。
4. 提交前运行：

   ```bash
   python -m compileall .
   python -m unittest discover -s tests -v
   ```

5. 在 PR 描述中说明改动目的、影响范围和验证结果。

## 注意事项

- 不要提交真实账户信息、API Key、Cookie 或个人持仓数据。
- 策略结果不构成投资建议；涉及收益的改动应说明数据区间和假设。

# A股多因子评分系统

一个面向学习与研究的 A 股多因子选股和评分项目。它使用动量、反转、波动率和量比等因子，对候选标的做截面标准化与综合排名，并提供基于 [baostock](http://baostock.com/) 的真实数据示例。

> 本项目仅供学习和研究，不构成投资建议。历史数据、因子表现和评分结果不保证未来收益，请独立判断并承担投资风险。

## 功能

- S2 四维评分模型
- S1 沙漏规则评分模型
- 通达信公式选股（B3/B4/B5）相关示例
- 实时/历史数据获取与评分
- 流动性筛选和策略池校正
- 多因子截面排名与 TopN 等权信号生成

## 环境要求

- Python 3.10 或更高版本
- 可访问 baostock 数据服务的网络环境（运行真实数据脚本时）

## 安装

```bash
git clone https://github.com/get-cmd/a-stock-scoring-system.git
cd a-stock-scoring-system
python -m venv .venv
```

激活虚拟环境后安装依赖：

```bash
pip install -r requirements.txt
```

## 运行示例

使用 baostock 真实数据进行评分：

```bash
python a_stock_real_data.py
```

其他示例脚本：

```bash
python a_stock_selection.py
python a_stock_selection_v2.py
python today_selection.py
```

其中 `today_selection.py` 是加密资产选股示例，数据来源和市场规则与 A 股不同，请勿直接套用 A 股策略结论。

## 项目结构

| 路径 | 说明 |
| --- | --- |
| `a_stock_real_data.py` | 使用 baostock 真实数据进行选股和评分 |
| `a_stock_selection.py` | A 股选股脚本示例 |
| `a_stock_selection_v2.py` | A 股选股脚本改进版 |
| `today_selection.py` | 加密资产今日选股示例 |
| `multi-factor/example_signal_engine.py` | 多因子截面排名信号引擎 |
| `multi-factor/SKILL.md` | 技能框架说明 |
| `tests/` | 单元测试 |

## 测试

```bash
python -m unittest discover -s tests -v
```

## 参与贡献

欢迎提交 Issue 和 Pull Request。开始前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。发现安全问题时，请按 [SECURITY.md](SECURITY.md) 私下报告。

## 许可证

本项目采用 [MIT License](LICENSE)。

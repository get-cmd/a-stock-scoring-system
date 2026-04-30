# A股多因子选股策略

这是一个基于A股市场的多因子选股和评分系统，包含：

- S2 四维评分模型
- S1 沙漏规则评分模型
- 通达信公式选股(B3/B4/B5)
- 实时/历史数据获取与评分机制
- 流动性筛选和策略池校正逻辑

## 文件说明

- `a_stock_real_data.py`：使用真实数据源（baostock）进行选股和评分的脚本
- `a_stock_selection.py`：A股选股脚本示例
- `a_stock_selection_v2.py`：A股选股脚本改进版
- `today_selection.py`：加密资产今日选股示例脚本
- `multi-factor/`：技能框架与示例引擎文件

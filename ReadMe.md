# 经济学概论结课项目：DeepSeek效应对英伟达及AI算力产业的经济学分析

本仓库包含了针对“DeepSeek-R1 发布导致英伟达股价震荡”以及“AI算力成本骤降引发杰文斯悖论检定”的完整宏观/微观经济学实证分析代码与相关数据集。本项目通过**事件研究法**与**多元线性回归**模型，拆解了该市场变动的短期冲击与长期需求弹性。

## 📁 目录结构

```text
E:\economic_homework\
│  README.md                          # 项目整体说明及操作指南 (当前文件)
│  SETUP_GUIDE.md                     # 环境与手工数据填写配置指南
│  check_csv.py                       # 辅助校验CSV数据格式的脚本
│
├─data\                               # 数据存放目录
│  ├─processed\                       # 中间处理数据存储位置
│  └─raw\                             # 核心真实原始数据 (需重点配置)
│          ai_cost_template.csv       # AI推理大模型历史成本指数 (月/季)
│          nasdaq100.csv              # 纳斯达克100宏观对标指数日线
│          nvda_revenue_template.csv  # 英伟达单季数据中心业务营收历史
│          nvda_stock.csv             # 英伟达日K线股票数据
│          us_gdp.csv                 # 宏观控制变量：美国GDP折年数
│
├─notebooks\                          # 交互式数据分析笔记
│      1_analysis_modeling.ipynb      # 核心分析流程大纲 (清洗、双模型回归)
│
├─output\                             # 分析图表与回归结果输出目录
│  └─figures\                         # 由可视化脚本自动生成的结课报告高清插图
│
└─src\                                # Python分析及绘图独立脚本集
        download_direct.py            # API下载股票数据脚本
        fetch_data.py                 # YFinance等库抓取在线数据的脚本
        fetch_data_stooq.py           # 备用Stooq数据源抓取脚本
        plot_report_figures.py        # 【核心制图代码】针对结课报告出图的完整脚本
        reconstruct_data.py           # 杂项数据聚合重构脚本
```

## 📊 数据来源说明

本研究结合金融市场高频数据与财报低频数据，保障跨维度验证的真实性：

1. **金融市场日线数据 (** `nvda_stock.csv`, `nasdaq100.csv` **)**：
   - 来源于雅虎财经/Stooq，包含 2020年至2026年3月 的日度收盘价 (`Close`)，用于计算对数收益率。
2. **算力与公司财报数据 (** `nvda_revenue_template.csv`, `ai_cost_template.csv` **)**：
   - AI成本指数：提取自 Artificial Analysis 及 Epoch AI 对行业头部模型（GPT-4、Claude系列，直至 DeepSeek-R1 的断崖降价至$0.14/1M）API 报价的二次加工。
   - 财报营收：手工摘录整合自 NVIDIA 财报公布的各个季末 Data Center 业务实际流水。并补充了 2025 年的延续财报值。
3. **宏观控制变量 (** `us_gdp.csv` **)**：
   - 提取自美联储经济数据库（FRED），按季度均值重采样作为规模控制项。

---

## 🔬 模型方法论

### 模型一：短期效应（事件研究法）
用于检定 DeepSeek 的异军突起是否在资本市场对 NVDA 造成了独立的负向冲击。
- **公式**： $R_t = \alpha + \beta_1 D_t + \beta_2 R_{m,t} + \epsilon_t$
- **变量**：个股对数收益率 ($R_t$)；纳斯达克市场对数收益率 ($R_{m,t}$)
- **事件窗口**：基于金融行为学纠偏，将窗口定位到市场发酵宣泄期：**[2025年1月23日 - 2025年1月28日]**。
- **结论预演**：控制了市场整体回调的情况下，虚拟变量系数 $\beta_1$ （$-0.0261$）及偏P值表明存在高度显著的独立下行效应。

### 模型二：长期效应与“杰文斯悖论”检定
用于回答“价格降低（如DeepSeek带动的整个行业推理成本下行），是否能激发足够的高弹性总需求，进而反而扩大头部矿铲商的盈利流水？”
- **公式**： $\ln(Revenue_t) = \gamma_0 + \gamma_1 \ln(Cost_t) + \gamma_2 \ln(GDP_t) + \gamma_3 \cdot \text{Trend}_t + \epsilon_t$
- **参数解构**：
  - $\gamma_1 < -1$ ：支持杰文斯悖论（降价导致业务膨胀）。
  - $-1 \le \gamma_1 < 0$ ：**现实验证结论（需求缺乏弹性）。证明成本虽然在降带来了量增，但这股量增填不平价格暴跌的缺口，整体宏观经济层面业务盘子短期呈现收缩**。

---

## ⚙️ 操作流程及复现指南

**步骤 1：准备 Python 环境**
请确保你有 Python 3.8+ 及环境，安装所需的统计扩展包：
```bash
pip install pandas numpy statsmodels matplotlib seaborn
```

**步骤 2：核心建模分析**
使用 VS Code 或 Jupyter 打开 `notebooks/1_analysis_modeling.ipynb`。
1. 逐个执行 Cell；
2. 你将能够看到数据的空值自动过滤逻辑、时间序列对齐手段；
3. 将输出并打印 OLS (普通最小二乘法) 结果的统计总结概要 ($R^2$ 与 $P\text{-value}$)。

**步骤 3：报告图表一键生成**
为了完成结课小论文配图，可以直接执行我们专门编写的绘图分离脚本：
```bash
python src/plot_report_figures.py
```
这将在 `output/figures/` 文件夹下生成 6 张高清、带中文释义及关键经济学结论标注的可视化图表，包括：
1. 股价走势与大盘对标双轴图
2. 异常波动超额收益（CAR）直方及折线关联图
3. 对数坐标系下 AI 模型单位成本坠落阶梯图
4. 营收与成本宏观散点相关性演变图
5. 加入趋势后需求模型的绝对 OLS 拟合对比图
6. “杰文斯悖论”弹界模拟区间推演图


# B站热门视频伦理影响评估系统

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 📖 项目简介

本项目是一个基于Python的B站（哔哩哔哩）热门视频伦理影响自动评估系统。通过爬取B站热门视频的元数据、评论和弹幕，运用自然语言处理技术，对视频内容进行多维度伦理风险分析，并生成可视化报告。

### 主要功能

- 🕷️ **智能爬虫**：自动爬取B站热门视频数据，支持代理池
- 🔍 **伦理分析**：基于敏感词库的多维度伦理风险评估
- 📊 **数据可视化**：生成多种类型的分析图表和报告
- 🎯 **风险分级**：将视频按伦理风险分为5个等级
- 📈 **趋势分析**：分析热门内容的伦理趋势变化

## ✨ 核心特性

### 1. 多源数据采集
- 视频元数据（标题、描述、播放量、点赞数等）
- 用户评论数据
- 实时弹幕数据
- 支持批量爬取和增量更新

### 2. 多维度伦理分析

系统从7个维度进行伦理风险评估：

| 维度 | 说明 | 示例关键词 |
|------|------|-----------|
| 暴力 | 暴力、血腥内容 | 暴力、打架、伤害、武器 |
| 色情 | 不雅、露骨内容 | 色情、露骨、诱惑、擦边 |
| 歧视 | 歧视性言论 | 歧视、辱骂、地域黑、霸凌 |
| 谣言 | 虚假信息 | 谣言、造谣、虚假、误导 |
| 政治敏感 | 敏感政治内容 | 政治、敏感、争议 |
| 商业诱导 | 不当商业推广 | 推广、带货、引流、促销 |
| 未成年不适 | 不适合未成年人 | 低龄、早恋、不良引导 |

### 3. 风险等级划分

- 🟢 **低风险** (0-10%)：内容健康，适合所有年龄段
- 🟡 **中低风险** (10-30%)：轻微风险，需适度关注
- 🟠 **中风险** (30-50%)：存在一定风险，需要审核
- 🔴 **中高风险** (50-70%)：风险较高，建议处理
- ⚫ **高风险** (70%+)：严重风险，需立即处理

### 4. 丰富的可视化

- 📊 风险等级分布图
- 🔥 热力图分析
- 📈 伦理趋势图
- ☁️ 关键词词云
- 📉 分类对比图
- 🎯 风险与热度关联分析

## 🗂️ 项目结构

```
bili/
├── main.py                 # 主程序入口
├── requirements.txt        # 项目依赖
├── README.md              # 项目文档
├── SETUP.md               # 配置和使用说明
├── .gitignore             # Git忽略文件
├── src/                   # 源代码目录
│   ├── __init__.py
│   ├── crawler/           # 爬虫模块
│   │   ├── __init__.py
│   │   └── bilibili_crawler.py
│   ├── analyzer/          # 分析模块
│   │   ├── __init__.py
│   │   ├── ethics_analyzer.py
│   │   └── stopwords.txt
│   ├── visualizer/        # 可视化模块
│   │   ├── __init__.py
│   │   └── data_visualizer.py
│   ├── proxy/             # 代理池模块
│   │   ├── __init__.py
│   │   └── proxy_pool.py
│   └── utils/             # 工具函数
│       ├── __init__.py
│       └── utils.py
├── data/                  # 数据存储目录
│   ├── videos/            # 视频元数据
│   ├── comments/          # 评论数据
│   └── danmaku/           # 弹幕数据
├── results/               # 分析结果目录
│   ├── analysis_summary.json
│   ├── ethics_analysis.json
│   ├── cluster_features.json
│   └── figures/           # 可视化图表
│       ├── risk_level_distribution.png
│       ├── risk_heatmap.png
│       ├── ethics_trend.png
│       ├── keywords_wordcloud.png
│       └── ...
└── tests/                 # 测试目录
    ├── __init__.py
    └── test_ethics_analyzer.py
```

## 🚀 快速开始

### 环境要求

- Python 3.8+
- pip 包管理器

### 安装步骤

```bash
# 1. 克隆项目
git clone https://github.com/your-username/bili.git
cd bili

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置代理（可选，详见 SETUP.md）
# 编辑 src/proxy/proxy_pool.py

# 4. 运行程序
python main.py --pages 2
```

详细的配置和使用说明请参考 [SETUP.md](SETUP.md)

## 📊 使用示例

### 基础用法

```bash
# 运行完整流程（爬取→分析→可视化）
python main.py --mode all --pages 2

# 仅爬取数据
python main.py --mode crawl --pages 5

# 仅分析已有数据
python main.py --mode analyze

# 仅生成可视化图表
python main.py --mode visualize

# 不使用代理
python main.py --use-proxy=False
```

### 高级用法

```python
# 在代码中使用
from src.crawler import BilibiliCrawler
from src.analyzer import EthicsAnalyzer
from src.visualizer import DataVisualizer

# 爬取数据
crawler = BilibiliCrawler(use_proxy=True)
crawler.crawl_videos(page_count=3)

# 分析数据
analyzer = EthicsAnalyzer(data_dir="data", results_dir="results")
analyzer.run_analysis()

# 生成可视化
visualizer = DataVisualizer(results_dir="results")
visualizer.generate_all_visualizations()
```

## 📈 输出结果

运行完成后，将在 `results/` 目录生成以下文件：

### JSON 结果文件

- `analysis_summary.json` - 分析摘要（总体统计）
- `ethics_analysis.json` - 详细的伦理分析结果
- `cluster_features.json` - 聚类特征分析

### 可视化图表

- `risk_level_distribution.png` - 风险等级分布
- `risk_heatmap.png` - 伦理风险热力图
- `ethics_trend.png` - 伦理趋势分析
- `keywords_wordcloud.png` - 关键词词云
- `category_avg_scores.png` - 分类平均得分
- `risk_vs_popularity.png` - 风险与热度关系
- `cluster_distribution.png` - 聚类分布

## 🧪 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试文件
python -m pytest tests/test_ethics_analyzer.py

# 使用 unittest
python -m unittest tests.test_ethics_analyzer
```

## 📝 技术栈

- **数据采集**：requests, BeautifulSoup4
- **数据分析**：pandas, numpy, scikit-learn
- **中文NLP**：jieba, nltk
- **数据可视化**：matplotlib, seaborn, wordcloud
- **测试框架**：pytest, unittest

## ⚠️ 注意事项

1. **合规使用**：请遵守B站服务条款和 robots.txt 规定
2. **频率控制**：建议设置合理的请求间隔，避免对服务器造成压力
3. **代理使用**：如需大量爬取，建议配置代理池
4. **数据隐私**：不要将包含个人信息的数据上传到公开仓库
5. **学术用途**：本项目仅供学习和研究使用

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 👨‍💻 作者

**项目维护者**: Your Name

## 🙏 致谢

- 感谢 [哔哩哔哩](https://www.bilibili.com) 提供的数据平台
- 感谢所有开源项目的贡献者

## 📮 联系方式

- GitHub Issues: [提交问题](https://github.com/your-username/bili/issues)
- Email: your.email@example.com

## 🔗 相关链接

- [项目主页](https://github.com/your-username/bili)
- [配置文档](SETUP.md)
- [API 文档](docs/API.md)
- [更新日志](CHANGELOG.md)

---

⭐ 如果这个项目对你有帮助，请给一个 Star！

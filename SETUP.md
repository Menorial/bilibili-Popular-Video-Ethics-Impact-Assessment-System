# 配置和使用说明文档

本文档详细说明如何配置和使用 B站热门视频伦理影响评估系统。

## 📋 目录

- [系统要求](#系统要求)
- [安装步骤](#安装步骤)
- [配置指南](#配置指南)
- [使用说明](#使用说明)
- [常见问题](#常见问题)
- [故障排除](#故障排除)

---

## 系统要求

### 硬件要求

- **CPU**: 双核及以上
- **内存**: 4GB 以上（推荐 8GB）
- **硬盘**: 至少 2GB 可用空间
- **网络**: 稳定的互联网连接

### 软件要求

- **操作系统**: Windows 10/11, macOS 10.14+, Ubuntu 18.04+
- **Python**: 3.8 或更高版本
- **pip**: 最新版本（通常随 Python 安装）

### 检查 Python 版本

```bash
# Windows
python --version

# macOS/Linux
python3 --version
```

如果版本低于 3.8，请前往 [Python 官网](https://www.python.org/downloads/) 下载最新版本。

---

## 安装步骤

### 1. 获取项目

#### 方式一：从 GitHub 克隆

```bash
git clone https://github.com/your-username/bili.git
cd bili
```

#### 方式二：下载 ZIP

1. 访问项目主页
2. 点击 "Code" → "Download ZIP"
3. 解压到目标目录
4. 进入项目目录

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

如果遇到网络问题，可以使用国内镜像：

```bash
# 使用清华镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 使用阿里云镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

### 4. 验证安装

```bash
python -c "import requests, pandas, matplotlib; print('所有依赖安装成功！')"
```

---

## 配置指南

### 代理配置（可选但推荐）

如果需要大量爬取数据或避免 IP 被限制，建议配置代理。

#### 步骤 1: 获取代理服务

推荐的代理服务提供商：
- [快代理](https://www.kuaidaili.com/)
- [阿布云](https://www.abuyun.com/)
- [芝麻代理](http://www.zhimaruanjian.com/)

#### 步骤 2: 配置代理信息

编辑 `src/proxy/proxy_pool.py` 文件：

```python
class ProxyPool:
    """快代理独享代理池，支持用户名密码认证"""
    def __init__(self):
        # TODO: 替换为你自己的代理用户名
        self.username = "your_proxy_username"  # ← 在这里填写你的用户名
        
        # TODO: 替换为你自己的代理密码
        self.password = "your_proxy_password"  # ← 在这里填写你的密码
        
        # TODO: 替换为你自己的代理IP地址
        self.proxy_ip = "proxy.example.com"    # ← 在这里填写代理IP
        
        # TODO: 替换为你自己的代理端口
        self.proxy_port = "8080"               # ← 在这里填写端口
        
        # TODO: 替换为你自己的学号（如不需要可删除）
        self.student_id = "YOUR_STUDENT_ID"    # ← 可选：学号水印
```

#### 配置示例

假设你的代理信息如下：
- 用户名: `myuser123`
- 密码: `mypass456`
- 代理地址: `proxy.example.com:8888`

修改后应该是：

```python
self.username = "myuser123"
self.password = "mypass456"
self.proxy_ip = "proxy.example.com"
self.proxy_port = "8888"
self.student_id = "2024001"  # 或删除此行
```

#### 步骤 3: 测试代理

```bash
python -c "from src.proxy.proxy_pool import get_proxy_pool; pool = get_proxy_pool(); print('代理配置成功！', pool.get_proxy())"
```

### 不使用代理

如果不需要代理，运行时添加 `--use-proxy=False` 参数：

```bash
python main.py --use-proxy=False --pages 2
```

---

## 使用说明

### 命令行参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--mode` | str | `all` | 运行模式：`all`, `crawl`, `analyze`, `visualize` |
| `--pages` | int | `2` | 爬取的热门页数（每页20个视频）|
| `--use-proxy` | bool | `True` | 是否使用代理池 |
| `--data-dir` | str | `data` | 数据存储目录 |
| `--results-dir` | str | `results` | 结果存储目录 |

### 使用场景

#### 场景 1: 完整运行（推荐新手）

```bash
# 爬取2页数据，并进行分析和可视化
python main.py --mode all --pages 2
```

**执行流程**：
1. 爬取 B站热门视频（约40个视频）
2. 下载评论和弹幕数据
3. 进行伦理影响分析
4. 生成可视化图表

**预计耗时**: 5-10分钟（取决于网络速度）

#### 场景 2: 仅爬取数据

```bash
# 爬取5页热门视频数据（约100个视频）
python main.py --mode crawl --pages 5
```

适用于：
- 需要收集大量数据
- 分批进行数据采集
- 更新已有数据

#### 场景 3: 仅分析数据

```bash
# 对已爬取的数据进行分析
python main.py --mode analyze
```

适用于：
- 已有爬取的数据
- 需要重新分析数据
- 调整分析参数后重新运行

#### 场景 4: 仅生成可视化

```bash
# 基于已有分析结果生成图表
python main.py --mode visualize
```

适用于：
- 已完成分析
- 需要重新生成图表
- 自定义可视化样式

#### 场景 5: 不使用代理

```bash
# 不使用代理进行爬取（小规模测试）
python main.py --use-proxy=False --pages 1
```

适用于：
- 测试运行
- 小规模数据采集
- 没有配置代理

#### 场景 6: 自定义目录

```bash
# 指定自定义的数据和结果目录
python main.py --data-dir my_data --results-dir my_results
```

### Python 代码中使用

#### 示例 1: 基础使用

```python
from src.crawler import BilibiliCrawler
from src.analyzer import EthicsAnalyzer
from src.visualizer import DataVisualizer

# 1. 爬取数据
crawler = BilibiliCrawler(use_proxy=True, data_dir="data")
crawler.crawl_videos(page_count=3)

# 2. 分析数据
analyzer = EthicsAnalyzer(data_dir="data", results_dir="results")
results = analyzer.run_analysis()

# 3. 生成可视化
visualizer = DataVisualizer(results_dir="results")
visualizer.generate_all_visualizations()

print("分析完成！")
```

#### 示例 2: 自定义分析

```python
from src.analyzer import EthicsAnalyzer

# 初始化分析器
analyzer = EthicsAnalyzer(data_dir="data", results_dir="results")

# 加载视频数据
videos = analyzer.load_videos()

# 分析单个视频
for video in videos[:5]:  # 只分析前5个视频
    result = analyzer.analyze_video(video)
    print(f"视频: {video['title']}")
    print(f"风险等级: {result['ethics_level']}")
    print(f"总分: {result['total_score']:.2f}")
    print("-" * 50)
```

#### 示例 3: 单独使用爬虫

```python
from src.crawler import BilibiliCrawler

# 初始化爬虫
crawler = BilibiliCrawler(use_proxy=False)

# 获取热门视频列表
videos = crawler.get_popular_videos(page_num=1)
print(f"获取到 {len(videos)} 个热门视频")

# 爬取单个视频的详细信息
for video in videos[:3]:
    bvid = video['bvid']
    
    # 获取视频详情
    video_info = crawler.get_video_info(bvid)
    
    # 获取评论
    comments = crawler.get_comments(bvid, count=50)
    
    # 获取弹幕
    danmaku = crawler.get_danmaku(bvid)
    
    print(f"视频 {bvid}:")
    print(f"  - 评论数: {len(comments)}")
    print(f"  - 弹幕数: {len(danmaku)}")
```

---

## 常见问题

### Q1: 安装依赖时出现错误

**A**: 常见原因和解决方法：

```bash
# 1. 升级 pip
python -m pip install --upgrade pip

# 2. 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3. 如果某个包安装失败，单独安装
pip install package_name -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: 运行时提示 "ModuleNotFoundError"

**A**: 确保在正确的虚拟环境中，并已安装所有依赖：

```bash
# 激活虚拟环境
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# 重新安装依赖
pip install -r requirements.txt
```

### Q3: 爬取数据时频繁失败

**A**: 可能的原因：

1. **网络问题**: 检查网络连接
2. **IP被限制**: 使用代理或降低爬取频率
3. **代理配置错误**: 验证代理信息是否正确

解决方法：

```bash
# 降低爬取频率（修改代码中的 sleep 时间）
# 或使用代理
python main.py --pages 1  # 先测试小规模爬取
```

### Q4: 中文显示乱码或方框

**A**: 需要安装中文字体：

**Windows**:
- 系统通常已有中文字体，无需额外安装

**macOS**:
```bash
# 安装中文字体
brew install font-wqy-microhei
```

**Linux**:
```bash
sudo apt-get install fonts-wqy-microhei
# 或
sudo yum install wqy-microhei-fonts
```

### Q5: 分析结果不准确

**A**: 伦理分析基于关键词匹配，可以优化：

1. **自定义敏感词库**: 编辑 `src/analyzer/ethics_analyzer.py` 中的 `sensitive_words`
2. **调整停用词**: 修改 `src/analyzer/stopwords.txt`
3. **调整权重**: 修改各维度的权重系数

### Q6: 生成的图表看不清

**A**: 可以调整图表参数：

编辑 `src/visualizer/data_visualizer.py`:

```python
# 修改图表大小
plt.figure(figsize=(12, 8))  # 默认是 (10, 6)

# 修改 DPI
plt.savefig(filename, dpi=300, bbox_inches='tight')  # 默认是 100
```

---

## 故障排除

### 问题：ImportError: No module named 'xxx'

**原因**: 缺少依赖包

**解决**:
```bash
pip install xxx
# 或重新安装所有依赖
pip install -r requirements.txt
```

### 问题：代理连接超时

**原因**: 代理配置错误或代理服务不可用

**解决**:
1. 验证代理信息是否正确
2. 测试代理是否可用
3. 联系代理服务提供商
4. 临时不使用代理: `--use-proxy=False`

### 问题：数据目录为空

**原因**: 爬虫未成功运行或数据保存失败

**解决**:
```bash
# 检查目录权限
# Windows
icacls data /grant Users:F

# Linux/macOS
chmod -R 755 data

# 重新运行爬虫
python main.py --mode crawl --pages 1
```

### 问题：内存不足

**原因**: 一次性处理的数据量过大

**解决**:
1. 减少爬取页数
2. 分批处理数据
3. 关闭其他占用内存的程序
4. 增加系统内存

### 问题：matplotlib 中文字体问题

**解决**:

```python
# 在代码开头添加
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']  # Windows
# plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']  # macOS
plt.rcParams['axes.unicode_minus'] = False
```

---

## 🆘 获取帮助

如果遇到本文档未涵盖的问题：

1. **查看日志**: 检查运行日志中的错误信息
2. **搜索 Issues**: 在 GitHub Issues 中搜索类似问题
3. **提交 Issue**: 详细描述问题和错误信息
4. **联系作者**: 通过 Email 联系项目维护者

---

## 📚 更多资源

- [主 README](README.md)
- [API 文档](docs/API.md)
- [开发指南](docs/DEVELOPMENT.md)
- [更新日志](CHANGELOG.md)

---

**最后更新**: 2025年10月

如有任何疑问，欢迎提交 Issue 或 Pull Request！

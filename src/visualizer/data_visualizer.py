import os
import json
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any
from collections import Counter
import jieba
from wordcloud import WordCloud
import matplotlib.font_manager as fm
from matplotlib.font_manager import FontProperties

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataVisualizer:
    """数据可视化类，用于生成B站热门视频伦理分析的可视化图表"""
    
    def __init__(self, results_dir: str = "results", output_dir: str = "results/figures"):
        """
        初始化可视化器
        
        Args:
            results_dir: 分析结果目录
            output_dir: 图表输出目录
        """
        self.results_dir = results_dir
        self.output_dir = output_dir
        
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 尝试设置中文字体
        self.setup_chinese_font()
    
    def setup_chinese_font(self):
        """设置中文字体支持"""
        try:
            # 尝试使用系统中可能存在的中文字体
            font_list = ['SimHei', 'Microsoft YaHei', 'SimSun', 'WenQuanYi Micro Hei', 'STSong']
            font_found = False
            
            for font_name in font_list:
                if len(fm.findSystemFonts(fontpaths=None, fontext='ttf')) > 0:
                    for font in fm.findSystemFonts(fontpaths=None, fontext='ttf'):
                        if font_name.lower() in os.path.basename(font).lower():
                            plt.rcParams['font.family'] = ['sans-serif']
                            plt.rcParams['font.sans-serif'] = [font_name]
                            plt.rcParams['axes.unicode_minus'] = False
                            font_found = True
                            logger.info(f"使用中文字体: {font_name}")
                            break
                if font_found:
                    break
            
            if not font_found:
                logger.warning("未找到合适的中文字体，图表中文可能显示为方块")
                
        except Exception as e:
            logger.error(f"设置中文字体失败: {str(e)}")
    
    def load_analysis_data(self) -> Dict:
        """加载分析结果数据"""
        analysis_file = os.path.join(self.results_dir, "ethics_analysis.json")
        summary_file = os.path.join(self.results_dir, "analysis_summary.json")
        cluster_file = os.path.join(self.results_dir, "cluster_features.json")
        
        data = {
            "analysis": None,
            "summary": None,
            "clusters": None
        }
        
        # 加载分析结果
        if os.path.exists(analysis_file):
            try:
                with open(analysis_file, 'r', encoding='utf-8') as f:
                    data["analysis"] = json.load(f)
                logger.info(f"已加载分析结果: {len(data['analysis'])} 个视频")
            except Exception as e:
                logger.error(f"加载分析结果失败: {str(e)}")
        else:
            logger.error(f"分析结果文件不存在: {analysis_file}")
        
        # 加载摘要
        if os.path.exists(summary_file):
            try:
                with open(summary_file, 'r', encoding='utf-8') as f:
                    data["summary"] = json.load(f)
                logger.info("已加载分析摘要")
            except Exception as e:
                logger.error(f"加载分析摘要失败: {str(e)}")
        
        # 加载聚类信息
        if os.path.exists(cluster_file):
            try:
                with open(cluster_file, 'r', encoding='utf-8') as f:
                    data["clusters"] = json.load(f)
                logger.info(f"已加载聚类信息: {len(data['clusters'])} 个聚类")
            except Exception as e:
                logger.error(f"加载聚类信息失败: {str(e)}")
        
        return data
    
    def plot_risk_level_distribution(self, data: Dict) -> None:
        """绘制风险等级分布图"""
        if not data["summary"] or "level_distribution" not in data["summary"]:
            logger.error("摘要数据中缺少风险等级分布信息")
            return
        
        try:
            # 获取风险等级分布数据
            level_dist = data["summary"]["level_distribution"]
            
            # 转换为DataFrame
            levels = ["低风险", "中低风险", "中风险", "中高风险", "高风险"]
            counts = [level_dist.get(level, 0) for level in levels]
            
            df = pd.DataFrame({"风险等级": levels, "视频数量": counts})
            
            # 创建图表
            plt.figure(figsize=(10, 6))
            sns.barplot(x="风险等级", y="视频数量", data=df, palette="YlOrRd")
            plt.title("视频伦理风险等级分布", fontsize=16)
            plt.xlabel("风险等级", fontsize=14)
            plt.ylabel("视频数量", fontsize=14)
            plt.xticks(fontsize=12)
            plt.yticks(fontsize=12)
            
            # 添加数值标签
            for i, count in enumerate(counts):
                plt.text(i, count + 0.1, str(count), ha='center', fontsize=12)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "risk_level_distribution.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"风险等级分布图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制风险等级分布图失败: {str(e)}")
    
    def plot_category_scores(self, data: Dict) -> None:
        """绘制各伦理类别平均分数图"""
        if not data["summary"] or "category_avg_scores" not in data["summary"]:
            logger.error("摘要数据中缺少伦理类别平均分数信息")
            return
        
        try:
            # 获取类别平均分数数据
            category_scores = data["summary"]["category_avg_scores"]
            
            # 转换为DataFrame
            categories = list(category_scores.keys())
            scores = [category_scores[cat] for cat in categories]
            
            df = pd.DataFrame({"伦理类别": categories, "平均敏感度分数": scores})
            
            # 排序
            df = df.sort_values("平均敏感度分数", ascending=False)
            
            # 创建图表
            plt.figure(figsize=(12, 7))
            bars = sns.barplot(x="伦理类别", y="平均敏感度分数", data=df, palette="Blues_r")
            plt.title("各伦理类别平均敏感度分数", fontsize=16)
            plt.xlabel("伦理类别", fontsize=14)
            plt.ylabel("平均敏感度分数", fontsize=14)
            plt.xticks(fontsize=12, rotation=45, ha="right")
            plt.yticks(fontsize=12)
            
            # 添加数值标签
            for i, score in enumerate(df["平均敏感度分数"]):
                plt.text(i, score + 0.01, f"{score:.3f}", ha='center', fontsize=10)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "category_avg_scores.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"伦理类别平均分数图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制伦理类别平均分数图失败: {str(e)}")
    
    def plot_cluster_distribution(self, data: Dict) -> None:
        """绘制聚类分布图"""
        if not data["summary"] or "cluster_distribution" not in data["summary"] or not data["clusters"]:
            logger.error("数据中缺少聚类分布信息")
            return
        
        try:
            # 获取聚类分布数据
            cluster_dist = data["summary"]["cluster_distribution"]
            
            # 获取聚类特征信息
            cluster_features = {cf["cluster"]: cf["main_feature"] for cf in data["clusters"]}
            
            # 转换为DataFrame
            clusters = sorted(cluster_dist.keys())
            counts = [cluster_dist[str(c)] for c in clusters]
            
            # 添加特征名称
            cluster_labels = [f"聚类{c}\n({cluster_features.get(c, '未知')})" for c in clusters]
            
            df = pd.DataFrame({"聚类": cluster_labels, "视频数量": counts})
            
            # 创建图表
            plt.figure(figsize=(10, 6))
            sns.barplot(x="聚类", y="视频数量", data=df, palette="viridis")
            plt.title("视频伦理特征聚类分布", fontsize=16)
            plt.xlabel("聚类 (主要特征)", fontsize=14)
            plt.ylabel("视频数量", fontsize=14)
            plt.xticks(fontsize=12)
            plt.yticks(fontsize=12)
            
            # 添加数值标签
            for i, count in enumerate(counts):
                plt.text(i, count + 0.1, str(count), ha='center', fontsize=12)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "cluster_distribution.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"聚类分布图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制聚类分布图失败: {str(e)}")
    
    def plot_risk_heatmap(self, data: Dict) -> None:
        """绘制风险热图"""
        if not data["analysis"]:
            logger.error("缺少视频分析数据")
            return
        
        try:
            # 准备数据
            categories = list(data["analysis"][0]["combined_scores"].keys())
            titles = [item["title"][:15] + "..." if len(item["title"]) > 15 else item["title"] 
                     for item in data["analysis"]]
            
            # 创建分数矩阵
            scores_matrix = []
            for item in data["analysis"]:
                scores = [item["combined_scores"][cat] for cat in categories]
                scores_matrix.append(scores)
            
            # 转换为numpy数组
            scores_array = np.array(scores_matrix)
            
            # 创建热图
            plt.figure(figsize=(14, 10))
            ax = sns.heatmap(scores_array, cmap="YlOrRd", linewidths=0.5, 
                           xticklabels=categories, yticklabels=titles)
            plt.title("视频伦理敏感度热图", fontsize=16)
            plt.xlabel("伦理类别", fontsize=14)
            plt.ylabel("视频标题", fontsize=14)
            
            # 旋转x轴标签
            plt.xticks(fontsize=12, rotation=45, ha="right")
            plt.yticks(fontsize=10)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "risk_heatmap.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"风险热图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制风险热图失败: {str(e)}")
    
    def generate_keywords_wordcloud(self, data: Dict) -> None:
        """生成关键词词云图"""
        if not data["analysis"]:
            logger.error("缺少视频分析数据")
            return
        
        try:
            # 收集所有关键词
            all_keywords = []
            for item in data["analysis"]:
                all_keywords.extend(item["keywords"])
            
            # 计算关键词频率
            keyword_freq = Counter(all_keywords)
            
            # 生成词云
            wordcloud = WordCloud(
                width=800, 
                height=400,
                background_color='white',
                max_words=100,
                contour_width=3,
                contour_color='steelblue',
                font_path=self.get_chinese_font_path()  # 尝试获取中文字体路径
            )
            
            wordcloud.generate_from_frequencies(keyword_freq)
            
            # 创建图表
            plt.figure(figsize=(12, 8))
            plt.imshow(wordcloud, interpolation='bilinear')
            plt.axis('off')
            plt.title("热门视频关键词云", fontsize=20)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "keywords_wordcloud.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"关键词词云图已保存: {output_file}")
        except Exception as e:
            logger.error(f"生成关键词词云图失败: {str(e)}")
    
    def get_chinese_font_path(self) -> str:
        """尝试获取系统中的中文字体路径"""
        # 常见中文字体名称
        chinese_fonts = ['SimHei', 'Microsoft YaHei', 'SimSun', 'WenQuanYi Micro Hei', 'STSong']
        
        for font_name in chinese_fonts:
            try:
                font_path = fm.findfont(FontProperties(family=font_name))
                if font_path and os.path.exists(font_path) and not font_path.endswith('DejaVuSans.ttf'):
                    return font_path
            except:
                continue
        
        # 如果找不到合适的字体，尝试返回第一个找到的ttf字体
        system_fonts = fm.findSystemFonts(fontpaths=None, fontext='ttf')
        if system_fonts:
            return system_fonts[0]
        
        # 如果还是找不到，返回默认字体
        return ""
    
    def plot_ethics_impact_over_time(self, data: Dict) -> None:
        """绘制伦理影响随时间的变化趋势图"""
        if not data["analysis"]:
            logger.error("缺少视频分析数据")
            return
        
        try:
            # 准备数据
            timestamps = []
            scores = []
            
            for item in data["analysis"]:
                # 获取发布时间戳
                pubdate = item.get("pubdate")
                if not pubdate:
                    continue
                
                timestamps.append(pubdate)
                scores.append(item["total_score"])
            
            # 创建DataFrame
            df = pd.DataFrame({"发布时间": timestamps, "伦理敏感度": scores})
            
            # 确保时间戳有序
            df = df.sort_values("发布时间")
            
            # 创建图表
            plt.figure(figsize=(12, 6))
            plt.scatter(df["发布时间"], df["伦理敏感度"], alpha=0.7)
            plt.plot(df["发布时间"], df["伦理敏感度"], 'r--', alpha=0.5)
            
            plt.title("伦理敏感度随时间变化趋势", fontsize=16)
            plt.xlabel("视频发布时间", fontsize=14)
            plt.ylabel("伦理敏感度分数", fontsize=14)
            plt.xticks(fontsize=12, rotation=45)
            plt.yticks(fontsize=12)
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "ethics_trend.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"伦理敏感度时间趋势图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制伦理影响时间趋势图失败: {str(e)}")
    
    def plot_risk_vs_popularity(self, data: Dict) -> None:
        """绘制风险与流行度关系散点图"""
        if not data["analysis"]:
            logger.error("缺少视频分析数据")
            return
        
        try:
            # 准备数据
            views = []
            scores = []
            titles = []
            
            for item in data["analysis"]:
                # 获取观看量
                view_count = item.get("view", 0)
                if view_count is None:
                    view_count = 0
                
                views.append(view_count)
                scores.append(item["total_score"])
                titles.append(item["title"])
            
            # 创建图表
            plt.figure(figsize=(12, 8))
            scatter = plt.scatter(views, scores, alpha=0.7, c=scores, cmap='YlOrRd', s=100)
            
            plt.title("伦理敏感度与视频流行度关系", fontsize=16)
            plt.xlabel("观看量", fontsize=14)
            plt.ylabel("伦理敏感度分数", fontsize=14)
            plt.xticks(fontsize=12)
            plt.yticks(fontsize=12)
            
            # 添加颜色条
            cbar = plt.colorbar(scatter)
            cbar.set_label('伦理敏感度分数', fontsize=14)
            
            # 设置对数刻度
            plt.xscale('log')
            
            # 保存图表
            output_file = os.path.join(self.output_dir, "risk_vs_popularity.png")
            plt.tight_layout()
            plt.savefig(output_file, dpi=300)
            plt.close()
            
            logger.info(f"风险与流行度关系图已保存: {output_file}")
        except Exception as e:
            logger.error(f"绘制风险与流行度关系图失败: {str(e)}")
    
    def generate_all_visualizations(self) -> None:
        """生成所有可视化图表"""
        # 加载数据
        data = self.load_analysis_data()
        
        if not data["analysis"]:
            logger.error("无法生成可视化图表：缺少分析数据")
            return
        
        # 生成各种图表
        self.plot_risk_level_distribution(data)
        self.plot_category_scores(data)
        self.plot_cluster_distribution(data)
        self.plot_risk_heatmap(data)
        self.generate_keywords_wordcloud(data)
        self.plot_ethics_impact_over_time(data)
        self.plot_risk_vs_popularity(data)
        
        logger.info("所有可视化图表生成完成")


if __name__ == "__main__":
    visualizer = DataVisualizer()
    visualizer.generate_all_visualizations() 
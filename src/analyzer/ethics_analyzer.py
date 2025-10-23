import os
import json
import logging
import pandas as pd
import jieba
import jieba.analyse
from collections import Counter
from typing import Dict, List, Tuple, Any
import re
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EthicsAnalyzer:
    """伦理影响评估分析器"""
    
    def __init__(self, data_dir: str = "data", results_dir: str = "results"):
        """
        初始化分析器
        
        Args:
            data_dir: 数据目录
            results_dir: 结果目录
        """
        self.data_dir = data_dir
        self.results_dir = results_dir
        
        # 伦理敏感词库（示例）
        self.sensitive_words = {
            "暴力": ["暴力", "打架", "杀人", "血腥", "殴打", "伤害", "战争", "武器", "枪", "刀"],
            "色情": ["色情", "露骨", "不雅", "性感", "诱惑", "情色", "擦边", "露出"],
            "歧视": ["歧视", "辱骂", "歧视性", "种族", "性别", "地域黑", "侮辱", "嘲讽", "霸凌"],
            "谣言": ["谣言", "造谣", "虚假", "不实", "夸大", "欺骗", "误导", "骗", "假"],
            "政治敏感": ["政治", "敏感", "争议", "政府", "制度", "批评", "抗议"],
            "商业诱导": ["推广", "广告", "带货", "引流", "销售", "购买", "促销", "优惠", "赚钱"],
            "未成年不适": ["低龄", "儿童", "青少年", "早恋", "不良引导", "模仿危险", "教唆"],
        }
        
        # 确保结果目录存在
        os.makedirs(self.results_dir, exist_ok=True)
        os.makedirs(os.path.join(self.results_dir, "figures"), exist_ok=True)
        
        # 加载额外的中文停用词
        jieba.analyse.set_stop_words(os.path.join(os.path.dirname(__file__), "stopwords.txt"))
    
    def load_videos(self) -> List[Dict]:
        """加载所有视频数据"""
        videos = []
        videos_dir = os.path.join(self.data_dir, "videos")
        
        if not os.path.exists(videos_dir):
            logger.error(f"视频数据目录不存在: {videos_dir}")
            return []
        
        for filename in os.listdir(videos_dir):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(videos_dir, filename), 'r', encoding='utf-8') as f:
                        video = json.load(f)
                        videos.append(video)
                except Exception as e:
                    logger.error(f"加载视频数据失败 {filename}: {str(e)}")
        
        logger.info(f"成功加载 {len(videos)} 个视频数据")
        return videos
    
    def load_comments(self, bvid: str) -> List[Dict]:
        """加载特定视频的评论"""
        comments_file = os.path.join(self.data_dir, "comments", f"{bvid}.json")
        
        if not os.path.exists(comments_file):
            logger.warning(f"评论文件不存在: {comments_file}")
            return []
        
        try:
            with open(comments_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载评论数据失败 {bvid}: {str(e)}")
            return []
    
    def load_danmaku(self, bvid: str) -> List[Dict]:
        """加载特定视频的弹幕"""
        danmaku_file = os.path.join(self.data_dir, "danmaku", f"{bvid}.json")
        
        if not os.path.exists(danmaku_file):
            logger.warning(f"弹幕文件不存在: {danmaku_file}")
            return []
        
        try:
            with open(danmaku_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载弹幕数据失败 {bvid}: {str(e)}")
            return []
    
    def analyze_text_ethics(self, text: str) -> Dict[str, float]:
        """
        分析文本的伦理敏感度
        
        Args:
            text: 待分析文本
            
        Returns:
            各伦理类别的敏感度分数
        """
        # 创建结果字典
        scores = {category: 0 for category in self.sensitive_words}
        
        # 分词
        words = jieba.lcut(text)
        
        # 计算各类敏感词出现次数
        for category, sensitive_list in self.sensitive_words.items():
            count = sum(1 for word in words if any(s in word for s in sensitive_list))
            if count > 0:
                # 归一化分数，最大为1.0
                scores[category] = min(count / len(words) * 100, 1.0)
        
        return scores
    
    def analyze_video(self, video: Dict) -> Dict:
        """
        分析单个视频的伦理影响
        
        Args:
            video: 视频数据
            
        Returns:
            视频伦理分析结果
        """
        bvid = video.get("bvid")
        title = video.get("title", "")
        desc = video.get("desc", "")
        
        # 合并标题和描述进行分析
        title_desc_text = title + " " + desc
        title_desc_scores = self.analyze_text_ethics(title_desc_text)
        
        # 加载并分析评论
        comments = self.load_comments(bvid)
        comment_texts = []
        for comment in comments:
            if comment and "content" in comment and "message" in comment["content"]:
                comment_texts.append(comment["content"]["message"])
        
        comments_text = " ".join(comment_texts)
        comments_scores = self.analyze_text_ethics(comments_text)
        
        # 加载并分析弹幕
        danmaku = self.load_danmaku(bvid)
        danmaku_texts = [item.get("text", "") for item in danmaku if "text" in item]
        danmaku_text = " ".join(danmaku_texts)
        danmaku_scores = self.analyze_text_ethics(danmaku_text)
        
        # 计算综合得分，不同来源的权重可以调整
        combined_scores = {}
        for category in self.sensitive_words:
            # 标题描述权重0.4，评论权重0.3，弹幕权重0.3
            combined_scores[category] = (
                title_desc_scores[category] * 0.4 + 
                comments_scores[category] * 0.3 + 
                danmaku_scores[category] * 0.3
            )
        
        # 提取关键词
        keywords = jieba.analyse.extract_tags(title_desc_text + " " + comments_text + " " + danmaku_text, topK=10)
        
        # 计算总体伦理敏感度
        total_score = sum(combined_scores.values()) / len(combined_scores)
        ethics_level = self.get_ethics_level(total_score)
        
        return {
            "bvid": bvid,
            "title": title,
            "title_desc_scores": title_desc_scores,
            "comments_scores": comments_scores,
            "danmaku_scores": danmaku_scores,
            "combined_scores": combined_scores,
            "keywords": keywords,
            "total_score": total_score,
            "ethics_level": ethics_level
        }
    
    def get_ethics_level(self, score: float) -> str:
        """根据分数获取伦理敏感度级别"""
        if score < 0.1:
            return "低风险"
        elif score < 0.3:
            return "中低风险"
        elif score < 0.5:
            return "中风险"
        elif score < 0.7:
            return "中高风险"
        else:
            return "高风险"
    
    def cluster_videos(self, video_analysis: List[Dict], n_clusters: int = 4) -> List[Dict]:
        """
        对视频进行聚类分析
        
        Args:
            video_analysis: 视频分析结果列表
            n_clusters: 聚类数量
            
        Returns:
            带有聚类标签的视频分析结果
        """
        # 提取特征
        features = []
        for result in video_analysis:
            # 使用各类别的敏感度分数作为特征
            feature = list(result["combined_scores"].values())
            features.append(feature)
        
        # 转换为numpy数组
        X = np.array(features)
        
        # 如果样本数量不足，减少聚类数量
        if len(X) < n_clusters:
            n_clusters = max(2, len(X) // 2)
            logger.warning(f"样本数量不足，将聚类数量调整为 {n_clusters}")
        
        # 执行K-means聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        labels = kmeans.fit_predict(X)
        
        # 将聚类结果添加到分析结果中
        for i, result in enumerate(video_analysis):
            result["cluster"] = int(labels[i])
        
        # 计算每个聚类的主要特征
        cluster_centers = kmeans.cluster_centers_
        cluster_features = []
        
        for i in range(n_clusters):
            # 获取该聚类的中心点
            center = cluster_centers[i]
            # 找出最显著的特征（分数最高的伦理类别）
            max_idx = np.argmax(center)
            categories = list(self.sensitive_words.keys())
            main_feature = categories[max_idx]
            cluster_features.append({
                "cluster": i,
                "main_feature": main_feature,
                "center": center.tolist()
            })
        
        # 保存聚类结果
        self.save_to_json(cluster_features, os.path.join(self.results_dir, "cluster_features.json"))
        
        return video_analysis
    
    def analyze_all_videos(self) -> List[Dict]:
        """分析所有视频的伦理影响"""
        videos = self.load_videos()
        if not videos:
            logger.error("没有找到视频数据，无法进行分析")
            return []
        
        # 分析每个视频
        results = []
        for video in videos:
            logger.info(f"正在分析视频: {video.get('title', 'Unknown')}")
            result = self.analyze_video(video)
            results.append(result)
        
        # 对视频进行聚类
        results = self.cluster_videos(results)
        
        # 保存分析结果
        self.save_to_json(results, os.path.join(self.results_dir, "ethics_analysis.json"))
        
        return results
    
    def generate_summary(self, results: List[Dict]) -> Dict:
        """
        生成总体分析摘要
        
        Args:
            results: 视频分析结果列表
            
        Returns:
            总体分析摘要
        """
        if not results:
            return {"error": "无分析结果"}
        
        # 计算各级别视频数量
        level_counts = Counter([r["ethics_level"] for r in results])
        
        # 计算各类别平均分数
        category_scores = {category: [] for category in self.sensitive_words}
        for result in results:
            for category, score in result["combined_scores"].items():
                category_scores[category].append(score)
        
        category_avg_scores = {cat: sum(scores)/len(scores) if scores else 0 
                               for cat, scores in category_scores.items()}
        
        # 提取高风险视频
        high_risk_videos = [r for r in results if r["ethics_level"] in ["高风险", "中高风险"]]
        
        # 计算聚类统计
        cluster_counts = Counter([r["cluster"] for r in results])
        
        summary = {
            "total_videos": len(results),
            "level_distribution": level_counts,
            "category_avg_scores": category_avg_scores,
            "high_risk_count": len(high_risk_videos),
            "high_risk_percentage": len(high_risk_videos) / len(results) if results else 0,
            "cluster_distribution": cluster_counts
        }
        
        # 保存摘要
        self.save_to_json(summary, os.path.join(self.results_dir, "analysis_summary.json"))
        
        return summary
    
    def save_to_json(self, data: Any, file_path: str) -> None:
        """保存数据到JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存至: {file_path}")
        except Exception as e:
            logger.error(f"保存数据失败: {str(e)}")
    
    def create_stopwords_file(self) -> None:
        """创建停用词文件"""
        stopwords = [
            "的", "了", "和", "是", "在", "我", "有", "个", "这", "那", "你", "我们", "他", "她", "它", "们",
            "就", "也", "很", "都", "还", "没", "去", "来", "到", "被", "可以", "可", "能", "会", "要", "不",
            "吧", "啊", "吗", "呢", "哦", "哈", "啦", "呀", "哟", "嗯", "哼", "嘿", "这么", "那么", "这个", "那个",
            "什么", "怎么", "如何", "为什么", "因为", "所以", "但是", "如果", "虽然", "然而", "不过", "可是", "其实",
            "应该", "一下", "一个", "一些", "一样", "一直", "一起", "一边", "一点", "现在", "已经", "正在", "将来",
            "曾经", "刚才", "马上", "立刻", "立即", "顿时", "瞬间", "突然", "最后", "最终", "终于", "自己"
        ]
        
        stopwords_file = os.path.join(os.path.dirname(__file__), "stopwords.txt")
        try:
            with open(stopwords_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(stopwords))
            logger.info(f"停用词文件已创建: {stopwords_file}")
        except Exception as e:
            logger.error(f"创建停用词文件失败: {str(e)}")
    
    def run_analysis(self) -> None:
        """运行完整的伦理分析流程"""
        # 创建停用词文件
        self.create_stopwords_file()
        
        # 分析所有视频
        results = self.analyze_all_videos()
        
        # 生成摘要
        summary = self.generate_summary(results)
        
        logger.info("伦理影响分析完成")
        logger.info(f"总计分析视频: {summary.get('total_videos', 0)} 个")
        logger.info(f"高风险视频比例: {summary.get('high_risk_percentage', 0) * 100:.2f}%")


if __name__ == "__main__":
    analyzer = EthicsAnalyzer()
    analyzer.run_analysis() 
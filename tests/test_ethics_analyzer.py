#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
伦理分析器模块测试
"""

import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.analyzer.ethics_analyzer import EthicsAnalyzer

class TestEthicsAnalyzer(unittest.TestCase):
    """伦理分析器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = EthicsAnalyzer(data_dir="tests/data", results_dir="tests/results")
        
        # 创建测试目录
        os.makedirs("tests/data/videos", exist_ok=True)
        os.makedirs("tests/data/comments", exist_ok=True)
        os.makedirs("tests/data/danmaku", exist_ok=True)
        os.makedirs("tests/results", exist_ok=True)
        
        # 创建伦理敏感词库
        self.sensitive_words = {
            "暴力": ["暴力", "打架", "杀人"],
            "色情": ["色情", "不雅", "擦边"],
            "歧视": ["歧视", "辱骂", "侮辱"],
        }
        
        # 创建测试数据
        self.test_video = {
            "bvid": "BV1234567890",
            "title": "测试视频标题，包含暴力内容",
            "desc": "这是一个测试描述，包含打架场景",
            "view": 10000,
            "pubdate": 1628553600
        }
        
        # 保存测试视频数据
        with open("tests/data/videos/BV1234567890.json", "w", encoding="utf-8") as f:
            json.dump(self.test_video, f, ensure_ascii=False)
    
    def tearDown(self):
        """测试后清理"""
        # 清理测试数据文件
        if os.path.exists("tests/data/videos/BV1234567890.json"):
            os.remove("tests/data/videos/BV1234567890.json")
    
    def test_analyze_text_ethics(self):
        """测试文本伦理分析功能"""
        # 测试文本
        text = "这是一个包含暴力和打架内容的测试文本"
        
        # 替换敏感词库为测试用库
        original_sensitive_words = self.analyzer.sensitive_words
        self.analyzer.sensitive_words = self.sensitive_words
        
        # 测试文本分析
        result = self.analyzer.analyze_text_ethics(text)
        
        # 恢复敏感词库
        self.analyzer.sensitive_words = original_sensitive_words
        
        # 验证结果
        self.assertIn("暴力", result)
        self.assertIn("色情", result)
        self.assertIn("歧视", result)
        self.assertTrue(result["暴力"] > 0)  # 应检测到暴力内容
        self.assertEqual(result["色情"], 0)  # 不应检测到色情内容
        self.assertEqual(result["歧视"], 0)  # 不应检测到歧视内容
    
    def test_get_ethics_level(self):
        """测试伦理级别判断功能"""
        self.assertEqual(self.analyzer.get_ethics_level(0.05), "低风险")
        self.assertEqual(self.analyzer.get_ethics_level(0.15), "中低风险")
        self.assertEqual(self.analyzer.get_ethics_level(0.35), "中风险")
        self.assertEqual(self.analyzer.get_ethics_level(0.55), "中高风险")
        self.assertEqual(self.analyzer.get_ethics_level(0.75), "高风险")
    
    @patch("src.analyzer.ethics_analyzer.EthicsAnalyzer.load_comments")
    @patch("src.analyzer.ethics_analyzer.EthicsAnalyzer.load_danmaku")
    def test_analyze_video(self, mock_load_danmaku, mock_load_comments):
        """测试视频分析功能"""
        # 模拟评论和弹幕数据
        mock_load_comments.return_value = [
            {"content": {"message": "这个视频真好看"}}
        ]
        mock_load_danmaku.return_value = [
            {"text": "好看"},
            {"text": "支持"}
        ]
        
        # 替换敏感词库为测试用库
        original_sensitive_words = self.analyzer.sensitive_words
        self.analyzer.sensitive_words = self.sensitive_words
        
        # 分析测试视频
        result = self.analyzer.analyze_video(self.test_video)
        
        # 恢复敏感词库
        self.analyzer.sensitive_words = original_sensitive_words
        
        # 验证结果
        self.assertEqual(result["bvid"], "BV1234567890")
        self.assertEqual(result["title"], "测试视频标题，包含暴力内容")
        self.assertIn("title_desc_scores", result)
        self.assertIn("comments_scores", result)
        self.assertIn("danmaku_scores", result)
        self.assertIn("combined_scores", result)
        self.assertIn("total_score", result)
        self.assertIn("ethics_level", result)
        
        # 测试标题描述中的暴力内容应被检测到
        self.assertTrue(result["title_desc_scores"]["暴力"] > 0)

if __name__ == "__main__":
    unittest.main() 
#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
B站热门视频伦理影响评估系统
主程序入口
"""

import os
import sys
import time
import argparse
import logging
from typing import Dict, List, Any
from datetime import datetime

from src.crawler import BilibiliCrawler
from src.analyzer import EthicsAnalyzer
from src.visualizer import DataVisualizer
from src.utils import setup_logger, get_timestamp

# 配置日志
logger = setup_logger("main")

def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="B站热门视频伦理影响评估系统")
    
    parser.add_argument("--mode", type=str, default="all", 
                        choices=["all", "crawl", "analyze", "visualize"],
                        help="运行模式: all-全部运行, crawl-仅爬取, analyze-仅分析, visualize-仅可视化")
    
    parser.add_argument("--pages", type=int, default=2,
                        help="爬取的热门页数")
    
    parser.add_argument("--use-proxy", action="store_true", default=True,
                        help="是否使用代理池")
    
    parser.add_argument("--data-dir", type=str, default="data",
                        help="数据存储目录")
    
    parser.add_argument("--results-dir", type=str, default="results",
                        help="结果存储目录")
    
    return parser.parse_args()

def run_crawler(args):
    """运行爬虫模块"""
    logger.info("开始运行爬虫模块")
    start_time = time.time()
    
    crawler = BilibiliCrawler(
        use_proxy=args.use_proxy,
        data_dir=args.data_dir
    )
    
    crawler.crawl_videos(page_count=args.pages)
    
    elapsed = time.time() - start_time
    logger.info(f"爬虫模块运行完成，耗时: {elapsed:.2f}秒")

def run_analyzer(args):
    """运行分析模块"""
    logger.info("开始运行伦理分析模块")
    start_time = time.time()
    
    analyzer = EthicsAnalyzer(
        data_dir=args.data_dir,
        results_dir=args.results_dir
    )
    
    analyzer.run_analysis()
    
    elapsed = time.time() - start_time
    logger.info(f"伦理分析模块运行完成，耗时: {elapsed:.2f}秒")

def run_visualizer(args):
    """运行可视化模块"""
    logger.info("开始运行数据可视化模块")
    start_time = time.time()
    
    visualizer = DataVisualizer(
        results_dir=args.results_dir,
        output_dir=os.path.join(args.results_dir, "figures")
    )
    
    visualizer.generate_all_visualizations()
    
    elapsed = time.time() - start_time
    logger.info(f"数据可视化模块运行完成，耗时: {elapsed:.2f}秒")

def main():
    """主函数"""
    args = parse_args()
    
    # 打印运行信息
    logger.info("=" * 50)
    logger.info("B站热门视频伦理影响评估系统")
    logger.info(f"运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"运行模式: {args.mode}")
    logger.info(f"爬取页数: {args.pages}")
    logger.info(f"使用代理: {args.use_proxy}")
    logger.info(f"数据目录: {args.data_dir}")
    logger.info(f"结果目录: {args.results_dir}")
    logger.info("=" * 50)
    
    # 确保目录存在
    os.makedirs(args.data_dir, exist_ok=True)
    os.makedirs(args.results_dir, exist_ok=True)
    
    # 根据模式运行对应模块
    if args.mode in ["all", "crawl"]:
        run_crawler(args)
    
    if args.mode in ["all", "analyze"]:
        run_analyzer(args)
    
    if args.mode in ["all", "visualize"]:
        run_visualizer(args)
    
    logger.info("程序运行完成！")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("程序被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"程序运行出错: {str(e)}", exc_info=True)
        sys.exit(1) 
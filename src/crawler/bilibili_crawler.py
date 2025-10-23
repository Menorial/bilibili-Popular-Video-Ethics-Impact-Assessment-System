import os
import json
import time
import random
import logging
import requests
from typing import Dict, List, Optional
from datetime import datetime
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.proxy.proxy_pool import get_proxy_pool

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BilibiliCrawler:
    """B站热门视频爬虫类"""
    
    def __init__(self, use_proxy: bool = True, max_retries: int = 3, data_dir: str = "data"):
        """
        初始化爬虫
        
        Args:
            use_proxy: 是否使用代理
            max_retries: 最大重试次数
            data_dir: 数据存储目录
        """
        self.use_proxy = use_proxy
        self.max_retries = max_retries
        self.data_dir = data_dir
        # TODO: 替换为你自己的学号（如不需要可删除）
        self.student_id = "YOUR_STUDENT_ID"
        self.proxy_pool = get_proxy_pool() if use_proxy else None
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://www.bilibili.com/',
            'X-Student-ID': self.student_id
        }
        
        # 确保数据目录存在
        os.makedirs(os.path.join(self.data_dir, "videos"), exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "comments"), exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "danmaku"), exist_ok=True)
    
    def make_request(self, url: str, params: Dict = None) -> Optional[Dict]:
        """
        发送HTTP请求，处理代理和重试逻辑
        
        Args:
            url: 请求URL
            params: 请求参数
            
        Returns:
            响应JSON或None（如果请求失败）
        """
        for retry in range(self.max_retries):
            try:
                proxies = self.proxy_pool.get_proxy() if self.use_proxy else None
                response = requests.get(
                    url, 
                    headers=self.headers, 
                    params=params, 
                    proxies=proxies,
                    timeout=10
                )
                response.raise_for_status()
                
                # 随机延迟，避免过快请求
                time.sleep(random.uniform(1, 3))
                
                return response.json()
            except Exception as e:
                logger.warning(f"请求失败 (重试 {retry+1}/{self.max_retries}): {str(e)}")
                # 如果不是最后一次重试，等待一段时间后重试
                if retry < self.max_retries - 1:
                    time.sleep(random.uniform(2, 5))
        
        logger.error(f"请求失败，已达到最大重试次数: {url}")
        return None
    
    def get_popular_videos(self, page: int = 1, page_size: int = 20) -> List[Dict]:
        """
        获取B站热门视频列表
        
        Args:
            page: 页码
            page_size: 每页视频数量
            
        Returns:
            热门视频列表
        """
        # B站热门视频API
        url = "https://api.bilibili.com/x/web-interface/popular"
        params = {
            "ps": page_size,
            "pn": page
        }
        
        response = self.make_request(url, params)
        if not response or response.get("code") != 0:
            logger.error("获取热门视频失败")
            return []
        
        videos = response.get("data", {}).get("list", [])
        logger.info(f"成功获取 {len(videos)} 个热门视频")
        return videos
    
    def get_video_info(self, bvid: str) -> Optional[Dict]:
        """
        获取视频详细信息
        
        Args:
            bvid: 视频BV号
            
        Returns:
            视频信息或None（如果获取失败）
        """
        url = "https://api.bilibili.com/x/web-interface/view"
        params = {"bvid": bvid}
        
        response = self.make_request(url, params)
        if not response or response.get("code") != 0:
            logger.error(f"获取视频信息失败: {bvid}")
            return None
        
        return response.get("data")
    
    def get_video_comments(self, aid: int, page: int = 1, page_size: int = 20) -> List[Dict]:
        """
        获取视频评论
        
        Args:
            aid: 视频AV号
            page: 页码
            page_size: 每页评论数
            
        Returns:
            评论列表
        """
        url = "https://api.bilibili.com/x/v2/reply"
        params = {
            "type": 1,
            "oid": aid,
            "pn": page,
            "ps": page_size,
            "sort": 2  # 按热度排序
        }
        
        response = self.make_request(url, params)
        if not response or response.get("code") != 0:
            logger.error(f"获取视频评论失败: av{aid}")
            return []
        
        replies = response.get("data", {}).get("replies", [])
        logger.info(f"成功获取 {len(replies)} 条评论")
        return replies
    
    def get_danmaku(self, cid: int) -> List[Dict]:
        """
        获取视频弹幕
        
        Args:
            cid: 视频分P的ID
            
        Returns:
            弹幕列表
        """
        url = f"https://api.bilibili.com/x/v1/dm/list.so?oid={cid}"
        
        try:
            proxies = self.proxy_pool.get_proxy() if self.use_proxy else None
            response = requests.get(url, headers=self.headers, proxies=proxies)
            response.raise_for_status()
            
            # 解析XML格式的弹幕
            # 简化处理，实际项目中应该使用XML解析
            danmaku_text = []
            for line in response.text.split('\n'):
                if '<d p=' in line:
                    # 提取弹幕文本
                    text = line.split('">')[1].split('</d>')[0]
                    danmaku_text.append({"text": text})
            
            logger.info(f"成功获取 {len(danmaku_text)} 条弹幕")
            return danmaku_text
        except Exception as e:
            logger.error(f"获取弹幕失败: {str(e)}")
            return []
    
    def save_to_json(self, data: Dict, file_path: str) -> None:
        """保存数据到JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存至: {file_path}")
        except Exception as e:
            logger.error(f"保存数据失败: {str(e)}")
    
    def crawl_videos(self, page_count: int = 5) -> None:
        """
        爬取多页热门视频数据
        
        Args:
            page_count: 爬取的页数
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        all_videos = []
        
        for page in range(1, page_count + 1):
            logger.info(f"开始爬取第 {page} 页热门视频")
            videos = self.get_popular_videos(page=page)
            
            for video in videos:
                bvid = video.get("bvid")
                if not bvid:
                    continue
                
                # 获取详细信息
                video_info = self.get_video_info(bvid)
                if not video_info:
                    continue
                
                # 视频基本信息
                video_data = {
                    "bvid": bvid,
                    "aid": video_info.get("aid"),
                    "title": video_info.get("title"),
                    "desc": video_info.get("desc"),
                    "owner": video_info.get("owner", {}).get("name"),
                    "pubdate": video_info.get("pubdate"),
                    "ctime": video_info.get("ctime"),
                    "duration": video_info.get("duration"),
                    "view": video_info.get("stat", {}).get("view"),
                    "danmaku": video_info.get("stat", {}).get("danmaku"),
                    "reply": video_info.get("stat", {}).get("reply"),
                    "favorite": video_info.get("stat", {}).get("favorite"),
                    "coin": video_info.get("stat", {}).get("coin"),
                    "share": video_info.get("stat", {}).get("share"),
                    "like": video_info.get("stat", {}).get("like"),
                    "tag": video_info.get("tag", "").split(","),
                    "tname": video_info.get("tname")
                }
                
                # 保存视频信息
                video_file = os.path.join(self.data_dir, "videos", f"{bvid}.json")
                self.save_to_json(video_data, video_file)
                all_videos.append(video_data)
                
                # 获取评论
                aid = video_info.get("aid")
                if aid:
                    comments = self.get_video_comments(aid)
                    comments_file = os.path.join(self.data_dir, "comments", f"{bvid}.json")
                    self.save_to_json(comments, comments_file)
                
                # 获取弹幕
                cid = video_info.get("cid")
                if cid:
                    danmaku = self.get_danmaku(cid)
                    danmaku_file = os.path.join(self.data_dir, "danmaku", f"{bvid}.json")
                    self.save_to_json(danmaku, danmaku_file)
                
                # 随机延迟，避免频繁请求
                time.sleep(random.uniform(2, 5))
        
        # 保存所有视频信息到一个文件
        all_videos_file = os.path.join(self.data_dir, f"popular_videos_{timestamp}.json")
        self.save_to_json(all_videos, all_videos_file)
        logger.info(f"爬取完成，共获取 {len(all_videos)} 个视频信息")


if __name__ == "__main__":
    # 创建爬虫并开始爬取
    crawler = BilibiliCrawler(use_proxy=True)
    crawler.crawl_videos(page_count=2)  # 爬取2页，避免过多请求 
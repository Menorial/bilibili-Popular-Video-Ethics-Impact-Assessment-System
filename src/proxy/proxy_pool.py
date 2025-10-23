import logging
from typing import Dict, Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProxyPool:
    """快代理独享代理池，支持用户名密码认证"""
    def __init__(self):
        # TODO: 替换为你自己的代理用户名
        self.username = "your_proxy_username"
        
        # TODO: 替换为你自己的代理密码
        self.password = "your_proxy_password"
        
        # TODO: 替换为你自己的代理IP地址
        self.proxy_ip = "proxy.example.com"
        
        # TODO: 替换为你自己的代理端口
        self.proxy_port = "8080"
        
        self.proxies = [{
            "ip": self.proxy_ip,
            "port": self.proxy_port,
            "username": self.username,
            "password": self.password
        }]
        
        # TODO: 替换为你自己的学号（如不需要可删除）
        self.student_id = "YOUR_STUDENT_ID"

    def get_proxy(self) -> Optional[Dict[str, str]]:
        """获取一个可用代理"""
        if not self.proxies:
            logger.warning("代理池为空，无法提供代理")
            return None
        proxy = self.proxies[0]
        proxy_url = f"http://{proxy['username']}:{proxy['password']}@{proxy['ip']}:{proxy['port']}"
        return {
            "http": proxy_url,
            "https": proxy_url
        }

    def get_proxy_stats(self) -> Dict:
        """获取代理池统计信息"""
        return {
            "total_proxies": len(self.proxies),
            "proxy_ip": self.proxy_ip,
            "proxy_port": self.proxy_port,
            "username": self.username
        }

# 单例模式实现代理池
_proxy_pool_instance = None

def get_proxy_pool() -> ProxyPool:
    global _proxy_pool_instance
    if _proxy_pool_instance is None:
        _proxy_pool_instance = ProxyPool()
    return _proxy_pool_instance

if __name__ == "__main__":
    pool = get_proxy_pool()
    proxy = pool.get_proxy()
    print(f"获取到代理: {proxy}")
    stats = pool.get_proxy_stats()
    print(f"代理池状态: {stats}") 
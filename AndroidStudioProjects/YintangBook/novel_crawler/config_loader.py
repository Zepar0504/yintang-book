"""
配置文件加载模块
"""

import yaml
from pathlib import Path
from typing import Optional


class ConfigLoader:
    """配置文件加载器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = {}
        self.load()
    
    def load(self) -> dict:
        """加载配置文件"""
        if not self.config_path.exists():
            print(f"配置文件不存在：{self.config_path}")
            return self.config
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
        except Exception as e:
            print(f"加载配置文件失败：{e}")
        
        return self.config
    
    def get_sources(self) -> list[dict]:
        """获取书源配置"""
        return self.config.get('sources', [])
    
    def get_download_config(self) -> dict:
        """获取下载配置"""
        return self.config.get('download', {
            'default_dir': './downloads',
            'max_concurrent': 10,
            'request_delay': 0.5,
            'retry_count': 3
        })
    
    def get_crawler_config(self) -> dict:
        """获取爬虫配置"""
        return self.config.get('crawler', {
            'timeout': 10,
            'random_ua': True
        })


def load_config(config_path: str = "config.yaml") -> ConfigLoader:
    """加载配置文件的便捷函数"""
    return ConfigLoader(config_path)

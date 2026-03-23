#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 GitHub 搜索并下载《逐玉》小说
"""

from __future__ import annotations
import os
import re
import sys
import time
import requests
import base64
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from fake_useragent import UserAgent


class GitHubZhuyuCrawler:
    """从 GitHub 爬取《逐玉》小说"""
    
    def __init__(self, download_dir: str = "downloads"):
        self.download_dir = Path(download_dir) / "zhuyu_github"
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': str(ua.chrome),
            'Accept': 'application/vnd.github.v3+json',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        })
        
        self.timeout = 30
        
        # GitHub API URLs
        self.search_api = "https://api.github.com/search/code"
        self.raw_base = "https://raw.githubusercontent.com"
    
    def search_github(self, keyword: str = '逐玉') -> List[Dict]:
        """搜索 GitHub 仓库"""
        results = []
        
        # 不同的搜索查询
        queries = [
            f'{keyword} 小说',
            f'{keyword} txt',
            f'{keyword} 电子书',
            keyword,
        ]
        
        for query in queries:
            print(f"\n搜索 GitHub: {query}")
            try:
                url = f"{self.search_api}?q={query}&per_page=10"
                resp = self.session.get(url, timeout=self.timeout)
                
                if resp.status_code == 401:
                    print("  需要 GitHub API 认证，尝试直接访问仓库...")
                    break
                    
                if resp.status_code != 200:
                    print(f"  状态码：{resp.status_code}")
                    continue
                
                data = resp.json()
                total = data.get('total_count', 0)
                print(f"  总结果：{total}")
                
                for item in data.get('items', [])[:10]:
                    repo = item.get('repository', {})
                    result = {
                        'name': item.get('name', ''),
                        'path': item.get('path', ''),
                        'repo_name': repo.get('full_name', ''),
                        'repo_url': repo.get('html_url', ''),
                        'file_url': item.get('html_url', ''),
                    }
                    results.append(result)
                    print(f"  - {result['name']} ({result['repo_name']})")
                    
            except Exception as e:
                print(f"  搜索失败：{str(e)[:60]}")
        
        return results
    
    def search_repositories(self, keyword: str = '逐玉') -> List[Dict]:
        """搜索包含关键词的 GitHub 仓库"""
        results = []
        
        print(f"\n搜索仓库：{keyword}")
        try:
            # 搜索仓库
            url = f"https://api.github.com/search/repositories?q={keyword}&per_page=20"
            resp = self.session.get(url, timeout=self.timeout)
            
            if resp.status_code != 200:
                print(f"  状态码：{resp.status_code}")
                return results
            
            data = resp.json()
            for item in data.get('items', [])[:10]:
                result = {
                    'name': item.get('name', ''),
                    'full_name': item.get('full_name', ''),
                    'description': item.get('description', ''),
                    'url': item.get('html_url', ''),
                    'stars': item.get('stargazers_count', 0),
                }
                results.append(result)
                print(f"  - {result['full_name']} (⭐{result['stars']})")
                
        except Exception as e:
            print(f"  搜索失败：{str(e)[:60]}")
        
        return results
    
    def get_repo_contents(self, repo_full_name: str, path: str = '') -> List[Dict]:
        """获取仓库内容列表"""
        contents = []
        
        try:
            api_url = f"https://api.github.com/repos/{repo_full_name}/contents/{path}"
            resp = self.session.get(api_url, timeout=self.timeout)
            
            if resp.status_code != 200:
                return contents
            
            data = resp.json()
            if isinstance(data, list):
                for item in data:
                    contents.append({
                        'name': item.get('name', ''),
                        'path': item.get('path', ''),
                        'type': item.get('type', ''),
                        'download_url': item.get('download_url', ''),
                    })
        except Exception as e:
            print(f"  获取内容失败：{str(e)[:50]}")
        
        return contents
    
    def find_novel_files(self, repo_full_name: str) -> List[Dict]:
        """在仓库中查找小说文件"""
        novel_files = []
        
        # 获取根目录内容
        contents = self.get_repo_contents(repo_full_name)
        
        # 查找可能的小说文件
        for item in contents:
            name = item['name'].lower()
            if ('逐玉' in name or 'zhuyu' in name or 
                name.endswith('.txt') or name.endswith('.md')):
                novel_files.append(item)
        
        # 递归查找子目录
        for item in contents:
            if item['type'] == 'dir':
                sub_contents = self.get_repo_contents(repo_full_name, item['path'])
                for sub in sub_contents:
                    sub_name = sub['name'].lower()
                    if ('逐玉' in sub_name or 'zhuyu' in sub_name or 
                        sub_name.endswith('.txt') or sub_name.endswith('.md')):
                        novel_files.append(sub)
        
        return novel_files
    
    def download_file(self, download_url: str, filename: str) -> Optional[str]:
        """下载单个文件"""
        try:
            print(f"  下载：{download_url[:70]}...")
            resp = self.session.get(download_url, timeout=self.timeout)
            
            if resp.status_code != 200:
                print(f"    失败：状态码 {resp.status_code}")
                return None
            
            content = resp.text
            
            # 验证内容
            if len(content) < 100:
                print(f"    文件内容过小")
                return None
            
            # 保存文件
            filepath = self.download_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"    成功！大小：{len(content):,} 字符")
            return str(filepath)
            
        except Exception as e:
            print(f"    下载失败：{str(e)[:50]}")
            return None
    
    def crawl_all(self, keyword: str = '逐玉') -> List[str]:
        """爬取所有可能的资源"""
        downloaded_files = []
        
        print("=" * 60)
        print("从 GitHub 搜索《逐玉》")
        print("=" * 60)
        
        # 1. 搜索代码文件
        code_results = self.search_github(keyword)
        
        # 2. 搜索仓库
        repo_results = self.search_repositories(keyword)
        
        # 3. 从仓库中查找小说文件
        for repo in repo_results:
            print(f"\n分析仓库：{repo['full_name']}")
            files = self.find_novel_files(repo['full_name'])
            
            for file_info in files:
                download_url = file_info.get('download_url')
                if download_url:
                    filename = f"{repo['name']}_{file_info['name']}"
                    filepath = self.download_file(download_url, filename)
                    if filepath:
                        downloaded_files.append(filepath)
        
        return downloaded_files


def main():
    """主函数"""
    print("=" * 60)
    print("GitHub《逐玉》小说爬虫")
    print("=" * 60)
    
    crawler = GitHubZhuyuCrawler(download_dir="./downloads")
    files = crawler.crawl_all('逐玉')
    
    print("\n" + "=" * 60)
    print("爬取完成")
    print("=" * 60)
    
    if files:
        print(f"下载文件数：{len(files)}")
        for f in files:
            print(f"  - {f}")
            size = os.path.getsize(f)
            print(f"    大小：{size:,} 字节")
        return 0
    else:
        print("GitHub 上没有找到《逐玉》小说资源。")
        print("建议：")
        print("1. 尝试直接访问 https://github.com/search?q=逐玉")
        print("2. 提供具体的书源 URL")
        return 1


if __name__ == "__main__":
    sys.exit(main())

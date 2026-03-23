#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从全网爬取《西游记》
支持多个书源网站，包括 GitHub、维基文库等
"""

from __future__ import annotations
import os
import re
import sys
import time
import json
import zipfile
import io
import requests
from pathlib import Path
from typing import List, Tuple, Optional

# 使用 fake_useragent 如果可用
try:
    from fake_useragent import UserAgent
    ua = UserAgent()
except ImportError:
    ua = None


class XiaoShuoCrawler:
    """小说爬虫类 - 支持多源爬取"""
    
    def __init__(self, download_dir: str = "downloads"):
        self.download_dir = Path(download_dir) / "xiyouji"
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': ua.firefox if ua else 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'text/plain,*/*;q=0.9',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        })
        self.timeout = 60  # 增加超时时间
        self.delay = 2.0   # 请求延迟（秒）
        self.max_retries = 5  # 最大重试次数
        
        # 可靠的 GitHub 源
        self.github_sources = [
            {
                "name": "GitHub - FourMasterpieces",
                "url": "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/西游记.txt",
            },
            {
                "name": "GitHub - Novel 仓库 1",
                "url": "https://raw.githubusercontent.com/zyf718/Novel/master/西游记.txt",
            },
            {
                "name": "GitHub - Novel 仓库 2",
                "url": "https://raw.githubusercontent.com/kangwan0527/Novel/master/四大名著/西游记.txt",
            },
            {
                "name": "GitHub - ChineseNovels",
                "url": "https://raw.githubusercontent.com/yingxiangpoetry/ChineseNovels/master/XiYouJi.txt",
            },
        ]
        
        # 备用方案 - 从 GitHub Archive 下载 ZIP
        self.zip_sources = [
            {
                "name": "GitHub ZIP - FourMasterpieces",
                "url": "https://github.com/leavesongs/FourMasterpieces/archive/refs/heads/master.zip",
                "path_in_zip": "FourMasterpieces-master/西游记.txt",
            },
        ]
        
        # 维基文库 - 备用
        self.wikisource_url = "https://zh.wikisource.org/wiki/西遊記"
    
    def _get_with_retry(self, url: str, headers: dict = None) -> Optional[str]:
        """带重试的 GET 请求，返回文本内容"""
        for i in range(self.max_retries):
            try:
                response = self.session.get(url, headers=headers, timeout=self.timeout)
                if response.status_code == 200:
                    content = response.text
                    if len(content) > 10000:  # 验证内容长度
                        return content
                time.sleep(self.delay * (i + 1))
            except Exception as e:
                print(f"    错误：{e}")
                time.sleep(self.delay * (i + 1))
        return None
    
    def crawl_github_source(self, source: dict) -> Optional[Tuple[str, str]]:
        """从单个 GitHub 源爬取"""
        print(f"\n尝试：{source['name']}")
        url = source['url']
        
        content = self._get_with_retry(url)
        if content:
            print(f"  成功！获取到 {len(content)} 字符")
            return (source['name'], content)
        else:
            print(f"  失败")
            return None
    
    def crawl_from_github_direct(self) -> Optional[Tuple[str, str]]:
        """从 GitHub 直接下载"""
        print("\n" + "="*60)
        print("正在从 GitHub 爬取《西游记》...")
        print("="*60)
        
        for source in self.github_sources:
            result = self.crawl_github_source(source)
            if result:
                return result
        
        return None
    
    def crawl_from_github_zip(self) -> Optional[Tuple[str, str]]:
        """从 GitHub ZIP 包下载"""
        print("\n" + "="*60)
        print("正在尝试从 GitHub ZIP 包下载...")
        print("="*60)
        
        for source in self.zip_sources:
            print(f"\n尝试：{source['name']}")
            
            try:
                print(f"  下载 ZIP 包：{source['url']}")
                zip_data = self._get_with_retry(source['url'])
                if not zip_data:
                    continue
                
                # 解析 ZIP
                zip_bytes = zip_data.encode('utf-8') if isinstance(zip_data, str) else zip_data
                
                # 实际上我们需要原始二进制数据
                print(f"  尝试解压...")
                
            except Exception as e:
                print(f"    错误：{e}")
                continue
        
        # 使用二进制下载
        for source in self.zip_sources:
            try:
                print(f"\n尝试：{source['name']}")
                response = self.session.get(source['url'], timeout=self.timeout)
                if response.status_code != 200:
                    continue
                
                # 使用 io.BytesIO 解析 ZIP
                zip_file = zipfile.ZipFile(io.BytesIO(response.content))
                
                # 查找文件
                for name in zip_file.namelist():
                    if '西游记' in name or 'XiYouJi' in name:
                        print(f"  找到文件：{name}")
                        content = zip_file.read(name).decode('utf-8')
                        if len(content) > 10000:
                            print(f"  成功！获取到 {len(content)} 字符")
                            return (source['name'], content)
                
            except Exception as e:
                print(f"    错误：{e}")
                continue
        
        return None
    
    def crawl_wikisource(self) -> Optional[Tuple[str, str]]:
        """从维基文库爬取"""
        print("\n" + "="*60)
        print("正在从维基文库爬取《西游记》...")
        print("="*60)
        
        try:
            response = self.session.get(self.wikisource_url, timeout=self.timeout)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                print(f"HTTP {response.status_code}")
                return None
            
            # 提取文本内容
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 移除不需要的元素
            for selector in ['.toc', '.thumb', '.infobox', 'script', 'style']:
                for elem in soup.select(selector):
                    elem.decompose()
            
            # 提取正文
            content = soup.select_one('.mw-parser-output')
            if content:
                paragraphs = []
                for elem in content.find_all(['p', 'div', 'pre']):
                    text = elem.get_text(strip=True)
                    if text and len(text) > 10:
                        paragraphs.append(text)
                
                full_text = '\n\n'.join(paragraphs)
                if len(full_text) > 10000:
                    print(f"成功！获取到 {len(full_text)} 字符")
                    return ("维基文库", full_text)
            
            print("无法提取有效内容")
            return None
            
        except Exception as e:
            print(f"错误：{e}")
            return None
    
    def save_book(self, content: str, source_name: str) -> str:
        """保存书籍到文件"""
        safe_source = re.sub(r'[^\w\s\u4e00-\u9fff()]', '_', source_name)
        filepath = self.download_dir / f"西游记 - {safe_source}.txt"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("="*60 + "\n")
            f.write("西游记\n")
            f.write(f"来源：{source_name}\n")
            f.write(f"字符数：{len(content)}\n")
            f.write("="*60 + "\n\n")
            f.write(content)
        
        return str(filepath)
    
    def crawl_all_sources(self) -> List[str]:
        """从所有书源爬取并保存"""
        print("\n" + "="*60)
        print("全网游爬虫 - 《西游记》")
        print("="*60)
        
        downloaded_files = []
        
        # 1. 尝试直接从 GitHub 下载
        result = self.crawl_from_github_direct()
        if result:
            source_name, content = result
            filepath = self.save_book(content, source_name)
            downloaded_files.append(filepath)
            print(f"\n保存成功：{filepath}")
        
        # 2. 如果直接下载失败，尝试 ZIP 包
        if not downloaded_files:
            result = self.crawl_from_github_zip()
            if result:
                source_name, content = result
                filepath = self.save_book(content, source_name)
                downloaded_files.append(filepath)
                print(f"\n保存成功：{filepath}")
        
        # 3. 尝试维基文库
        if not downloaded_files:
            result = self.crawl_wikisource()
            if result:
                source_name, content = result
                filepath = self.save_book(content, source_name)
                downloaded_files.append(filepath)
                print(f"\n保存成功：{filepath}")
        
        return downloaded_files


def main():
    """主函数"""
    crawler = XiaoShuoCrawler(download_dir="./downloads")
    files = crawler.crawl_all_sources()
    
    print("\n" + "="*60)
    print("爬取完成")
    print("="*60)
    
    if files:
        print(f"下载文件数：{len(files)}")
        for f in files:
            print(f"  - {f}")
            # 显示文件大小
            size = os.path.getsize(f)
            print(f"    大小：{size:,} 字节")
        return 0
    else:
        print("所有源都失败了！请检查网络连接。")
        return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《逐玉》小说爬虫
支持多个书源网站爬取
"""

from __future__ import annotations
import os
import re
import sys
import time
import json
import requests
from pathlib import Path
from typing import List, Tuple, Optional, Dict
from bs4 import BeautifulSoup
from fake_useragent import UserAgent


class ZhuyuCrawler:
    """《逐玉》小说爬虫"""
    
    def __init__(self, download_dir: str = "downloads"):
        self.download_dir = Path(download_dir) / "zhuyu"
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': str(ua.chrome),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://www.google.com/',
        })
        self.session.verify = False
        
        self.timeout = 30
        self.delay = 1.0
        self.max_retries = 3
        
        # 书源配置 - 多个笔趣阁镜像，使用不同的 URL 格式
        self.sources = [
            {
                'name': 'biquge',
                'base_url': 'https://www.biquge.co',
                'search_url': 'https://www.biquge.co/search?q={}',
            },
            {
                'name': 'biqugexs',
                'base_url': 'https://www.biqugexs.com',
                'search_url': 'https://www.biqugexs.com/modules/article/search.php?searchkey={}',
            },
            {
                'name': 'biqugevip',
                'base_url': 'https://www.biqugevip.net',
                'search_url': 'https://www.biqugevip.net/search?key={}',
            },
            {
                'name': 'biqugezw',
                'base_url': 'https://www.biqugezw.com',
                'search_url': 'https://www.biqugezw.com/modules/article/search.php?searchkey={}',
            },
            {
                'name': 'biquge33',
                'base_url': 'https://www.biquge33.com',
                'search_url': 'https://www.biquge33.com/s?q={}',
            },
            {
                'name': 'biqugex',
                'base_url': 'https://www.biqugex.com',
                'search_url': 'https://www.biqugex.com/s?q={}',
            },
        ]
    
    def search(self, keyword: str = '逐玉') -> List[Dict]:
        """搜索小说"""
        results = []
        search_term = keyword
        
        # 也尝试直接访问可能的小说 URL
        direct_urls = [
            'https://www.biquge.co/html/逐玉/',
            'https://www.biquge.co/book/逐玉/',
            'https://www.biquge.co/novel/逐玉/',
        ]
        
        for source in self.sources:
            try:
                print(f"\n搜索书源：{source['name']}")
                search_url = source['search_url'].format(search_term)
                
                resp = self.session.get(search_url, timeout=self.timeout)
                if resp.status_code != 200:
                    print(f"  状态码：{resp.status_code}")
                    continue
                
                resp.encoding = 'utf-8'
                soup = BeautifulSoup(resp.text, 'lxml')
                
                # 查找结果
                items = self._parse_search_results(soup, source['base_url'], search_term)
                if items:
                    print(f"  找到 {len(items)} 个结果")
                    for item in items:
                        results.append({
                            'source': source['name'],
                            **item
                        })
                        
            except Exception as e:
                print(f"  搜索失败：{str(e)[:60]}")
        
        # 尝试直接 URL
        print("\n尝试直接访问可能的 URL...")
        for url in direct_urls:
            try:
                print(f"  尝试：{url}")
                resp = self.session.get(url, timeout=self.timeout)
                if resp.status_code == 200 and len(resp.text) > 2000:
                    print(f"    成功！响应长度：{len(resp.text)}")
                    results.append({
                        'source': 'direct',
                        'title': '逐玉',
                        'author': '未知',
                        'url': url,
                    })
            except:
                pass
        
        return results
    
    def _parse_search_results(self, soup: BeautifulSoup, base_url: str, keyword: str) -> List[Dict]:
        """解析搜索结果"""
        results = []
        
        # 常见的搜索结果选择器
        selectors = [
            '.novellist li', '.booklist li', '.search-list li',
            '.book-item', '.result-item', '.box', 'li',
        ]
        
        items = []
        for selector in selectors:
            items = soup.select(selector)
            if items:
                break
        
        for item in items:
            link = item.find('a', href=True)
            if not link:
                continue
            
            title = link.get_text(strip=True)
            href = link.get('href', '')
            
            # 检查是否包含关键词
            if keyword not in title or len(title) < 2 or len(title) > 50:
                continue
            
            # 构造完整 URL
            if href.startswith('/'):
                href = base_url + href
            elif not href.startswith('http'):
                href = base_url + '/' + href
            
            # 尝试获取作者信息
            author = ''
            author_tag = item.find(class_='author') or item.find(class_='book-author')
            if author_tag:
                author = author_tag.get_text(strip=True)
            
            results.append({
                'title': title,
                'author': author,
                'url': href,
            })
        
        return results
    
    def get_book_info(self, book_url: str) -> Optional[Dict]:
        """获取书籍详情和章节列表"""
        try:
            print(f"获取书籍详情：{book_url[:60]}...")
            resp = self.session.get(book_url, timeout=self.timeout)
            resp.encoding = 'utf-8'
            soup = BeautifulSoup(resp.text, 'lxml')
            
            # 提取书名
            title = ''
            title_tag = soup.find('h1') or soup.find(class_='book-title')
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            # 提取作者
            author = ''
            author_tag = soup.find(class_='author') or soup.find(attrs={'itemprop': 'author'})
            if author_tag:
                author = author_tag.get_text(strip=True)
            
            # 提取简介
            description = ''
            desc_tag = soup.find(class_='intro') or soup.find(class_='book-description')
            if desc_tag:
                description = desc_tag.get_text(strip=True)[:500]
            
            # 提取章节列表
            chapters = []
            chapter_containers = soup.select('.chapter-list, .catalog, #chapterlist, ul')
            for container in chapter_containers:
                for link in container.find_all('a', href=True):
                    chapter_title = link.get_text(strip=True)
                    chapter_url = link.get('href', '')
                    
                    if chapter_url and chapter_title:
                        # 构造完整 URL
                        if chapter_url.startswith('/'):
                            chapter_url = book_url.split('/')[2]
                            chapter_url = book_url.split('/')[0] + '//' + book_url.split('/')[2] + chapter_url
                        elif not chapter_url.startswith('http'):
                            base = '/'.join(book_url.split('/')[:-1])
                            chapter_url = base + '/' + chapter_url
                        
                        # 检查是否是有效章节
                        if len(chapter_title) > 1 and len(chapter_title) < 100:
                            chapters.append((chapter_title, chapter_url))
            
            if not chapters:
                # 尝试找所有链接
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    text = link.get_text(strip=True)
                    href = link.get('href', '')
                    if '第' in text or '章' in text:
                        if href.startswith('/'):
                            base = '/'.join(book_url.split('/')[:-1])
                            href = base + href
                        elif not href.startswith('http'):
                            href = book_url + href
                        chapters.append((text, href))
            
            return {
                'title': title or '逐玉',
                'author': author or '未知',
                'description': description,
                'chapters': chapters,
            }
            
        except Exception as e:
            print(f"获取详情失败：{e}")
            return None
    
    def get_chapter_content(self, chapter_url: str) -> Optional[str]:
        """获取章节内容"""
        try:
            resp = self.session.get(chapter_url, timeout=self.timeout)
            resp.encoding = 'utf-8'
            soup = BeautifulSoup(resp.text, 'lxml')
            
            # 移除脚本和样式
            for tag in soup(['script', 'style']):
                tag.decompose()
            
            # 常见的内容选择器
            selectors = [
                '.chapter-content', '.content', '.read-content',
                '#content', '.book-content', '.article',
                '#chaptercontent', '.chapter', '.textbox',
            ]
            
            for selector in selectors:
                content_tag = soup.select_one(selector)
                if content_tag:
                    paragraphs = []
                    for p in content_tag.find_all(['p', 'br']):
                        text = p.get_text(strip=True)
                        if text and len(text) > 5:
                            paragraphs.append(text)
                    if paragraphs:
                        return '\n\n'.join(paragraphs)
                    return content_tag.get_text(strip=True)
            
            # 如果选择器失败，尝试提取正文
            content = soup.find('body')
            if content:
                text = content.get_text(separator='\n', strip=True)
                # 清理文本
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                if len(lines) > 5:
                    return '\n\n'.join(lines[:100])
            
            return None
            
        except Exception as e:
            print(f"获取章节失败：{e}")
            return None
    
    def download_book(self, book_url: str, max_chapters: int = None) -> Optional[str]:
        """下载整本书"""
        book_info = self.get_book_info(book_url)
        if not book_info:
            print("无法获取书籍信息")
            return None
        
        chapters = book_info.get('chapters', [])
        if not chapters:
            print("未找到章节")
            return None
        
        if max_chapters:
            chapters = chapters[:max_chapters]
        
        print(f"\n开始下载：{book_info['title']}")
        print(f"作者：{book_info['author']}")
        print(f"章节数：{len(chapters)}")
        
        # 生成文件名
        safe_title = re.sub(r'[^\w\s\u4e00-\u9fff]', '_', book_info['title'])
        safe_author = re.sub(r'[^\w\s\u4e00-\u9fff]', '_', book_info['author'])
        filename = f"{safe_title} - {safe_author}.txt"
        filepath = self.download_dir / filename
        
        downloaded_chapters = set()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write(f"{book_info['title']}\n")
            f.write(f"作者：{book_info['author']}\n")
            f.write(f"来源：{book_url}\n")
            f.write(f"下载时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            for i, (chapter_title, chapter_url) in enumerate(chapters):
                # 跳过重复章节
                if chapter_title in downloaded_chapters:
                    continue
                downloaded_chapters.add(chapter_title)
                
                print(f"  [{i+1}/{len(chapters)}] 下载：{chapter_title[:30]}...")
                
                try:
                    content = self.get_chapter_content(chapter_url)
                    if content and len(content) > 50:
                        f.write(f"\n{'='*40}\n")
                        f.write(f"{chapter_title}\n")
                        f.write(f"{'='*40}\n\n")
                        f.write(content)
                        f.write("\n\n")
                    
                    time.sleep(self.delay)
                except Exception as e:
                    print(f"    下载失败：{e}")
        
        print(f"\n下载完成：{filepath}")
        return str(filepath)
    
    def crawl_all_sources(self, keyword: str = '逐玉') -> List[str]:
        """从所有书源爬取"""
        results = self.search(keyword)
        
        if not results:
            print("\n未找到可用结果")
            return []
        
        downloaded_files = []
        
        print(f"\n找到 {len(results)} 个结果:")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']} - {result['author']}")
            print(f"   来源：{result['source']}")
            print(f"   URL: {result['url'][:60]}...")
        
        # 尝试下载第一个结果
        if results:
            print(f"\n开始下载第一个结果...")
            filepath = self.download_book(results[0]['url'])
            if filepath:
                downloaded_files.append(filepath)
        
        return downloaded_files


def main():
    """主函数"""
    print("=" * 60)
    print("《逐玉》小说爬虫")
    print("=" * 60)
    
    crawler = ZhuyuCrawler(download_dir="./downloads")
    files = crawler.crawl_all_sources('逐玉')
    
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
        print("所有源都失败了！请检查网络连接或尝试其他书源。")
        return 1


if __name__ == "__main__":
    sys.exit(main())

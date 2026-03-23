#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从维基文库下载四大名著
维基文库：https://zh.wikisource.org/
"""

import os
import sys
import re
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from pathlib import Path

# 四大名著在维基文库的页面
MASTERPIECES = {
    "红楼梦": "https://zh.wikisource.org/wiki/紅樓夢",
    "西游记": "https://zh.wikisource.org/wiki/西遊記",
    "水浒传": "https://zh.wikisource.org/wiki/水滸傳",
    "三国演义": "https://zh.wikisource.org/wiki/三國演義",
}


class WikisourceCrawler:
    """维基文库爬虫"""
    
    def __init__(self, download_dir="downloads"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': UserAgent().random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.timeout = 30
    
    def get_book_url(self, title: str) -> str:
        """获取书籍在维基文库的 URL"""
        return MASTERPIECES.get(title, "")
    
    def get_chapter_links(self, book_url: str) -> list[tuple[str, str]]:
        """获取书籍目录和章节链接"""
        try:
            response = self.session.get(book_url, timeout=self.timeout)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            chapters = []
            
            # 维基文库通常有目录页面，链接到各个章节
            # 查找目录链接
            toc_links = soup.select('.toc a')
            for link in toc_links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                if href and text:
                    # 判断是否是内部锚点还是完整链接
                    if href.startswith('/wiki/'):
                        full_url = f"https://zh.wikisource.org{href}"
                    elif href.startswith('http'):
                        full_url = href
                    else:
                        # 锚点链接，使用基 URL
                        full_url = f"{book_url}#{href.split('#')[-1]}" if '#' in href else book_url
                    
                    if full_url.startswith('http'):
                        chapters.append((text, full_url))
            
            # 如果没有找到目录，尝试查找所有内部链接
            if not chapters:
                all_links = soup.select('a')
                for link in all_links:
                    href = link.get('href', '')
                    text = link.get_text(strip=True)
                    if href and text and '/wiki/' in href:
                        if href.startswith('/wiki/'):
                            full_url = f"https://zh.wikisource.org{href}"
                        else:
                            full_url = href
                        # 过滤，只保留可能相关的链接
                        if any(keyword in full_url for keyword in ['紅樓夢', '西遊記', '水滸傳', '三國演義', '第', '回']):
                            chapters.append((text, full_url))
            
            # 如果还是没有，就使用当前页面作为单章
            if not chapters:
                chapters.append(("全文", book_url))
            
            return chapters
        except Exception as e:
            print(f"获取目录失败：{e}")
            return [("全文", book_url)]
    
    def get_chapter_content(self, chapter_url: str) -> str:
        """获取章节内容"""
        try:
            # 处理锚点链接
            base_url = chapter_url.split('#')[0]
            anchor = chapter_url.split('#')[-1] if '#' in chapter_url else None
            
            response = self.session.get(base_url, timeout=self.timeout)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 如果有锚点，尝试获取特定章节
            if anchor:
                content_tag = soup.select_one(f'#{anchor}')
                if content_tag:
                    # 获取锚点后到下一个标题的内容
                    paragraphs = []
                    for elem in content_tag.find_all_next(['p', 'div']):
                        text = elem.get_text(strip=True)
                        if text:
                            paragraphs.append(text)
                        # 如果遇到新的标题，停止
                        if elem.name in ['h1', 'h2', 'h3', 'h4'] and elem.get('id'):
                            break
                    return '\n\n'.join(paragraphs[:100])  # 限制段落数
            
            # 获取页面正文内容
            # 维基文库内容通常在 mw-parser-output 中
            content = soup.select_one('.mw-parser-output')
            if content:
                # 移除目录
                for toc in content.select('.toc'):
                    toc.decompose()
                
                paragraphs = []
                for p in content.find_all(['p', 'div']):
                    text = p.get_text(strip=True)
                    if text and len(text) > 5:
                        paragraphs.append(text)
                
                return '\n\n'.join(paragraphs)
            
            return soup.get_text()
        except Exception as e:
            return f"获取失败：{e}"
    
    def download_book(self, title: str, max_chapters: int = None) -> str:
        """下载整本书"""
        book_url = self.get_book_url(title)
        if not book_url:
            print(f"未知书籍：{title}")
            return ""
        
        print(f"\n开始下载：{title}")
        print(f"URL: {book_url}")
        
        # 创建书籍目录
        book_dir = self.download_dir / "wikisource"
        book_dir.mkdir(parents=True, exist_ok=True)
        
        safe_title = re.sub(r'[^\w\s\u4e00-\u9fff]', '_', title)
        filepath = book_dir / f"{safe_title}.txt"
        
        chapters = self.get_chapter_links(book_url)
        print(f"找到 {len(chapters)} 章")
        
        if max_chapters and len(chapters) > max_chapters:
            chapters = chapters[:max_chapters]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"{'='*60}\n")
            f.write(f"{title}\n")
            f.write(f"来源：{book_url}\n")
            f.write(f"{'='*60}\n\n")
            
            downloaded = []
            for chapter_title, chapter_url in chapters:
                if chapter_title in downloaded:
                    continue  # 跳过重复章节
                downloaded.append(chapter_title)
                
                print(f"  下载：{chapter_title}")
                
                # 检查是否是锚点链接（同一页面）
                if chapter_url == book_url or chapter_url.startswith(book_url.split('#')[0]):
                    if len(downloaded) > 1:
                        continue  # 如果是同一页面且有多个章节标记，跳过
                
                content = self.get_chapter_content(chapter_url)
                if content and len(content) > 50:
                    f.write(f"\n{'-'*40}\n")
                    f.write(f"{chapter_title}\n")
                    f.write(f"{'-'*40}\n\n")
                    f.write(content)
                    f.write("\n\n")
        
        print(f"下载完成：{filepath}")
        return str(filepath)


def main():
    """主函数"""
    print("=" * 60)
    print("从维基文库下载四大名著")
    print("=" * 60)
    
    crawler = WikisourceCrawler(download_dir="./downloads")
    
    success_count = 0
    failed_books = []
    
    for title in MASTERPIECES.keys():
        try:
            filepath = crawler.download_book(title)
            if filepath:
                success_count += 1
            else:
                failed_books.append(title)
        except Exception as e:
            print(f"下载《{title}》时出错：{e}")
            failed_books.append(title)
    
    print("\n" + "=" * 60)
    print("下载总结")
    print("=" * 60)
    print(f"成功：{success_count}/4")
    if failed_books:
        print(f"失败的书籍：{', '.join(failed_books)}")
    print(f"下载目录：{os.path.abspath('./downloads/wikisource')}")


if __name__ == "__main__":
    main()

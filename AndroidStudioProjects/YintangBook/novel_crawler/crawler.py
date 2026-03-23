"""
小说爬虫主模块
支持多书源搜索、书籍下载、章节爬取等功能
"""

import asyncio
import aiohttp
import aiofiles
import os
import re
import json
from pathlib import Path
from typing import Optional
from dataclasses import asdict

from source_adapter import (
    BaseSourceAdapter,
    DefaultSourceAdapter,
    BookInfo,
    SearchResult
)


class NovelCrawler:
    """小说爬虫主类"""
    
    def __init__(self, sources: list[dict] = None, download_dir: str = "downloads"):
        """
        初始化爬虫
        
        Args:
            sources: 书源配置列表，每个书源包含 name, base_url, search_path 等
            download_dir: 下载目录
        """
        self.sources: list[BaseSourceAdapter] = []
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        if sources:
            for source in sources:
                adapter = DefaultSourceAdapter(
                    base_url=source.get('base_url', ''),
                    search_path=source.get('search_path', '/search/'),
                    book_selector=source.get('book_selector')
                )
                self.sources.append(adapter)
    
    def add_source(self, adapter: BaseSourceAdapter):
        """添加书源"""
        self.sources.append(adapter)
    
    def search_all_sources(self, keyword: str) -> list[SearchResult]:
        """在所有书源中搜索"""
        all_results = []
        
        for source in self.sources:
            try:
                results = source.search(keyword)
                all_results.extend(results)
                print(f"[{source.base_url}] 搜索到 {len(results)} 条结果")
            except Exception as e:
                print(f"[{source.base_url}] 搜索失败：{e}")
        
        return all_results
    
    def search_by_source(self, keyword: str, source_index: int) -> list[SearchResult]:
        """在指定书源中搜索"""
        if 0 <= source_index < len(self.sources):
            return self.sources[source_index].search(keyword)
        return []
    
    def get_book_info(self, book_url: str, source_index: int = 0) -> Optional[BookInfo]:
        """获取书籍详情"""
        if 0 <= source_index < len(self.sources):
            return self.sources[source_index].get_book_info(book_url)
        return None
    
    async def _fetch_chapter(self, session: aiohttp.ClientSession, 
                             source: BaseSourceAdapter,
                             title: str, url: str, index: int) -> tuple[int, str, str]:
        """异步获取章节内容"""
        try:
            async with session.get(url) as response:
                html = await response.text(encoding='utf-8')
                
                # 简单的内容提取逻辑
                content = self._extract_chapter_content(html)
                
                return (index, title, content)
        except Exception as e:
            return (index, title, f"获取失败：{e}")
    
    def _extract_chapter_content(self, html: str) -> str:
        """从 HTML 中提取章节内容"""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'lxml')
        
        # 移除脚本和样式
        for tag in soup(['script', 'style']):
            tag.decompose()
        
        # 尝试多种选择器
        content_selectors = [
            '.chapter-content', '.content', '.read-content',
            '#chaptercontent', '#content', '.book-content'
        ]
        
        for selector in content_selectors:
            content_tag = soup.select_one(selector)
            if content_tag:
                break
        else:
            content_tag = soup.find('body')
        
        if content_tag:
            paragraphs = []
            for p in content_tag.find_all(['p', 'br']):
                text = p.get_text(strip=True)
                if text and len(text) > 10:
                    paragraphs.append(text)
            return '\n\n'.join(paragraphs)
        
        return "无法提取内容"
    
    async def download_book(self, book_info: BookInfo, source: BaseSourceAdapter,
                            max_chapters: int = None, delay: float = 0.5) -> str:
        """
        下载整本书
        
        Args:
            book_info: 书籍信息
            source: 书源适配器
            max_chapters: 最大章节数（None 表示全部下载）
            delay: 请求延迟（秒）
        
        Returns:
            保存的文件路径
        """
        # 生成文件名
        safe_title = re.sub(r'[^\w\s\u4e00-\u9fff]', '_', book_info.title)
        safe_author = re.sub(r'[^\w\s\u4e00-\u9fff]', '_', book_info.author)
        filename = f"{safe_title} - {safe_author}.txt"
        filepath = self.download_dir / filename
        
        chapters = book_info.chapters
        if max_chapters:
            chapters = chapters[:max_chapters]
        
        print(f"开始下载：{book_info.title}")
        print(f"共 {len(chapters)} 章")
        
        # 限制并发数
        connector = aiohttp.TCPConnector(limit=10)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = []
            for i, (title, url) in enumerate(chapters):
                task = self._fetch_chapter(session, source, title, url, i)
                tasks.append(task)
                
                # 分批处理
                if (i + 1) % 20 == 0:
                    results = await asyncio.gather(*tasks[-20:])
                    await self._save_chapters(filepath, results)
                    await asyncio.sleep(delay * 5)
            
            # 处理剩余任务
            if tasks:
                results = await asyncio.gather(*tasks)
                await self._save_chapters(filepath, results)
        
        # 保存书籍元信息
        metadata_file = self.download_dir / f"{safe_title}_metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(book_info), f, ensure_ascii=False, indent=2)
        
        print(f"下载完成：{filepath}")
        return str(filepath)
    
    async def _save_chapters(self, filepath: Path, results: list[tuple[int, str, str]]):
        """保存章节到文件"""
        # 按索引排序
        results.sort(key=lambda x: x[0])
        
        async with aiofiles.open(filepath, 'a', encoding='utf-8') as f:
            for _, title, content in results:
                await f.write(f"\n{'='*50}\n")
                await f.write(f"{title}\n")
                await f.write(f"{'='*50}\n\n")
                await f.write(content)
                await f.write("\n\n")
    
    def download_book_sync(self, book_url: str, source_index: int = 0,
                           max_chapters: int = None) -> Optional[str]:
        """同步方式下载书籍（便捷方法）"""
        if not (0 <= source_index < len(self.sources)):
            print("无效的书源索引")
            return None
        
        source = self.sources[source_index]
        book_info = source.get_book_info(book_url)
        
        if not book_info:
            print("无法获取书籍信息")
            return None
        
        return asyncio.run(self.download_book(book_info, source, max_chapters))


def create_default_crawler(download_dir: str = "downloads") -> NovelCrawler:
    """创建默认爬虫实例（使用示例书源）"""
    
    # 示例书源配置 - 用户需要替换为实际可用的书源
    sources = [
        {
            'name': '示例书源 1',
            'base_url': 'https://example-novel-site.com',
            'search_path': '/search?q=',
        },
        # 添加更多书源...
    ]
    
    return NovelCrawler(sources=sources, download_dir=download_dir)


if __name__ == '__main__':
    # 示例用法
    crawler = create_default_crawler()
    
    print("小说爬虫已启动")
    print("用法:")
    print("1. crawler.search_all_sources('书名') - 搜索书籍")
    print("2. crawler.download_book_sync(book_url) - 下载书籍")

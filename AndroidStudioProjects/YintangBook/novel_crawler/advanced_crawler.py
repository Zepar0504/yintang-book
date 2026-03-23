"""
高级小说爬虫模块
- 支持阅读 APP 书源格式导入
- 智能并发控制
- 自动重试和错误处理
- 进度追踪
"""

import asyncio
import aiohttp
import aiofiles
import re
import json
import os
import time
from pathlib import Path
from typing import Optional, Callable
from dataclasses import asdict
from datetime import datetime

from source_adapter import (
    BaseSourceAdapter, 
    DefaultSourceAdapter, 
    BookInfo, 
    SearchResult,
    SourceConfig,
    load_sources_from_yaml,
    create_adapter
)


class ProgressTracker:
    """下载进度追踪器"""
    
    def __init__(self, total: int, callback: Optional[Callable] = None):
        self.total = total
        self.current = 0
        self.callback = callback
        self.start_time = time.time()
        self.errors = []
    
    def update(self, chapter_title: str, success: bool = True, error: str = None):
        """更新进度"""
        self.current += 1
        if not success:
            self.errors.append({'title': chapter_title, 'error': error})
        
        # 计算进度
        progress = self.current / self.total * 100
        elapsed = time.time() - self.start_time
        eta = (elapsed / self.current * (self.total - self.current)) if self.current > 0 else 0
        
        if self.callback:
            self.callback(progress, self.current, self.total, chapter_title, eta)
    
    def get_summary(self) -> dict:
        """获取下载摘要"""
        return {
            'total': self.total,
            'completed': self.current,
            'failed': len(self.errors),
            'errors': self.errors,
            'elapsed_time': time.time() - self.start_time
        }


class AdvancedNovelCrawler:
    """高级小说爬虫"""
    
    def __init__(
        self, 
        download_dir: str = "downloads",
        max_concurrent: int = 5,
        request_delay: float = 1.0,
        max_retries: int = 3,
        timeout: int = 30
    ):
        """
        初始化高级爬虫
        
        Args:
            download_dir: 下载目录
            max_concurrent: 最大并发数
            request_delay: 请求延迟 (秒)
            max_retries: 最大重试次数
            timeout: 请求超时 (秒)
        """
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        
        self.sources: list[BaseSourceAdapter] = []
        self.max_concurrent = max_concurrent
        self.request_delay = request_delay
        self.max_retries = max_retries
        self.timeout = timeout
        
        # 会话配置
        self.session: Optional[aiohttp.ClientSession] = None
        self.semaphore = asyncio.Semaphore(max_concurrent)
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        connector = aiohttp.TCPConnector(limit=self.max_concurrent * 2)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=self.timeout)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.close()
    
    def add_source_from_config(self, config: SourceConfig):
        """从配置添加书源"""
        adapter = create_adapter(config)
        self.sources.append(adapter)
        print(f"已添加书源：{config.name}")
    
    def load_sources(self, yaml_path: str):
        """从 YAML 文件批量加载书源"""
        configs = load_sources_from_yaml(yaml_path)
        for config in configs:
            self.add_source_from_config(config)
        print(f"已从 {yaml_path} 加载 {len(configs)} 个书源")
    
    def search(self, keyword: str, source_index: Optional[int] = None) -> list[SearchResult]:
        """搜索书籍"""
        results = []
        
        if source_index is not None:
            if 0 <= source_index < len(self.sources):
                return self.sources[source_index].search(keyword)
            return []
        
        # 搜索所有书源
        for i, source in enumerate(self.sources):
            try:
                source_results = source.search(keyword)
                results.extend(source_results)
                print(f"[{source.config.name}] 搜索到 {len(source_results)} 条结果")
            except Exception as e:
                print(f"[{getattr(source, 'config', None) and source.config.name or i}] 搜索失败：{e}")
        
        # 去重（基于 URL）
        seen_urls = set()
        unique_results = []
        for r in results:
            if r.url not in seen_urls:
                seen_urls.add(r.url)
                unique_results.append(r)
        
        return unique_results
    
    def get_book_info(self, book_url: str, source_index: int = 0) -> Optional[BookInfo]:
        """获取书籍详情"""
        if 0 <= source_index < len(self.sources):
            return self.sources[source_index].get_book_info(book_url)
        return None
    
    async def fetch_chapter(
        self, 
        source: BaseSourceAdapter,
        title: str, 
        url: str, 
        index: int
    ) -> tuple[int, str, str]:
        """获取章节内容（带重试）"""
        async with self.semaphore:
            for attempt in range(self.max_retries):
                try:
                    # 请求延迟
                    if attempt > 0:
                        await asyncio.sleep(self.request_delay * attempt)
                    
                    # 使用同步适配器的方法
                    loop = asyncio.get_event_loop()
                    content = await loop.run_in_executor(
                        None, 
                        lambda: source.get_chapter_content(url)
                    )
                    
                    if "获取失败" in content or "无法提取" in content:
                        raise Exception(content)
                    
                    return (index, title, content)
                    
                except Exception as e:
                    if attempt == self.max_retries - 1:
                        return (index, title, f"获取失败（重试{self.max_retries}次后仍失败）: {e}")
                    await asyncio.sleep(self.request_delay)
    
    async def download_book(
        self, 
        book_info: BookInfo, 
        source: BaseSourceAdapter,
        max_chapters: Optional[int] = None,
        progress_callback: Optional[Callable] = None,
        save_metadata: bool = True
    ) -> str:
        """
        下载整本书
        
        Args:
            book_info: 书籍信息
            source: 书源适配器
            max_chapters: 最大章节数
            progress_callback: 进度回调函数 (progress, current, total, chapter_title, eta)
            save_metadata: 是否保存元信息
        
        Returns:
            保存的文件路径
        """
        # 生成文件名
        safe_title = re.sub(r'[^\w\s\u4e00-\u9fff\-_]', '_', book_info.title)
        safe_author = re.sub(r'[^\w\s\u4e00-\u9fff\-_]', '_', book_info.author or "未知")
        filename = f"{safe_title} - {safe_author}.txt"
        filepath = self.download_dir / filename
        
        chapters = book_info.chapters
        if max_chapters:
            chapters = chapters[:max_chapters]
        
        print(f"\n开始下载：{book_info.title}")
        print(f"作者：{book_info.author}")
        print(f"共 {len(chapters)} 章")
        
        if not self.session:
            # 如果没有创建会话，临时创建一个
            async with aiohttp.ClientSession() as session:
                self.session = session
                result = await self._do_download(filepath, chapters, source, progress_callback)
                self.session = None
                return result
        
        return await self._do_download(filepath, chapters, source, progress_callback)
    
    async def _do_download(
        self, 
        filepath: Path, 
        chapters: list[tuple[str, str]], 
        source: BaseSourceAdapter,
        progress_callback: Optional[Callable] = None
    ) -> str:
        """执行下载"""
        tracker = ProgressTracker(len(chapters), progress_callback)
        
        # 清空文件
        filepath.write_text("", encoding='utf-8')
        
        # 写入书籍信息
        async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
            await f.write(f"书名：{getattr(self, '_book_title', '')}\n")
            await f.write(f"作者：{getattr(self, '_book_author', '')}\n")
            await f.write(f"下载时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            await f.write(f"章节数：{len(chapters)}\n")
            await f.write("=" * 60 + "\n\n")
        
        # 分批下载
        batch_size = 10
        for i in range(0, len(chapters), batch_size):
            batch = chapters[i:i + batch_size]
            tasks = [
                self.fetch_chapter(source, title, url, j + i) 
                for j, (title, url) in enumerate(batch)
            ]
            
            results = await asyncio.gather(*tasks)
            
            # 保存章节
            await self._save_chapters(filepath, results)
            
            # 批量延迟，避免被封
            if i + batch_size < len(chapters):
                await asyncio.sleep(self.request_delay * 3)
        
        # 打印摘要
        summary = tracker.get_summary()
        print(f"\n下载完成!")
        print(f"成功：{summary['completed'] - len(summary['errors'])} 章")
        print(f"失败：{len(summary['errors'])} 章")
        print(f"耗时：{summary['elapsed_time']:.1f} 秒")
        print(f"文件：{filepath}")
        
        if summary['errors']:
            print("\n失败的章节:")
            for err in summary['errors'][:10]:  # 只显示前 10 个
                print(f"  - {err['title']}: {err['error']}")
        
        return str(filepath)
    
    async def _save_chapters(self, filepath: Path, results: list[tuple[int, str, str]]):
        """保存章节到文件"""
        results.sort(key=lambda x: x[0])
        
        async with aiofiles.open(filepath, 'a', encoding='utf-8') as f:
            for _, title, content in results:
                await f.write(f"\n{'='*50}\n")
                await f.write(f"{title}\n")
                await f.write(f"{'='*50}\n\n")
                await f.write(content)
                await f.write("\n\n")
    
    def download_sync(
        self, 
        book_url: str, 
        source_index: int = 0,
        max_chapters: Optional[int] = None,
        progress_callback: Optional[Callable] = None
    ) -> Optional[str]:
        """同步方式下载书籍（便捷方法）"""
        if not (0 <= source_index < len(self.sources)):
            print("无效的书源索引")
            return None
        
        source = self.sources[source_index]
        book_info = source.get_book_info(book_url)
        
        if not book_info:
            print("无法获取书籍信息")
            return None
        
        # 保存书籍信息供下载时使用
        self._book_title = book_info.title
        self._book_author = book_info.author
        
        return asyncio.run(self.download_book(book_info, source, max_chapters, progress_callback))
    
    def export_search_results(self, results: list[SearchResult], filename: str):
        """导出搜索结果"""
        data = [asdict(r) for r in results]
        filepath = self.download_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已导出 {len(results)} 条结果到 {filepath}")


def print_progress(progress: float, current: int, total: int, chapter: str, eta: float):
    """打印进度条"""
    bar_length = 30
    filled = int(bar_length * progress / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    eta_str = f"{eta:.0f}秒" if eta < 60 else f"{eta/60:.1f}分"
    print(f"\r[{bar}] {progress:.1f}% ({current}/{total}) {chapter[:20]}... 剩余:{eta_str}", end='')


# 便捷函数
def create_crawler(
    download_dir: str = "downloads",
    sources_yaml: Optional[str] = None,
    **kwargs
) -> AdvancedNovelCrawler:
    """创建爬虫实例"""
    crawler = AdvancedNovelCrawler(download_dir=download_dir, **kwargs)
    
    if sources_yaml:
        crawler.load_sources(sources_yaml)
    
    return crawler


if __name__ == '__main__':
    # 示例用法
    async def main():
        async with AdvancedNovelCrawler(
            download_dir='downloads',
            max_concurrent=5,
            request_delay=1.0
        ) as crawler:
            
            # 加载书源
            crawler.load_sources('book_sources.yaml')
            
            # 搜索
            results = crawler.search('西游记')
            
            if results:
                print(f"\n找到 {len(results)} 条结果:")
                for i, r in enumerate(results[:5]):
                    print(f"{i+1}. {r.title} - {r.author}")
                
                # 下载第一本的前 10 章测试
                book_info = crawler.get_book_info(results[0].url)
                if book_info:
                    await crawler.download_book(
                        book_info, 
                        crawler.sources[0],
                        max_chapters=10,
                        progress_callback=print_progress
                    )
    
    asyncio.run(main())

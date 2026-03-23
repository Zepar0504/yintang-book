#!/usr/bin/env python3
"""
小说爬虫命令行入口
"""

import argparse
import asyncio
from pathlib import Path

from crawler import NovelCrawler
from config_loader import load_config
from source_adapter import DefaultSourceAdapter


def create_crawler_from_config(config_path: str = "config.yaml") -> NovelCrawler:
    """从配置文件创建爬虫实例"""
    config = load_config(config_path)
    
    sources = config.get_sources()
    download_config = config.get_download_config()
    
    crawler = NovelCrawler(
        sources=sources,
        download_dir=download_config.get('default_dir', './downloads')
    )
    
    return crawler


def main():
    parser = argparse.ArgumentParser(
        description="小说爬虫 - 支持多书源搜索和下载",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  %(prog)s search "斗破苍穹"           # 搜索书籍
  %(prog)s download "https://..."     # 下载书籍
  %(prog)s search "斗破苍穹" --source 0  # 在指定书源搜索
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索书籍')
    search_parser.add_argument('keyword', help='搜索关键词')
    search_parser.add_argument('--source', '-s', type=int, default=-1,
                               help='书源索引（-1 表示搜索所有书源）')
    search_parser.add_argument('--config', '-c', type=str, default='config.yaml',
                               help='配置文件路径')
    
    # download 命令
    download_parser = subparsers.add_parser('download', help='下载书籍')
    download_parser.add_argument('url', help='书籍详情页面 URL')
    download_parser.add_argument('--source', '-s', type=int, default=0,
                               help='书源索引')
    download_parser.add_argument('--chapters', '-n', type=int, default=None,
                                 help='最大章节数（不指定则下载全部）')
    download_parser.add_argument('--config', '-c', type=str, default='config.yaml',
                                 help='配置文件路径')
    
    # list 命令
    list_parser = subparsers.add_parser('list', help='列出可用书源')
    list_parser.add_argument('--config', '-c', type=str, default='config.yaml',
                             help='配置文件路径')
    
    args = parser.parse_args()
    
    if args.command == 'list':
        config = load_config(args.config)
        sources = config.get_sources()
        print(f"\n已配置 {len(sources)} 个书源:\n")
        for i, source in enumerate(sources):
            print(f"  [{i}] {source.get('name', '未命名')}")
            print(f"      URL: {source.get('base_url', 'N/A')}")
        print()
    
    elif args.command == 'search':
        crawler = create_crawler_from_config(args.config)
        
        if args.source >= 0:
            results = crawler.search_by_source(args.keyword, args.source)
        else:
            results = crawler.search_all_sources(args.keyword)
        
        print(f"\n搜索结果 (共 {len(results)} 条):\n")
        for i, result in enumerate(results, 1):
            print(f"[{i}] {result.title}")
            print(f"    作者：{result.author}")
            print(f"    来源：{result.source}")
            print(f"    链接：{result.url}")
            if result.description:
                print(f"    简介：{result.description[:50]}...")
            print()
    
    elif args.command == 'download':
        crawler = create_crawler_from_config(args.config)
        
        print(f"开始下载书籍...")
        print(f"URL: {args.url}")
        print(f"书源索引：{args.source}")
        
        filepath = crawler.download_book_sync(
            args.url,
            source_index=args.source,
            max_chapters=args.chapters
        )
        
        if filepath:
            print(f"\n下载完成！")
            print(f"文件位置：{filepath}")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

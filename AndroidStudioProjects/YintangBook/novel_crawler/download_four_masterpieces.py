#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
下载四大名著脚本
四大名著：《红楼梦》、《西游记》、《水浒传》、《三国演义》
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawler import NovelCrawler
from config_loader import load_config
from source_adapter import DefaultSourceAdapter

# 四大名著
FOUR_MASTERPIECES = [
    {"title": "红楼梦", "alternative_names": ["石头记"]},
    {"title": "西游记", "alternative_names": []},
    {"title": "水浒传", "alternative_names": ["水浒全传"]},
    {"title": "三国演义", "alternative_names": ["三国志通俗演义"]},
]


def find_book_in_results(results, target_titles):
    """在搜索结果中查找目标书籍"""
    for result in results:
        for title in target_titles:
            if title in result.title:
                return result
    return None


def download_novel(crawler, book_name, alternative_names=None):
    """搜索并下载小说"""
    all_titles = [book_name] + (alternative_names or [])
    print(f"\n{'='*60}")
    print(f"正在搜索：{book_name}")
    print(f"{'='*60}")
    
    # 搜索所有书名
    for title in all_titles:
        results = crawler.search_all_sources(title)
        if results:
            book = find_book_in_results(results, [book_name])
            if not book and results:
                book = results[0]  # 使用第一个结果
            
            if book:
                print(f"找到书籍：{book.title} - {book.author}")
                print(f"书籍链接：{book.url}")
                
                # 下载书籍
                filepath = crawler.download_book_sync(book.url, max_chapters=200)
                if filepath:
                    print(f"下载完成：{filepath}")
                    return True
    
    print(f"未找到《{book_name}》")
    return False


def main():
    """主函数"""
    print("=" * 60)
    print("四大名著下载脚本")
    print("=" * 60)
    
    # 从配置文件加载书源
    config = load_config("config.yaml")
    sources = config.get_sources()
    
    if not sources:
        print("错误：配置文件中没有找到书源")
        print("请编辑 config.yaml 文件添加书源配置")
        return
    
    print(f"已配置 {len(sources)} 个书源")
    for i, source in enumerate(sources):
        print(f"  [{i}] {source.get('name', '未命名')} - {source.get('base_url')}")
    
    # 创建爬虫实例
    download_dir = config.get_download_config().get('default_dir', './downloads')
    crawler = NovelCrawler(sources=sources, download_dir=download_dir)
    
    # 下载四大名著
    success_count = 0
    failed_books = []
    
    for book in FOUR_MASTERPIECES:
        title = book["title"]
        alternatives = book.get("alternative_names", [])
        
        try:
            if download_novel(crawler, title, alternatives):
                success_count += 1
            else:
                failed_books.append(title)
            
            # 每本书之间等待一段时间
            import time
            time.sleep(2)
        except Exception as e:
            print(f"下载《{title}》时出错：{e}")
            failed_books.append(title)
    
    # 输出总结
    print("\n" + "=" * 60)
    print("下载总结")
    print("=" * 60)
    print(f"成功：{success_count}/4")
    if failed_books:
        print(f"失败的书籍：{', '.join(failed_books)}")
    print(f"下载目录：{os.path.abspath(download_dir)}")


if __name__ == "__main__":
    main()

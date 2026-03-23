#!/usr/bin/env python3
"""
小说爬虫使用示例
演示如何使用 book_sources.yaml 配置和高级爬虫功能
"""

from advanced_crawler import create_crawler, print_progress
from pathlib import Path


def example_basic_search():
    """基础搜索示例"""
    print("=" * 50)
    print("示例 1: 基础书籍搜索")
    print("=" * 50)
    
    crawler = create_crawler(
        download_dir='downloads',
        sources_yaml='book_sources.yaml'
    )
    
    # 搜索书籍
    keyword = input("请输入要搜索的书名：").strip() or "西游记"
    results = crawler.search(keyword)
    
    if not results:
        print("未找到相关书籍")
        return results
    
    print(f"\n找到 {len(results)} 条结果:")
    for i, r in enumerate(results[:10]):
        print(f"  {i+1}. {r.title} - {r.author}")
        print(f"     链接：{r.url[:50]}...")
    
    return results


def example_download_book(book_url: str = None):
    """下载书籍示例"""
    print("=" * 50)
    print("示例 2: 下载书籍")
    print("=" * 50)
    
    crawler = create_crawler(
        download_dir='downloads',
        sources_yaml='book_sources.yaml',
        max_concurrent=5,
        request_delay=1.0
    )
    
    if not book_url:
        # 先搜索
        keyword = input("请输入要下载的书名：").strip() or "西游记"
        results = crawler.search(keyword)
        
        if not results:
            print("未找到书籍")
            return
        
        # 选择要下载的书
        try:
            index = int(input(f"请选择要下载的书籍 (1-{min(10, len(results))}): ") or "1") - 1
            book_url = results[index].url
        except (ValueError, IndexError):
            book_url = results[0].url
    
    # 获取书籍信息
    book_info = crawler.get_book_info(book_url, source_index=0)
    if not book_info:
        print("无法获取书籍信息")
        return
    
    print(f"\n书籍信息:")
    print(f"  书名：{book_info.title}")
    print(f"  作者：{book_info.author or '未知'}")
    print(f"  章节数：{len(book_info.chapters)}")
    
    # 确认下载
    max_chapters = input("请输入要下载的章节数 (留空下载全部): ").strip()
    max_chapters = int(max_chapters) if max_chapters.isdigit() else None
    
    if max_chapters:
        print(f"开始下载前 {max_chapters} 章...")
    else:
        print(f"开始下载全部 {len(book_info.chapters)} 章...")
    
    # 下载
    crawler.download_sync(
        book_url,
        max_chapters=max_chapters,
        progress_callback=print_progress
    )
    
    print("\n下载完成!")


def example_batch_download():
    """批量下载示例"""
    print("=" * 50)
    print("示例 3: 批量下载多本书籍")
    print("=" * 50)
    
    crawler = create_crawler(
        download_dir='downloads',
        sources_yaml='book_sources.yaml',
        max_concurrent=3,
        request_delay=2.0  # 批量下载时降低频率
    )
    
    # 从文件读取书单
    book_list_file = Path('book_list.txt')
    
    if not book_list_file.exists():
        print(f"书单文件不存在，创建示例文件：{book_list_file}")
        book_list_file.write_text(
            "西游记\n三国演义\n红楼梦\n水浒传\n",
            encoding='utf-8'
        )
        print("已创建示例书单，请编辑后重新运行")
        return
    
    # 读取书单
    book_names = [
        line.strip() 
        for line in book_list_file.read_text(encoding='utf-8').splitlines() 
        if line.strip()
    ]
    
    print(f"书单中有 {len(book_names)} 本书")
    
    for i, name in enumerate(book_names, 1):
        print(f"\n[{i}/{len(book_names)}] 正在处理：{name}")
        
        results = crawler.search(name, source_index=0)
        if not results:
            print(f"  ❌ 未找到：{name}")
            continue
        
        # 下载第一本匹配的书的前 5 章（测试用）
        book_info = crawler.get_book_info(results[0].url, source_index=0)
        if book_info:
            try:
                crawler.download_sync(
                    results[0].url,
                    max_chapters=5,  # 测试用，只下载 5 章
                    progress_callback=None
                )
                print(f"  ✅ 已下载：{book_info.title}")
            except Exception as e:
                print(f"  ❌ 下载失败：{e}")
        else:
            print(f"  ❌ 无法获取书籍信息")
        
        # 书籍之间增加延迟
        if i < len(book_names):
            import time
            time.sleep(3)


def example_advanced_usage():
    """高级用法示例"""
    print("=" * 50)
    print("示例 4: 高级用法 - 自定义配置")
    print("=" * 50)
    
    from advanced_crawler import AdvancedNovelCrawler
    
    async def run():
        async with AdvancedNovelCrawler(
            download_dir='downloads/custom',
            max_concurrent=5,
            request_delay=1.0,
            max_retries=3,
            timeout=30
        ) as crawler:
            # 加载书源
            crawler.load_sources('book_sources.yaml')
            
            # 搜索
            keyword = "四大名著"
            results = crawler.search(keyword)
            
            if results:
                print(f"搜索到 {len(results)} 条结果")
                
                # 导出搜索结果
                crawler.export_search_results(results, 'search_results.json')
                print("已导出搜索结果到 search_results.json")
    
    import asyncio
    asyncio.run(run())


def main():
    """主菜单"""
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║           小说爬虫 - 使用示例                      ║
    ╠═══════════════════════════════════════════════════╣
    ║  1. 搜索书籍                                      ║
    ║  2. 下载书籍                                      ║
    ║  3. 批量下载                                      ║
    ║  4. 高级用法                                      ║
    ║  0. 退出                                          ║
    ╚═══════════════════════════════════════════════════╝
    """)
    
    while True:
        choice = input("请选择功能 (0-4): ").strip()
        
        if choice == '1':
            example_basic_search()
        elif choice == '2':
            example_download_book()
        elif choice == '3':
            example_batch_download()
        elif choice == '4':
            example_advanced_usage()
        elif choice == '0':
            print("再见!")
            break
        else:
            print("无效选择，请重试")
        
        # 询问是否继续
        if choice != '0':
            cont = input("\n是否继续？(y/n): ").strip().lower()
            if cont != 'y':
                break


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    
    if len(sys.argv) > 1:
        # 命令行参数模式
        mode = sys.argv[1]
        if mode == 'search':
            example_basic_search()
        elif mode == 'download':
            book_url = sys.argv[2] if len(sys.argv) > 2 else None
            example_download_book(book_url)
        elif mode == 'batch':
            example_batch_download()
        else:
            print(f"未知模式：{mode}")
    else:
        # 交互模式
        main()

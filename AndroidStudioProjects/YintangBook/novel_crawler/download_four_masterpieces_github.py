#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 GitHub 开源项目下载四大名著
使用 https://github.com/ZixuanWangZ/Novel 仓库中的原始文本
"""

import os
import sys
import requests
from pathlib import Path

# GitHub 仓库原始文件 URL
GITHUB_RAW_BASE = "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/"

# 四大名著文件名
MASTERPIECES = {
    "红楼梦": "红楼梦.txt",
    "西游记": "西游记.txt", 
    "水浒传": "水浒传.txt",
    "三国演义": "三国演义.txt",
}

# 备用 URL（不同的开源仓库）
BACKUP_URLS = {
    "红楼梦": [
        "https://raw.githubusercontent.com/zyf718/Novel/master/红楼梦.txt",
        "https://raw.githubusercontent.com/kangwan0527/Novel/master/四大名著/红楼梦.txt",
    ],
    "西游记": [
        "https://raw.githubusercontent.com/zyf718/Novel/master/西游记.txt",
        "https://raw.githubusercontent.com/kangwan0527/Novel/master/四大名著/西游记.txt",
    ],
    "水浒传": [
        "https://raw.githubusercontent.com/zyf718/Novel/master/水浒传.txt",
        "https://raw.githubusercontent.com/kangwan0527/Novel/master/四大名著/水浒传.txt",
    ],
    "三国演义": [
        "https://raw.githubusercontent.com/zyf718/Novel/master/三国演义.txt",
        "https://raw.githubusercontent.com/kangwan0527/Novel/master/四大名著/三国演义.txt",
    ],
}


class GitHubNovelDownloader:
    """GitHub 小说下载器"""
    
    def __init__(self, download_dir="downloads"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/plain,*/*;q=0.9',
        })
        self.timeout = 30
    
    def download_novel(self, title: str) -> str:
        """下载单本小说"""
        filename = MASTERPIECES.get(title)
        if not filename:
            print(f"未知书籍：{title}")
            return ""
        
        print(f"\n正在下载：{title}")
        
        # 尝试主 URL
        urls_to_try = [f"{GITHUB_RAW_BASE}{filename}"] + BACKUP_URLS.get(title, [])
        
        for url in urls_to_try:
            try:
                print(f"  尝试 URL: {url[:60]}...")
                response = self.session.get(url, timeout=self.timeout)
                
                if response.status_code == 200:
                    content = response.text
                    
                    # 验证内容
                    if len(content) < 1000:
                        print(f"  内容过短，跳过")
                        continue
                    
                    # 保存文件
                    save_path = self.download_dir / "github_novels" / f"{title}.txt"
                    save_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    with open(save_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    print(f"  下载成功：{save_path}")
                    print(f"  文件大小：{len(content)} 字符")
                    return str(save_path)
                else:
                    print(f"  HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"  请求失败：{e}")
        
        print(f"  所有 URL 都失败了")
        return ""
    
    def download_all(self):
        """下载所有四大名著"""
        print("=" * 60)
        print("从 GitHub 下载四大名著")
        print("=" * 60)
        
        success_count = 0
        failed_books = []
        results = {}
        
        for title in MASTERPIECES.keys():
            filepath = self.download_novel(title)
            if filepath:
                success_count += 1
                results[title] = filepath
            else:
                failed_books.append(title)
        
        print("\n" + "=" * 60)
        print("下载总结")
        print("=" * 60)
        print(f"成功：{success_count}/4")
        if failed_books:
            print(f"失败的书籍：{', '.join(failed_books)}")
        print(f"下载目录：{os.path.abspath(self.download_dir / 'github_novels')}")
        
        return results


def main():
    downloader = GitHubNovelDownloader(download_dir="./downloads")
    downloader.download_all()


if __name__ == "__main__":
    main()

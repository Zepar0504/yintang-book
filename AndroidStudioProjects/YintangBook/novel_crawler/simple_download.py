#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单下载脚本 - 从 GitHub 直接下载四大名著
"""

import requests
import os
from pathlib import Path

# 四大名著 GitHub 源
BOOKS = {
    "西游记": [
        "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/西游记.txt",
        "https://raw.githubusercontent.com/zyf718/Novel/master/西游记.txt",
    ],
    "红楼梦": [
        "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/红楼梦.txt",
        "https://raw.githubusercontent.com/zyf718/Novel/master/红楼梦.txt",
    ],
    "水浒传": [
        "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/水浒传.txt",
        "https://raw.githubusercontent.com/zyf718/Novel/master/水浒传.txt",
    ],
    "三国演义": [
        "https://raw.githubusercontent.com/leavesongs/FourMasterpieces/master/三国演义.txt",
        "https://raw.githubusercontent.com/zyf718/Novel/master/三国演义.txt",
    ],
}

def download_book(title, urls):
    """从多个源下载一本书"""
    print(f"\n{'='*60}")
    print(f"正在下载：{title}")
    print(f"{'='*60}")
    
    download_dir = Path("./downloads/g古典名著")
    download_dir.mkdir(parents=True, exist_ok=True)
    
    for url in urls:
        print(f"  尝试：{url}")
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                content = response.text
                if len(content) > 10000:  # 验证内容
                    filepath = download_dir / f"{title}.txt"
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"  ✓ 下载成功！大小：{len(content):,} 字符")
                    print(f"  保存至：{filepath}")
                    return True
                else:
                    print(f"  ✗ 内容太短：{len(content)} 字符")
            else:
                print(f"  ✗ HTTP {response.status_code}")
        except Exception as e:
            print(f"  ✗ 错误：{e}")
    
    print(f"  ✗ 所有源都失败了")
    return False


def main():
    print("=" * 60)
    print("四大名著下载器 - GitHub 源")
    print("=" * 60)
    
    success_count = 0
    for title, urls in BOOKS.items():
        if download_book(title, urls):
            success_count += 1
    
    print("\n" + "=" * 60)
    print(f"下载完成：成功 {success_count}/4")
    print(f"下载目录：{os.path.abspath('./downloads/古典名著')}")
    print("=" * 60)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从阅读 APP (Legado) 导入书源配置

使用方法:
    python import_legado_sources.py legado_sources.json
    python import_legado_sources.py --url https://example.com/source.json
    python import_legado_sources.py --fetch  # 从在线仓库获取
"""

import argparse
import json
import sys
from pathlib import Path

# 导入现有工具
from legado_import import (
    load_legado_sources,
    parse_legado_source,
    export_to_yaml,
    fetch_online_sources
)


def main():
    parser = argparse.ArgumentParser(
        description='从阅读 APP 导入书源配置',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s legado_sources.json              # 从本地 JSON 文件导入
  %(prog)s --url https://xxx.com/source.json # 从 URL 导入
  %(prog)s --fetch                           # 从在线仓库获取
  %(prog)s --fetch --repo https://custom.url # 从自定义仓库获取
        """
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        help='阅读 APP 书源 JSON 文件路径'
    )
    
    parser.add_argument(
        '--url', '-u',
        help='书源 JSON 的 URL 地址'
    )
    
    parser.add_argument(
        '--fetch', '-f',
        action='store_true',
        help='从在线书源仓库获取书源'
    )
    
    parser.add_argument(
        '--repo',
        default='https://repo.legado.ci/api/sources',
        help='在线书源仓库 URL (默认：https://repo.legado.ci/api/sources)'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='imported_sources.yaml',
        help='输出 YAML 文件路径 (默认：imported_sources.yaml)'
    )
    
    parser.add_argument(
        '--filter',
        help='按名称过滤书源 (支持关键词匹配)'
    )
    
    args = parser.parse_args()
    
    # 检查输入
    if not args.input_file and not args.url and not args.fetch:
        parser.print_help()
        print("\n错误：请提供书源文件、URL 或使用 --fetch 参数")
        sys.exit(1)
    
    sources = []
    
    # 方式 1: 从本地文件加载
    if args.input_file:
        print(f"从文件加载书源：{args.input_file}")
        sources = load_legado_sources(args.input_file)
    
    # 方式 2: 从 URL 获取
    elif args.url:
        import requests
        print(f"从 URL 获取书源：{args.url}")
        try:
            response = requests.get(args.url, timeout=10)
            response.raise_for_status()
            content = response.text
            
            # 尝试解析
            if content.strip().startswith('['):
                data = json.loads(content)
                for item in data:
                    source = parse_legado_source(json.dumps(item))
                    if source:
                        sources.append(source)
            elif content.strip().startswith('{'):
                source = parse_legado_source(content)
                if source:
                    sources.append(source)
            
            print(f"成功解析 {len(sources)} 个书源")
        except Exception as e:
            print(f"获取书源失败：{e}")
            sys.exit(1)
    
    # 方式 3: 从在线仓库获取
    elif args.fetch:
        print(f"从在线仓库获取书源：{args.repo}")
        online_sources = fetch_online_sources(args.repo)
        
        if not online_sources:
            print("未能获取在线书源")
            sys.exit(1)
        
        print(f"获取到 {len(online_sources)} 个书源链接")
        
        # 下载书源
        import requests
        for i, source_link in enumerate(online_sources[:20]):  # 限制 20 个
            try:
                response = requests.get(source_link['url'], timeout=5)
                if response.status_code == 200:
                    source = parse_legado_source(response.text)
                    if source:
                        sources.append(source)
                        print(f"  [{len(sources)}] {source.source_name}")
            except Exception as e:
                continue
    
    # 过滤书源
    if args.filter and sources:
        keyword = args.filter.lower()
        filtered = [s for s in sources if keyword in s.source_name.lower()]
        if filtered:
            print(f"\n过滤后剩余 {len(filtered)} 个书源 (关键词：{args.filter})")
            sources = filtered
        else:
            print(f"没有匹配关键词 '{args.filter}' 的书源")
            sys.exit(1)
    
    # 导出到 YAML
    if sources:
        print(f"\n导出 {len(sources)} 个书源到：{args.output}")
        export_to_yaml(sources, args.output)
        
        # 显示书源列表
        print("\n导入的书源列表:")
        print("-" * 50)
        for i, s in enumerate(sources, 1):
            print(f"  {i}. {s.source_name}")
            print(f"     URL: {s.source_url}")
            print()
    else:
        print("未能解析任何书源")
        sys.exit(1)


if __name__ == '__main__':
    main()

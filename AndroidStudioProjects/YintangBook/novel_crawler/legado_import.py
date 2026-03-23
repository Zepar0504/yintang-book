"""
阅读 APP (Legado) 书源导入工具
支持导入阅读 APP 的书源 JSON 格式

书源格式文档：https://www.yuque.com/legado/wiki/source-links
书源市场：https://repo.legado.ci/
"""

import json
import re
from typing import Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class LegadoBookSource:
    """阅读 APP 书源"""
    source_name: str  # 书源名称
    source_url: str   # 书源 URL
    search_url: str   # 搜索 URL
    book_url_pattern: str  # 书籍 URL 正则
    search_author: str  # 作者选择规则
    search_title: str   # 标题选择规则
    book_info_pattern: dict  # 书籍信息规则
    chapter_url_pattern: str  # 章节 URL 规则
    content_url_pattern: str  # 内容 URL 规则
    
    def to_dict(self) -> dict:
        return {
            'sourceName': self.source_name,
            'sourceUrl': self.source_url,
            'searchUrl': self.search_url,
            'ruleSearch': {
                'author': self.search_author,
                'bookName': self.search_title,
                'bookUrl': '',
                'lastChapter': ''
            },
            'ruleBookInfo': self.book_info_pattern,
            'ruleToc': self.chapter_url_pattern,
            'ruleContent': self.content_url_pattern
        }


def parse_legado_source(json_str: str) -> Optional[LegadoBookSource]:
    """解析阅读 APP 书源 JSON"""
    try:
        data = json.loads(json_str)
        
        return LegadoBookSource(
            source_name=data.get('sourceName', data.get('bookSourceName', '')),
            source_url=data.get('sourceUrl', data.get('bookSourceUrl', '')),
            search_url=data.get('searchUrl', ''),
            book_url_pattern=data.get('bookUrlPattern', ''),
            search_author=data.get('ruleSearch', {}).get('author', '') if isinstance(data.get('ruleSearch'), dict) else data.get('ruleSearch_author', ''),
            search_title=data.get('ruleSearch', {}).get('bookName', '') if isinstance(data.get('ruleSearch'), dict) else data.get('ruleSearch_bookName', ''),
            book_info_pattern=data.get('ruleBookInfo', {}),
            chapter_url_pattern=data.get('ruleToc', '') or data.get('ruleChapter', ''),
            content_url_pattern=data.get('ruleContent', '')
        )
    except Exception as e:
        print(f"解析书源失败：{e}")
        return None


def load_legado_sources(file_path: str) -> list[LegadoBookSource]:
    """从文件加载阅读书源"""
    path = Path(file_path)
    if not path.exists():
        print(f"文件不存在：{file_path}")
        return []
    
    sources = []
    
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 尝试解析 JSON
    try:
        # 可能是单个书源
        if content.strip().startswith('{'):
            source = parse_legado_source(content)
            if source:
                sources.append(source)
        # 可能是书源数组
        elif content.strip().startswith('['):
            data = json.loads(content)
            for item in data:
                source = parse_legado_source(json.dumps(item))
                if source:
                    sources.append(source)
        # 可能是多行 JSON（每行一个书源）
        else:
            for line in content.splitlines():
                line = line.strip()
                if line.startswith('{'):
                    source = parse_legado_source(line)
                    if source:
                        sources.append(source)
    except json.JSONDecodeError as e:
        print(f"JSON 解析失败：{e}")
    
    if sources:
        print(f"成功加载 {len(sources)} 个书源")
        for s in sources:
            print(f"  - {s.source_name}: {s.source_url}")
    
    return sources


def fetch_online_sources(repo_url: str = "https://repo.legado.ci/api/sources") -> list[dict]:
    """从在线仓库获取书源"""
    import requests
    
    try:
        response = requests.get(repo_url, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"获取在线书源失败：{e}")
        return []


def export_to_yaml(sources: list[LegadoBookSource], output_path: str):
    """导出为 YAML 格式"""
    import yaml
    
    yaml_content = {
        'sources': [],
        'note': '由阅读 APP 书源导入生成'
    }
    
    for s in sources:
        # 简化转换
        yaml_content['sources'].append({
            'name': s.source_name,
            'base_url': s.source_url,
            'search_path': s.search_url.split(s.source_url)[-1] if s.search_url.startswith(s.source_url) else s.search_url,
            'chapter_content_selector': s.content_url_pattern if not s.content_url_pattern.startswith('{') else '',
            'description': f'从阅读 APP 导入的书源'
        })
    
    with open(output_path, 'w', encoding='utf-8') as f:
        # 使用 allow_unicode 替代 ensure_ascii
        yaml.dump(yaml_content, f, allow_unicode=True, default_flow_style=False, indent=2)
    
    print(f"已导出 {len(sources)} 个书源到 {output_path}")


# 常用书源规则解析函数
def parse_css_selector(rule: str) -> str:
    """
    将阅读 APP 的规则转换为 CSS 选择器
    
    阅读 APP 规则示例:
    - tag.a@href
    - class.title@text
    - id.content@html
    
    返回:
    - a (tag=a)
    - .title (class=title)
    - #content (id=content)
    """
    if not rule:
        return ''
    
    # 提取选择器部分
    selector = re.split(r'[@|]', rule)[0].strip()
    
    # 解析前缀
    if selector.startswith('tag.'):
        return selector[4:]
    elif selector.startswith('class.'):
        return '.' + selector[6:]
    elif selector.startswith('id.'):
        return '#' + selector[3:]
    elif selector.startswith('name.'):
        return f'[name="{selector[5:]}"]'
    
    return selector


if __name__ == '__main__':
    # 测试
    print("阅读 APP 书源导入工具")
    print("=" * 40)
    
    # 示例书源 JSON
    test_source = '''
    {
        "sourceName": "笔趣阁",
        "sourceUrl": "https://www.bqg1234.com",
        "searchUrl": "https://www.bqg1234.com/user/search.html?q={{key}}",
        "ruleSearch": {
            "author": "tag.dd@text",
            "bookName": "tag.dt@text"
        },
        "ruleToc": "id.list a@text",
        "ruleContent": "id.content@html"
    }
    '''
    
    source = parse_legado_source(test_source)
    if source:
        print(f"书源名称：{source.source_name}")
        print(f"书源 URL: {source.source_url}")
        print(f"搜索 URL: {source.search_url}")

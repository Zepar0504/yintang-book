"""
书源适配器模块
负责从配置文件中加载书源，并提供统一的接口
"""

import yaml
import requests
from bs4 import BeautifulSoup
from typing import Optional
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SearchResult:
    """搜索结果"""
    title: str
    author: str
    url: str
    description: str = ""
    cover_url: str = ""


@dataclass
class BookInfo:
    """书籍信息"""
    title: str
    author: str
    url: str
    description: str = ""
    cover_url: str = ""
    chapters: list[tuple[str, str]] = field(default_factory=list)  # [(chapter_title, chapter_url), ...]
    status: str = ""  # 连载/完结
    last_updated: str = ""
    categories: list[str] = field(default_factory=list)


@dataclass
class SourceConfig:
    """书源配置"""
    name: str
    base_url: str
    search_path: str
    search_selector: str = ""
    title_selector: str = "h1"
    chapter_list_selector: str = ""
    chapter_content_selector: str = ".content"
    description: str = ""
    notes: str = ""
    requires_login: bool = False
    

class BaseSourceAdapter:
    """书源适配器基类"""
    
    def __init__(self, config: SourceConfig):
        self.config = config
        self.base_url = config.base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
    
    def search(self, keyword: str) -> list[SearchResult]:
        """搜索书籍"""
        raise NotImplementedError
    
    def get_book_info(self, book_url: str) -> Optional[BookInfo]:
        """获取书籍信息"""
        raise NotImplementedError
    
    def get_chapter_content(self, chapter_url: str) -> str:
        """获取章节内容"""
        raise NotImplementedError


class DefaultSourceAdapter(BaseSourceAdapter):
    """默认书源适配器 - 使用 CSS 选择器配置"""
    
    def __init__(self, config: SourceConfig):
        super().__init__(config)
    
    def _make_url(self, path: str) -> str:
        """构建完整 URL"""
        if path.startswith('http'):
            return path
        return f"{self.base_url}{path}"
    
    def search(self, keyword: str) -> list[SearchResult]:
        """搜索书籍"""
        search_url = f"{self.base_url}{self.config.search_path}{keyword}"
        results = []
        
        try:
            response = self.session.get(search_url, timeout=10)
            response.encoding = response.apparent_encoding or 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 查找搜索结果
            search_items = soup.select(self.config.search_selector)
            
            for item in search_items:
                try:
                    # 尝试多种选择器获取标题
                    title_tag = item.select_one('h3, h4, .title, a[title]')
                    if not title_tag:
                        title_tag = item.find('a', string=True)
                    if not title_tag:
                        continue
                    
                    title = title_tag.get_text(strip=True)
                    url = self._make_url(title_tag.get('href', ''))
                    
                    # 获取作者
                    author_tag = item.select_one('.author, .meta, span')
                    author = author_tag.get_text(strip=True) if author_tag else "未知"
                    
                    # 获取描述
                    desc_tag = item.select_one('.desc, .intro, p')
                    description = desc_tag.get_text(strip=True) if desc_tag else ""
                    
                    results.append(SearchResult(
                        title=title,
                        author=author,
                        url=url,
                        description=description
                    ))
                except Exception as e:
                    print(f"解析搜索结果项失败：{e}")
                    continue
                    
        except Exception as e:
            print(f"[{self.config.name}] 搜索失败：{e}")
        
        return results
    
    def get_book_info(self, book_url: str) -> Optional[BookInfo]:
        """获取书籍信息"""
        try:
            response = self.session.get(book_url, timeout=10)
            response.encoding = response.apparent_encoding or 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 获取标题
            title_tag = soup.select_one(self.config.title_selector)
            title = title_tag.get_text(strip=True) if title_tag else "未知书籍"
            
            # 获取作者
            author_tag = soup.select_one('.author, .meta span, .book-info .author')
            author = author_tag.get_text(strip=True) if author_tag else "未知"
            
            # 获取描述
            desc_tag = soup.select_one('.intro, .description, .book-desc')
            description = desc_tag.get_text(strip=True) if desc_tag else ""
            
            # 获取章节列表
            chapters = []
            chapter_items = soup.select(self.config.chapter_list_selector)
            
            for item in chapter_items:
                try:
                    chapter_tag = item.find('a')
                    if chapter_tag:
                        chapter_title = chapter_tag.get_text(strip=True)
                        chapter_url = self._make_url(chapter_tag.get('href', ''))
                        chapters.append((chapter_title, chapter_url))
                except Exception:
                    continue
            
            return BookInfo(
                title=title,
                author=author,
                url=book_url,
                description=description,
                chapters=chapters
            )
            
        except Exception as e:
            print(f"[{self.config.name}] 获取书籍信息失败：{e}")
            return None
    
    def get_chapter_content(self, chapter_url: str) -> str:
        """获取章节内容"""
        try:
            response = self.session.get(chapter_url, timeout=10)
            response.encoding = response.apparent_encoding or 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 获取章节内容
            content_tag = soup.select_one(self.config.chapter_content_selector)
            
            if content_tag:
                # 清理内容
                for script in content_tag(['script', 'style']):
                    script.decompose()
                
                # 提取文本
                paragraphs = []
                for p in content_tag.find_all(['p', 'br']):
                    text = p.get_text(strip=True)
                    if text and len(text) > 5:
                        paragraphs.append(text)
                
                if paragraphs:
                    return '\n\n'.join(paragraphs)
                
                return content_tag.get_text(separator='\n', strip=True)
            
            return "无法提取章节内容"
            
        except Exception as e:
            return f"获取章节失败：{e}"


class BiqugeAdapter(BaseSourceAdapter):
    """笔趣阁专用适配器"""
    
    def search(self, keyword: str) -> list[SearchResult]:
        """搜索书籍"""
        search_url = f"{self.base_url}{self.config.search_path}{keyword}"
        results = []
        
        try:
            response = self.session.get(search_url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 笔趣阁搜索结果
            for item in soup.select('dl>dt, .bookbox'):
                try:
                    title_tag = item.select_one('a')
                    if not title_tag:
                        continue
                    
                    title = title_tag.get_text(strip=True)
                    url = self._make_url(title_tag.get('href', ''))
                    
                    # 作者信息在<dd>中
                    dd = item.find_next_sibling('dd')
                    author = "未知"
                    if dd:
                        author_text = dd.get_text(strip=True)
                        if '作者:' in author_text or '作者：' in author_text:
                            author = author_text.split(':')[-1].split(':')[-1].strip()
                    
                    results.append(SearchResult(
                        title=title,
                        author=author,
                        url=url
                    ))
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"[笔趣阁] 搜索失败：{e}")
        
        return results
    
    def get_book_info(self, book_url: str) -> Optional[BookInfo]:
        """获取书籍信息"""
        try:
            response = self.session.get(book_url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 标题
            title = soup.select_one('h1')
            title_text = title.get_text(strip=True) if title else "未知书籍"
            
            # 章节列表 - 笔趣阁格式
            chapters = []
            for item in soup.select('#list>dl>dd>a, .chapter-list a'):
                chapter_title = item.get_text(strip=True)
                chapter_url = self._make_url(item.get('href', ''))
                chapters.append((chapter_title, chapter_url))
            
            return BookInfo(
                title=title_text,
                author="未知",
                url=book_url,
                chapters=chapters
            )
            
        except Exception as e:
            print(f"[笔趣阁] 获取书籍信息失败：{e}")
            return None
    
    def get_chapter_content(self, chapter_url: str) -> str:
        """获取章节内容"""
        try:
            response = self.session.get(chapter_url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 笔趣阁章节内容
            content = soup.select_one('#content, .chapter-content')
            if content:
                # 移除广告
                for script in content(['script', 'div']):
                    if '广告' in script.get_text() or '推荐' in script.get_text():
                        script.decompose()
                
                text = content.get_text(separator='\n', strip=True)
                # 清理多余的空白
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                return '\n\n'.join(lines)
            
            return "无法提取章节内容"
            
        except Exception as e:
            return f"获取章节失败：{e}"


def load_sources_from_yaml(yaml_path: str) -> list[SourceConfig]:
    """从 YAML 文件加载书源配置"""
    path = Path(yaml_path)
    if not path.exists():
        print(f"书源配置文件不存在：{yaml_path}")
        return []
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        sources = []
        for source in config.get('sources', []):
            sources.append(SourceConfig(
                name=source.get('name', '未命名书源'),
                base_url=source.get('base_url', ''),
                search_path=source.get('search_path', '/search/'),
                search_selector=source.get('search_selector', ''),
                title_selector=source.get('title_selector', 'h1'),
                chapter_list_selector=source.get('chapter_list_selector', ''),
                chapter_content_selector=source.get('chapter_content_selector', '.content'),
                description=source.get('description', ''),
                notes=source.get('notes', ''),
                requires_login=source.get('requires_login', False)
            ))
        
        return sources
        
    except Exception as e:
        print(f"加载书源配置失败：{e}")
        return []


def create_adapter(config: SourceConfig) -> BaseSourceAdapter:
    """根据配置创建适配器"""
    # 检查是否是笔趣阁
    if 'biquge' in config.name.lower() or '笔趣阁' in config.name:
        return BiqugeAdapter(config)
    return DefaultSourceAdapter(config)


if __name__ == '__main__':
    # 测试加载书源
    sources = load_sources_from_yaml('book_sources.yaml')
    print(f"加载了 {len(sources)} 个书源:")
    for src in sources:
        print(f"  - {src.name}: {src.base_url}")

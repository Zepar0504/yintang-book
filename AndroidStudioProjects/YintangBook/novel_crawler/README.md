# 小说爬虫 (Novel Crawler)

一个支持多书源的 Python 网络爬虫，可用于搜索和下载公开的免费小说。

## ⚠️ 免责声明

本工具仅供学习和技术交流使用。请遵守以下规定：

1. **遵守法律法规** - 确保爬取行为符合当地法律法规
2. **尊重版权** - 不要爬取和传播受版权保护的内容
3. **遵守 robots.txt** - 爬取前请检查目标网站的 robots.txt 文件
4. **合理爬取** - 设置适当的请求延迟，避免对目标服务器造成压力
5. **个人使用** - 仅限个人学习使用，不得用于商业用途

## 功能特性

- 🔍 多书源搜索
- 📚 批量章节爬取
- ⚡ 异步并发下载
- 🔧 可配置的书源适配器
- 📝 自动保存书籍元信息

## 安装

```bash
# 克隆或复制项目到本地
cd novel_crawler

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 1. 配置文件

编辑 `config.yaml` 文件，添加书源配置：

```yaml
sources:
  - name: "示例书源"
    base_url: "https://example.com"
    search_path: "/search?q="
    encoding: "utf-8"
```

### 2. 命令行使用

```bash
# 查看已配置的书源
python main.py list

# 搜索书籍
python main.py search "斗破苍穹"

# 在指定书源搜索
python main.py search "斗破苍穹" --source 0

# 下载书籍
python main.py download "https://example.com/book/12345"

# 下载前 N 章
python main.py download "https://example.com/book/12345" --chapters 100
```

### 3. Python 代码使用

```python
from crawler import NovelCrawler
from source_adapter import DefaultSourceAdapter

# 创建爬虫实例
crawler = NovelCrawler(
    sources=[{
        'name': '示例书源',
        'base_url': 'https://example.com',
        'search_path': '/search?q='
    }],
    download_dir='downloads'
)

# 搜索书籍
results = crawler.search_all_sources("斗破苍穹")
for result in results:
    print(f"{result.title} - {result.author}")

# 下载书籍
filepath = crawler.download_book_sync(book_url="https://example.com/book/123")
print(f"下载完成：{filepath}")
```

## 项目结构

```
novel_crawler/
├── main.py              # 命令行入口
├── crawler.py           # 爬虫主模块
├── source_adapter.py    # 书源适配器接口
├── config_loader.py     # 配置加载器
├── config.yaml          # 配置文件
├── requirements.txt     # Python 依赖
├── downloads/           # 下载的书籍（自动生成）
└── README.md            # 说明文档
```

## 自定义书源适配器

对于需要特殊解析逻辑的网站，可以继承 `BaseSourceAdapter` 类：

```python
from source_adapter import BaseSourceAdapter, BookInfo, SearchResult
from bs4 import BeautifulSoup

class CustomSourceAdapter(BaseSourceAdapter):
    def search(self, keyword: str) -> list[SearchResult]:
        url = f"{self.base_url}/search?q={keyword}"
        html = self._get(url)
        soup = BeautifulSoup(html, 'lxml')
        
        results = []
        for item in soup.select('.search-item'):
            results.append(SearchResult(
                title=item.select_one('.title').text,
                author=item.select_one('.author').text,
                url=item.select_one('a')['href'],
                source=self.base_url
            ))
        return results
    
    def get_book_info(self, book_url: str) -> BookInfo:
        # 实现书籍详情获取逻辑
        pass
    
    def get_chapter_content(self, chapter_url: str) -> str:
        # 实现章节内容获取逻辑
        pass
```

## 注意事项

1. **书源配置** - 示例配置中的 URL 仅为演示，需要替换为实际可用的书源
2. **反爬机制** - 部分网站可能有反爬虫机制，需要根据实际情况调整
3. **编码问题** - 中文网站可能使用 GBK 编码，需要在配置中指定
4. **请求频率** - 建议设置适当的请求延迟，避免被封 IP

## 依赖说明

- `requests` - HTTP 请求
- `beautifulsoup4` - HTML 解析
- `lxml` - XML/HTML 解析器
- `aiohttp` - 异步 HTTP 请求
- `aiofiles` - 异步文件操作
- `fake-useragent` - 随机 User-Agent
- `pyyaml` - YAML 配置解析

## 许可证

MIT License

---

**请合理使用本工具，尊重知识产权，支持正版。**

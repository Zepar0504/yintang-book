# 国内小说网站爬虫使用指南

## ⚠️ 重要声明

1. **版权提示**: 爬取受版权保护的小说内容可能涉及法律风险。请仅爬取：
   - 公版书籍（如古典名著）
   - 作者明确允许的作品
   - 仅供个人学习研究使用

2. **反爬虫政策**: 各大网站有反爬虫机制，过度频繁请求可能导致 IP 被封

3. **合理使用**: 建议设置合理的请求延迟，不要对目标网站造成负担

---

## 书源说明

### 推荐使用的书源类型

| 类型 | 稳定性 | 速度 | 法律风险 | 推荐度 |
|------|--------|------|----------|--------|
| 笔趣阁系列 | ⭐⭐⭐⭐ | 快 | 中 | ⭐⭐⭐ |
| 免费小说站 | ⭐⭐⭐ | 中 | 低 | ⭐⭐⭐⭐ |
| 正版平台免费区 | ⭐⭐ | 慢 | 无 | ⭐⭐⭐⭐⭐ |
| 古典文学网站 | ⭐⭐⭐⭐⭐ | 快 | 无 | ⭐⭐⭐⭐⭐ |

### 可用书源列表

#### 1. 笔趣阁系列（最稳定）
- 笔趣阁主站：https://www.bqg1234.com
- 多个镜像站点可轮换使用

#### 2. 免费小说平台
- 69 书吧：https://www.69shu.com
- 红薯网：https://www.hongshu.com
- 小说 5200: https://www.xs5200.com

#### 3. 正版平台（仅免费章节）
- 起点中文网免费区
- 纵横中文网免费区
- 17K 小说网免费区

#### 4. 古典文学（最安全）
- 维基文库：https://zh.wikisource.org
- 中国哲学书电子化计划：https://ctext.org
- 古诗文网：https://www.gushiwen.cn

---

## 使用方法

### 1. 快速开始

```python
from novel_crawler.crawler import NovelCrawler
from novel_crawler.source_adapter import load_sources_from_yaml, create_adapter

# 加载书源配置
sources = load_sources_from_yaml('book_sources.yaml')

# 创建爬虫
crawler = NovelCrawler(download_dir='downloads')

# 添加书源
for config in sources:
    adapter = create_adapter(config)
    crawler.add_source(adapter)

# 搜索书籍
results = crawler.search_all_sources('西游记')
for r in results:
    print(f"{r.title} - {r.author}")
    print(f"  URL: {r.url}")

# 下载书籍（选择第一个结果）
if results:
    book_info = crawler.get_book_info(results[0].url, source_index=0)
    if book_info:
        crawler.download_book_sync(book_info.chapters[0][1])  # 下载第一章测试
```

### 2. 配置书源

编辑 `book_sources.yaml` 添加新书源：

```yaml
sources:
  - name: "我的书源"
    base_url: "https://example.com"
    search_path: "/search?q="
    search_selector: ".book-item"
    title_selector: "h1"
    chapter_list_selector: ".chapter-list a"
    chapter_content_selector: ".content"
    description: "书源描述"
```

### 3. 高级配置

#### 设置请求延迟和重试
```python
from novel_crawler.crawler import NovelCrawler

crawler = NovelCrawler(
    download_dir='downloads',
    request_delay=2.0,  # 请求间隔 2 秒
    max_retries=3       # 失败重试 3 次
)
```

#### 使用代理 IP（可选）
```yaml
settings:
  proxy_pool:
    enabled: true
    proxies:
      - "http://user:pass@proxy1:8080"
      - "http://user:pass@proxy2:8080"
```

---

## 常见问题

### Q: 搜索不到书籍？
**A**: 可能是：
- 书源 URL 已变更
- 网站有反爬虫机制
- 需要登录或 Cookie

解决方案：切换其他书源或更新书源配置

### Q: 下载时连接超时？
**A**: 可能是：
- 网络问题
- 网站屏蔽了你的 IP

解决方案：
- 增加超时时间
- 使用代理
- 降低请求频率

### Q: 章节内容为空？
**A**: 可能是：
- CSS 选择器配置不正确
- 网站结构变更

解决方案：检查并更新 `chapter_content_selector`

### Q: 获取到乱码？
**A**: 编码问题。检查网页的实际编码：
```python
import requests
r = requests.get(url)
print(r.apparent_encoding)  # 查看实际编码
```

---

## 扩展阅读

### 相关项目
- [Legado/阅读](https://github.com/gedoor/legado) - Android 阅读 APP，有大量书源
- [书源市场](https://www.yuque.com/legado/wiki/source-links) - 书源分享社区

### 技术文档
- [BeautifulSoup 文档](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Requests 文档](https://docs.python-requests.org/)
- [aiohttp 文档](https://docs.aiohttp.org/)

---

## 更新日志

- 2024: 初始版本，支持多个笔趣阁镜像站
- 后续将添加更多稳定书源

## 贡献

欢迎提交新的书源配置或改进建议！

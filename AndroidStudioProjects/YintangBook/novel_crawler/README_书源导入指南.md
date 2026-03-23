# 从阅读 APP (Legado) 导入书源配置指南

本指南介绍如何从「阅读」(Legado) APP 导入书源配置到爬虫工具。

---

## 📱 什么是阅读 APP

[阅读](https://github.com/gedoor/legado) 是一款开源的 Android 小说阅读器，支持导入自定义书源，可以从多个网站抓取小说内容。

- **GitHub**: https://github.com/gedoor/legado
- **书源市场**: https://repo.legado.ci/
- **官方文档**: https://www.yuque.com/legado/wiki

---

## 📥 获取书源 JSON 文件

### 方式 1: 从在线书源市场获取（推荐）

访问以下网站获取书源：

| 网站 | URL |
|------|-----|
| 书源市场 | https://repo.legado.ci/ |
| 书源分享社区 | https://www.yuque.com/legado/wiki/source-links |
| GitHub 书源项目 | 搜索 "legado book source" |

### 方式 2: 从阅读 APP 导出

1. 打开「阅读」APP
2. 进入「书源管理」页面
3. 长按选择要导出的书源（可多选）
4. 点击右上角菜单 → 「导出」
5. 选择「导出为 JSON 文件」
6. 将导出的 JSON 文件复制到电脑

### 方式 3: 从书源分享链接导入

1. 在 QQ/微信群或论坛找到书源分享链接
2. 复制链接地址（通常是 `.json` 结尾）
3. 使用浏览器下载或直接用导入工具获取

---

## 🛠️ 使用方法

### 安装依赖

```bash
cd novel_crawler
pip install -r requirements.txt
```

确保已安装以下依赖：
```
requests
beautifulsoup4
pyyaml
aiohttp
aiofiles
```

### 方法 A: 从本地 JSON 文件导入

```bash
# 基本用法
python import_legado_sources.py legado_sources.json

# 指定输出文件名
python import_legado_sources.py legado_sources.json -o my_sources.yaml

# 按名称过滤书源
python import_legado_sources.py legado_sources.json --filter 笔趣阁
```

### 方法 B: 从 URL 导入

```bash
# 从书源分享链接导入
python import_legado_sources.py --url https://example.com/book_source.json

# 指定输出文件
python import_legado_sources.py --url https://example.com/source.json -o output.yaml
```

### 方法 C: 从在线仓库批量获取

```bash
# 从官方仓库获取热门书源
python import_legado_sources.py --fetch

# 从自定义仓库获取
python import_legado_sources.py --fetch --repo https://custom-repo.com/api/sources
```

---

## 📋 输出文件说明

导入工具会生成 YAML 格式的书源配置文件，类似：

```yaml
sources:
  - name: "笔趣阁"
    base_url: "https://www.bqg1234.com"
    search_path: "/user/search.html?q="
    chapter_content_selector: "#content"
    description: "从阅读 APP 导入的书源"
    
  - name: "69 书吧"
    base_url: "https://www.69shu.com"
    search_path: "/search?keyword="
    chapter_content_selector: ".content"
    description: "从阅读 APP 导入的书源"

note: "由阅读 APP 书源导入生成"
```

---

## 🔧 使用导入的书源

### 1. 搜索书籍

```python
from advanced_crawler import create_crawler

crawler = create_crawler(
    download_dir='downloads',
    sources_yaml='imported_sources.yaml',  # 使用导入的书源
    max_concurrent=3
)

# 搜索书籍
results = crawler.search('西游记')
for r in results:
    print(f"{r.title} - {r.author}")
```

### 2. 下载小说

```python
# 下载整本书
crawler.download_sync(
    results[0].url,
    max_chapters=None,  # None = 所有章节
    progress_callback=lambda p, c, t, ch, eta: print(f"\r{p:.1f}%", end='')
)
```

---

## 🔍 常见问题

### Q: 导入后书源无法使用？

**A**: 可能的原因：
1. 书源规则与 crawler 不完全兼容
2. 网站结构已变更
3. 网站需要登录或 Cookie

**解决方案**：
- 检查书源的 CSS 选择器配置
- 尝试其他书源
- 手动调整 `book_sources.yaml` 中的配置

### Q: 如何查看导入的书源详情？

**A**: 打开生成的 YAML 文件，每个书源包含：
- `name`: 书源名称
- `base_url`: 网站地址
- `search_path`: 搜索路径
- `chapter_content_selector`: 章节内容选择器

### Q: 如何手动编辑书源？

**A**: 用文本编辑器打开 YAML 文件，修改对应字段：

```yaml
sources:
  - name: "修改书名"
    base_url: "https://新网址.com"
    # ... 其他配置
```

---

## 📚 推荐书源

| 书源名称 | 网址 | 特点 |
|---------|------|------|
| 笔趣阁 | https://www.bqg1234.com | 最稳定，更新快 |
| 69 书吧 | https://www.69shu.com | 免费，无广告 |
| 红薯网 | https://www.hongshu.com | 正版免费区 |
| 小说 5200 | https://www.xs5200.com | 聚合站，书源多 |

---

## ⚠️ 注意事项

1. **版权问题**: 仅用于个人学习研究，请勿用于商业目的
2. **请求频率**: 设置合理的请求延迟（建议 2 秒以上）
3. **遵守规则**: 遵守目标网站的 robots.txt 协议
4. **法律风险**: 爬取受版权保护的内容可能违法

---

## 🔗 相关链接

- [阅读 APP GitHub](https://github.com/gedoor/legado)
- [书源市场](https://repo.legado.ci/)
- [书源格式文档](https://www.yuque.com/legado/wiki/source-links)
- [爬虫工具文档](爬书方案说明.md)

---

**最后更新**: 2026 年 3 月

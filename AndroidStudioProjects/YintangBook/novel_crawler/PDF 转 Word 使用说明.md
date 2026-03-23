# PDF 转 Word 文档脚本

## 概述

[`pdf_to_word.py`](pdf_to_word.py) 是一个用于将 PDF 文件转换为 Word (.docx) 格式的 Python 脚本。

## 安装依赖

```bash
pip install -r requirements.txt
```

或者单独安装：

```bash
pip install pdf2docx
```

## 使用方法

### 1. 转换单个 PDF 文件

```bash
# 基本用法（输出同名的.docx 文件）
python pdf_to_word.py input.pdf

# 指定输出文件路径
python pdf_to_word.py input.pdf -o output.docx
```

### 2. 转换指定页码范围

```bash
# 转换第 1-6 页（页码从 0 开始）
python pdf_to_word.py input.pdf --start-page 0 --end-page 5
```

### 3. 批量转换整个目录

```bash
# 转换目录下所有 PDF 文件
python pdf_to_word.py --dir ./pdf_files

# 指定输出目录
python pdf_to_word.py --dir ./pdf_files --output-dir ./word_files

# 使用自定义文件匹配模式
python pdf_to_word.py --dir ./files --pattern "*.pdf"
```

## 功能特性

- ✅ 保留 PDF 的原始格式
- ✅ 支持表格、图片、列表等复杂布局
- ✅ 支持批量转换
- ✅ 支持指定页码范围转换
- ✅ 自动创建输出目录

## 注意事项

1. **扫描版 PDF**：如果 PDF 是扫描的图片格式，需要先进行 OCR 识别。此脚本主要针对文本型 PDF。

2. **复杂排版**：非常复杂的 PDF 排版（如多栏、复杂公式等）可能在转换后需要手动调整。

3. **加密 PDF**：加密的 PDF 文件需要先解除密码才能转换。

## 替代方案

如果 `pdf2docx` 效果不理想，可以尝试以下替代方案：

1. **pdf2docx (推荐)** - 本脚本使用的库，效果较好
2. **SimpleITK + python-docx** - 适合简单 PDF
3. **在线转换工具** - 适合少量文件

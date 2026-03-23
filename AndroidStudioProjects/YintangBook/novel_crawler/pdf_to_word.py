#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 转 Word 文档转换脚本

使用 pdf2docx 库将 PDF 文件转换为 Word (.docx) 格式。
支持批量转换和单个文件转换。

使用方法:
    # 转换单个文件
    python pdf_to_word.py input.pdf
    
    # 转换单个文件并指定输出路径
    python pdf_to_word.py input.pdf -o output.docx
    
    # 批量转换整个目录
    python pdf_to_word.py --dir ./pdf_files
    
    # 批量转换并指定输出目录
    python pdf_to_word.py --dir ./pdf_files --output-dir ./word_files
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List, Optional

try:
    from pdf2docx import Converter
except ImportError:
    print("错误：未找到 pdf2docx 库")
    print("请运行：pip install pdf2docx")
    sys.exit(1)


def convert_pdf_to_word(
    pdf_path: str,
    output_path: Optional[str] = None,
    start_page: int = 0,
    end_page: Optional[int] = None
) -> bool:
    """
    将单个 PDF 文件转换为 Word 文档
    
    Args:
        pdf_path: PDF 文件路径
        output_path: 输出 Word 文件路径（可选，默认为同目录下的.docx 文件）
        start_page: 起始页码（从 0 开始）
        end_page: 结束页码（None 表示转换到最后一页）
    
    Returns:
        bool: 转换是否成功
    """
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"错误：文件不存在：{pdf_path}")
        return False
    
    if not pdf_path.suffix.lower() == '.pdf':
        print(f"错误：不是 PDF 文件：{pdf_path}")
        return False
    
    # 确定输出路径
    if output_path:
        output_path = Path(output_path)
    else:
        output_path = pdf_path.with_suffix('.docx')
    
    # 确保输出目录存在
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        print(f"正在转换：{pdf_path.name}")
        
        # 创建转换器
        cv = Converter(str(pdf_path))
        
        # 执行转换
        cv.convert(
            str(output_path),
            start=start_page,
            end=end_page
        )
        
        # 关闭转换器
        cv.close()
        
        print(f"转换成功：{output_path}")
        return True
        
    except Exception as e:
        print(f"转换失败：{e}")
        return False


def batch_convert(
    input_dir: str,
    output_dir: Optional[str] = None,
    pattern: str = "*.pdf"
) -> dict:
    """
    批量转换目录中的所有 PDF 文件
    
    Args:
        input_dir: 输入目录路径
        output_dir: 输出目录路径（可选，默认为输入目录）
        pattern: 文件匹配模式
    
    Returns:
        dict: 包含成功和失败文件数量的统计信息
    """
    input_dir = Path(input_dir)
    
    if not input_dir.exists():
        print(f"错误：目录不存在：{input_dir}")
        return {"success": 0, "failed": 0}
    
    if not input_dir.is_dir():
        print(f"错误：不是目录：{input_dir}")
        return {"success": 0, "failed": 0}
    
    # 确定输出目录
    if output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = input_dir
    
    # 查找所有 PDF 文件
    pdf_files = list(input_dir.glob(pattern))
    
    if not pdf_files:
        print(f"在 {input_dir} 中未找到 PDF 文件")
        return {"success": 0, "failed": 0}
    
    print(f"找到 {len(pdf_files)} 个 PDF 文件")
    
    stats = {"success": 0, "failed": 0}
    
    for pdf_file in pdf_files:
        output_path = output_dir / pdf_file.with_suffix('.docx').name
        
        if convert_pdf_to_word(str(pdf_file), str(output_path)):
            stats["success"] += 1
        else:
            stats["failed"] += 1
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description="PDF 转 Word 文档转换工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    # 转换单个文件
    python pdf_to_word.py document.pdf
    
    # 转换单个文件并指定输出路径
    python pdf_to_word.py document.pdf -o result.docx
    
    # 转换指定页码范围
    python pdf_to_word.py document.pdf --start-page 0 --end-page 5
    
    # 批量转换目录中的所有 PDF
    python pdf_to_word.py --dir ./pdf_folder
    
    # 批量转换并指定输出目录
    python pdf_to_word.py --dir ./pdf_folder --output-dir ./word_folder
        """
    )
    
    parser.add_argument(
        "input_file",
        nargs="?",
        help="输入的 PDF 文件路径"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="输出的 Word 文件路径"
    )
    
    parser.add_argument(
        "--dir",
        help="批量转换的输入目录"
    )
    
    parser.add_argument(
        "--output-dir",
        help="批量转换的输出目录"
    )
    
    parser.add_argument(
        "--pattern",
        default="*.pdf",
        help="文件匹配模式 (默认：*.pdf)"
    )
    
    parser.add_argument(
        "--start-page",
        type=int,
        default=0,
        help="起始页码 (从 0 开始，默认：0)"
    )
    
    parser.add_argument(
        "--end-page",
        type=int,
        default=None,
        help="结束页码 (None 表示到最后，默认：None)"
    )
    
    args = parser.parse_args()
    
    # 检查输入
    if not args.input_file and not args.dir:
        parser.print_help()
        print("\n错误：请指定输入文件或输入目录")
        sys.exit(1)
    
    # 单个文件转换
    if args.input_file:
        success = convert_pdf_to_word(
            args.input_file,
            args.output,
            args.start_page,
            args.end_page
        )
        sys.exit(0 if success else 1)
    
    # 批量转换
    if args.dir:
        stats = batch_convert(
            args.dir,
            args.output_dir,
            args.pattern
        )
        print(f"\n转换完成：成功 {stats['success']} 个，失败 {stats['failed']} 个")
        sys.exit(0 if stats['failed'] == 0 else 1)


if __name__ == "__main__":
    main()

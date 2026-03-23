import requests
from bs4 import BeautifulSoup
import argparse
import re
import os

# 清理文件名中的非法字符
def clean_filename(filename):
    """替换文件名中的非法字符为下划线"""
    return re.sub(r'[<>:"/\\|?*]', '_', filename)

# 搜索书籍（Project Gutenberg）
def gutenberg_search(query):
    """搜索书名并返回书籍列表（含标题和ID）"""
    base_url = "https://www.gutenberg.org"
    search_url = f"{base_url}/ebooks/search/?query={query}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"网络请求失败: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    books = []
    for entry in soup.find_all('div', class_='bookshort'):
        title_tag = entry.find('a', class_='link')
        if not title_tag:
            continue
        title = title_tag.text.strip()
        book_id = title_tag['href'].split('/')[-2]  # 提取书籍ID（如 /ebooks/1513 -> 1513）
        books.append({'title': title, 'id': book_id})
    
    return books

# 获取书籍的下载链接
def get_download_links(book_id):
    """获取书籍的可用格式下载链接"""
    base_url = "https://www.gutenberg.org"
    book_url = f"{base_url}/ebooks/{book_id}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    
    try:
        response = requests.get(book_url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"无法访问书籍页面: {e}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    download_section = soup.find('div', class_='download-options')
    if not download_section:
        print("未找到下载选项")
        return None

    links = []
    for a_tag in download_section.find_all('a', href=True):
        href = a_tag['href']
        if href.startswith('/files/'):
            # 提取格式后缀（如 .pdf, .epub）
            fmt = href.split('.')[-1].upper()
            full_url = f"{base_url}{href}"
            links.append({'format': fmt, 'url': full_url})
    
    return links

# 下载文件
def download_file(url, save_path):
    """下载文件并保存到指定路径"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        with open(save_path, 'wb') as f:
            f.write(response.content)
        print(f"✓ 下载成功: {save_path}")
    except Exception as e:
        print(f"✗ 下载失败: {e}")

def main():
    parser = argparse.ArgumentParser(description="从 Project Gutenberg 下载免费电子书")
    parser.add_argument("book_title", help="要搜索的书籍标题")
    args = parser.parse_args()

    # 搜索书籍
    books = gutenberg_search(args.book_title)
    if not books:
        print("未找到匹配的书籍")
        return

    print("\n找到以下书籍:")
    for i, book in enumerate(books, 1):
        print(f"{i}. 《{book['title']}》 (ID: {book['id']})")

    # 选择书籍
    try:
        choice = int(input("\n请输入要下载的书籍序号: "))
        if not (1 <= choice <= len(books)):
            raise ValueError
        selected_book = books[choice - 1]
    except ValueError:
        print("错误: 请输入有效的数字序号")
        return

    # 获取下载链接
    download_links = get_download_links(selected_book['id'])
    if not download_links:
        print("未找到可用的下载格式")
        return

    print("\n可用格式:")
    for i, dl in enumerate(download_links, 1):
        print(f"{i}. {dl['format']}")

    # 选择格式
    try:
        fmt_choice = int(input("\n请输入要下载的格式序号 (PDF/EPUB等): "))
        if not (1 <= fmt_choice <= len(download_links)):
            raise ValueError
        selected_format = download_links[fmt_choice - 1]
    except ValueError:
        print("错误: 请输入有效的格式序号")
        return

    # 构建保存路径
    clean_title = clean_filename(selected_book['title'])
    save_path = f"{clean_title}.{selected_format['format'].lower()}"
    
    # 下载文件
    print(f"\n正在下载 {selected_book['title']} ({selected_format['format']}格式)...")
    download_file(selected_format['url'], save_path)

if __name__ == "__main__":
    print("="*50)
    print("⚠️ 注意：仅下载公共领域的免费书籍，遵守版权法规！")
    print("="*50)
    main()
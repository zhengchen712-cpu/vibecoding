#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import time
import re

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def baidu_search(query):
    url = f"https://www.baidu.com/s?wd={query}"
    try:
        r = requests.get(url, headers=headers, timeout=15)
        r.encoding = 'utf-8'
        return r.text
    except Exception as e:
        print(f"请求失败: {e}")
        return None

def parse_results(html):
    if not html:
        return []
    soup = BeautifulSoup(html, 'html.parser')
    results = []
    for item in soup.find_all('div', class_='result'):
        title_elem = item.find('h3')
        if title_elem:
            title = title_elem.get_text(strip=True)
            link_elem = title_elem.find('a')
            link = link_elem['href'] if link_elem else ''
            abstract_elem = item.find('div', class_='c-abstract')
            abstract = abstract_elem.get_text(strip=True) if abstract_elem else ''
            results.append({
                'title': title,
                'link': link,
                'abstract': abstract
            })
    return results

def main():
    queries = [
        "天津2024高校毕业生人数 就业率",
        "天津重点央企名单 招聘",
        "天津市考 竞争比 进面分数 2024",
        "天津海河英才 租房补贴 标准"
    ]
    
    for q in queries:
        print(f"\n{'='*60}")
        print(f"搜索: {q}")
        print('='*60)
        html = baidu_search(q)
        results = parse_results(html)
        for i, res in enumerate(results[:5], 1):
            print(f"\n{i}. {res['title']}")
            print(f"   {res['abstract']}")
            print(f"   链接: {res['link']}")
        time.sleep(2)

if __name__ == "__main__":
    main()

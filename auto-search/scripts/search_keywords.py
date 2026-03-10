#!/usr/bin/env python3
"""
关键词搜索脚本
支持多关键词同时搜索、结果过滤和排序
"""

import argparse
import requests
from bs4 import BeautifulSoup
import json
import time
import os
from datetime import datetime
import re
from urllib.parse import urljoin, urlparse
import concurrent.futures
from collections import defaultdict

class KeywordSearcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.results = []
        self.search_history = []
    
    def search_baidu(self, query, max_results=10):
        """百度搜索"""
        try:
            url = f"https://www.baidu.com/s?wd={query}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for item in soup.select('.result'):
                title_elem = item.select_one('h3')
                link_elem = item.select_one('a')
                desc_elem = item.select_one('.c-abstract')
                
                if title_elem and link_elem:
                    result = {
                        'title': title_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'description': desc_elem.get_text(strip=True) if desc_elem else '',
                        'source': 'baidu',
                        'search_time': datetime.now().isoformat()
                    }
                    results.append(result)
            
            return results[:max_results]
        except Exception as e:
            print(f"百度搜索失败: {e}")
            return []
    
    def search_google(self, query, max_results=10):
        """Google搜索"""
        try:
            # 使用代理或搜索API
            url = f"https://www.google.com/search?q={query}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for item in soup.select('.g'):
                title_elem = item.select_one('h3')
                link_elem = item.select_one('a')
                desc_elem = item.select_one('.VwiC3b')
                
                if title_elem and link_elem:
                    result = {
                        'title': title_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'description': desc_elem.get_text(strip=True) if desc_elem else '',
                        'source': 'google',
                        'search_time': datetime.now().isoformat()
                    }
                    results.append(result)
            
            return results[:max_results]
        except Exception as e:
            print(f"Google搜索失败: {e}")
            return []
    
    def search_news(self, query, max_results=10):
        """新闻搜索"""
        try:
            # 使用百度新闻搜索
            url = f"https://www.baidu.com/s?wd={query}&tn=news"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for item in soup.select('.result'):
                title_elem = item.select_one('h3')
                link_elem = item.select_one('a')
                desc_elem = item.select_one('.c-abstract')
                
                if title_elem and link_elem:
                    result = {
                        'title': title_elem.get_text(strip=True),
                        'url': link_elem.get('href', ''),
                        'description': desc_elem.get_text(strip=True) if desc_elem else '',
                        'source': 'baidu_news',
                        'search_time': datetime.now().isoformat(),
                        'type': 'news'
                    }
                    results.append(result)
            
            return results[:max_results]
        except Exception as e:
            print(f"新闻搜索失败: {e}")
            return []
    
    def search_multiple_sources(self, query, sources=['baidu', 'google'], max_results=5):
        """多源搜索"""
        all_results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_source = {
                executor.submit(self.search_baidu, query, max_results): 'baidu',
                executor.submit(self.search_google, query, max_results): 'google',
                executor.submit(self.search_news, query, max_results): 'news'
            }
            
            for future in concurrent.futures.as_completed(future_to_source):
                source = future_to_source[future]
                try:
                    results = future.result()
                    all_results.extend(results)
                except Exception as e:
                    print(f"{source}搜索出错: {e}")
        
        return all_results
    
    def filter_results(self, results, keywords=None, min_length=50):
        """过滤搜索结果"""
        filtered = []
        
        for result in results:
            # 过滤描述长度
            if len(result.get('description', '')) < min_length:
                continue
            
            # 关键词过滤
            if keywords:
                desc_lower = result.get('description', '').lower()
                if any(keyword.lower() in desc_lower for keyword in keywords):
                    filtered.append(result)
            else:
                filtered.append(result)
        
        return filtered
    
    def rank_results(self, results, query):
        """搜索结果排序"""
        if not query:
            return results
        
        query_words = query.lower().split()
        
        def score_result(result):
            score = 0
            title = result.get('title', '').lower()
            desc = result.get('description', '').lower()
            
            # 标题匹配权重更高
            for word in query_words:
                if word in title:
                    score += 10
                if word in desc:
                    score += 1
            
            return score
        
        return sorted(results, key=score_result, reverse=True)
    
    def save_results(self, results, output_dir, filename=None):
        """保存搜索结果"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"search_{timestamp}.json"
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                'query': query,
                'results': results,
                'total_count': len(results),
                'search_time': datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        print(f"搜索结果已保存到: {filepath}")
        return filepath
    
    def search(self, query, sources=['baidu'], max_results=10, output_dir='results'):
        """执行搜索"""
        print(f"开始搜索: {query}")
        
        # 执行多源搜索
        all_results = self.search_multiple_sources(query, sources, max_results)
        
        # 过滤和排序
        filtered_results = self.filter_results(all_results)
        ranked_results = self.rank_results(filtered_results, query)
        
        # 保存结果
        self.save_results(ranked_results, output_dir)
        
        # 更新搜索历史
        self.search_history.append({
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'result_count': len(ranked_results)
        })
        
        print(f"搜索完成，找到 {len(ranked_results)} 个结果")
        return ranked_results

def main():
    parser = argparse.ArgumentParser(description='关键词搜索')
    parser.add_argument('query', help='搜索关键词')
    parser.add_argument('--sources', '-s', nargs='+', default=['baidu'], 
                       choices=['baidu', 'google', 'news'], help='搜索源')
    parser.add_argument('--max-results', '-m', type=int, default=10, help='最大结果数')
    parser.add_argument('--output', '-o', default='results', help='输出目录')
    parser.add_argument('--filter', '-f', help='额外过滤关键词')
    
    args = parser.parse_args()
    
    # 创建搜索器
    searcher = KeywordSearcher()
    
    # 执行搜索
    results = searcher.search(args.query, args.sources, args.max_results, args.output)
    
    # 显示结果
    print("\n搜索结果:")
    for i, result in enumerate(results[:5], 1):
        print(f"{i}. {result['title']}")
        print(f"   {result['url']}")
        print(f"   {result['description'][:100]}...")
        print()
    
    return 0

if __name__ == '__main__':
    exit(main())
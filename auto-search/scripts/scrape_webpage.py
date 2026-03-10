#!/usr/bin/env python3
"""
单个网页内容抓取脚本
支持HTML解析、内容清洗和格式化输出
"""

import argparse
import requests
from bs4 import BeautifulSoup
import json
import time
import os
from datetime import datetime
import re

class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_page(self, url, timeout=30):
        """抓取网页内容"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"抓取失败: {e}")
            return None
    
    def parse_content(self, html, selectors=None):
        """解析网页内容"""
        soup = BeautifulSoup(html, 'html.parser')
        
        if selectors:
            result = {}
            for key, selector in selectors.items():
                elements = soup.select(selector)
                result[key] = [elem.get_text(strip=True) for elem in elements]
            return result
        else:
            # 默认提取主要内容
            title = soup.find('title')
            content = soup.find('body')
            
            return {
                'title': title.get_text(strip=True) if title else '',
                'content': content.get_text(strip=True) if content else '',
                'url': soup.find('link', rel='canonical').get('href') if soup.find('link', rel='canonical') else ''
            }
    
    def clean_text(self, text):
        """清洗文本内容"""
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 移除特殊字符
        text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()\[\]{}"\'<>-]', '', text)
        return text.strip()
    
    def save_result(self, data, output_dir, filename=None):
        """保存结果到文件"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scrape_{timestamp}.json"
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"结果已保存到: {filepath}")
        return filepath

def main():
    parser = argparse.ArgumentParser(description='单个网页内容抓取')
    parser.add_argument('url', help='要抓取的网页URL')
    parser.add_argument('--output', '-o', default='results', help='输出目录 (默认: results)')
    parser.add_argument('--selectors', '-s', help='CSS选择器配置文件路径')
    parser.add_argument('--timeout', '-t', type=int, default=30, help='请求超时时间 (秒)')
    parser.add_argument('--delay', '-d', type=float, default=1.0, help='请求延迟时间 (秒)')
    
    args = parser.parse_args()
    
    # 读取选择器配置
    selectors = None
    if args.selectors and os.path.exists(args.selectors):
        with open(args.selectors, 'r', encoding='utf-8') as f:
            selectors = json.load(f)
    
    # 创建抓取器
    scraper = WebScraper()
    
    print(f"开始抓取: {args.url}")
    
    # 抓取网页
    html = scraper.fetch_page(args.url, args.timeout)
    if not html:
        print("抓取失败，程序退出")
        return 1
    
    # 解析内容
    result = scraper.parse_content(html, selectors)
    
    # 清洗文本
    if isinstance(result, dict):
        for key in result:
            if isinstance(result[key], str):
                result[key] = scraper.clean_text(result[key])
            elif isinstance(result[key], list):
                result[key] = [scraper.clean_text(item) for item in result[key]]
    
    # 添加元数据
    result['metadata'] = {
        'url': args.url,
        'scraped_at': datetime.now().isoformat(),
        'selectors_used': selectors is not None
    }
    
    # 保存结果
    scraper.save_result(result, args.output)
    
    print("抓取完成!")
    return 0

if __name__ == '__main__':
    exit(main())
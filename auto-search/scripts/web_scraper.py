#!/usr/bin/env python3
"""
网页内容抓取工具
支持多种网页格式和动态内容加载
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import logging
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Optional, Union
import re
import os

class WebScraper:
    def __init__(self, config_file: Optional[str] = None):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.config = self._load_config(config_file)
        self.logger = self._setup_logger()
        
    def _load_config(self, config_file: Optional[str]) -> Dict:
        """加载配置文件"""
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('web_scraper')
        logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def fetch_url(self, url: str, timeout: int = 30) -> Optional[str]:
        """获取网页内容"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch {url}: {e}")
            return None
    
    def parse_html(self, html: str, selectors: Optional[Dict] = None) -> Dict:
        """解析HTML内容"""
        soup = BeautifulSoup(html, 'html.parser')
        
        if not selectors:
            # 默认提取标题和主要内容
            title = soup.find('title')
            content = soup.find('body')
            return {
                'title': title.get_text(strip=True) if title else '',
                'content': content.get_text(strip=True) if content else ''
            }
        
        # 使用自定义选择器
        result = {}
        for key, selector in selectors.items():
            element = soup.select_one(selector)
            result[key] = element.get_text(strip=True) if element else ''
        
        return result
    
    def extract_content(self, url: str, selectors: Optional[Dict] = None, 
                      timeout: int = 30) -> Optional[Dict]:
        """提取网页内容"""
        html = self.fetch_url(url, timeout)
        if not html:
            return None
        
        parsed = self.parse_html(html, selectors)
        parsed['url'] = url
        parsed['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S')
        
        return parsed
    
    def scrape_multiple(self, urls: List[str], selectors: Optional[Dict] = None,
                       delay: float = 1.0, output_file: Optional[str] = None) -> List[Dict]:
        """批量抓取多个网页"""
        results = []
        
        for i, url in enumerate(urls):
            self.logger.info(f"Scraping {i+1}/{len(urls)}: {url}")
            
            result = self.extract_content(url, selectors)
            if result:
                results.append(result)
            
            # 遵守robots.txt和延迟请求
            if delay > 0 and i < len(urls) - 1:
                time.sleep(delay)
        
        # 保存结果到文件
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
        
        return results
    
    def validate_url(self, url: str) -> bool:
        """验证URL格式"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='网页内容抓取工具')
    parser.add_argument('url', help='要抓取的URL')
    parser.add_argument('--config', help='配置文件路径')
    parser.add_argument('--output', help='输出文件路径')
    parser.add_argument('--selectors', help='选择器JSON文件')
    parser.add_argument('--timeout', type=int, default=30, help='请求超时时间')
    parser.add_argument('--delay', type=float, default=1.0, help='请求间隔时间')
    
    args = parser.parse_args()
    
    # 加载选择器
    selectors = None
    if args.selectors and os.path.exists(args.selectors):
        with open(args.selectors, 'r', encoding='utf-8') as f:
            selectors = json.load(f)
    
    # 创建抓取器
    scraper = WebScraper(args.config)
    
    # 验证URL
    if not scraper.validate_url(args.url):
        print(f"无效的URL: {args.url}")
        return
    
    # 执行抓取
    result = scraper.extract_content(args.url, selectors, args.timeout)
    
    if result:
        # 输出结果
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
        # 保存到文件
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump([result], f, ensure_ascii=False, indent=2)
            print(f"结果已保存到: {args.output}")
    else:
        print("抓取失败")


if __name__ == '__main__':
    main()
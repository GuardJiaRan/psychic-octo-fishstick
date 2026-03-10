#!/usr/bin/env python3
"""
搜索结果处理器
支持数据存储、去重、导出和统计分析
"""

import json
import sqlite3
import pandas as pd
import csv
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from dataclasses import dataclass, asdict
import os
import hashlib
from pathlib import Path

@dataclass
class SearchResult:
    """搜索结果数据类"""
    id: str
    title: str
    url: str
    snippet: str
    source: str
    timestamp: str
    relevance_score: float = 0.0
    keywords: List[str] = None
    category: str = ""
    
    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def get_content_hash(self) -> str:
        """获取内容哈希值用于去重"""
        content = f"{self.title}{self.url}{self.snippet}"
        return hashlib.md5(content.encode()).hexdigest()

class ResultProcessor:
    def __init__(self, data_dir: str = "search_data"):
        self.data_dir = data_dir
        self.logger = self._setup_logger()
        
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
        # 初始化数据库
        self.db_path = os.path.join(data_dir, "search_results.db")
        self._init_database()
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('result_processor')
        logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _init_database(self):
        """初始化数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 创建搜索结果表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS search_results (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    snippet TEXT,
                    source TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    relevance_score REAL DEFAULT 0.0,
                    keywords TEXT,
                    category TEXT,
                    content_hash TEXT UNIQUE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON search_results(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_source ON search_results(source)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON search_results(category)')
            cursor.execute('CREATE INDEX IF NOT EXISTS keywords ON search_results(keywords)')
            
            conn.commit()
            conn.close()
            
            self.logger.info("数据库初始化完成")
            
        except Exception as e:
            self.logger.error(f"数据库初始化失败: {e}")
    
    def save_results(self, results: List[Dict], query: str, category: str = ""):
        """保存搜索结果"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for result_data in results:
                # 生成唯一ID
                result_id = f"{result_data.get('source', 'unknown')}_{hashlib.md5(result_data.get('url', '').encode()).hexdigest()[:8]}"
                
                # 获取内容哈希
                content_hash = self._get_content_hash(result_data)
                
                # 提取关键词
                keywords = self._extract_keywords(result_data.get('snippet', ''))
                
                # 插入或更新结果
                cursor.execute('''
                    INSERT OR REPLACE INTO search_results 
                    (id, title, url, snippet, source, timestamp, relevance_score, keywords, category, content_hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    result_id,
                    result_data.get('title', ''),
                    result_data.get('url', ''),
                    result_data.get('snippet', ''),
                    result_data.get('source', ''),
                    result_data.get('timestamp', datetime.now().isoformat()),
                    result_data.get('relevance_score', 0.0),
                    json.dumps(keywords),
                    category,
                    content_hash
                ))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"保存了 {len(results)} 个搜索结果")
            
        except Exception as e:
            self.logger.error(f"保存结果失败: {e}")
    
    def _get_content_hash(self, result_data: Dict) -> str:
        """获取内容哈希值"""
        content = f"{result_data.get('title', '')}{result_data.get('url', '')}{result_data.get('snippet', '')}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取，实际可以使用更复杂的NLP技术
        words = []
        for word in text.lower().split():
            if len(word) > 2 and word.isalpha():
                words.append(word)
        
        # 去重并返回前N个关键词
        unique_words = list(set(words))
        return unique_words[:max_keywords]
    
    def search_results(self, query: str = "", source: str = "", category: str = "",
                      start_date: str = "", end_date: str = "", 
                      limit: int = 100) -> List[Dict]:
        """搜索结果"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 构建查询条件
            conditions = []
            params = []
            
            if query:
                conditions.append("(title LIKE ? OR snippet LIKE ?)")
                params.extend([f"%{query}%", f"%{query}%"])
            
            if source:
                conditions.append("source = ?")
                params.append(source)
            
            if category:
                conditions.append("category = ?")
                params.append(category)
            
            if start_date:
                conditions.append("timestamp >= ?")
                params.append(start_date)
            
            if end_date:
                conditions.append("timestamp <= ?")
                params.append(end_date)
            
            # 构建SQL查询
            sql = "SELECT * FROM search_results"
            if conditions:
                sql += " WHERE " + " AND ".join(conditions)
            sql += " ORDER BY relevance_score DESC, timestamp DESC"
            if limit:
                sql += " LIMIT ?"
                params.append(limit)
            
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            # 转换为字典列表
            columns = [desc[0] for desc in cursor.description]
            results = []
            for row in rows:
                result = dict(zip(columns, row))
                if result['keywords']:
                    result['keywords'] = json.loads(result['keywords'])
                results.append(result)
            
            conn.close()
            return results
            
        except Exception as e:
            self.logger.error(f"搜索结果失败: {e}")
            return []
    
    def export_results(self, output_file: str, format: str = "json", **kwargs):
        """导出结果"""
        try:
            # 获取搜索结果
            results = self.search_results(**kwargs)
            
            if format == "json":
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
            
            elif format == "csv":
                df = pd.DataFrame(results)
                df.to_csv(output_file, index=False, encoding='utf-8')
            
            elif format == "excel":
                df = pd.DataFrame(results)
                df.to_excel(output_file, index=False)
            
            elif format == "markdown":
                df = pd.DataFrame(results)
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(df.to_markdown(index=False))
            
            self.logger.info(f"结果已导出到: {output_file}")
            
        except Exception as e:
            self.logger.error(f"导出结果失败: {e}")
    
    def get_statistics(self, start_date: str = "", end_date: str = "") -> Dict:
        """获取统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 基础统计
            cursor.execute("SELECT COUNT(*) FROM search_results")
            total_results = cursor.fetchone()[0]
            
            # 按来源统计
            cursor.execute("SELECT source, COUNT(*) FROM search_results GROUP BY source")
            source_stats = dict(cursor.fetchall())
            
            # 按类别统计
            cursor.execute("SELECT category, COUNT(*) FROM search_results GROUP BY category")
            category_stats = dict(cursor.fetchall())
            
            # 按日期统计
            cursor.execute("SELECT DATE(timestamp) as date, COUNT(*) FROM search_results GROUP BY DATE(timestamp) ORDER BY date")
            date_stats = dict(cursor.fetchall())
            
            # 平均相关性得分
            cursor.execute("SELECT AVG(relevance_score) FROM search_results")
            avg_relevance = cursor.fetchone()[0] or 0.0
            
            conn.close()
            
            return {
                'total_results': total_results,
                'source_stats': source_stats,
                'category_stats': category_stats,
                'date_stats': date_stats,
                'avg_relevance_score': avg_relevance,
                'period': f"{start_date} to {end_date}" if start_date and end_date else "all time"
            }
            
        except Exception as e:
            self.logger.error(f"获取统计信息失败: {e}")
            return {}
    
    def cleanup_old_results(self, days: int = 30):
        """清理旧结果"""
        try:
            cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM search_results WHERE timestamp < ?", (cutoff_date,))
            deleted_count = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"清理了 {deleted_count} 个旧结果")
            
        except Exception as e:
            self.logger.error(f"清理旧结果失败: {e}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='搜索结果处理器')
    parser.add_argument('--data-dir', default='search_data', help='数据目录')
    parser.add_argument('--action', choices=['save', 'search', 'export', 'stats', 'cleanup'], 
                       default='search', help='操作类型')
    parser.add_argument('--input', help='输入文件路径')
    parser.add_argument('--output', help='输出文件路径')
    parser.add_argument('--query', help='搜索关键词')
    parser.add_argument('--source', help='搜索来源')
    parser.add_argument('--category', help='结果类别')
    parser.add_argument('--format', choices=['json', 'csv', 'excel', 'markdown'], 
                       default='json', help='导出格式')
    parser.add_argument('--limit', type=int, default=100, help='结果数量限制')
    parser.add_argument('--days', type=int, help='清理天数')
    
    args = parser.parse_args()
    
    # 创建处理器
    processor = ResultProcessor(args.data_dir)
    
    if args.action == 'save':
        # 从文件加载结果并保存
        if args.input:
            with open(args.input, 'r', encoding='utf-8') as f:
                results = json.load(f)
            processor.save_results(results, args.query or "unknown", args.category)
    
    elif args.action == 'search':
        # 搜索结果
        results = processor.search_results(
            query=args.query,
            source=args.source,
            category=args.category,
            limit=args.limit
        )
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    elif args.action == 'export':
        # 导出结果
        if args.output:
            processor.export_results(
                args.output,
                args.format,
                query=args.query,
                source=args.source,
                category=args.category,
                limit=args.limit
            )
    
    elif args.action == 'stats':
        # 获取统计信息
        stats = processor.get_statistics()
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    
    elif args.action == 'cleanup':
        # 清理旧结果
        if args.days:
            processor.cleanup_old_results(args.days)


if __name__ == '__main__':
    main()
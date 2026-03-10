# API接口文档

## 核心接口

### 1. 网页抓取接口

#### WebFetcher
```python
class WebFetcher:
    def fetch_url(self, url: str, timeout: int = 30) -> Optional[str]
    def parse_html(self, html: str, selectors: Optional[Dict] = None) -> Dict
    def extract_content(self, url: str, selectors: Optional[Dict] = None, timeout: int = 30) -> Optional[Dict]
    def scrape_multiple(self, urls: List[str], selectors: Optional[Dict] = None, delay: float = 1.0, output_file: Optional[str] = None) -> List[Dict]
```

#### 使用示例
```python
# 创建抓取器
fetcher = WebFetcher()

# 抓取单个网页
result = fetcher.extract_content("https://example.com")

# 批量抓取
urls = ["https://example1.com", "https://example2.com"]
results = fetcher.scrape_multiple(urls)

# 使用自定义选择器
selectors = {
    "title": "h1.title",
    "content": ".content",
    "date": ".date"
}
result = fetcher.extract_content("https://example.com", selectors)
```

### 2. 搜索接口

#### KeywordSearcher
```python
class KeywordSearcher:
    def search(self, query: str, engines: List[str] = None, count: int = 10, filter_results: bool = True) -> List[SearchResult]
    def save_results(self, results: List[SearchResult], output_file: str)
```

#### 使用示例
```python
# 创建搜索器
searcher = KeywordSearcher()

# 执行搜索
results = searcher.search("人工智能", engines=["google", "bing"], count=10)

# 保存结果
searcher.save_results(results, "search_results.json")
```

### 3. 定时任务接口

#### TaskScheduler
```python
class TaskScheduler:
    def add_task(self, task: Task)
    def remove_task(self, task_id: str)
    def start(self)
    def stop(self)
    def get_task_status(self, task_id: str) -> Optional[Dict]
    def list_tasks(self) -> List[Dict]
    def enable_task(self, task_id: str)
    def disable_task(self, task_id: str)
```

#### 使用示例
```python
# 创建调度器
scheduler = TaskScheduler()

# 创建任务
task = Task(
    id="news_monitor",
    name="新闻监控",
    command="python keyword_search.py '科技新闻'",
    schedule="daily",
    enabled=True
)

# 添加任务
scheduler.add_task(task)

# 启动调度器
scheduler.start()
```

### 4. 结果处理接口

#### ResultProcessor
```python
class ResultProcessor:
    def save_results(self, results: List[Dict], query: str, category: str = "")
    def search_results(self, query: str = "", source: str = "", category: str = "", start_date: str = "", end_date: str = "", limit: int = 100) -> List[Dict]
    def export_results(self, output_file: str, format: str = "json", **kwargs)
    def get_statistics(self, start_date: str = "", end_date: str = "") -> Dict
    def cleanup_old_results(self, days: int = 30)
```

#### 使用示例
```python
# 创建处理器
processor = ResultProcessor()

# 保存结果
processor.save_results(search_results, "人工智能搜索", "技术")

# 搜索结果
results = processor.search_results(query="人工智能", category="技术")

# 导出结果
processor.export_results("results.json", format="json", query="人工智能")

# 获取统计信息
stats = processor.get_statistics()
```

## 配置接口

### 1. 配置文件格式

#### 任务配置
```json
{
  "tasks": [
    {
      "id": "news_monitor",
      "name": "新闻监控",
      "command": "python keyword_search.py '科技新闻'",
      "schedule": "daily",
      "enabled": true,
      "max_retries": 3,
      "timeout": 300,
      "working_dir": "/path/to/working/directory",
      "env_vars": {
        "API_KEY": "your_api_key",
        "LOG_LEVEL": "INFO"
      }
    }
  ]
}
```

#### 网站配置
```json
{
  "websites": {
    "example": {
      "url": "https://example.com",
      "selectors": {
        "title": "h1.title",
        "content": ".content",
        "date": ".date"
      },
      "rate_limit": 2
    }
  }
}
```

### 2. 配置管理

#### 配置加载
```python
# 从文件加载配置
config = load_config("config.json")

# 更新配置
update_config("config.json", new_config)

# 验证配置
validate_config(config)
```

## 数据结构

### 1. 搜索结果结构
```python
@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source: str
    timestamp: str
    relevance_score: float = 0.0
    keywords: List[str] = None
    category: str = ""
```

### 2. 任务结构
```python
@dataclass
class Task:
    id: str
    name: str
    command: str
    schedule: str
    enabled: bool = True
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    run_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    max_retries: int = 3
    timeout: int = 300
    working_dir: Optional[str] = None
    env_vars: Optional[Dict] = None
```

### 3. 统计信息结构
```python
@dataclass
class Statistics:
    total_results: int
    source_stats: Dict[str, int]
    category_stats: Dict[str, int]
    date_stats: Dict[str, int]
    avg_relevance_score: float
    period: str
```

## 错误处理

### 1. 异常类型
```python
class SearchError(Exception):
    """搜索相关异常"""
    pass

class ScrapingError(Exception):
    """抓取相关异常"""
    pass

class SchedulingError(Exception):
    """调度相关异常"""
    pass

class ProcessingError(Exception):
    """处理相关异常"""
    pass
```

### 2. 错误处理示例
```python
try:
    results = searcher.search("关键词")
except SearchError as e:
    logger.error(f"搜索失败: {e}")
    # 重试逻辑
    results = searcher.search("关键词", retry=True)

try:
    processor.save_results(results, "查询")
except ProcessingError as e:
    logger.error(f"保存结果失败: {e}")
    # 降级处理
    save_to_file(results, "backup.json")
```

## 性能优化

### 1. 并发处理
```python
# 并行搜索
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(search_single, queries))
```

### 2. 缓存机制
```python
import functools

@functools.lru_cache(maxsize=100)
def cached_search(query):
    return searcher.search(query)
```

### 3. 批量处理
```python
# 批量处理URL列表
def batch_scrape(urls, batch_size=10):
    for i in range(0, len(urls), batch_size):
        batch = urls[i:i + batch_size]
        results = fetcher.scrape_multiple(batch)
        yield results
```

## 监控和日志

### 1. 日志配置
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('search.log'),
        logging.StreamHandler()
    ]
)
```

### 2. 性能监控
```python
import time

def monitor_performance(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logger.info(f"{func.__name__} 执行时间: {end_time - start_time:.2f}秒")
        return result
    return wrapper
```

## 扩展接口

### 1. 自定义搜索引擎
```python
class CustomSearchEngine:
    def search(self, query: str, count: int = 10) -> List[SearchResult]:
        # 实现自定义搜索逻辑
        pass

# 注册自定义引擎
searcher.engines['custom'] = CustomSearchEngine()
```

### 2. 自定义结果处理器
```python
class CustomResultProcessor:
    def process(self, results: List[Dict]) -> List[Dict]:
        # 实现自定义处理逻辑
        pass

# 使用自定义处理器
processor = CustomResultProcessor()
processed_results = processor.process(results)
```
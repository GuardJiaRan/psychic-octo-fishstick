# 常见问题解决

## 网络相关问题

### 1. 连接超时
**问题**: 网页抓取时出现连接超时错误

**解决方案**:
```python
# 增加超时时间
fetcher = WebFetcher()
result = fetcher.extract_content(url, timeout=60)  # 增加到60秒

# 使用重试机制
import time

def fetch_with_retry(url, max_retries=3, delay=5):
    for i in range(max_retries):
        try:
            return fetcher.extract_content(url)
        except Exception as e:
            if i < max_retries - 1:
                time.sleep(delay)
            else:
                raise e
```

### 2. HTTP 403/404错误
**问题**: 访问网站时被拒绝或页面不存在

**解决方案**:
```python
# 设置合理的User-Agent
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
session = requests.Session()
session.headers.update(headers)

# 检查URL有效性
def validate_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False
```

### 3. 反爬虫机制
**问题**: 网站阻止自动化访问

**解决方案**:
```python
# 使用代理
proxies = {
    'http': 'http://proxy.example.com:8080',
    'https': 'https://proxy.example.com:8080'
}
response = requests.get(url, proxies=proxies)

# 添加随机延迟
import random
time.sleep(random.uniform(1, 3))  # 随机延迟1-3秒

# 使用会话保持
session = requests.Session()
session.headers.update({
    'Cookie': 'session_id=example',
    'Referer': 'https://example.com'
})
```

## 搜索相关问题

### 1. 搜索结果为空
**问题**: 搜索时没有返回任何结果

**解决方案**:
```python
# 检查关键词
def validate_keywords(query):
    if len(query.strip()) < 2:
        return False, "关键词太短"
    return True, "关键词有效"

# 尝试不同的搜索引擎
def multi_engine_search(query):
    engines = ['google', 'bing', 'duckduckgo']
    all_results = []
    
    for engine in engines:
        try:
            results = searcher.search(query, engines=[engine])
            all_results.extend(results)
        except Exception as e:
            logger.error(f"{engine}搜索失败: {e}")
    
    return all_results
```

### 2. 搜索结果不相关
**问题**: 搜索结果与查询内容不匹配

**解决方案**:
```python
# 使用精确匹配
def precise_search(query):
    exact_query = f'"{query}"'  # 添加引号进行精确匹配
    return searcher.search(exact_query)

# 使用高级搜索语法
def advanced_search(query, site=None, filetype=None):
    advanced_query = query
    if site:
        advanced_query += f" site:{site}"
    if filetype:
        advanced_query += f" filetype:{filetype}"
    return searcher.search(advanced_query)
```

### 3. 搜索频率限制
**问题**: 搜索过于频繁被限制

**解决方案**:
```python
# 实现搜索频率控制
from datetime import datetime, timedelta

class SearchLimiter:
    def __init__(self, max_per_minute=10):
        self.max_per_minute = max_per_minute
        self.search_times = []
    
    def can_search(self):
        now = datetime.now()
        # 清理1分钟前的记录
        self.search_times = [t for t in self.search_times if now - t < timedelta(minutes=1)]
        
        if len(self.search_times) < self.max_per_minute:
            self.search_times.append(now)
            return True
        return False

# 使用限流器
limiter = SearchLimiter()
if limiter.can_search():
    results = searcher.search(query)
else:
    print("搜索频率过高，请稍后再试")
```

## 数据处理问题

### 1. 数据解析错误
**问题**: HTML解析失败或数据格式不正确

**解决方案**:
```python
# 使用多种解析器
def robust_parse(html):
    try:
        # 使用BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        return soup
    except Exception as e:
        try:
            # 使用lxml
            soup = BeautifulSoup(html, 'lxml')
            return soup
        except Exception as e2:
            # 使用html5lib
            soup = BeautifulSoup(html, 'html5lib')
            return soup

# 设置备选选择器
def extract_with_fallback(soup, selectors):
    for key, selector in selectors.items():
        element = soup.select_one(selector)
        if element:
            return element.get_text(strip=True)
    return None
```

### 2. 数据存储错误
**问题**: 数据库操作失败或文件写入错误

**解决方案**:
```python
# 数据库操作重试
def db_retry(operation, max_retries=3):
    for i in range(max_retries):
        try:
            return operation()
        except sqlite3.Error as e:
            if i < max_retries - 1:
                time.sleep(1)
            else:
                raise e

# 文件写入安全
def safe_write(filename, data):
    try:
        # 写入临时文件
        temp_file = filename + '.tmp'
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # 原子性重命名
        os.replace(temp_file, filename)
    except Exception as e:
        # 清理临时文件
        if os.path.exists(temp_file):
            os.remove(temp_file)
        raise e
```

### 3. 数据去重问题
**问题**: 重复数据导致结果不准确

**解决方案**:
```python
# 基于内容哈希去重
def deduplicate_by_content(results):
    seen_hashes = set()
    unique_results = []
    
    for result in results:
        content_hash = hashlib.md5(
            f"{result.get('title', '')}{result.get('url', '')}{result.get('snippet', '')}"
            .encode()
        ).hexdigest()
        
        if content_hash not in seen_hashes:
            seen_hashes.add(content_hash)
            unique_results.append(result)
    
    return unique_results

# 基于URL去重
def deduplicate_by_url(results):
    seen_urls = set()
    unique_results = []
    
    for result in results:
        url = result.get('url', '')
        if url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(result)
    
    return unique_results
```

## 定时任务问题

### 1. 任务执行失败
**问题**: 定时任务执行失败或异常

**解决方案**:
```python
# 任务执行包装器
def task_wrapper(task_func):
    def wrapper(*args, **kwargs):
        try:
            result = task_func(*args, **kwargs)
            logger.info(f"任务执行成功: {task_func.__name__}")
            return result
        except Exception as e:
            logger.error(f"任务执行失败: {task_func.__name__} - {e}")
            # 发送通知
            send_notification(f"任务失败: {task_func.__name__}", str(e))
            raise e
    return wrapper

# 使用包装器
@task_wrapper
def daily_search():
    results = searcher.search("每日新闻")
    processor.save_results(results, "每日新闻", "news")
```

### 2. 任务调度冲突
**问题**: 多个任务同时执行导致资源冲突

**解决方案**:
```python
# 任务锁机制
import threading

class TaskLock:
    def __init__(self):
        self.locks = {}
    
    def acquire(self, task_id):
        if task_id not in self.locks:
            self.locks[task_id] = threading.Lock()
        return self.locks[task_id].acquire(timeout=60)  # 60秒超时
    
    def release(self, task_id):
        if task_id in self.locks:
            self.locks[task_id].release()

# 使用任务锁
task_lock = TaskLock()

def safe_execute_task(task_id, task_func):
    if task_lock.acquire(task_id):
        try:
            return task_func()
        finally:
            task_lock.release(task_id)
    else:
        logger.error(f"任务 {task_id} 正在执行中，跳过")
```

### 3. 系统资源不足
**问题**: 任务执行时系统资源不足

**解决方案**:
```python
# 资源监控
import psutil

def check_system_resources():
    cpu_percent = psutil.cpu_percent()
    memory_percent = psutil.virtual_memory().percent
    
    if cpu_percent > 90 or memory_percent > 90:
        logger.warning("系统资源使用率过高")
        return False
    return True

# 资源限制的任务执行
def resource_limited_task(task_func):
    def wrapper(*args, **kwargs):
        if not check_system_resources():
            logger.error("系统资源不足，跳过任务执行")
            return None
        
        try:
            return task_func(*args, **kwargs)
        except MemoryError:
            logger.error("内存不足，任务执行失败")
            # 释放内存
            import gc
            gc.collect()
            raise
    return wrapper
```

## 性能优化问题

### 1. 搜索速度慢
**问题**: 搜索操作响应时间过长

**解决方案**:
```python
# 并行搜索
from concurrent.futures import ThreadPoolExecutor

def parallel_search(queries, max_workers=5):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(search_single, queries))
    return results

# 缓存搜索结果
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_search(query):
    return searcher.search(query)
```

### 2. 内存使用过高
**问题**: 处理大量数据时内存不足

**解决方案**:
```python
# 分批处理
def batch_process(items, batch_size=100):
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        process_batch(batch)
        # 清理内存
        del batch
        import gc
        gc.collect()

# 使用生成器
def lazy_process(items):
    for item in items:
        yield process_item(item)
```

### 3. 磁盘空间不足
**问题**: 数据存储导致磁盘空间不足

**解决方案**:
```python
# 磁盘空间监控
import shutil

def check_disk_space(path, min_space_gb=1):
    total, used, free = shutil.disk_usage(path)
    free_gb = free / (1024**3)
    
    if free_gb < min_space_gb:
        logger.warning(f"磁盘空间不足: {path} 剩余 {free_gb:.2f}GB")
        return False
    return True

# 自动清理旧数据
def auto_cleanup(data_dir, max_age_days=30):
    cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)
    
    for filename in os.listdir(data_dir):
        filepath = os.path.join(data_dir, filename)
        if os.path.getmtime(filepath) < cutoff_time:
            try:
                os.remove(filepath)
                logger.info(f"清理旧文件: {filename}")
            except Exception as e:
                logger.error(f"清理文件失败: {filename} - {e}")
```

## 配置和部署问题

### 1. 配置文件错误
**问题**: 配置文件格式错误或配置项缺失

**解决方案**:
```python
# 配置文件验证
import json
from jsonschema import validate, ValidationError

config_schema = {
    "type": "object",
    "properties": {
        "tasks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "command": {"type": "string"},
                    "schedule": {"type": "string"}
                },
                "required": ["id", "name", "command", "schedule"]
            }
        }
    }
}

def validate_config(config):
    try:
        validate(config, config_schema)
        return True
    except ValidationError as e:
        logger.error(f"配置验证失败: {e}")
        return False
```

### 2. 依赖库缺失
**问题**: 缺少必要的Python库

**解决方案**:
```python
# 依赖检查
def check_dependencies():
    required_packages = [
        'requests',
        'beautifulsoup4',
        'pandas',
        'schedule',
        'psutil'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"缺少依赖包: {', '.join(missing_packages)}")
        return False
    return True

# 自动安装依赖
def install_dependencies():
    import subprocess
    
    required_packages = [
        'requests',
        'beautifulsoup4',
        'pandas',
        'schedule',
        'psutil'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            logger.info(f"正在安装 {package}...")
            subprocess.check_call(['pip', 'install', package])
```

### 3. 日志文件过大
**问题**: 日志文件过大导致磁盘空间占用

**解决方案**:
```python
# 日志轮转
import logging
from logging.handlers import RotatingFileHandler

def setup_rotating_log(log_file, max_size=10*1024*1024, backup_count=5):
    handler = RotatingFileHandler(
        log_file,
        maxBytes=max_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    
    logger = logging.getLogger()
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

# 定期清理日志
def cleanup_logs(log_dir, max_age_days=7):
    import glob
    
    log_files = glob.glob(os.path.join(log_dir, "*.log"))
    cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)
    
    for log_file in log_files:
        if os.path.getmtime(log_file) < cutoff_time:
            try:
                os.remove(log_file)
                logger.info(f"清理日志文件: {log_file}")
            except Exception as e:
                logger.error(f"清理日志文件失败: {log_file} - {e}")
```
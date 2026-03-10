# 网页抓取最佳实践

## 基础配置

### 1. User-Agent 设置
```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}
```

### 2. 请求延迟
```python
import time
time.sleep(1)  # 请求间隔1秒
```

### 3. 错误处理
```python
try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
except requests.RequestException as e:
    print(f"请求失败: {e}")
```

## CSS 选择器

### 1. 基本选择器
```css
h1                    # 标题
.title                # 类选择器
#main-content         # ID选择器
div p                 # 后代选择器
div > p               # 子选择器
```

### 2. 属性选择器
```css
a[href]              # 有href属性的a标签
a[href^="https"]     # href以https开头
a[href$=".pdf"]      # href以.pdf结尾
a[href*="example"]   # href包含example
```

### 3. 伪类选择器
```css
li:first-child        # 第一个li
li:last-child         # 最后一个li
li:nth-child(2)       # 第二个li
li:nth-child(even)    # 偶数li
li:nth-child(odd)     # 奇数li
```

## 内容解析

### 1. 文本提取
```python
# 提取标题
title = soup.find('title').get_text(strip=True)

# 提取段落
paragraphs = [p.get_text(strip=True) for p in soup.find_all('p')]

# 提取链接
links = [a.get('href') for a in soup.find_all('a')]
```

### 2. 表格处理
```python
# 提取表格数据
table = soup.find('table')
rows = table.find_all('tr')

for row in rows:
    cells = row.find_all(['td', 'th'])
    row_data = [cell.get_text(strip=True) for cell in cells]
```

### 3. 图片处理
```python
# 提取图片
images = soup.find_all('img')
for img in images:
    src = img.get('src')
    alt = img.get('alt', '')
```

## 数据清洗

### 1. 文本清洗
```python
import re

def clean_text(text):
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text)
    # 移除特殊字符
    text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()\[\]{}"\'<>-]', '', text)
    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    return text.strip()
```

### 2. 数据格式化
```python
# 日期格式化
from datetime import datetime
date_str = "2023-03-09"
date_obj = datetime.strptime(date_str, "%Y-%m-%d")

# 数字格式化
import locale
locale.setlocale(locale.LC_ALL, 'zh_CN.UTF-8')
```

## 性能优化

### 1. 并发请求
```python
import concurrent.futures

def scrape_multiple(urls):
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(scrape_url, url) for url in urls]
        results = [future.result() for future in futures]
    return results
```

### 2. 请求限速
```python
import time
from ratelimit import limits, sleep_and_retry

@sleep_and_retry
@limits(calls=10, period=60)  # 每分钟10次请求
def limited_request(url):
    return requests.get(url)
```

### 3. 缓存机制
```python
import requests_cache

# 启用缓存
requests_cache.install_cache('cache', expire_after=3600)

# 执行请求
response = requests.get(url)
```

## 反爬虫应对

### 1. IP轮换
```python
proxies = {
    'http': 'http://proxy1.example.com:8080',
    'https': 'https://proxy2.example.com:8080'
}

response = requests.get(url, proxies=proxies)
```

### 2. Cookie管理
```python
session = requests.Session()
session.cookies.set('session_id', '12345')

response = session.get(url)
```

### 3. 验证码处理
```python
# 使用OCR处理验证码
from PIL import Image
import pytesseract

image = Image.open('captcha.png')
text = pytesseract.image_to_string(image)
```

## 合法合规

### 1. robots.txt检查
```python
def check_robots_txt(url):
    base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
    robots_url = f"{base_url}/robots.txt"
    
    response = requests.get(robots_url)
    if response.status_code == 200:
        return response.text
    return None
```

### 2. 请求频率控制
```python
# 遵守网站的请求频率限制
request_interval = 2  # 2秒间隔
time.sleep(request_interval)
```

### 3. 数据使用声明
```python
# 在抓取的数据中添加来源信息
data['source'] = url
data['scraped_at'] = datetime.now().isoformat()
data['user_agent'] = headers['User-Agent']
```

## 错误处理

### 1. 网络错误
```python
try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
except requests.exceptions.RequestException as e:
    logger.error(f"网络请求失败: {e}")
    return None
```

### 2. 解析错误
```python
try:
    soup = BeautifulSoup(html, 'html.parser')
except Exception as e:
    logger.error(f"HTML解析失败: {e}")
    return None
```

### 3. 数据验证
```python
def validate_data(data):
    required_fields = ['title', 'content']
    for field in required_fields:
        if field not in data or not data[field]:
            return False
    return True
```

## 调试技巧

### 1. 保存原始HTML
```python
with open('raw_page.html', 'w', encoding='utf-8') as f:
    f.write(response.text)
```

### 2. 选择器测试
```python
# 测试CSS选择器
elements = soup.select('.title')
print(f"找到 {len(elements)} 个元素")
```

### 3. 数据检查
```python
# 检查提取的数据
for item in data:
    print(f"标题: {item.get('title', 'N/A')}")
    print(f"长度: {len(item.get('content', ''))}")
    print("-" * 50)
```
---
name: auto-search
description: 自动化搜索技能，支持网页内容抓取、关键词搜索和定时任务执行。使用当需要：(1) 批量抓取网页内容并提取有用信息，(2) 执行关键词搜索并汇总结果，(3) 设置定时任务进行定期搜索和信息监控，(4) 管理搜索结果和历史数据。
---

# Auto Search

## Overview

自动化搜索技能提供强大的网页内容抓取、关键词搜索和定时任务功能，帮助用户高效获取网络信息并进行自动化监控。该技能集成了多种搜索和抓取工具，支持自定义搜索策略、结果分析和定时执行。

## Core Capabilities

### 1. Web Content Scraping
抓取网页内容并提取结构化信息，支持多种格式和网站类型。

**使用场景：**
- 收集新闻文章和博客内容
- 提取产品信息和价格数据
- 监控论坛和社交媒体讨论
- 获取学术论文和研究报告

**基本用法：**
```python
# 使用 web_fetch 抓取网页内容
web_fetch(url="https://example.com", extract_mode="markdown")
```

### 2. Keyword Search
执行关键词搜索并汇总结果，支持多平台搜索和结果过滤。

**使用场景：**
- 在多个搜索引擎中搜索特定关键词
- 监控品牌和竞争对手信息
- 收集行业趋势和热点话题
- 获取特定主题的权威信息

**基本用法：**
```python
# 使用 web_search 执行关键词搜索
web_search(query="人工智能最新进展", count=5)
```

### 3. Scheduled Tasks
设置和管理定时搜索任务，支持灵活的调度策略。

**使用场景：**
- 定期监控网站更新
- 自动收集每日新闻摘要
- 跟踪关键词变化趋势
- 批量处理搜索任务

**基本用法：**
```python
# 设置定时搜索任务
schedule_search(
    query="技术新闻",
    interval="daily",
    time="09:00",
    sources=["techcrunch", "github"]
)
```

## Workflow Decision Tree

### Step 1: 确定搜索需求
- **内容抓取**：确定目标网站和内容类型
- **关键词搜索**：定义搜索关键词和目标平台
- **定时任务**：设置执行频率和时间

### Step 2: 选择搜索策略
- **单次搜索**：使用 web_search 进行即时搜索
- **批量抓取**：使用 web_fetch 获取多个页面内容
- **定时监控**：使用 schedule_search 设置周期性任务

### Step 3: 执行搜索任务
- 调用相应的搜索函数
- 处理搜索结果
- 存储和整理数据

### Step 4: 结果分析和存储
- 提取关键信息
- 生成搜索报告
- 保存历史数据

## Advanced Features

### Search Result Management
- 结果去重和排序
- 相关性评分
- 自动分类和标签
- 历史数据查询

### Multi-Source Search
- 支持多个搜索引擎
- 自定义搜索权重
- 结果聚合和对比
- 来源可靠性评估

### Custom Extraction Rules
- 自定义内容提取规则
- 结构化数据输出
- 正则表达式匹配
- 智能内容过滤

## Resources

### scripts/
包含可执行的搜索和抓取脚本，支持各种自动化任务。

**主要脚本：**
- `web_scraper.py` - 网页内容抓取工具
- `keyword_search.py` - 关键词搜索引擎
- `scheduler.py` - 定时任务管理器
- `result_processor.py` - 搜索结果处理器

### references/
包含搜索策略、工具使用指南和技术参考文档。

**主要参考：**
- `search_strategies.md` - 搜索策略指南
- `extraction_rules.md` - 内容提取规则
- `api_documentation.md` - API接口文档
- `troubleshooting.md` - 常见问题解决

### assets/
包含搜索模板、配置文件和示例数据。

**主要资源：**
- `search_templates/` - 搜索任务模板
- `config/` - 配置文件
- `examples/` - 示例搜索结果

## Examples

### Example 1: 新闻内容监控
```python
# 监控科技新闻网站
web_search(
    query="人工智能,机器学习,区块链",
    sources=["techcrunch", "github", "medium"],
    count=10
)
```

### Example 2: 产品价格跟踪
```python
# 跟踪产品价格变化
web_fetch(
    url="https://example-store.com/products",
    extract_mode="markdown",
    save_results=True
)
```

### Example 3: 定时关键词监控
```python
# 设置每日关键词监控
schedule_search(
    query="行业动态",
    interval="daily",
    time="08:00",
    sources=["news", "blog", "forum"],
    save_history=True
)
```

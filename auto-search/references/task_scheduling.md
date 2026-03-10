# 定时任务配置指南

## Cron表达式

### 基本格式
Cron表达式由5个字段组成，用空格分隔：
```
分钟 小时 日 月 星期
```

### 字段说明
- **分钟**: 0-59
- **小时**: 0-23
- **日**: 1-31
- **月**: 1-12
- **星期**: 0-7 (0和7都表示周日)

### 常用表达式示例

#### 每分钟执行
```
* * * * *
```

#### 每小时执行
```
0 * * * *
```

#### 每天执行
```
0 0 * * *
```

#### 每天特定时间执行
```
0 9 * * *    # 每天9点
0 18 * * *   # 每天18点
```

#### 每周执行
```
0 9 * * 1    # 每周一9点
0 9 * * 0    # 每周日9点
```

#### 每月执行
```
0 9 1 * *    # 每月1号9点
```

#### 特定间隔执行
```
*/5 * * * *  # 每5分钟
*/15 * * * * # 每15分钟
0 */2 * * *  # 每2小时
```

## 任务管理

### 1. 创建任务
```bash
# 创建搜索任务
./scripts/schedule_task.py create --name "news_monitor" --command "./scripts/search_keywords.py 科技新闻" --schedule "0 9 * * *" --description "每日科技新闻搜索"

# 创建网页抓取任务
./scripts/schedule_task.py create --name "content_scrape" --command "./scripts/scrape_webpage.py https://example.com" --schedule "0 */6 * * *" --description "每6小时抓取一次内容"
```

### 2. 查看任务
```bash
# 列出所有任务
./scripts/schedule_task.py list

# 查看特定任务
./scripts/schedule_task.py list --name news_monitor
```

### 3. 启动调度器
```bash
# 启动调度器
./scripts/schedule_task.py start

# 停止调度器
./scripts/schedule_task.py stop
```

## 任务配置示例

### 1. 新闻监控任务
```json
{
  "name": "news_monitor",
  "command": "./scripts/search_keywords.py 科技新闻",
  "schedule": "0 9 * * *",
  "description": "每日科技新闻搜索",
  "retries": 3,
  "timeout": 300,
  "status": "active"
}
```

### 2. 网站监控任务
```json
{
  "name": "website_monitor",
  "command": "./scripts/scrape_webpage.py https://example.com --output monitor_data",
  "schedule": "*/30 * * * *",
  "description": "每30分钟监控网站内容",
  "retries": 2,
  "timeout": 60,
  "status": "active"
}
```

### 3. 数据备份任务
```json
{
  "name": "data_backup",
  "command": "./scripts/manage_results.py --backup --compress",
  "schedule": "0 2 * * *",
  "description": "每日凌晨2点备份数据",
  "retries": 5,
  "timeout": 600,
  "status": "active"
}
```

## 高级配置

### 1. 条件触发任务
```json
{
  "name": "conditional_task",
  "command": "./scripts/custom_check.py",
  "schedule": "*/10 * * * *",
  "description": "条件检查任务",
  "condition": "file_exists:/tmp/trigger.txt",
  "retries": 1,
  "timeout": 30,
  "status": "active"
}
```

### 2. 依赖任务
```json
{
  "name": "dependent_task",
  "command": "./scripts/final_processing.py",
  "schedule": "0 10 * * *",
  "description": "依赖其他处理的任务",
  "depends_on": ["data_collection", "data_validation"],
  "retries": 3,
  "timeout": 180,
  "status": "active"
}
```

### 3. 邮件通知任务
```json
{
  "name": "email_notification",
  "command": "./scripts/send_report.py --email admin@example.com",
  "schedule": "0 8 * * *",
  "description": "每日报告邮件通知",
  "retries": 2,
  "timeout": 120,
  "status": "active"
}
```

## 监控和调试

### 1. 日志查看
```bash
# 查看调度器日志
tail -f logs/scheduler.log

# 查看任务执行日志
tail -f logs/news_monitor_*.log
```

### 2. 任务状态检查
```bash
# 检查任务运行状态
./scripts/schedule_task.py list

# 检查任务执行历史
ls -la logs/ | grep task_name
```

### 3. 性能监控
```bash
# 监控任务执行时间
grep "执行时间" logs/scheduler.log

# 监控任务成功率
grep "成功" logs/scheduler.log | wc -l
grep "失败" logs/scheduler.log | wc -l
```

## 最佳实践

### 1. 任务设计原则
- **单一职责**: 每个任务只做一件事
- **幂等性**: 多次执行结果相同
- **错误处理**: 完善的异常处理机制
- **资源控制**: 合理设置超时和重试次数

### 2. 性能优化
- **请求间隔**: 避免过于频繁的请求
- **并发控制**: 合理设置并发数
- **内存管理**: 及时释放不需要的资源
- **数据压缩**: 对大文件进行压缩存储

### 3. 安全考虑
- **权限控制**: 限制任务执行权限
- **数据加密**: 敏感数据加密存储
- **访问日志**: 记录所有操作日志
- **定期清理**: 定期清理过期数据

### 4. 维护建议
- **定期检查**: 定期检查任务执行状态
- **日志清理**: 定期清理过期日志
- **配置备份**: 定期备份任务配置
- **版本控制**: 使用版本控制管理脚本

## 故障排除

### 1. 任务不执行
- 检查Cron表达式格式
- 确认调度器已启动
- 检查任务权限
- 查看错误日志

### 2. 任务执行失败
- 检查命令语法
- 确认依赖文件存在
- 检查网络连接
- 查看详细错误信息

### 3. 性能问题
- 检查系统资源使用
- 优化任务执行时间
- 调整并发设置
- 清理临时文件

## 常用任务模板

### 1. 数据收集模板
```json
{
  "name": "data_collection",
  "command": "./scripts/collect_data.py --source sources.json --output data/",
  "schedule": "0 */4 * * *",
  "description": "每4小时收集一次数据",
  "retries": 3,
  "timeout": 600,
  "status": "active"
}
```

### 2. 数据处理模板
```json
{
  "name": "data_processing",
  "command": "./scripts/process_data.py --input data/ --output processed/",
  "schedule": "0 1 * * *",
  "description": "每天凌晨1点处理数据",
  "retries": 2,
  "timeout": 1200,
  "status": "active"
}
```

### 3. 报告生成模板
```json
{
  "name": "report_generation",
  "command": "./scripts/generate_report.py --input processed/ --output reports/",
  "schedule": "0 8 * * *",
  "description": "每天早上8点生成报告",
  "retries": 1,
  "timeout": 300,
  "status": "active"
}
```
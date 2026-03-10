#!/usr/bin/env python3
"""
定时任务管理器
支持Cron表达式、任务队列和执行监控
"""

import json
import time
import logging
import threading
import schedule
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
import subprocess
import signal

@dataclass
class Task:
    """任务数据类"""
    id: str
    name: str
    command: str
    schedule: str  # Cron表达式
    enabled: bool = True
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    run_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    max_retries: int = 3
    timeout: int = 300  # 5分钟
    working_dir: Optional[str] = None
    env_vars: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)

class TaskScheduler:
    def __init__(self, config_file: Optional[str] = None, data_dir: str = "task_data"):
        self.config_file = config_file
        self.data_dir = data_dir
        self.tasks: Dict[str, Task] = {}
        self.running = False
        self.logger = self._setup_logger()
        
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
        # 加载配置
        self._load_config()
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志记录"""
        logger = logging.getLogger('task_scheduler')
        logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _load_config(self):
        """加载配置文件"""
        if self.config_file and os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    for task_data in config.get('tasks', []):
                        task = Task(**task_data)
                        self.tasks[task.id] = task
                self.logger.info(f"加载了 {len(self.tasks)} 个任务")
            except Exception as e:
                self.logger.error(f"加载配置失败: {e}")
    
    def _save_config(self):
        """保存配置文件"""
        config = {
            'tasks': [task.to_dict() for task in self.tasks.values()]
        }
        
        config_file = self.config_file or os.path.join(self.data_dir, 'tasks.json')
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    def _signal_handler(self, signum, frame):
        """处理信号"""
        self.logger.info("接收到停止信号，正在关闭调度器...")
        self.stop()
    
    def add_task(self, task: Task):
        """添加任务"""
        self.tasks[task.id] = task
        self._save_config()
        self._schedule_task(task)
        self.logger.info(f"添加任务: {task.name} ({task.id})")
    
    def remove_task(self, task_id: str):
        """删除任务"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            # 取消调度
            schedule.clear(task_id)
            del self.tasks[task_id]
            self._save_config()
            self.logger.info(f"删除任务: {task.name} ({task_id})")
    
    def _schedule_task(self, task: Task):
        """调度单个任务"""
        if not task.enabled:
            return
        
        try:
            # 解析Cron表达式并设置调度
            # 这里简化处理，实际应该使用完整的Cron解析器
            if task.schedule == "daily":
                schedule.every().day.at("09:00").do(self._run_task, task).tag(task.id)
            elif task.schedule == "hourly":
                schedule.every().hour.do(self._run_task, task).tag(task.id)
            elif task.schedule.startswith("every "):
                # 处理间隔任务，如 "every 30 minutes"
                interval = int(task.schedule.split()[1])
                if "minutes" in task.schedule:
                    schedule.every(interval).minutes.do(self._run_task, task).tag(task.id)
                elif "hours" in task.schedule:
                    schedule.every(interval).hours.do(self._run_task, task).tag(task.id)
            else:
                # 尝试直接使用Cron表达式
                schedule.every().day.at(task.schedule).do(self._run_task, task).tag(task.id)
            
            self.logger.info(f"调度任务: {task.name} ({task.id}) - {task.schedule}")
        except Exception as e:
            self.logger.error(f"调度任务失败: {task.name} - {e}")
    
    def _run_task(self, task: Task):
        """执行任务"""
        try:
            self.logger.info(f"开始执行任务: {task.name} ({task.id})")
            
            # 更新任务状态
            task.last_run = datetime.now().isoformat()
            task.run_count += 1
            
            # 准备环境变量
            env = os.environ.copy()
            if task.env_vars:
                env.update(task.env_vars)
            
            # 执行命令
            result = subprocess.run(
                task.command,
                shell=True,
                cwd=task.working_dir,
                env=env,
                timeout=task.timeout,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                task.success_count += 1
                self.logger.info(f"任务执行成功: {task.name}")
                if result.stdout:
                    self.logger.info(f"输出: {result.stdout}")
            else:
                task.failure_count += 1
                self.logger.error(f"任务执行失败: {task.name}")
                if result.stderr:
                    self.logger.error(f"错误: {result.stderr}")
            
            # 重试逻辑
            if task.failure_count > 0 and task.failure_count <= task.max_retries:
                self.logger.info(f"准备重试任务: {task.name} (重试次数: {task.failure_count})")
                time.sleep(60)  # 等待1分钟后重试
                self._run_task(task)
            
        except subprocess.TimeoutExpired:
            task.failure_count += 1
            self.logger.error(f"任务执行超时: {task.name}")
        except Exception as e:
            task.failure_count += 1
            self.logger.error(f"任务执行异常: {task.name} - {e}")
        
        # 保存状态
        self._save_config()
    
    def start(self):
        """启动调度器"""
        if self.running:
            return
        
        self.running = True
        self.logger.info("任务调度器已启动")
        
        # 调度所有任务
        for task in self.tasks.values():
            self._schedule_task(task)
        
        # 主循环
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        """停止调度器"""
        self.running = False
        schedule.clear()
        self.logger.info("任务调度器已停止")
    
    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """获取任务状态"""
        if task_id in self.tasks:
            return self.tasks[task_id].to_dict()
        return None
    
    def list_tasks(self) -> List[Dict]:
        """列出所有任务"""
        return [task.to_dict() for task in self.tasks.values()]
    
    def enable_task(self, task_id: str):
        """启用任务"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = True
            self._schedule_task(self.tasks[task_id])
            self._save_config()
            self.logger.info(f"启用任务: {self.tasks[task_id].name}")
    
    def disable_task(self, task_id: str):
        """禁用任务"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = False
            schedule.clear(task_id)
            self._save_config()
            self.logger.info(f"禁用任务: {self.tasks[task_id].name}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='定时任务管理器')
    parser.add_argument('--config', help='配置文件路径')
    parser.add_argument('--data-dir', default='task_data', help='数据目录')
    parser.add_argument('--action', choices=['start', 'stop', 'status', 'list'], 
                       default='start', help='操作类型')
    parser.add_argument('--task-id', help='任务ID')
    
    args = parser.parse_args()
    
    # 创建调度器
    scheduler = TaskScheduler(args.config, args.data_dir)
    
    if args.action == 'start':
        scheduler.start()
    elif args.action == 'stop':
        scheduler.stop()
    elif args.action == 'status':
        if args.task_id:
            status = scheduler.get_task_status(args.task_id)
            if status:
                print(json.dumps(status, ensure_ascii=False, indent=2))
            else:
                print(f"任务不存在: {args.task_id}")
        else:
            print("调度器运行中" if scheduler.running else "调度器已停止")
    elif args.action == 'list':
        tasks = scheduler.list_tasks()
        print(json.dumps(tasks, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
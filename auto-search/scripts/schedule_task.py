#!/usr/bin/env python3
"""
定时任务管理脚本
支持Cron表达式、任务队列和执行监控
"""

import argparse
import json
import os
import time
import subprocess
import schedule
import threading
from datetime import datetime, timedelta
import logging
from pathlib import Path

class TaskScheduler:
    def __init__(self, task_dir='tasks', log_dir='logs'):
        self.task_dir = Path(task_dir)
        self.log_dir = Path(log_dir)
        self.task_dir.mkdir(exist_ok=True)
        self.log_dir.mkdir(exist_ok=True)
        
        # 设置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_dir / 'scheduler.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        self.tasks = {}
        self.running = False
        self.scheduler_thread = None
    
    def load_tasks(self):
        """加载所有任务"""
        self.tasks = {}
        for task_file in self.task_dir.glob('*.json'):
            try:
                with open(task_file, 'r', encoding='utf-8') as f:
                    task_data = json.load(f)
                    self.tasks[task_data['name']] = task_data
            except Exception as e:
                self.logger.error(f"加载任务失败 {task_file}: {e}")
    
    def save_task(self, task_data):
        """保存任务"""
        task_file = self.task_dir / f"{task_data['name']}.json"
        with open(task_file, 'w', encoding='utf-8') as f:
            json.dump(task_data, f, ensure_ascii=False, indent=2)
        self.tasks[task_data['name']] = task_data
    
    def create_task(self, name, command, schedule_expr, description='', retries=3, timeout=300):
        """创建新任务"""
        task_data = {
            'name': name,
            'command': command,
            'schedule': schedule_expr,
            'description': description,
            'retries': retries,
            'timeout': timeout,
            'created_at': datetime.now().isoformat(),
            'last_run': None,
            'next_run': None,
            'status': 'created',
            'runs': 0,
            'successes': 0,
            'failures': 0
        }
        
        self.save_task(task_data)
        self.logger.info(f"任务已创建: {name}")
        return task_data
    
    def parse_cron(self, cron_expr):
        """解析Cron表达式"""
        try:
            parts = cron_expr.split()
            if len(parts) != 5:
                raise ValueError("无效的Cron表达式格式")
            
            minute, hour, day, month, weekday = parts
            
            # 创建调度任务
            if minute == '*':
                schedule.every().minute.do(self.run_task)
            elif hour == '*':
                schedule.every().hour.do(self.run_task)
            elif day == '*':
                schedule.every().day.at("00:00").do(self.run_task)
            else:
                # 简化的Cron解析
                if hour.isdigit() and minute.isdigit():
                    schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(self.run_task)
                else:
                    schedule.every().day.at("09:00").do(self.run_task)  # 默认时间
            
            return True
        except Exception as e:
            self.logger.error(f"Cron表达式解析失败: {e}")
            return False
    
    def run_task(self, task_name):
        """执行单个任务"""
        if task_name not in self.tasks:
            self.logger.error(f"任务不存在: {task_name}")
            return False
        
        task = self.tasks[task_name]
        self.logger.info(f"开始执行任务: {task_name}")
        
        # 更新任务状态
        task['status'] = 'running'
        task['last_run'] = datetime.now().isoformat()
        task['runs'] += 1
        self.save_task(task)
        
        try:
            # 执行命令
            result = subprocess.run(
                task['command'],
                shell=True,
                timeout=task['timeout'],
                capture_output=True,
                text=True
            )
            
            # 记录结果
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'exit_code': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'success': result.returncode == 0
            }
            
            # 保存执行日志
            log_file = self.log_dir / f"{task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(log_entry, f, ensure_ascii=False, indent=2)
            
            # 更新任务统计
            if result.returncode == 0:
                task['successes'] += 1
                task['status'] = 'success'
                self.logger.info(f"任务执行成功: {task_name}")
            else:
                task['failures'] += 1
                task['status'] = 'failed'
                self.logger.error(f"任务执行失败: {task_name}, 退出码: {result.returncode}")
            
        except subprocess.TimeoutExpired:
            task['failures'] += 1
            task['status'] = 'timeout'
            self.logger.error(f"任务执行超时: {task_name}")
        except Exception as e:
            task['failures'] += 1
            task['status'] = 'error'
            self.logger.error(f"任务执行出错: {task_name}, 错误: {e}")
        
        # 保存更新后的任务
        self.save_task(task)
        return task['status'] == 'success'
    
    def start_scheduler(self):
        """启动调度器"""
        if self.running:
            self.logger.warning("调度器已经在运行")
            return
        
        self.running = True
        self.load_tasks()
        
        # 为每个任务设置调度
        for task_name, task in self.tasks.items():
            if task['status'] == 'active':
                self.parse_cron(task['schedule'])
        
        # 启动调度线程
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        self.logger.info("调度器已启动")
    
    def stop_scheduler(self):
        """停止调度器"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
        schedule.clear()
        self.logger.info("调度器已停止")
    
    def _run_scheduler(self):
        """调度器运行循环"""
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def list_tasks(self):
        """列出所有任务"""
        print("任务列表:")
        print("-" * 80)
        for task_name, task in self.tasks.items():
            status = task.get('status', 'unknown')
            last_run = task.get('last_run', '从未运行')
            next_run = task.get('next_run', '未设置')
            
            print(f"任务名称: {task_name}")
            print(f"状态: {status}")
            print(f"命令: {task['command']}")
            print(f"调度: {task['schedule']}")
            print(f"最后运行: {last_run}")
            print(f"运行次数: {task['runs']}")
            print(f"成功次数: {task['successes']}")
            print(f"失败次数: {task['failures']}")
            print("-" * 80)
    
    def remove_task(self, task_name):
        """删除任务"""
        if task_name in self.tasks:
            del self.tasks[task_name]
            task_file = self.task_dir / f"{task_name}.json"
            if task_file.exists():
                task_file.unlink()
            self.logger.info(f"任务已删除: {task_name}")
            return True
        else:
            self.logger.error(f"任务不存在: {task_name}")
            return False

def main():
    parser = argparse.ArgumentParser(description='定时任务管理')
    parser.add_argument('action', choices=['create', 'list', 'remove', 'start', 'stop'], 
                       help='操作类型')
    parser.add_argument('--name', '-n', help='任务名称')
    parser.add_argument('--command', '-c', help='执行命令')
    parser.add_argument('--schedule', '-s', help='Cron表达式')
    parser.add_argument('--description', '-d', help='任务描述')
    parser.add_argument('--retries', '-r', type=int, default=3, help='重试次数')
    parser.add_argument('--timeout', '-t', type=int, default=300, help='超时时间(秒)')
    parser.add_argument('--task-dir', default='tasks', help='任务目录')
    parser.add_argument('--log-dir', default='logs', help='日志目录')
    
    args = parser.parse_args()
    
    scheduler = TaskScheduler(args.task_dir, args.log_dir)
    
    if args.action == 'create':
        if not all([args.name, args.command, args.schedule]):
            print("错误: 创建任务需要 --name, --command, --schedule 参数")
            return 1
        
        scheduler.create_task(
            args.name,
            args.command,
            args.schedule,
            args.description or '',
            args.retries,
            args.timeout
        )
    
    elif args.action == 'list':
        scheduler.list_tasks()
    
    elif args.action == 'remove':
        if not args.name:
            print("错误: 删除任务需要 --name 参数")
            return 1
        
        scheduler.remove_task(args.name)
    
    elif args.action == 'start':
        scheduler.start_scheduler()
        print("调度器已启动，按 Ctrl+C 停止")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            scheduler.stop_scheduler()
    
    elif args.action == 'stop':
        scheduler.stop_scheduler()
    
    return 0

if __name__ == '__main__':
    exit(main())
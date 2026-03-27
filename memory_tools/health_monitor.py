#!/usr/bin/env python3
"""
健康监控工具 - 每日自动检查向量化任务状态和系统健康
"""

import os
import json
import gzip
import psutil
from datetime import datetime, timedelta
import subprocess

class HealthMonitor:
    def __init__(self):
        self.workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.memory_dir = os.path.join(self.workspace_dir, "memory")
        self.vector_store = os.path.join(self.workspace_dir, "vector_store_v2.json.gz")
        self.log_file = os.path.join(self.workspace_dir, "vectorize_v2.log")
        self.report_dir = os.path.join(self.workspace_dir, "health_reports")
        
        # 创建报告目录
        os.makedirs(self.report_dir, exist_ok=True)
    
    def check_storage_usage(self):
        """检查存储使用情况"""
        print("💾 检查存储使用...")
        
        results = {}
        
        # 检查向量存储
        if os.path.exists(self.vector_store):
            size_bytes = os.path.getsize(self.vector_store)
            size_mb = size_bytes / (1024 * 1024)
            
            # 读取对话数量
            try:
                with gzip.open(self.vector_store, 'rt', encoding='utf-8') as f:
                    data = json.load(f)
                    # 检查不同的键名
                    if "dialogs" in data:
                        dialog_count = len(data.get("dialogs", []))
                    elif "conversations" in data:
                        dialog_count = len(data.get("conversations", []))
                    else:
                        dialog_count = 0
            except:
                dialog_count = 0
            
            results["vector_store"] = {
                "exists": True,
                "size_bytes": size_bytes,
                "size_mb": round(size_mb, 2),
                "dialog_count": dialog_count,
                "avg_size_per_dialog": round(size_bytes / max(dialog_count, 1), 2)
            }
        else:
            results["vector_store"] = {"exists": False}
        
        # 检查记忆目录
        if os.path.exists(self.memory_dir):
            total_size = 0
            file_count = 0
            
            for root, dirs, files in os.walk(self.memory_dir):
                for file in files:
                    if file.endswith('.md'):
                        file_path = os.path.join(root, file)
                        total_size += os.path.getsize(file_path)
                        file_count += 1
            
            results["memory_files"] = {
                "count": file_count,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "avg_size_per_file": round(total_size / max(file_count, 1), 2)
            }
        else:
            results["memory_files"] = {"exists": False}
        
        return results
    
    def check_log_status(self):
        """检查日志状态"""
        print("📝 检查日志状态...")
        
        results = {
            "log_exists": False,
            "last_run": None,
            "success_count": 0,
            "error_count": 0,
            "recent_errors": []
        }
        
        if os.path.exists(self.log_file):
            results["log_exists"] = True
            
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                if lines:
                    # 分析最后100行
                    recent_lines = lines[-100:]
                    
                    # 查找最后运行时间
                    for line in reversed(recent_lines):
                        if "开始向量化" in line or "Starting vectorization" in line:
                            # 提取时间戳
                            parts = line.split()
                            for part in parts:
                                if part.startswith("2026-"):
                                    results["last_run"] = part
                                    break
                            break
                    
                    # 统计成功和错误
                    for line in recent_lines:
                        if "成功" in line or "success" in line.lower():
                            results["success_count"] += 1
                        elif "错误" in line or "error" in line.lower() or "失败" in line:
                            results["error_count"] += 1
                            if len(results["recent_errors"]) < 5:
                                results["recent_errors"].append(line.strip())
            except Exception as e:
                results["log_error"] = str(e)
        
        return results
    
    def check_cron_status(self):
        """检查定时任务状态"""
        print("⏱️ 检查定时任务...")
        
        results = {
            "cron_installed": False,
            "vector_tasks": [],
            "last_execution": None
        }
        
        try:
            # 检查crontab
            cmd = ["crontab", "-l"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                results["cron_installed"] = True
                lines = result.stdout.strip().split('\n')
                
                # 查找向量化相关任务
                vector_tasks = []
                for line in lines:
                    if "vector" in line.lower() or "memory" in line.lower():
                        vector_tasks.append(line.strip())
                
                results["vector_tasks"] = vector_tasks
                
                # 尝试查找最后执行时间（通过日志）
                if os.path.exists(self.log_file):
                    try:
                        with open(self.log_file, 'r', encoding='utf-8') as f:
                            for line in reversed(f.readlines()):
                                if "开始向量化" in line:
                                    parts = line.split()
                                    for part in parts:
                                        if part.startswith("2026-"):
                                            results["last_execution"] = part
                                            break
                                    break
                    except:
                        pass
        except Exception as e:
            results["error"] = str(e)
        
        return results
    
    def check_system_resources(self):
        """检查系统资源"""
        print("🖥️ 检查系统资源...")
        
        results = {}
        
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 内存使用
            memory = psutil.virtual_memory()
            
            # 磁盘使用
            disk = psutil.disk_usage('/')
            
            # Ollama进程检查
            ollama_running = False
            for proc in psutil.process_iter(['name']):
                try:
                    if 'ollama' in proc.info['name'].lower():
                        ollama_running = True
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            results = {
                "cpu_percent": round(cpu_percent, 1),
                "memory_percent": round(memory.percent, 1),
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_percent": round(disk.percent, 1),
                "disk_free_gb": round(disk.free / (1024**3), 2),
                "ollama_running": ollama_running
            }
        except Exception as e:
            results["error"] = str(e)
        
        return results
    
    def run_search_test(self):
        """运行搜索测试"""
        print("🔎 运行搜索测试...")
        
        test_cases = [
            {"query": "向量库", "expected": True},
            {"query": "对话记录", "expected": True},
            {"query": "美利坚", "expected": True},
            {"query": "随机测试查询12345", "expected": False}  # 应该找不到
        ]
        
        results = []
        
        for test in test_cases:
            try:
                cmd = ["python3", "unified_search.py", test["query"], "--limit", "2"]
                result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.workspace_dir)
                
                success = result.returncode == 0
                has_results = "对话ID:" in result.stdout
                
                test_passed = (has_results == test["expected"])
                
                results.append({
                    "query": test["query"],
                    "success": success,
                    "has_results": has_results,
                    "expected": test["expected"],
                    "passed": test_passed,
                    "output_preview": result.stdout[:100] if result.stdout else ""
                })
            except Exception as e:
                results.append({
                    "query": test["query"],
                    "success": False,
                    "error": str(e),
                    "passed": False
                })
        
        return results
    
    def generate_health_score(self, all_results):
        """生成健康分数"""
        score = 100
        
        deductions = []
        
        # 存储检查
        storage = all_results["storage"]
        if not storage["vector_store"]["exists"]:
            score -= 30
            deductions.append("向量存储不存在")
        elif storage["vector_store"]["dialog_count"] < 100:
            score -= 10
            deductions.append(f"对话数量不足: {storage['vector_store']['dialog_count']}")
        
        # 日志检查
        logs = all_results["logs"]
        if not logs["log_exists"]:
            score -= 10
            deductions.append("日志文件不存在")
        elif logs["error_count"] > 0:
            score -= min(logs["error_count"] * 5, 20)
            deductions.append(f"发现{logs['error_count']}个错误")
        
        # 定时任务检查
        cron = all_results["cron"]
        if not cron["cron_installed"]:
            score -= 20
            deductions.append("定时任务未安装")
        elif len(cron["vector_tasks"]) == 0:
            score -= 15
            deductions.append("无向量化定时任务")
        
        # 系统资源检查
        system = all_results["system"]
        if system.get("cpu_percent", 0) > 80:
            score -= 5
            deductions.append(f"CPU使用率高: {system['cpu_percent']}%")
        if system.get("memory_percent", 0) > 85:
            score -= 5
            deductions.append(f"内存使用率高: {system['memory_percent']}%")
        if not system.get("ollama_running", False):
            score -= 25
            deductions.append("Ollama服务未运行")
        
        # 搜索测试检查
        tests = all_results["search_tests"]
        failed_tests = [t for t in tests if not t["passed"]]
        if failed_tests:
            score -= len(failed_tests) * 10
            deductions.append(f"{len(failed_tests)}个搜索测试失败")
        
        # 确保分数在0-100之间
        score = max(0, min(100, score))
        
        # 确定健康等级
        if score >= 90:
            health_level = "EXCELLENT"
            emoji = "💚"
        elif score >= 70:
            health_level = "GOOD"
            emoji = "💛"
        elif score >= 50:
            health_level = "FAIR"
            emoji = "🧡"
        else:
            health_level = "POOR"
            emoji = "❤️"
        
        return {
            "score": score,
            "level": health_level,
            "emoji": emoji,
            "deductions": deductions,
            "max_possible": 100
        }
    
    def run_full_check(self):
        """运行完整健康检查"""
        print("=" * 60)
        print("🏥 记忆系统健康检查")
        print("=" * 60)
        
        timestamp = datetime.now()
        
        # 运行所有检查
        print("\n运行检查中...")
        storage_results = self.check_storage_usage()
        log_results = self.check_log_status()
        cron_results = self.check_cron_status()
        system_results = self.check_system_resources()
        test_results = self.run_search_test()
        
        # 汇总结果
        all_results = {
            "timestamp": timestamp.isoformat(),
            "storage": storage_results,
            "logs": log_results,
            "cron": cron_results,
            "system": system_results,
            "search_tests": test_results
        }
        
        # 生成健康分数
        health_score = self.generate_health_score(all_results)
        all_results["health_score"] = health_score
        
        # 打印摘要
        print("\n📊 健康检查摘要:")
        print(f"  总体健康: {health_score['emoji']} {health_score['level']} ({health_score['score']}/100)")
        
        print(f"\n💾 存储状态:")
        if storage_results.get("vector_store", {}).get("exists"):
            vs = storage_results["vector_store"]
            print(f"  • 向量存储: {vs['dialog_count']}对话, {vs['size_mb']}MB")
        else:
            print(f"  • 向量存储: ❌ 不存在")
        
        if storage_results.get("memory_files", {}).get("count", 0) > 0:
            mf = storage_results["memory_files"]
            print(f"  • 记忆文件: {mf['count']}文件, {mf['total_size_mb']}MB")
        
        print(f"\n📝 日志状态:")
        if log_results["log_exists"]:
            print(f"  • 最后运行: {log_results['last_run'] or '未知'}")
            print(f"  • 成功/错误: {log_results['success_count']}/{log_results['error_count']}")
        else:
            print(f"  • 日志文件: ❌ 不存在")
        
        print(f"\n⏱️ 定时任务:")
        if cron_results["cron_installed"]:
            print(f"  • 已安装: ✅")
            print(f"  • 向量任务: {len(cron_results['vector_tasks'])}个")
            if cron_results["last_execution"]:
                print(f"  • 最后执行: {cron_results['last_execution']}")
        else:
            print(f"  • 定时任务: ❌ 未安装")
        
        print(f"\n🖥️ 系统资源:")
        if "error" not in system_results:
            print(f"  • CPU: {system_results.get('cpu_percent', 'N/A')}%")
            print(f"  • 内存: {system_results.get('memory_percent', 'N/A')}% ({system_results.get('memory_available_gb', 'N/A')}GB可用)")
            print(f"  • 磁盘: {system_results.get('disk_percent', 'N/A')}% ({system_results.get('disk_free_gb', 'N/A')}GB可用)")
            print(f"  • Ollama: {'✅ 运行中' if system_results.get('ollama_running') else '❌ 未运行'}")
        
        print(f"\n🔎 搜索测试:")
        passed_tests = len([t for t in test_results if t["passed"]])
        total_tests = len(test_results)
        print(f"  • 通过率: {passed_tests}/{total_tests}")
        
        if health_score["deductions"]:
            print(f"\n⚠️ 扣分项:")
            for deduction in health_score["deductions"]:
                print(f"  • {deduction}")
        
        print("\n" + "=" * 60)
        
        # 保存报告
        report_file = os.path.join(
            self.report_dir, 
            f"health_report_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(all_results, f, ensure_ascii=False, indent=2)
        
        print(f"📄 详细报告已保存: {report_file}")
        
        # 生成简明日志
        log_entry = f"{timestamp.isoformat()} | 健康检查 | 分数: {health_score['score']} | 等级: {health_score['level']} | 对话: {storage_results.get('vector_store', {}).get('dialog_count', 0)}\n"
        
        health_log = os.path.join(self.report_dir, "health_history.log")
        with open(health_log, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        return all_results

def main():
    """主函数"""
    monitor = HealthMonitor()
    results = monitor.run_full_check()
    
    # 返回退出码（用于脚本）
    if results["health_score"]["score"] >= 70:
        return 0  # 健康
    elif results["health_score"]["score"] >= 50:
        return 1  # 警告
    else:
        return 2  # 不健康

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
#!/usr/bin/env python3
"""
系统验证工具 - 验证新向量库系统的完整性
"""

import json
import gzip
import os
from datetime import datetime
import subprocess

class SystemValidator:
    def __init__(self):
        self.workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.memory_dir = os.path.join(self.workspace_dir, "memory")
        self.vector_store_v2 = os.path.join(self.workspace_dir, "vector_store_v2.json.gz")
        self.vector_store_v1 = os.path.join(self.workspace_dir, "vector_store.json")
        
    def validate_vector_stores(self):
        """验证向量存储完整性"""
        print("🔍 验证向量存储完整性...")
        
        results = {
            "v2_store": {"exists": False, "size": 0, "dialog_count": 0},
            "v1_store": {"exists": False, "size": 0, "dialog_count": 0},
            "total_dialogs": 0
        }
        
        # 检查V2存储
        if os.path.exists(self.vector_store_v2):
            results["v2_store"]["exists"] = True
            results["v2_store"]["size"] = os.path.getsize(self.vector_store_v2)
            
            try:
                with gzip.open(self.vector_store_v2, 'rt', encoding='utf-8') as f:
                    data = json.load(f)
                    # 检查不同的键名
                    if "dialogs" in data:
                        results["v2_store"]["dialog_count"] = len(data.get("dialogs", []))
                    elif "conversations" in data:
                        results["v2_store"]["dialog_count"] = len(data.get("conversations", []))
                    else:
                        # 尝试计算顶层对象的数量
                        results["v2_store"]["dialog_count"] = len(data)
            except Exception as e:
                print(f"  读取V2存储失败: {e}")
        
        # 检查V1存储
        if os.path.exists(self.vector_store_v1):
            results["v1_store"]["exists"] = True
            results["v1_store"]["size"] = os.path.getsize(self.vector_store_v1)
            
            try:
                with open(self.vector_store_v1, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results["v1_store"]["dialog_count"] = len(data.get("dialogs", []))
            except Exception as e:
                print(f"  读取V1存储失败: {e}")
        
        results["total_dialogs"] = (
            results["v2_store"]["dialog_count"] + 
            results["v1_store"]["dialog_count"]
        )
        
        return results
    
    def validate_memory_files(self):
        """验证记忆文件完整性"""
        print("📁 验证记忆文件完整性...")
        
        memory_files = []
        if os.path.exists(self.memory_dir):
            for file in os.listdir(self.memory_dir):
                if file.endswith('.md'):
                    file_path = os.path.join(self.memory_dir, file)
                    size = os.path.getsize(file_path)
                    memory_files.append({
                        "name": file,
                        "size": size,
                        "path": file_path
                    })
        
        return {
            "count": len(memory_files),
            "files": memory_files,
            "total_size": sum(f["size"] for f in memory_files)
        }
    
    def test_unified_search(self):
        """测试统一搜索功能"""
        print("🔎 测试统一搜索功能...")
        
        test_queries = [
            "美利坚能挺过300年吗",
            "向量库",
            "对话记录",
            "图片处理"
        ]
        
        results = []
        for query in test_queries:
            try:
                # 调用unified_search.py进行测试
                cmd = ["python3", "unified_search.py", query, "--limit", "3"]
                result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.workspace_dir)
                
                if result.returncode == 0:
                    # 解析结果
                    lines = result.stdout.strip().split('\n')
                    match_count = len([l for l in lines if "相似度" in l])
                    results.append({
                        "query": query,
                        "success": True,
                        "matches": match_count,
                        "output_preview": lines[:5] if lines else []
                    })
                else:
                    results.append({
                        "query": query,
                        "success": False,
                        "error": result.stderr[:100]
                    })
            except Exception as e:
                results.append({
                    "query": query,
                    "success": False,
                    "error": str(e)
                })
        
        return results
    
    def check_time_coverage(self):
        """检查时间覆盖范围"""
        print("⏰ 检查时间覆盖范围...")
        
        # 从记忆文件中提取日期
        dates = []
        if os.path.exists(self.memory_dir):
            for file in os.listdir(self.memory_dir):
                if file.startswith('2026-') and file.endswith('.md'):
                    try:
                        date_str = file.replace('.md', '')
                        dates.append(datetime.strptime(date_str, "%Y-%m-%d"))
                    except:
                        pass
        
        if dates:
            min_date = min(dates)
            max_date = max(dates)
            date_range = (max_date - min_date).days + 1
            
            return {
                "start_date": min_date.strftime("%Y-%m-%d"),
                "end_date": max_date.strftime("%Y-%m-%d"),
                "days_covered": date_range,
                "date_count": len(dates)
            }
        else:
            return {
                "start_date": "未知",
                "end_date": "未知", 
                "days_covered": 0,
                "date_count": 0
            }
    
    def validate_cron_tasks(self):
        """验证定时任务"""
        print("⏱️ 验证定时任务...")
        
        try:
            # 检查crontab
            result = subprocess.run(
                ["crontab", "-l"], 
                capture_output=True, 
                text=True
            )
            
            cron_lines = []
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                cron_lines = [l for l in lines if "vector" in l.lower() or "memory" in l.lower()]
            
            return {
                "has_crontab": result.returncode == 0,
                "vector_cron_count": len(cron_lines),
                "cron_lines": cron_lines
            }
        except Exception as e:
            return {
                "has_crontab": False,
                "vector_cron_count": 0,
                "error": str(e)
            }
    
    def run_full_validation(self):
        """运行完整验证"""
        print("=" * 60)
        print("🧠 记忆系统完整性验证")
        print("=" * 60)
        
        validation_results = {
            "timestamp": datetime.now().isoformat(),
            "vector_stores": self.validate_vector_stores(),
            "memory_files": self.validate_memory_files(),
            "search_tests": self.test_unified_search(),
            "time_coverage": self.check_time_coverage(),
            "cron_tasks": self.validate_cron_tasks(),
            "overall_status": "PENDING"
        }
        
        # 计算总体状态
        issues = []
        
        # 检查向量存储
        if not validation_results["vector_stores"]["v2_store"]["exists"]:
            issues.append("V2向量存储不存在")
        elif validation_results["vector_stores"]["v2_store"]["dialog_count"] == 0:
            issues.append("V2向量存储为空")
        
        if validation_results["vector_stores"]["total_dialogs"] < 300:
            issues.append(f"对话总数不足: {validation_results['vector_stores']['total_dialogs']}/319")
        
        # 检查搜索功能
        failed_searches = [r for r in validation_results["search_tests"] if not r["success"]]
        if failed_searches:
            issues.append(f"{len(failed_searches)}个搜索测试失败")
        
        # 检查时间覆盖
        if validation_results["time_coverage"]["days_covered"] < 10:
            issues.append(f"时间覆盖不足: {validation_results['time_coverage']['days_covered']}天")
        
        # 确定状态
        if not issues:
            validation_results["overall_status"] = "HEALTHY"
            status_emoji = "✅"
        elif len(issues) <= 2:
            validation_results["overall_status"] = "WARNING"
            status_emoji = "⚠️"
        else:
            validation_results["overall_status"] = "CRITICAL"
            status_emoji = "❌"
        
        validation_results["issues"] = issues
        
        # 打印摘要
        print("\n📊 验证结果摘要:")
        print(f"  总体状态: {status_emoji} {validation_results['overall_status']}")
        print(f"  向量存储: V2({validation_results['vector_stores']['v2_store']['dialog_count']}) + V1({validation_results['vector_stores']['v1_store']['dialog_count']}) = {validation_results['vector_stores']['total_dialogs']}个对话")
        print(f"  记忆文件: {validation_results['memory_files']['count']}个文件, {validation_results['memory_files']['total_size']/1024:.1f}KB")
        print(f"  时间覆盖: {validation_results['time_coverage']['start_date']} 至 {validation_results['time_coverage']['end_date']} ({validation_results['time_coverage']['days_covered']}天)")
        print(f"  搜索测试: {len([r for r in validation_results['search_tests'] if r['success']])}/{len(validation_results['search_tests'])} 成功")
        print(f"  定时任务: {validation_results['cron_tasks']['vector_cron_count']}个相关任务")
        
        if issues:
            print(f"\n⚠️ 发现的问题:")
            for issue in issues:
                print(f"  • {issue}")
        
        print("\n" + "=" * 60)
        
        # 保存验证结果
        report_file = os.path.join(self.workspace_dir, "validation_report.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(validation_results, f, ensure_ascii=False, indent=2)
        
        print(f"📄 详细报告已保存: {report_file}")
        
        return validation_results

if __name__ == "__main__":
    validator = SystemValidator()
    results = validator.run_full_validation()
#!/usr/bin/env python3
"""
定期评估工具 - 定期评估记忆系统效果并生成改进建议
"""

import os
import json
import csv
from datetime import datetime, timedelta
import subprocess
from collections import defaultdict

class PeriodicEvaluator:
    def __init__(self):
        self.workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.evaluation_dir = os.path.join(self.workspace_dir, "evaluations")
        self.health_reports_dir = os.path.join(self.workspace_dir, "health_reports")
        
        # 创建目录
        os.makedirs(self.evaluation_dir, exist_ok=True)
        os.makedirs(self.health_reports_dir, exist_ok=True)
        
        # 评估指标文件
        self.metrics_file = os.path.join(self.evaluation_dir, "metrics_history.csv")
        self.improvements_file = os.path.join(self.evaluation_dir, "improvement_suggestions.json")
        
    def load_historical_data(self, days=30):
        """加载历史数据"""
        print("📊 加载历史数据...")
        
        data = {
            "health_scores": [],
            "dialog_counts": [],
            "search_performance": [],
            "dates": []
        }
        
        # 检查健康报告目录
        if os.path.exists(self.health_reports_dir):
            report_files = []
            for file in os.listdir(self.health_reports_dir):
                if file.startswith("health_report_") and file.endswith(".json"):
                    report_files.append(file)
            
            # 按时间排序
            report_files.sort(reverse=True)
            
            # 加载最近days天的数据
            for file in report_files[:min(len(report_files), days)]:
                try:
                    file_path = os.path.join(self.health_reports_dir, file)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        report = json.load(f)
                    
                    # 提取时间戳
                    timestamp = report.get("timestamp", "")
                    if timestamp:
                        date_str = timestamp.split("T")[0]
                        
                        # 提取健康分数
                        health_score = report.get("health_score", {}).get("score", 0)
                        
                        # 提取对话数量
                        dialog_count = report.get("storage", {}).get("vector_store", {}).get("dialog_count", 0)
                        
                        # 提取搜索性能
                        search_tests = report.get("search_tests", [])
                        search_success = len([t for t in search_tests if t.get("passed", False)])
                        search_total = len(search_tests)
                        search_rate = search_success / max(search_total, 1)
                        
                        data["dates"].append(date_str)
                        data["health_scores"].append(health_score)
                        data["dialog_counts"].append(dialog_count)
                        data["search_performance"].append(search_rate * 100)
                        
                except Exception as e:
                    print(f"  加载报告 {file} 失败: {e}")
        
        return data
    
    def calculate_trends(self, data):
        """计算趋势"""
        print("📈 计算趋势...")
        
        trends = {}
        
        if len(data["health_scores"]) >= 2:
            # 健康分数趋势
            recent_scores = data["health_scores"][:7]  # 最近7天
            if len(recent_scores) >= 2:
                avg_recent = sum(recent_scores) / len(recent_scores)
                avg_older = sum(data["health_scores"][7:14]) / max(len(data["health_scores"][7:14]), 1)
                
                if avg_recent > avg_older * 1.05:
                    trends["health"] = "improving"
                elif avg_recent < avg_older * 0.95:
                    trends["health"] = "declining"
                else:
                    trends["health"] = "stable"
            else:
                trends["health"] = "insufficient_data"
        
        if len(data["dialog_counts"]) >= 2:
            # 对话数量趋势
            recent_counts = data["dialog_counts"][:7]
            if len(recent_counts) >= 2:
                growth = recent_counts[0] - recent_counts[-1]
                if growth > 10:
                    trends["growth"] = "rapid"
                elif growth > 0:
                    trends["growth"] = "slow"
                elif growth == 0:
                    trends["growth"] = "stagnant"
                else:
                    trends["growth"] = "declining"
            else:
                trends["growth"] = "insufficient_data"
        
        if len(data["search_performance"]) >= 2:
            # 搜索性能趋势
            recent_perf = data["search_performance"][:7]
            if len(recent_perf) >= 2:
                avg_perf = sum(recent_perf) / len(recent_perf)
                if avg_perf >= 90:
                    trends["search"] = "excellent"
                elif avg_perf >= 70:
                    trends["search"] = "good"
                elif avg_perf >= 50:
                    trends["search"] = "fair"
                else:
                    trends["search"] = "poor"
            else:
                trends["search"] = "insufficient_data"
        
        return trends
    
    def analyze_improvement_areas(self, data, trends):
        """分析改进领域"""
        print("🔍 分析改进领域...")
        
        improvements = []
        
        # 基于健康分数
        if data.get("health_scores"):
            avg_health = sum(data["health_scores"]) / len(data["health_scores"])
            
            if avg_health < 70:
                improvements.append({
                    "area": "系统健康",
                    "priority": "high",
                    "issue": f"平均健康分数较低 ({avg_health:.1f}/100)",
                    "suggestion": "检查定时任务、Ollama服务和存储完整性",
                    "action": "运行 system_validator.py 进行详细诊断"
                })
        
        # 基于搜索性能
        if data.get("search_performance"):
            avg_search = sum(data["search_performance"]) / len(data["search_performance"])
            
            if avg_search < 80:
                improvements.append({
                    "area": "搜索性能",
                    "priority": "medium",
                    "issue": f"搜索成功率较低 ({avg_search:.1f}%)",
                    "suggestion": "优化搜索算法或重新向量化部分对话",
                    "action": "运行 search_optimization.py 进行优化"
                })
        
        # 基于增长趋势
        if trends.get("growth") == "stagnant":
            improvements.append({
                "area": "数据增长",
                "priority": "medium",
                "issue": "对话数量增长停滞",
                "suggestion": "检查向量化定时任务是否正常运行",
                "action": "验证 cron 任务和日志文件"
            })
        
        # 基于趋势分析
        if trends.get("health") == "declining":
            improvements.append({
                "area": "系统趋势",
                "priority": "high",
                "issue": "系统健康分数呈下降趋势",
                "suggestion": "立即进行系统诊断和修复",
                "action": "运行完整的健康检查和修复流程"
            })
        
        # 如果没有发现问题，添加积极反馈
        if not improvements:
            improvements.append({
                "area": "整体状态",
                "priority": "low",
                "issue": "系统运行良好",
                "suggestion": "继续保持当前维护策略",
                "action": "定期监控，预防性维护"
            })
        
        return improvements
    
    def generate_metrics_report(self, data, trends, improvements):
        """生成指标报告"""
        print("📋 生成指标报告...")
        
        timestamp = datetime.now()
        report_id = timestamp.strftime("%Y%m%d_%H%M%S")
        
        report = {
            "evaluation_id": report_id,
            "timestamp": timestamp.isoformat(),
            "period_days": len(data["dates"]),
            "summary": {
                "avg_health_score": sum(data["health_scores"]) / max(len(data["health_scores"]), 1) if data["health_scores"] else 0,
                "total_dialogs": data["dialog_counts"][0] if data["dialog_counts"] else 0,
                "avg_search_performance": sum(data["search_performance"]) / max(len(data["search_performance"]), 1) if data["search_performance"] else 0
            },
            "trends": trends,
            "improvements": improvements,
            "raw_data": {
                "dates": data["dates"],
                "health_scores": data["health_scores"],
                "dialog_counts": data["dialog_counts"],
                "search_performance": data["search_performance"]
            }
        }
        
        # 保存详细报告
        report_file = os.path.join(self.evaluation_dir, f"evaluation_report_{report_id}.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        # 更新指标历史CSV
        self.update_metrics_csv(report)
        
        # 保存改进建议
        self.update_improvements_json(improvements, report_id)
        
        return report, report_file
    
    def update_metrics_csv(self, report):
        """更新指标历史CSV"""
        file_exists = os.path.exists(self.metrics_file)
        
        with open(self.metrics_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # 写入表头
            if not file_exists:
                writer.writerow([
                    "timestamp", "evaluation_id", "avg_health_score",
                    "total_dialogs", "avg_search_performance",
                    "health_trend", "growth_trend", "search_trend",
                    "improvement_count"
                ])
            
            # 写入数据
            writer.writerow([
                report["timestamp"],
                report["evaluation_id"],
                round(report["summary"]["avg_health_score"], 2),
                report["summary"]["total_dialogs"],
                round(report["summary"]["avg_search_performance"], 2),
                report["trends"].get("health", "unknown"),
                report["trends"].get("growth", "unknown"),
                report["trends"].get("search", "unknown"),
                len(report["improvements"])
            ])
    
    def update_improvements_json(self, improvements, report_id):
        """更新改进建议JSON"""
        all_improvements = []
        
        # 加载现有建议
        if os.path.exists(self.improvements_file):
            try:
                with open(self.improvements_file, 'r', encoding='utf-8') as f:
                    all_improvements = json.load(f)
            except:
                all_improvements = []
        
        # 添加时间戳和报告ID
        for imp in improvements:
            imp["evaluation_id"] = report_id
            imp["timestamp"] = datetime.now().isoformat()
            imp["status"] = "pending"  # pending, in_progress, completed, rejected
        
        # 添加新建议
        all_improvements.extend(improvements)
        
        # 只保留最近100条
        if len(all_improvements) > 100:
            all_improvements = all_improvements[-100:]
        
        # 保存
        with open(self.improvements_file, 'w', encoding='utf-8') as f:
            json.dump(all_improvements, f, ensure_ascii=False, indent=2)
    
    def generate_executive_summary(self, report, report_file):
        """生成执行摘要"""
        print("\n" + "=" * 60)
        print("📈 定期评估执行摘要")
        print("=" * 60)
        
        summary = report["summary"]
        trends = report["trends"]
        improvements = report["improvements"]
        
        print(f"评估时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"数据周期: {report['period_days']}天")
        print(f"评估ID: {report['evaluation_id']}")
        
        print(f"\n📊 关键指标:")
        print(f"  • 平均健康分数: {summary['avg_health_score']:.1f}/100")
        print(f"  • 对话总数: {summary['total_dialogs']}")
        print(f"  • 平均搜索成功率: {summary['avg_search_performance']:.1f}%")
        
        print(f"\n📈 趋势分析:")
        print(f"  • 系统健康: {trends.get('health', '未知').upper()}")
        print(f"  • 数据增长: {trends.get('growth', '未知').upper()}")
        print(f"  • 搜索性能: {trends.get('search', '未知').upper()}")
        
        print(f"\n🔧 改进建议 ({len(improvements)}个):")
        
        # 按优先级分组
        high_priority = [i for i in improvements if i["priority"] == "high"]
        medium_priority = [i for i in improvements if i["priority"] == "medium"]
        low_priority = [i for i in improvements if i["priority"] == "low"]
        
        if high_priority:
            print(f"\n  🔴 高优先级:")
            for imp in high_priority:
                print(f"    • {imp['area']}: {imp['issue']}")
                print(f"      建议: {imp['suggestion']}")
        
        if medium_priority:
            print(f"\n  🟡 中优先级:")
            for imp in medium_priority:
                print(f"    • {imp['area']}: {imp['issue']}")
                print(f"      建议: {imp['suggestion']}")
        
        if low_priority:
            print(f"\n  🟢 低优先级:")
            for imp in low_priority:
                print(f"    • {imp['area']}: {imp['issue']}")
                print(f"      建议: {imp['suggestion']}")
        
        print(f"\n📄 详细报告: {report_file}")
        print(f"📈 指标历史: {self.metrics_file}")
        print(f"💡 改进建议: {self.improvements_file}")
        
        print("\n" + "=" * 60)
        
        # 生成建议执行清单
        if improvements:
            action_file = os.path.join(self.evaluation_dir, f"action_items_{report['evaluation_id']}.md")
            with open(action_file, 'w', encoding='utf-8') as f:
                f.write(f"# 改进行动清单 - {report['evaluation_id']}\n\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                for imp in improvements:
                    priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(imp["priority"], "⚪")
                    f.write(f"## {priority_emoji} {imp['area']} ({imp['priority'].upper()})\n\n")
                    f.write(f"**问题**: {imp['issue']}\n\n")
                    f.write(f"**建议**: {imp['suggestion']}\n\n")
                    f.write(f"**行动**: {imp['action']}\n\n")
                    f.write(f"**状态**: {imp.get('status', 'pending')}\n\n")
                    f.write("---\n\n")
            
            print(f"📝 行动清单: {action_file}")
    
    def run_evaluation(self, days=30):
        """运行完整评估"""
        print("=" * 60)
        print("🧪 记忆系统定期评估")
        print("=" * 60)
        
        # 1. 加载历史数据
        data = self.load_historical_data(days)
        
        if not data["dates"]:
            print("⚠️ 没有找到足够的历史数据，至少需要1天的健康报告")
            print("   请先运行 health_monitor.py 生成健康报告")
            return None
        
        # 2. 计算趋势
        trends = self.calculate_trends(data)
        
        # 3. 分析改进领域
        improvements = self.analyze_improvement_areas(data, trends)
        
        # 4. 生成报告
        report, report_file = self.generate_metrics_report(data, trends, improvements)
        
        # 5. 生成执行摘要
        self.generate_executive_summary(report, report_file)
        
        return report

def main():
    """主函数"""
    import sys
    
    # 解析参数
    days = 30
    if len(sys.argv) > 1:
        try:
            days = int(sys.argv[1])
        except:
            print(f"警告: 无法解析天数参数 '{sys.argv[1]}', 使用默认值30天")
    
    print(f"运行 {days} 天周期评估...")
    
    evaluator = PeriodicEvaluator()
    report = evaluator.run_evaluation(days)
    
    if report:
        # 根据评估结果返回适当的退出码
        high_priority = len([i for i in report["improvements"] if i["priority"] == "high"])
        
        if high_priority > 0:
            return 2  # 需要立即关注
        elif len(report["improvements"]) > 0:
            return 1  # 需要改进
        else:
            return 0  # 良好
    else:
        return 3  # 评估失败

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
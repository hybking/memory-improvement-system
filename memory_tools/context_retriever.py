#!/usr/bin/env python3
"""
上下文检索工具 - 对话前自动检索相关历史记忆
"""

import os
import sys
import json
import subprocess
from datetime import datetime

class ContextRetriever:
    def __init__(self):
        self.workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.unified_search = os.path.join(self.workspace_dir, "unified_search.py")
        
    def extract_keywords(self, query):
        """从查询中提取关键词"""
        # 简单的关键词提取（可后续增强）
        stop_words = {"的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这"}
        
        words = query.split()
        keywords = [w for w in words if w not in stop_words and len(w) > 1]
        
        # 如果没有提取到关键词，使用整个查询
        if not keywords:
            keywords = [query]
            
        return keywords
    
    def search_related_dialogs(self, query, limit=5):
        """搜索相关对话"""
        try:
            cmd = ["python3", self.unified_search, query, "--limit", str(limit)]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.workspace_dir)
            
            if result.returncode == 0:
                return self.parse_search_results(result.stdout)
            else:
                print(f"搜索失败: {result.stderr}")
                return []
        except Exception as e:
            print(f"搜索异常: {e}")
            return []
    
    def parse_search_results(self, output):
        """解析搜索结果"""
        dialogs = []
        lines = output.strip().split('\n')
        
        current_dialog = {}
        for line in lines:
            if "对话ID:" in line:
                if current_dialog:
                    dialogs.append(current_dialog)
                current_dialog = {"id": line.split(":")[1].strip()}
            elif "时间:" in line:
                current_dialog["time"] = line.split(":")[1].strip()
            elif "相似度:" in line:
                current_dialog["similarity"] = float(line.split(":")[1].strip().replace("%", ""))
            elif "内容:" in line:
                content = line.split(":", 1)[1].strip()
                if "content" not in current_dialog:
                    current_dialog["content"] = content
                else:
                    current_dialog["content"] += "\n" + content
            elif line.strip() and not line.startswith("=") and not line.startswith("搜索"):
                # 继续内容
                if "content" in current_dialog:
                    current_dialog["content"] += "\n" + line.strip()
        
        if current_dialog:
            dialogs.append(current_dialog)
        
        return dialogs
    
    def categorize_dialogs(self, dialogs):
        """对话分类"""
        categories = {
            "technical": [],      # 技术讨论
            "decision": [],       # 决策点
            "preference": [],     # 偏好记录
            "todo": [],           # 待办事项
            "general": []         # 一般对话
        }
        
        tech_keywords = {"代码", "API", "配置", "安装", "脚本", "Python", "Git", "系统", "工具", "开发"}
        decision_keywords = {"决定", "选择", "方案", "计划", "策略", "建议", "推荐"}
        todo_keywords = {"待办", "需要", "应该", "要", "下次", "以后", "记得", "提醒"}
        preference_keywords = {"喜欢", "偏好", "习惯", "通常", "一般", "总是", "从不"}
        
        for dialog in dialogs:
            content = dialog.get("content", "").lower()
            
            # 检查关键词
            if any(keyword in content for keyword in tech_keywords):
                categories["technical"].append(dialog)
            elif any(keyword in content for keyword in decision_keywords):
                categories["decision"].append(dialog)
            elif any(keyword in content for keyword in todo_keywords):
                categories["todo"].append(dialog)
            elif any(keyword in content for keyword in preference_keywords):
                categories["preference"].append(dialog)
            else:
                categories["general"].append(dialog)
        
        return categories
    
    def extract_key_info(self, dialogs):
        """提取关键信息"""
        key_info = {
            "decisions": [],
            "preferences": [],
            "todos": [],
            "technical_notes": [],
            "important_dates": []
        }
        
        for dialog in dialogs:
            content = dialog.get("content", "")
            
            # 提取决策（包含"决定"、"选择"等词）
            if any(word in content for word in ["决定", "选择", "方案"]):
                key_info["decisions"].append({
                    "content": content[:200] + "..." if len(content) > 200 else content,
                    "time": dialog.get("time", ""),
                    "similarity": dialog.get("similarity", 0)
                })
            
            # 提取偏好（包含"喜欢"、"偏好"等词）
            if any(word in content for word in ["喜欢", "偏好", "习惯"]):
                key_info["preferences"].append({
                    "content": content[:200] + "..." if len(content) > 200 else content,
                    "time": dialog.get("time", ""),
                    "similarity": dialog.get("similarity", 0)
                })
            
            # 提取待办（包含"需要"、"应该"、"下次"等词）
            if any(word in content for word in ["需要", "应该", "要", "下次", "待办"]):
                key_info["todos"].append({
                    "content": content[:200] + "..." if len(content) > 200 else content,
                    "time": dialog.get("time", ""),
                    "similarity": dialog.get("similarity", 0)
                })
            
            # 提取技术笔记（包含技术关键词）
            tech_words = ["代码", "API", "Python", "脚本", "配置", "安装"]
            if any(word in content for word in tech_words):
                key_info["technical_notes"].append({
                    "content": content[:200] + "..." if len(content) > 200 else content,
                    "time": dialog.get("time", ""),
                    "similarity": dialog.get("similarity", 0)
                })
        
        # 去重（基于内容前100字符）
        for key in key_info:
            seen = set()
            unique_items = []
            for item in key_info[key]:
                content_start = item["content"][:100]
                if content_start not in seen:
                    seen.add(content_start)
                    unique_items.append(item)
            key_info[key] = unique_items
        
        return key_info
    
    def generate_context_summary(self, key_info, query):
        """生成上下文摘要"""
        summary_parts = []
        
        # 添加相关决策
        if key_info["decisions"]:
            summary_parts.append("📋 **相关决策**:")
            for i, decision in enumerate(key_info["decisions"][:3], 1):
                summary_parts.append(f"  {i}. {decision['content']}")
        
        # 添加用户偏好
        if key_info["preferences"]:
            summary_parts.append("\n❤️ **用户偏好**:")
            for i, pref in enumerate(key_info["preferences"][:3], 1):
                summary_parts.append(f"  {i}. {pref['content']}")
        
        # 添加待办事项
        if key_info["todos"]:
            summary_parts.append("\n✅ **待办事项**:")
            for i, todo in enumerate(key_info["todos"][:3], 1):
                summary_parts.append(f"  {i}. {todo['content']}")
        
        # 添加技术笔记
        if key_info["technical_notes"]:
            summary_parts.append("\n💻 **技术笔记**:")
            for i, note in enumerate(key_info["technical_notes"][:3], 1):
                summary_parts.append(f"  {i}. {note['content']}")
        
        # 如果没有找到相关信息
        if not summary_parts:
            summary_parts.append("🔍 未找到直接相关的历史对话。")
            summary_parts.append("💡 建议：这是新话题，可以从基础开始讨论。")
        
        # 添加查询建议
        summary_parts.append(f"\n🎯 **当前查询**: {query}")
        summary_parts.append(f"⏰ **检索时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(summary_parts)
    
    def get_contextual_memory(self, query, search_limit=5):
        """主函数：获取上下文记忆"""
        print(f"🔍 正在检索相关记忆: '{query}'")
        
        # 1. 搜索相关对话
        dialogs = self.search_related_dialogs(query, search_limit)
        
        if not dialogs:
            return {
                "query": query,
                "found_dialogs": 0,
                "summary": "🔍 未找到相关历史对话。",
                "key_info": {},
                "raw_dialogs": []
            }
        
        print(f"  找到 {len(dialogs)} 个相关对话")
        
        # 2. 分类对话
        categories = self.categorize_dialogs(dialogs)
        
        # 3. 提取关键信息
        key_info = self.extract_key_info(dialogs)
        
        # 4. 生成摘要
        summary = self.generate_context_summary(key_info, query)
        
        result = {
            "query": query,
            "found_dialogs": len(dialogs),
            "categories": {k: len(v) for k, v in categories.items()},
            "key_info_counts": {k: len(v) for k, v in key_info.items()},
            "summary": summary,
            "key_info": key_info,
            "raw_dialogs": dialogs[:3]  # 只保留前3个原始对话
        }
        
        return result

def main():
    """命令行接口"""
    if len(sys.argv) < 2:
        print("用法: python context_retriever.py <查询内容> [搜索数量]")
        print("示例: python context_retriever.py '向量库系统' 5")
        sys.exit(1)
    
    query = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    retriever = ContextRetriever()
    result = retriever.get_contextual_memory(query, limit)
    
    print("\n" + "=" * 60)
    print("🧠 上下文记忆检索结果")
    print("=" * 60)
    print(f"查询: {result['query']}")
    print(f"找到对话: {result['found_dialogs']}个")
    
    if result['found_dialogs'] > 0:
        print(f"分类: {result['categories']}")
        print(f"关键信息: {result['key_info_counts']}")
        print("\n" + result['summary'])
    else:
        print("\n" + result['summary'])
    
    print("=" * 60)
    
    # 保存结果
    output_file = f"context_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 详细结果已保存: {output_file}")

if __name__ == "__main__":
    main()
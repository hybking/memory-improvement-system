#!/usr/bin/env python3
"""
增强版上下文检索工具 - 自动触发 + 主动关联
"""

import os
import sys
import json
import re
from datetime import datetime, timedelta
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from context_retriever import ContextRetriever

class EnhancedContextRetriever(ContextRetriever):
    def __init__(self):
        super().__init__()
        # 触发词库
        self.trigger_words = {
            "time_reference": ["上次", "之前", "昨天", "前天", "上周", "上个月", "以前", "曾经", "记得", "说过", "讨论过"],
            "context_needed": ["关于", "那个", "这个", "它", "他", "她", "它们"],
            "comparison": ["相比", "对比", "类似", "一样", "不同", "区别"],
            "continuation": ["继续", "接着", "然后", "接下来", "还有", "另外"]
        }
        
        # 话题类型识别
        self.topic_patterns = {
            "technical": ["代码", "API", "配置", "安装", "脚本", "Python", "Git", "系统", "工具", "开发", "技术", "实现"],
            "decision": ["决定", "选择", "方案", "计划", "策略", "建议", "推荐", "应该", "需要"],
            "project": ["项目", "任务", "工作", "进展", "完成", "开始", "结束"],
            "preference": ["喜欢", "偏好", "习惯", "通常", "一般", "总是", "从不", "希望", "想要"],
            "github": ["GitHub", "仓库", "代码", "提交", "push", "pull", "分支", "合并"]
        }
        
        # 记忆优先级规则
        self.priority_rules = {
            "high": ["决定", "选择", "偏好", "重要", "关键", "必须", "应该"],
            "medium": ["方案", "计划", "技术", "实现", "配置", "安装"],
            "low": ["闲聊", "日常", "简单", "随便", "可能"]
        }
    
    def should_auto_trigger(self, user_message):
        """判断是否应该自动触发记忆检索"""
        message_lower = user_message.lower()
        
        # 检查触发词
        for category, words in self.trigger_words.items():
            for word in words:
                if word in message_lower:
                    return True
        
        # 检查话题类型（如果是技术/决策话题，自动触发）
        for topic_type, patterns in self.topic_patterns.items():
            for pattern in patterns:
                if pattern.lower() in message_lower:
                    return True
        
        # 检查消息长度（长消息更可能需要上下文）
        if len(user_message) > 50:
            return True
        
        return False
    
    def extract_search_query(self, user_message):
        """从用户消息中提取搜索查询"""
        message_lower = user_message.lower()
        
        # 1. 提取时间相关查询
        time_queries = []
        for time_word in self.trigger_words["time_reference"]:
            if time_word in message_lower:
                # 提取时间词后的内容
                idx = message_lower.find(time_word)
                after_time = user_message[idx + len(time_word):].strip()
                if after_time and len(after_time) > 2:
                    time_queries.append(after_time)
        
        # 2. 提取话题关键词
        topic_keywords = []
        for topic_type, patterns in self.topic_patterns.items():
            for pattern in patterns:
                pattern_lower = pattern.lower()
                if pattern_lower in message_lower:
                    topic_keywords.append(pattern)
        
        # 3. 提取实体（简单的名词提取）
        # 移除常见虚词
        stop_words = {"的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一"}
        words = re.findall(r'[\u4e00-\u9fffA-Za-z0-9]+', user_message)
        entity_words = [w for w in words if w not in stop_words and len(w) > 1]
        
        # 组合查询
        queries = []
        
        # 优先使用时间相关查询
        if time_queries:
            queries.extend(time_queries)
        
        # 添加话题关键词
        if topic_keywords:
            queries.extend(topic_keywords)
        
        # 添加实体词
        if entity_words:
            # 取前3个实体词
            queries.extend(entity_words[:3])
        
        # 去重
        unique_queries = []
        seen = set()
        for q in queries:
            if q not in seen:
                seen.add(q)
                unique_queries.append(q)
        
        # 如果没有提取到查询，使用整个消息（去除常见词）
        if not unique_queries:
            filtered_words = [w for w in words if w not in stop_words]
            if filtered_words:
                unique_queries.append(" ".join(filtered_words[:5]))
            else:
                unique_queries.append(user_message[:50])
        
        return unique_queries
    
    def determine_priority(self, user_message, search_results):
        """确定记忆优先级"""
        message_lower = user_message.lower()
        
        # 检查高优先级关键词
        for word in self.priority_rules["high"]:
            if word in message_lower:
                return "high"
        
        # 检查中优先级关键词
        for word in self.priority_rules["medium"]:
            if word in message_lower:
                return "medium"
        
        # 根据搜索结果数量调整
        if search_results and len(search_results) > 0:
            # 如果有高度相关的结果，提高优先级
            high_similarity = any(r.get("similarity", 0) > 70 for r in search_results)
            if high_similarity:
                return "high"
        
        return "low"
    
    def format_context_for_response(self, context_result, priority="medium"):
        """格式化上下文用于回复"""
        if not context_result or context_result.get("found_dialogs", 0) == 0:
            return None
        
        query = context_result.get("query", "")
        dialogs = context_result.get("raw_dialogs", [])
        key_info = context_result.get("key_info", {})
        
        # 根据优先级选择格式
        if priority == "high":
            # 高优先级：详细上下文
            formatted = "📌 **相关历史记录（自动关联）**:\n\n"
            
            if key_info.get("decisions"):
                formatted += "**相关决策**:\n"
                for i, decision in enumerate(key_info["decisions"][:2], 1):
                    formatted += f"{i}. {decision['content'][:100]}...\n"
                formatted += "\n"
            
            if key_info.get("preferences"):
                formatted += "**用户偏好**:\n"
                for i, pref in enumerate(key_info["preferences"][:2], 1):
                    formatted += f"{i}. {pref['content'][:100]}...\n"
                formatted += "\n"
            
            if dialogs:
                formatted += "**最近讨论**:\n"
                for i, dialog in enumerate(dialogs[:2], 1):
                    time_str = dialog.get("time", "").split("T")[0] if "T" in dialog.get("time", "") else dialog.get("time", "")
                    content_preview = dialog.get("content", "")[:150] + "..." if len(dialog.get("content", "")) > 150 else dialog.get("content", "")
                    formatted += f"{i}. [{time_str}] {content_preview}\n"
        
        elif priority == "medium":
            # 中优先级：简洁上下文
            formatted = "📌 **相关背景**:\n"
            
            # 提取最重要的信息
            important_points = []
            
            if key_info.get("decisions"):
                important_points.append(f"决策: {key_info['decisions'][0]['content'][:80]}...")
            
            if key_info.get("preferences"):
                important_points.append(f"偏好: {key_info['preferences'][0]['content'][:80]}...")
            
            if key_info.get("todos"):
                important_points.append(f"待办: {key_info['todos'][0]['content'][:80]}...")
            
            if important_points:
                for point in important_points[:3]:
                    formatted += f"• {point}\n"
            elif dialogs:
                # 如果没有关键信息，显示最近对话
                latest_dialog = dialogs[0]
                time_str = latest_dialog.get("time", "").split("T")[0] if "T" in latest_dialog.get("time", "") else latest_dialog.get("time", "")
                formatted += f"• 最近讨论 [{time_str}]: {latest_dialog.get('content', '')[:100]}...\n"
        
        else:
            # 低优先级：最小化上下文
            if dialogs:
                latest_dialog = dialogs[0]
                time_str = latest_dialog.get("time", "").split("T")[0] if "T" in latest_dialog.get("time", "") else latest_dialog.get("time", "")
                formatted = f"📝 注：相关讨论 [{time_str}]: {latest_dialog.get('content', '')[:80]}..."
            else:
                return None
        
        return formatted
    
    def get_auto_context(self, user_message, search_limit=3):
        """自动获取上下文（主函数）"""
        # 1. 判断是否需要自动触发
        if not self.should_auto_trigger(user_message):
            return None
        
        print(f"🔍 自动触发记忆检索: '{user_message[:50]}...'")
        
        # 2. 提取搜索查询
        queries = self.extract_search_query(user_message)
        
        if not queries:
            return None
        
        # 3. 搜索相关对话（使用第一个查询）
        primary_query = queries[0]
        search_results = self.search_related_dialogs(primary_query, search_limit)
        
        if not search_results:
            # 如果没有结果，尝试其他查询
            for alt_query in queries[1:]:
                search_results = self.search_related_dialogs(alt_query, search_limit)
                if search_results:
                    primary_query = alt_query
                    break
        
        if not search_results:
            print(f"  未找到相关对话")
            return None
        
        print(f"  找到 {len(search_results)} 个相关对话")
        
        # 4. 提取关键信息
        key_info = self.extract_key_info(search_results)
        
        # 5. 确定优先级
        priority = self.determine_priority(user_message, search_results)
        
        # 6. 生成上下文结果
        context_result = {
            "query": primary_query,
            "found_dialogs": len(search_results),
            "priority": priority,
            "key_info": key_info,
            "raw_dialogs": search_results[:2]  # 只保留前2个原始对话
        }
        
        # 7. 格式化用于回复
        formatted_context = self.format_context_for_response(context_result, priority)
        
        return {
            "context": formatted_context,
            "raw_result": context_result,
            "triggered_by": self.get_trigger_reason(user_message)
        }
    
    def get_trigger_reason(self, user_message):
        """获取触发原因"""
        reasons = []
        message_lower = user_message.lower()
        
        # 检查触发词
        for category, words in self.trigger_words.items():
            for word in words:
                if word in message_lower:
                    reasons.append(f"触发词: '{word}'")
                    break
        
        # 检查话题类型
        for topic_type, patterns in self.topic_patterns.items():
            for pattern in patterns:
                if pattern.lower() in message_lower:
                    reasons.append(f"话题类型: {topic_type}")
                    break
        
        # 检查消息长度
        if len(user_message) > 50:
            reasons.append("消息较长")
        
        return ", ".join(reasons) if reasons else "自动判断"

# 测试函数
def test_auto_context():
    """测试自动上下文功能"""
    test_cases = [
        "上次我们讨论的GitHub仓库怎么样了？",
        "关于向量库系统，有什么新进展吗？",
        "我记得你之前提到过喜欢蓝色的东西",
        "那个技术方案决定了吗？",
        "今天天气不错"  # 这个不应该触发
    ]
    
    retriever = EnhancedContextRetriever()
    
    print("🧪 测试自动上下文触发")
    print("=" * 60)
    
    for test in test_cases:
        print(f"\n测试: '{test}'")
        result = retriever.get_auto_context(test)
        
        if result:
            print(f"✅ 触发: {result['triggered_by']}")
            if result['context']:
                print(f"📝 上下文:\n{result['context']}")
        else:
            print(f"❌ 未触发")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    # 命令行接口
    if len(sys.argv) > 1:
        user_message = " ".join(sys.argv[1:])
        retriever = EnhancedContextRetriever()
        result = retriever.get_auto_context(user_message)
        
        if result:
            print("\n" + "=" * 60)
            print("🧠 自动上下文检索结果")
            print("=" * 60)
            print(f"用户消息: {user_message}")
            print(f"触发原因: {result['triggered_by']}")
            print(f"查询: {result['raw_result']['query']}")
            print(f"找到对话: {result['raw_result']['found_dialogs']}个")
            print(f"优先级: {result['raw_result']['priority']}")
            
            if result['context']:
                print("\n" + result['context'])
            else:
                print("\n⚠️ 找到相关对话但无法格式化上下文")
        else:
            print("ℹ️ 未触发自动上下文检索")
        print("=" * 60)
    else:
        # 运行测试
        test_auto_context()
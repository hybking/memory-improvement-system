#!/usr/bin/env python3
"""
自动上下文演示 - 展示如何实现"一提醒就主动找出来"
"""

import os
import sys
import re

class AutoContextDemo:
    def __init__(self):
        self.workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # 核心触发逻辑
        self.auto_triggers = {
            # 时间触发词
            "time": ["上次", "之前", "昨天", "前天", "上周", "上个月", "以前", "曾经", "记得", "说过", "讨论过", "还记得"],
            
            # 上下文触发词  
            "context": ["关于", "那个", "这个", "它", "他", "她", "它们", "其", "该"],
            
            # 比较触发词
            "compare": ["相比", "对比", "类似", "一样", "不同", "区别", "差异"],
            
            # 继续触发词
            "continue": ["继续", "接着", "然后", "接下来", "还有", "另外", "再说"]
        }
        
        # 重要话题（自动高优先级）
        self.important_topics = {
            "github": ["github", "仓库", "代码", "提交", "push", "pull", "分支", "合并", "token"],
            "向量库": ["向量", "向量库", "向量化", "记忆", "搜索", "对话记录"],
            "技术": ["代码", "api", "配置", "安装", "脚本", "python", "git", "系统", "工具", "开发"],
            "决策": ["决定", "选择", "方案", "计划", "策略", "建议", "推荐"],
            "偏好": ["喜欢", "偏好", "习惯", "通常", "一般", "总是", "从不"]
        }
    
    def should_auto_search(self, user_message):
        """判断是否应该自动搜索"""
        msg_lower = user_message.lower()
        
        # 检查所有触发词
        for category, triggers in self.auto_triggers.items():
            for trigger in triggers:
                if trigger in msg_lower:
                    return True
        
        # 检查重要话题
        for topic, keywords in self.important_topics.items():
            for keyword in keywords:
                if keyword in msg_lower:
                    return True
        
        # 长消息自动触发
        if len(user_message) > 40:
            return True
            
        return False
    
    def extract_search_terms(self, user_message):
        """提取搜索词"""
        msg_lower = user_message.lower()
        search_terms = []
        
        # 1. 提取时间词后的内容（最高优先级）
        for time_word in self.auto_triggers["time"]:
            if time_word in msg_lower:
                idx = msg_lower.find(time_word)
                after_time = user_message[idx + len(time_word):].strip()
                if after_time and len(after_time) > 2:
                    # 取前20个字符作为搜索词
                    search_term = after_time[:20].strip()
                    search_terms.append(search_term)
        
        # 2. 提取重要话题关键词
        for topic, keywords in self.important_topics.items():
            for keyword in keywords:
                if keyword in msg_lower:
                    search_terms.append(keyword)
        
        # 3. 提取名词性词汇（简单实现）
        # 移除常见虚词
        stop_words = {"的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这"}
        words = re.findall(r'[\u4e00-\u9fffA-Za-z0-9]+', user_message)
        nouns = [w for w in words if w not in stop_words and len(w) > 1]
        
        # 添加名词
        search_terms.extend(nouns[:3])
        
        # 去重
        unique_terms = []
        seen = set()
        for term in search_terms:
            if term not in seen:
                seen.add(term)
                unique_terms.append(term)
        
        return unique_terms
    
    def simulate_search(self, search_terms):
        """模拟搜索过程"""
        # 这里应该调用实际的搜索工具
        # 现在用模拟数据演示
        
        mock_results = {
            "github": [
                {
                    "time": "2026-03-26 13:29",
                    "content": "基于找到的GitHub账号 (hybking) 和有效的token，我现在可以为你做以下事情...",
                    "relevance": "高"
                },
                {
                    "time": "2026-03-26 13:25", 
                    "content": "GitHub部署成功完成！已创建 vectorize-system 仓库",
                    "relevance": "高"
                }
            ],
            "向量库": [
                {
                    "time": "2026-03-26 18:06",
                    "content": "对话记录向量化系统重建完成，现在有1159个对话",
                    "relevance": "高"
                },
                {
                    "time": "2026-03-27 08:41",
                    "content": "记忆改善方案第一版实施进展汇报",
                    "relevance": "中"
                }
            ],
            "记忆": [
                {
                    "time": "2026-03-27 09:11",
                    "content": "向量数据库就是一个智能目录，完整内容在session中",
                    "relevance": "高"
                }
            ]
        }
        
        results = []
        for term in search_terms[:2]:  # 只取前2个搜索词
            if term in mock_results:
                results.extend(mock_results[term])
        
        return results
    
    def format_context(self, search_terms, search_results):
        """格式化上下文"""
        if not search_results:
            return None
        
        formatted = "🧠 **自动关联的历史上下文**:\n\n"
        
        # 按时间排序（最近优先）
        sorted_results = sorted(search_results, key=lambda x: x.get("time", ""), reverse=True)
        
        for i, result in enumerate(sorted_results[:3], 1):
            time_display = result.get("time", "未知时间")
            content_preview = result.get("content", "")[:120] + "..." if len(result.get("content", "")) > 120 else result.get("content", "")
            relevance = result.get("relevance", "中")
            
            relevance_emoji = "🔴" if relevance == "高" else "🟡" if relevance == "中" else "🟢"
            
            formatted += f"{relevance_emoji} **{time_display}**\n"
            formatted += f"   {content_preview}\n\n"
        
        # 添加搜索词信息
        formatted += f"📌 **触发词**: {', '.join(search_terms[:3])}\n"
        
        return formatted
    
    def process_message(self, user_message):
        """处理用户消息"""
        print(f"\n📥 用户消息: {user_message}")
        
        # 1. 判断是否触发
        if not self.should_auto_search(user_message):
            print("❌ 未触发自动搜索（日常闲聊）")
            return None
        
        print("✅ 触发自动记忆搜索")
        
        # 2. 提取搜索词
        search_terms = self.extract_search_terms(user_message)
        print(f"🔍 搜索词: {search_terms}")
        
        # 3. 搜索相关记忆
        search_results = self.simulate_search(search_terms)
        
        if not search_results:
            print("⚠️ 未找到相关历史记录")
            return None
        
        print(f"📊 找到 {len(search_results)} 条相关记录")
        
        # 4. 格式化上下文
        context = self.format_context(search_terms, search_results)
        
        return context

def main():
    """主函数"""
    demo = AutoContextDemo()
    
    print("=" * 70)
    print("🧠 自动上下文关联演示")
    print("=" * 70)
    
    # 测试用例
    test_messages = [
        "上次我们讨论的GitHub仓库怎么样了？",
        "关于向量库系统，有什么新进展吗？",
        "我记得你之前提到过喜欢蓝色的东西",
        "那个技术方案决定了吗？",
        "今天天气不错，适合散步",
        "向量数据库的存储策略需要优化吗？",
        "记忆改善方案的GitHub仓库创建了吗？"
    ]
    
    for msg in test_messages:
        result = demo.process_message(msg)
        if result:
            print(result)
            print("-" * 70)
    
    print("\n" + "=" * 70)
    print("💡 实现原理总结:")
    print("=" * 70)
    print("""
    1. **自动触发机制**:
       - 检测时间词（上次、之前、记得）
       - 检测上下文词（关于、那个、这个）
       - 检测重要话题（GitHub、向量库、技术、决策）
    
    2. **智能搜索**:
       - 提取关键词进行搜索
       - 优先搜索时间词后的内容
       - 结合话题关键词
    
    3. **主动提供**:
       - 自动格式化上下文
       - 按相关性排序
       - 提供时间戳和内容预览
    
    4. **集成到对话**:
       - 每次用户消息都自动检查
       - 找到相关历史就主动提供
       - 让对话自然连贯
    """)

if __name__ == "__main__":
    main()
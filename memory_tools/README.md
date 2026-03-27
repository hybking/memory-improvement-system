# 🧠 记忆改善工具集

基于OpenClaw向量库新系统的记忆功能升级工具集，实现记忆从被动存储到主动智能服务的转变。

## 🎯 核心功能

### 1. 系统验证工具 (`system_validator.py`)
验证向量库系统的完整性，确保所有组件正常运行。

### 2. 上下文检索工具 (`context_retriever.py`)
对话前自动检索相关历史记忆，提供连贯的上下文支持。

### 3. 健康监控工具 (`health_monitor.py`)
每日自动检查系统健康状态，生成健康分数和报告。

### 4. 定期评估工具 (`periodic_evaluator.py`)
定期评估系统效果，分析趋势，生成改进建议。

## 🚀 快速开始

### 安装依赖
```bash
# 确保Python3已安装
python3 --version

# 安装必要库
pip3 install psutil
```

### 验证系统完整性
```bash
cd /root/.openclaw/workspace
python3 memory_tools/system_validator.py
```

### 测试上下文检索
```bash
python3 memory_tools/context_retriever.py "向量库系统"
```

### 运行健康检查
```bash
python3 memory_tools/health_monitor.py
```

### 进行定期评估
```bash
# 7天评估
python3 memory_tools/periodic_evaluator.py 7

# 30天评估  
python3 memory_tools/periodic_evaluator.py 30
```

## 📊 输出示例

### 系统验证输出
```
🧠 记忆系统完整性验证
============================================================
📊 验证结果摘要:
  总体状态: ✅ HEALTHY
  向量存储: V2(36) + V1(283) = 319个对话
  记忆文件: 15个文件, 45.2KB
  时间覆盖: 2026-03-11 至 2026-03-26 (16天)
  搜索测试: 4/4 成功
  定时任务: 2个相关任务
```

### 健康检查输出
```
🏥 记忆系统健康检查
============================================================
📊 健康检查摘要:
  总体健康: 💚 EXCELLENT (92/100)
  
💾 存储状态:
  • 向量存储: 319对话, 0.27MB
  • 记忆文件: 15文件, 0.04MB
  
📝 日志状态:
  • 最后运行: 2026-03-27
  • 成功/错误: 12/0
  
⏱️ 定时任务:
  • 已安装: ✅
  • 向量任务: 2个
  • 最后执行: 2026-03-27 06:00
  
🖥️ 系统资源:
  • CPU: 15.2%
  • 内存: 45.3% (3.2GB可用)
  • 磁盘: 28.7% (45.2GB可用)
  • Ollama: ✅ 运行中
  
🔎 搜索测试:
  • 通过率: 4/4
```

### 定期评估输出
```
📈 定期评估执行摘要
============================================================
评估时间: 2026-03-27 08:00:00
数据周期: 7天
评估ID: 20260327_080000

📊 关键指标:
  • 平均健康分数: 89.3/100
  • 对话总数: 319
  • 平均搜索成功率: 92.5%

📈 趋势分析:
  • 系统健康: STABLE
  • 数据增长: SLOW
  • 搜索性能: EXCELLENT

🔧 改进建议 (2个):

  🟡 中优先级:
    • 数据增长: 对话数量增长停滞
      建议: 检查向量化定时任务是否正常运行
      
  🟢 低优先级:
    • 整体状态: 系统运行良好
      建议: 继续保持当前维护策略
```

## ⚙️ 配置定时任务

### 推荐定时任务配置
```bash
# 编辑crontab
crontab -e

# 添加以下内容
# 记忆系统维护任务
0 2 * * * cd /root/.openclaw/workspace && python3 memory_tools/health_monitor.py >> logs/health_monitor.log 2>&1
0 3 * * 0 cd /root/.openclaw/workspace && python3 memory_tools/periodic_evaluator.py 7 >> logs/evaluator.log 2>&1
0 4 1 * * cd /root/.openclaw/workspace && python3 memory_tools/periodic_evaluator.py 30 >> logs/monthly_eval.log 2>&1
```

### 定时任务说明
1. **每日健康检查** (凌晨2点): 监控系统健康状态
2. **每周评估** (周日凌晨3点): 分析7天趋势，生成改进建议
3. **每月全面评估** (1号凌晨4点): 分析30天趋势，制定长期改进计划

## 📁 文件结构

```
memory_tools/
├── system_validator.py      # 系统验证工具
├── context_retriever.py     # 上下文检索工具
├── health_monitor.py        # 健康监控工具
├── periodic_evaluator.py    # 定期评估工具
├── IMPLEMENTATION_PLAN.md   # 实施计划
├── README.md               # 使用说明
└── tests/                  # 测试文件

reports/
├── health_reports/         # 健康报告目录
│   ├── health_report_20260327_075000.json
│   └── health_history.log
└── evaluations/           # 评估报告目录
    ├── evaluation_report_20260327_075100.json
    ├── metrics_history.csv
    ├── improvement_suggestions.json
    └── action_items_20260327_075100.md

logs/                      # 日志目录（自动创建）
├── health_monitor.log
├── evaluator.log
└── monthly_eval.log
```

## 🔧 工具详细说明

### system_validator.py
```bash
# 完整验证
python3 system_validator.py

# 输出文件
validation_report.json
```

**验证内容**:
- 向量存储完整性
- 记忆文件完整性
- 搜索功能测试
- 时间覆盖检查
- 定时任务验证

### context_retriever.py
```bash
# 基本使用
python3 context_retriever.py "查询内容"

# 指定搜索数量
python3 context_retriever.py "查询内容" 10

# 输出文件
context_result_YYYYMMDD_HHMMSS.json
```

**功能**:
- 语义搜索相关对话
- 提取关键信息（决策、偏好、待办）
- 生成上下文摘要
- 对话分类（技术、决策、偏好等）

### health_monitor.py
```bash
# 运行健康检查
python3 health_monitor.py

# 退出码说明
# 0: 健康 (>=70分)
# 1: 警告 (50-69分)
# 2: 不健康 (<50分)

# 输出文件
health_reports/health_report_YYYYMMDD_HHMMSS.json
health_reports/health_history.log
```

**监控指标**:
- 存储使用情况
- 日志状态分析
- 定时任务检查
- 系统资源监控
- 搜索测试运行
- 健康分数计算

### periodic_evaluator.py
```bash
# 7天评估
python3 periodic_evaluator.py 7

# 30天评估
python3 periodic_evaluator.py 30

# 退出码说明
# 0: 良好 (无高优先级改进)
# 1: 需要改进 (有中低优先级改进)
# 2: 需要立即关注 (有高优先级改进)
# 3: 评估失败

# 输出文件
evaluations/evaluation_report_YYYYMMDD_HHMMSS.json
evaluations/metrics_history.csv
evaluations/improvement_suggestions.json
evaluations/action_items_YYYYMMDD_HHMMSS.md
```

**评估内容**:
- 历史数据分析
- 趋势计算（健康、增长、搜索）
- 改进领域识别
- 执行摘要生成
- 行动清单创建

## 🛠️ 故障排除

### 常见问题

#### 1. 工具运行失败
```bash
# 检查Python版本
python3 --version

# 检查依赖
pip3 list | grep psutil

# 检查工作目录
pwd
# 应该在 /root/.openclaw/workspace
```

#### 2. 搜索功能不正常
```bash
# 测试unified_search.py
python3 unified_search.py "测试"

# 检查Ollama服务
ps aux | grep ollama

# 检查向量存储
ls -lh vector_store_v2.json.gz
```

#### 3. 定时任务不运行
```bash
# 检查crontab
crontab -l

# 检查日志
tail -f logs/health_monitor.log

# 手动测试命令
cd /root/.openclaw/workspace && python3 memory_tools/health_monitor.py
```

#### 4. 存储空间不足
```bash
# 检查存储使用
python3 memory_tools/health_monitor.py

# 清理旧报告（保留最近30天）
find reports/health_reports -name "*.json" -mtime +30 -delete
find reports/evaluations -name "*.json" -mtime +30 -delete
```

## 📈 成功指标

### 健康分数等级
- **90-100**: 💚 EXCELLENT - 优秀
- **70-89**: 💛 GOOD - 良好
- **50-69**: 🧡 FAIR - 一般
- **0-49**: ❤️ POOR - 差

### 改进优先级
- **🔴 HIGH**: 需要立即处理
- **🟡 MEDIUM**: 建议尽快处理
- **🟢 LOW**: 可以稍后处理

### 趋势状态
- **IMPROVING**: 趋势向好
- **STABLE**: 趋势稳定
- **DECLINING**: 趋势下降
- **INSUFFICIENT_DATA**: 数据不足

## 🔄 持续改进流程

1. **每日监控**: 健康检查发现问题
2. **每周评估**: 分析趋势，识别改进领域
3. **生成建议**: 基于评估结果生成改进建议
4. **实施改进**: 执行改进措施
5. **验证效果**: 下次评估验证改进效果
6. **循环优化**: 形成持续改进循环

## 📞 支持

### 问题反馈
- 通过Feishu即时沟通
- 查看详细错误日志
- 参考故障排除指南

### 文档更新
- 定期更新使用说明
- 维护技术文档
- 记录实施经验

### 版本更新
- 关注GitHub更新
- 定期评估工具效果
- 根据反馈优化功能

---

**版本**: v1.0
**最后更新**: 2026-03-27
**作者**: 云香（AI助手）
**基于系统**: OpenClaw向量库新系统（2026-03-26重建）
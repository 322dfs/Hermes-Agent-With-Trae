# Hermes Agent - 智能AI助手框架

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)

## 项目简介

Hermes Agent 是一个功能强大的智能AI助手框架，支持多种大模型后端，包括本地Ollama模型和远程API（如DeepSeek）。通过Trae IDE精准命令控制，实现了从部署到使用的全流程自动化，为用户提供智能的开发辅助和日常任务处理能力。

## 核心特性

- **多模型支持**：Ollama本地模型 + DeepSeek API + OpenAI API + Anthropic API
- **智能任务执行**：自动解析和执行开发任务，生成代码和文件
- **记忆系统**：持久化存储对话历史，支持上下文理解
- **工具集成**：文件操作、命令执行、目录管理等多种工具
- **跨平台兼容**：支持Windows、Linux系统
- **Docker部署**：提供容器化部署方案

## 技术架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              Hermes Agent                              │
├─────────────────┬─────────────────┬──────────────────┬─────────────────┤
│  前端界面      │  核心引擎      │  模型接口       │  工具系统       │
│  - 命令行交互  │  - 任务解析    │  - Ollama API   │  - 文件操作     │
│  - 对话管理    │  - 记忆管理    │  - DeepSeek API │  - 命令执行     │
│  - 命令系统    │  - 工具调度    │  - OpenAI API   │  - 目录管理     │
└─────────────────┴─────────────────┴──────────────────┴─────────────────┘
```

## 快速开始

### 环境要求

- Python 3.8+
- 网络连接（使用远程API时）
- 可选：Ollama本地模型服务

### 安装部署

1. **克隆项目**
   ```bash
   git clone https://github.com/322dfs/Hermes-Agent-With-Trae.git
   cd Hermes-Agent-With-Trae
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境变量**
   编辑 `.env` 文件：
   ```bash
   # 选择一种模型配置方式
   
   # 1. DeepSeek API配置（推荐）
   DEEPSEEK_API_KEY=your_deepseek_api_key
   DEEPSEEK_MODEL=deepseek-chat
   
   # 2. Ollama本地模型配置
   # OLLAMA_API_URL=http://localhost:11434
   # OLLAMA_MODEL=llama2:7b
   
   # 3. OpenAI API配置
   # OPENAI_API_KEY=your_openai_api_key
   ```

4. **启动服务**
   ```bash
   python main.py
   ```

## 使用指南

### 基本对话

```
You: 你好，你能做什么？
Hermes: 我是Hermes，你的智能AI助手。我可以帮你写代码、回答问题、生成文档等。
```

### 命令系统

| 命令 | 功能 | 示例 |
|------|------|------|
| `/help` | 显示帮助信息 | 输入 `/help` |
| `/task` | 执行任务文件 | 输入 `/task` |
| `/memory` | 查看保存的记忆 | 输入 `/memory` |
| `/clear` | 清除对话历史 | 输入 `/clear` |
| `/save` | 手动保存记忆 | 输入 `/save` |
| `/model` | 显示当前模型 | 输入 `/model` |
| `/switch` | 切换模型 | 输入 `/switch llama2:7b` |
| `/exit` | 退出程序 | 输入 `/exit` |

### 任务执行

创建 `workspace/current_task.md` 文件，描述您的任务：

```markdown
# 任务：创建Hello World程序

## 需求
- 使用Python语言
- 输出"Hello World!"
- 保存在hello-world目录
```

然后执行：
```
You: /task
```

Hermes会自动分析任务并执行，生成所需的文件和目录。

## 实际应用场景

### 1. 代码开发

```
You: 帮我写一个Python函数，实现快速排序算法
```

### 2. 文档生成

```
You: 写一份项目技术方案，主题是智能客服系统
```

### 3. 数据分析

```
You: 解释什么是机器学习中的监督学习
```

### 4. 创意写作

```
You: 帮我想5个关于人工智能的科技博客标题
```

## 项目结构

```
hermes-agent/
├── main.py              # 主程序文件
├── .env                 # 环境变量配置
├── .env.example         # 环境变量模板
├── .gitignore           # Git忽略配置
├── LICENSE              # MIT开源许可证
├── README.md            # 项目说明
├── docker-compose.yml   # Docker配置
├── Dockerfile           # Docker镜像
├── start.sh             # 启动脚本
└── workspace/           # 工作目录
    ├── calculator/      # 计算器示例
    ├── hello-world/     # Hello World示例
    ├── todo-app/        # 待办事项应用示例
    └── current_task.md  # 任务描述文件
```

## 高级功能

### 1. 模型切换

```
You: /switch deepseek-chat
```

### 2. 任务自动化

创建任务文件后，使用 `--task` 参数自动执行：

```bash
python main.py --task
```

### 3. Docker部署

```bash
docker-compose up -d
```

## 技术栈

- **核心语言**：Python 3.8+
- **网络请求**：requests
- **模型接口**：OpenAI SDK, Ollama API
- **容器化**：Docker
- **配置管理**：dotenv

## 性能优化

- **模型选择**：根据任务复杂度选择合适的模型
- **提示词优化**：使用清晰、具体的任务描述
- **内存管理**：定期清理对话历史，避免内存占用过高
- **网络优化**：使用稳定的网络连接，减少API调用失败

## 故障排除

### 常见问题

1. **模型连接失败**
   - 检查API密钥是否正确
   - 确认网络连接正常
   - 验证模型服务是否运行

2. **任务执行超时**
   - 使用更小的模型
   - 简化任务描述
   - 增加超时时间

3. **文件操作失败**
   - 检查文件权限
   - 确认目录存在
   - 验证路径格式

## 贡献指南

欢迎贡献代码和建议！

1. Fork本项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 许可证

本项目遵循MIT许可证。详见 [LICENSE](LICENSE) 文件。

## 更新日志

### v2.0.0 (2026-04-25)
- **新增DeepSeek API支持**：集成DeepSeek大模型
- **智能任务执行**：自动解析和执行开发任务
- **项目结构优化**：更清晰的代码组织
- **性能提升**：优化模型调用和任务执行

### v1.0.0 (2026-04-25)
- 初始版本发布
- 支持Ollama本地模型
- 基本对话和命令系统
- Docker部署支持

## 联系方式

- **项目主页**：https://github.com/322dfs/Hermes-Agent-With-Trae
- **问题反馈**：https://github.com/322dfs/Hermes-Agent-With-Trae/issues

---

**Hermes Agent - 让AI助手真正为你工作！** 🚀
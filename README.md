# local-ai-agent-setup
基于 Open WebUI 和 Ollama 的个人本地 AI 助理，支持 RAG 知识库、联网搜索和自定义工具调用
# 本地 AI Agent 系统

> 基于 Open WebUI 和 Ollama 的个人本地 AI 助理，支持 RAG 知识库、联网搜索和自定义工具调用。

## 🎯 项目目标

在本地笔记本（RTX 2070 Super）上搭建一套完整的 AI Agent 系统：
- ✅ 本地模型运行（Qwen2.5-7B）
- ✅ 联网搜索（SearXNG）
- ✅ 知识库 RAG（Open WebUI）
- ✅ 自定义工具调用
- ✅ 技能驱动的自动化工作流

## 🏗️ 技术架构

| 组件 | 技术选型 |
|------|----------|
| 本地模型 | Ollama + Qwen2.5-7B |
| Web 界面 | Open WebUI v0.11.0 |
| 联网搜索 | SearXNG（走 Clash 代理） |
| 知识库 | Open WebUI RAG |
| 容器管理 | Docker Compose |

## 📂 目录结构
<img width="363" height="493" alt="image" src="https://github.com/user-attachments/assets/adac813b-c618-42d2-9bd2-2d4f5e862d59" />


## 🚀 快速开始

```bash
# 克隆仓库
git clone https://github.com/Yofixx/local-ai-agent-setup.git
cd local-ai-agent-setup

# 启动服务
docker-compose up -d

# 访问 Open WebUI
http://localhost:3000

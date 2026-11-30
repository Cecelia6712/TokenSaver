<div align="center">



\# 📉 TokenSaver



\*\*An Intelligent Context Compression Engine for LLMs.\*\*

\*\*专为大语言模型设计的智能上下文压缩引擎。\*\*



\[!\[Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)

\[!\[Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io/)

\[!\[License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

\[!\[PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/你的用户名/TokenSaver/pulls)



\*杜绝 `user input too long`，把每一分 API 费用都花在刀刃上。\*



\[快速开始](#-快速开始) • \[核心特性](#-核心特性) • \[架构设计](#-架构设计)



</div>



\---



\## 💡 为什么需要 TokenSaver？



在处理长文档（如学术 PDF、大型源码库）时，LLM 的上下文窗口不仅昂贵，而且充斥着\*\*格式噪声\*\*（排版空格、页眉页脚、重复目录、无用注释）。



\*\*TokenSaver\*\* 是一个开箱即用的 Web 应用，通过底层的正则引擎与词频统计算法，在\*\*不丢失核心语义\*\*的前提下，物理超度文本与代码中的冗余信息。



> \*\*实测数据\*\*：在处理密集的数学公式 PDF 时，可实现 \*\*20% \~ 26%\*\* 的 Token 节省率；处理代码文件（JS/CSS）时，节省率可达 \*\*30%+\*\*。



\---



\## ✨ 核心特性



\- 🧩 \*\*插件化架构 (Plugin Architecture)\*\*：基于 `Extractor` 与 `Processor` 双核驱动，高内聚低耦合。

\- 📄 \*\*PDF 深度清洗\*\*：独创长串目录去重、页眉页脚剔除与断行合并算法，无缝拼接破碎公式。

\- 💻 \*\*Code Minifier\*\*：智能识别代码结构，保护字符串字面量，极限剥离注释与缩进。

\- 📊 \*\*精准 Token 审计\*\*：底层接入 OpenAI `tiktoken` 分词器，实时生成压缩报告。

\- 🐳 \*\*容器化部署\*\*：原生支持 Docker，一键推送到任何云服务器。



\---



\## 📸 界面预览 (Screenshots)



\*(在这里插入你那张 26.3% 节省率的网页截图！)\*



\---



\## 🚀 快速开始 (Quick Start)



\### 本地运行 (Local Deployment)



```bash

\# 1. 克隆仓库

git clone https://github.com/你的用户名/TokenSaver.git

cd TokenSaver



\# 2. 安装依赖

pip install -r requirements.txt



\# 3. 启动应用

streamlit run app.py


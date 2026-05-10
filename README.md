# 🫀 PulseAI · 数字化中医脉诊分析系统

> **2026 智启觉醒 · AI Coding 大赛参赛作品**
> 
> 本项目是一款融合传统中医理论与现代信号处理技术的数字化脉诊平台。通过 AI 算法对脉搏信号进行实时特征提取与多维度分析，致力于实现中医脉象诊断的标准化与可视化。

---

## 🚀 项目核心亮点 (Highlights)

* **⚡ 云端原生部署**: 深度集成 CloudStudio 云端开发环境，实现从代码托管到线上运行的全链路闭环。
* **🧬 AI 信号处理**: 基于 Python 开发的核心算法，能够精准提取脉搏波峰（Peaks）、计算心率（BPM）并分析平均振幅（Amplitude）。
* **🎨 赛博大屏可视化**: 采用 ECharts 构建响应式数据看板，以高度直观的动态曲线展示中医脉象波动。
* **🔗 前后端分离架构**: 采用 FastAPI 构建高性能异步接口，支持数据的高效传输与跨域调用。

## 🛠️ 技术栈 (Tech Stack)

* **后端引擎**: Python 3.11+ / FastAPI / Uvicorn (负责算法逻辑)
* **前端展示**: JavaScript / HTML5 / CSS3 (赛博朋克 UI 框架)
* **数据可视化**: Apache ECharts 5.x
* **云原生环境**: CloudStudio (集成化部署)
* **代码托管**: GitHub

## 📂 项目结构 (Structure)

```text
.
├── PulseAI/
│   ├── run.py              # 后端服务启动入口
│   ├── requirements.txt     # 项目依赖清单
│   ├── api/                # API 路由定义
│   ├── models/             # 脉搏分析核心算法
│   └── web/                # 前端可视化大屏
│       └── index.html      # 系统主界面
└── README.md               # 项目说明文档

⚡ 快速启动 (Quick Start)

1. 环境配置
在终端执行以下命令进入项目并安装依赖：
bash
cd PulseAI
pip install -r requirements.txt
2. 启动后端大脑
执行运行脚本启动分析引擎：
python run.py
3. 连接赛博前端
打开 web/index.html。
找到 API_URL 变量。
将其替换为 CloudStudio 端口管理生成的 8000 端口 预览地址
📊 算法逻辑简述
系统通过高斯滤波对原始脉搏波数据进行预处理，利用动态阈值算法捕捉压力信号波峰。其中核心心率计算公式为：

![Formula](https://render.githubusercontent.com/render/math?math=BPM%20%3D%20%5Cfrac%7B60%20%5Ctimes%20SampleRate%7D%7BMeanInterval%7D)

# 🏠 HouseWatch - 贝壳房源智能监控系统

基于 AI 驱动的贝壳找房房源智能监控与分析平台，自动采集二手房/新房/租房信息，深度分析房源性价比和投资价值，实时推送通知。

## ✨ 核心功能

- **🔍 智能监控** - 多任务并发监控贝壳房源，支持二手房/新房/租房
- **🤖 AI 分析** - 自然语言创建任务，AI 深度分析房源性价比和投资潜力
- **📊 精准筛选** - 城市/区域/价格/面积/户型/楼层/朝向/装修多维度筛选
- **💰 价格追踪** - 房源价格变动趋势记录与可视化展示
- **🔔 即时通知** - 支持 ntfy.sh、企业微信、Bark、Telegram、Webhook 多渠道推送
- **⏰ 定时调度** - Cron 表达式灵活配置监控周期
- **📈 数据可视化** - 仪表盘统计、价格趋势图、AI 分析报告
- **🐳 容器化部署** - Docker 一键部署

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI + Uvicorn |
| 爬虫 | Playwright (Chromium 无头浏览器) |
| AI | OpenAI 兼容 API (多模态模型) |
| 数据库 | SQLite (WAL 模式) |
| 调度 | APScheduler |
| 前端 | Vue 3 + TypeScript + Vite + Tailwind CSS |
| 部署 | Docker + Docker Compose |

## 🚀 快速开始

### Docker 部署 (推荐)

```bash
# 1. 克隆项目
git clone <repo-url>
cd housewatch

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 AI API Key 等配置

# 3. 启动服务
docker-compose up -d

# 4. 访问 http://localhost:8765
```

### 本地开发

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. 安装依赖
pip install -r requirements.txt
playwright install chromium

# 3. 配置环境变量
cp .env.example .env

# 4. 启动服务
python -m uvicorn src.app:app --host 0.0.0.0 --port 8765 --reload
```

## 📁 项目结构

```
housewatch/
├── src/                          # 后端源码
│   ├── app.py                    # FastAPI 入口
│   ├── scraper.py                # 贝壳爬虫
│   ├── parsers.py                # 页面解析器
│   ├── ai_handler.py             # AI 分析
│   ├── api/routes/               # API 路由
│   ├── domain/models/            # 领域模型
│   ├── services/                 # 业务服务
│   └── infrastructure/           # 基础设施
├── web-ui/                       # Vue 3 前端
├── prompts/                      # Prompt 模板
├── data/                         # SQLite 数据 (运行时)
├── logs/                         # 日志 (运行时)
├── .env.example                  # 环境变量示例
├── requirements.txt              # Python 依赖
├── Dockerfile                    # Docker 构建
└── docker-compose.yml            # 容器编排
```

## ⚙️ 配置说明

编辑 `.env` 文件配置以下核心参数：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| AI_BASE_URL | AI API 地址 | https://api.openai.com/v1 |
| AI_API_KEY | AI API Key | - |
| AI_MODEL | AI 模型名称 | gpt-4o |
| SCRAPER_HEADLESS | 无头浏览器模式 | true |
| SCRAPER_REQUEST_INTERVAL | 请求间隔(秒) | 3 |
| LOGIN_USERNAME | 登录用户名 | admin |
| LOGIN_PASSWORD | 登录密码 | admin123 |

## 📄 License

MIT

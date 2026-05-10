# AI Digital Twin IP 孵化器

## 项目概览
将个人经验转化为可交互、可变现的AI数字分身SaaS平台。

## 技术栈
- **后端**: Python FastAPI + LangGraph + PostgreSQL + Milvus
- **前端**: React + Next.js + Tailwind
- **AI**: DeepSeek/Qwen + BGE-M3 + FunASR
- **部署**: Docker Compose → Kubernetes

## 项目结构
```
backend/
├── main.py                    # FastAPI 入口
├── common/                    # 公共模块 (config/auth/exceptions)
├── infrastructure/            # 基础设施 (database/cache/storage/mq)
├── services/                  # 业务微服务
│   ├── user_service/          # 用户与认证
│   ├── avatar_service/        # 数字分身管理
│   ├── content_service/       # 内容采编与知识库
│   ├── conversation_service/  # 对话与WebSocket
│   └── order_service/         # 订单支付
└── ai/                        # AI核心
    ├── agent-orchestrator/    # LangGraph Agent编排
    ├── rag-pipeline/          # RAG检索生成
    ├── style-encoder/         # 风格特征编码
    ├── consistency-monitor/   # 人设一致性监控
    └── inference-service/     # LLM推理服务
frontend/
├── admin/                     # Web管理端 (React+AntD)
├── user-web/                   # 用户端 (Next.js)
└── miniapp/                    # 微信小程序 (Taro)
deploy/
├── docker-compose/             # 开发环境
└── scripts/                    # 运维脚本
```

## 核心命令
- `make dev` — 启动开发服务器
- `make db-up` — 启动基础设施 (PostgreSQL/Redis/Milvus)
- `make test` — 运行测试
- `make lint` — 代码检查

## 架构文档
详见 `docs/architecture.md`

## 开发规范
- Python 3.11+, FastAPI
- SQLAlchemy 2.0 async ORM
- Alembic 数据库迁移
- Ruff 代码检查 + Black 格式化
- 所有业务逻辑在 service 层，API 路由在 router 层

## Phase 1 MVP 状态
- [x] 架构设计文档
- [x] 后端骨架搭建 (FastAPI + SQLAlchemy async)
- [x] 数据模型定义 (6张核心表)
- [x] 数据库迁移脚本 (Alembic)
- [x] 用户注册/登录 API
- [x] 数字分身 CRUD API
- [x] 内容采编完整管道 (上传→ASR→分块→索引)
- [x] 内容管理 REST API (上传/文本/URL导入/列表/删除/重建)
- [x] Agent + RAG 对话 (LangGraph v2)
- [x] WebSocket 实时通信 (含参数校验)
- [x] DeepSeek LLM 集成 + 降级策略
- [x] FunASR 语音识别集成 (Paraformer-large)
- [x] Milvus 向量检索集成
- [x] MinIO 对象存储
- [x] 风格档案提取 (统计特征, 自动从知识库提取)
- [x] 人设一致性监控 (4维度评分 + 分级阻断)
- [x] 分布式锁 (Redis)
- [x] JWT 认证
- [x] Redis 缓存封装
- [x] 请求日志中间件
- [x] Docker Compose 完整部署 (含backend服务)
- [x] 单元测试 (style_encoder + consistency + order)
- [x] 前端管理端 (React + Ant Design, 6个页面)
- [x] 前端用户端 (Next.js, 发现页+聊天+购买)
- [x] 订单支付服务 (微信支付/余额/模拟, 分账结算)
- [x] CI/CD 配置 (GitHub Actions: lint+test+build)
- [x] 微信小程序 (Taro, 首页+聊天页)
- [x] 全局代码质量: Python导入路径修复 (dash→underscore)
- [ ] ASR音频处理集成
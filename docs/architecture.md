# AI数字分身IP孵化器 —— 系统架构设计文档

> 版本: v1.0 | 日期: 2026-05-10 | 状态: 草案

---

## 目录

1. [系统概述](#1-系统概述)
2. [系统架构总览](#2-系统架构总览)
3. [核心模块设计](#3-核心模块设计)
4. [数据架构](#4-数据架构)
5. [部署与运维](#5-部署与运维)
6. [API设计](#6-api设计)
7. [安全与合规](#7-安全与合规)
8. [实施路线图](#8-实施路线图)

---

## 1. 系统概述

### 1.1 产品定位

AI数字分身IP孵化器是一个将个人经验转化为可交互、可变现数字资产的SaaS平台。目标用户包括：资深导游、退休教师、非遗传承人、行业专家、时间有限的KOL等拥有独特人生经历或专业技能的人群。

### 1.2 核心价值主张

- **经验资产化**: 将隐性知识转化为可规模化的数字服务
- **风格克隆**: 不仅复制知识，更复现人格特质和交流风格
- **低成本运营**: 单分身初始投入 5,000-20,000 元，后期边际成本趋零
- **多元变现**: 付费问答、在线课程、个性化咨询多种收入模式

### 1.3 技术选型原则

- 优先使用开源组件，降低License成本
- 适配中文场景（中文分词、中文向量模型、中文LLM）
- 模块化设计，每个模块可独立部署和扩展
- 安全合规，满足《个人信息保护法》要求

---

## 2. 系统架构总览

### 2.1 分层架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         接入层 (Access Layer)                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ Web客户端      │  │ 微信小程序   │  │ Mobile H5     │  │ OpenAPI/SDK  │    │
│  │ (React)       │  │ (Taro/uni-)  │  │ (Mobile Web)  │  │ (对外接口)    │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
│         │                 │                 │                 │             │
│         └────────────┬────┴─────────────────┴─────────────────┘             │
│                      │                                                       │
│  ┌───────────────────▼───────────────────────────────────────────────────┐  │
│  │                    API Gateway (Nginx/APISIX)                         │  │
│  │              负载均衡 | 限流 | 认证 | 路由 | 日志                       │  │
│  └───────────────────┬───────────────────────────────────────────────────┘  │
└──────────────────────┼──────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────────────────┐
│                        业务服务层 (Business Services)                        │
│                                                                             │
│  ┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌──────────────┐    │
│  │用户服务        │ │数字分身服务    │ │内容采编服务    │ │订单支付服务  │    │
│  │user-service   │ │avatar-service │ │content-service│ │order-service │    │
│  │               │ │               │ │               │ │              │    │
│  │· 注册/认证    │ │· 分身创建/配置│ │· 多格式采集   │ │· 订单管理    │    │
│  │· 角色权限     │ │· 知识库绑定   │ │· 内容处理流水 │ │· 支付集成    │    │
│  │· IP主入驻     │ │· 对话会话管理 │ │· 向量化索引   │ │· 分账结算    │    │
│  └───────┬───────┘ └───────┬───────┘ └───────┬───────┘ └──────┬─────┘    │
│          │                 │                 │                 │           │
│  ┌───────▼───────┐ ┌───────▼───────┐ ┌───────▼───────┐                   │
│  │风格建模服务    │ │人设一致性服务  │ │推荐与发现服务  │                   │
│  │style-service  │ │consistency-svc│ │discovery-svc  │                   │
│  │               │ │               │ │               │                   │
│  │· 语调特征提取 │ │· 输出一致性   │ │· 分身发现     │                   │
│  │· 表达习惯学习 │ │   评分        │ │· 个性化推荐   │                   │
│  │· 风格向量编码 │ │· 偏差告警     │ │· 热度排行     │                   │
│  └───────────────┘ └───────────────┘ └───────────────┘                   │
└─────────────────────────────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────────────────┐
│                        AI服务层 (AI Services)                                │
│                                                                             │
│  ┌─────────────────────────────┐  ┌─────────────────────────────┐         │
│  │  Agent编排引擎               │  │  模型推理服务                │         │
│  │  agent-orchestrator         │  │  inference-service           │         │
│  │                             │  │                             │         │
│  │  · LangGraph工作流编排      │  │  · LLM推理 (Qwen/DeepSeek)  │         │
│  │  · 对话状态管理             │  │  · Embedding生成             │         │
│  │  · 工具调用(Tool Calling)   │  │  · Rerank排序                │         │
│  │  · 多轮记忆管理             │  │  · 风格生成控制              │         │
│  │  · 付费/免费路由            │  │  · 内容审核过滤              │         │
│  └──────────────┬──────────────┘  └──────────────┬──────────────┘         │
│                 │                                │                          │
│  ┌──────────────▼────────────────────────────────▼──────────────┐         │
│  │                     RAG检索增强生成管道                        │         │
│  │                     rag-pipeline                              │         │
│  │                                                               │         │
│  │  Query → 意图识别 → 多路召回 → 融合排序 → 上下文组装 → 生成   │         │
│  └───────────────────────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────────────────┐
│                        数据基础层 (Data Infrastructure)                      │
│                                                                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐       │
│  │ PostgreSQL   │ │ Redis        │ │ Milvus       │ │ MinIO        │       │
│  │ (业务数据)   │ │ (缓存/会话)  │ │ (向量存储)   │ │ (对象存储)   │       │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘       │
│  ┌──────────────┐ ┌──────────────┐                                          │
│  │ RabbitMQ     │ │ Elasticsearch│                                          │
│  │ (消息队列)   │ │ (全文搜索)   │                                          │
│  └──────────────┘ └──────────────┘                                          │
└─────────────────────────────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────────────────┐
│                       运维与监控层 (DevOps)                                  │
│                                                                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐       │
│  │ Prometheus   │ │ Grafana      │ │ ELK/Fluentd  │ │ Jaeger       │       │
│  │ (指标采集)   │ │ (可视化)     │ │ (日志收集)   │ │ (链路追踪)   │       │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘       │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 数据流

#### 内容采编与知识库构建流

```
IP主原始内容(文本/音频/视频)
  → 内容采编服务(content-service): 格式识别与预处理
  → ASR引擎(FunASR): 音频/视频转文字
  → 内容处理流水线:
      ├─ 文本清洗与结构化
      ├─ 智能分段(按语义/话题)
      ├─ Embedding生成(BGE-M3)
      └─ 向量存入Milvus
  → 风格特征提取(style-service):
      ├─ 语调特征(tone analysis)
      ├─ 句式偏好(sentence pattern)
      └─ 风格向量编码 → PostgreSQL
  → 知识库就绪，数字分身可激活
```

#### 互动对话流

```
用户发起对话/提问
  → WebSocket连接 → avatar-service
  → 意图分类: 付费 or 免费?
      ├─ 免费: 基础寒暄/预设FAQ
      └─ 付费: 校验订单状态 → agent-orchestrator
  → Agent编排:
      ├─ 查询改写与扩展
      ├─ RAG多路召回(向量 + 关键词 + 知识图谱)
      ├─ 融合排序(reranker)
      ├─ 风格注入(style prompt template)
      └─ LLM生成(含风格控制参数)
  → 人设一致性检测(consistency-svc):
      ├─ 风格向量相似度对比
      └─ 偏差超过阈值 → 重写或告警
  → 流式返回用户(SSE/WebSocket streaming)
  → 对话存档 → 分析仪表盘
```

#### 支付与分账流

```
用户发起购买请求
  → order-service: 创建订单
  → 调用支付网关(微信支付/支付宝)
  → 支付回调验证
  → 更新订单状态
  → 按周期结算:
      ├─ 计算分账比例(平台:IP主)
      ├─ 生成结算单
      └─ 调用分账API
  → IP主可提现
```

### 2.3 技术栈

| 层次 | 组件 | 技术选型 | 说明 |
|------|------|---------|------|
| 前端 | Web管理端 | React 18 + Ant Design 5 + Zustand | 成熟的企业级UI库 |
| 前端 | 用户端 | Next.js 14 (SSR) + Tailwind CSS | SEO友好, 性能优秀 |
| 前端 | 微信小程序 | Taro 3.x + NutUI | 跨端框架, 一套代码多端 |
| 后端 | API框架 | Python FastAPI + Pydantic v2 | 高性能异步, 自动文档 |
| 后端 | Agent编排 | LangGraph + LangChain | 状态图工作流, 工具调用 |
| 后端 | 任务队列 | Celery + RabbitMQ | 异步内容处理 |
| AI | 大语言模型 | Qwen3-72B / DeepSeek-V3 | 中文能力强, 开源可自部署 |
| AI | Embedding模型 | BGE-M3 / text2vec-large-chinese | 中文向量化SOTA |
| AI | Reranker | BGE-Reranker-v2-m3 | 召回结果重排序 |
| AI | 语音识别 | FunASR (Paraformer-large) | 阿里达摩院, 中文ASR最优 |
| AI | 语音合成 | GPT-SoVITS / CosyVoice | 少样本声音克隆, 支持中文 |
| AI | Agent框架备选 | Dify / FastGPT | 可视化的AI应用构建平台 |
| 向量库 | 向量数据库 | Milvus 2.4+ | 分布式, 十亿级向量检索 |
| 数据库 | 关系型 | PostgreSQL 16 + pgvector | 兼顾业务数据与轻量向量 |
| 缓存 | 缓存 | Redis 7 + RediSearch | 会话缓存, 实时计数 |
| 搜索 | 搜索引擎 | Elasticsearch 8 | 全文搜索, 日志分析 |
| 存储 | 对象存储 | MinIO (自部署) / 阿里云OSS | S3兼容, 多媒体文件存储 |
| 消息 | 消息队列 | RabbitMQ | 异步解耦, 可靠投递 |
| 网关 | API网关 | APISIX / Nginx | 高性能, 插件丰富 |
| 容器 | 容器编排 | Docker Compose (初期) → K8s (后期) | 渐进式架构演进 |
| 监控 | 可观测性 | Prometheus + Grafana + Jaeger | 全链路监控 |
| DevOps | CI/CD | GitHub Actions + ArgoCD | GitOps流程 |

---

## 3. 核心模块设计

### 3.1 知识库模块 (Knowledge Base Module)

#### 3.1.1 多格式内容采集

```
content-ingestion/
├── connectors/
│   ├── text_connector.py      # txt/markdown/pdf/docx导入
│   ├── audio_connector.py     # mp3/wav/m4a音频导入
│   ├── video_connector.py     # mp4/mov视频导入
│   ├── url_connector.py       # 公众号文章/网页抓取
│   └── social_connector.py    # 社交媒体API对接(微博/知乎/小红书)
├── processors/
│   ├── asr_processor.py       # FunASR语音转文字
│   ├── ocr_processor.py       # PaddleOCR图片文字提取
│   ├── clean_processor.py     # 文本清洗(去噪/去重/格式化)
│   └── diarization.py         # 说话人分离(多方对话场景)
└── pipeline.py                # Celery异步处理管道
```

**采集策略**:

- **文本内容**: 直接解析，支持公众号合集链接一键导入
- **音频内容**: FunASR (Paraformer-large) 进行中文ASR，输出带时间戳文本
- **视频内容**: 提取音频轨道 → ASR + 关键帧提取 → OCR补充字幕
- **现场录制**: 平台提供录音小程序，IP主可直接口述录制内容

#### 3.1.2 分块策略

采用混合分块策略：

| 内容类型 | 分块策略 | 块大小 | 重叠 |
|---------|---------|--------|------|
| 叙述性文章 | 按段落 + 语义边界 | 512 tokens | 64 tokens |
| 对话/访谈 | 按Q&A对切分 | 单轮对话 | 50 tokens |
| 教程/知识 | 按主题/步骤 | 1024 tokens | 128 tokens |
| 短回答 | 保持完整性 | 不切分 | 0 |
| 长视频字幕 | 按场景/时间窗口 | 30秒窗口 | 5秒 |

#### 3.1.3 向量存储方案

**主存储: Milvus**

```yaml
# Milvus Collection Schema
collection_name: knowledge_chunks
fields:
  - id: VARCHAR (primary)
  - chunk_text: VARCHAR (max_length=65535)
  - embedding: FLOAT_VECTOR (dim=1024)  # BGE-M3输出维度
  - avatar_id: VARCHAR (分区键)
  - content_type: VARCHAR
  - source_url: VARCHAR
  - created_at: TIMESTAMP
  - topic_tags: ARRAY<VARCHAR>

index:
  index_type: IVF_FLAT
  metric_type: COSINE
  nlist: 128

partition_key: avatar_id  # 按数字分身分区, 实现租户隔离
```

**辅助存储**: PostgreSQL + pgvector 用于轻量级场景和开发环境

### 3.2 风格/语调模型 (Tone & Style Model)

#### 3.2.1 风格维度

| 维度 | 描述 | 提取方法 |
|------|------|---------|
| 语调 (Tone) | 正式/亲切/幽默/严肃 | LLM分类 + 情感分析 |
| 句式偏好 | 长短句比例, 修辞手法 | 统计特征 + 句法分析 |
| 词汇特征 | 高频词, 口头禅, 方言词 | TF-IDF + LLM辅助标注 |
| 互动模式 | 是否反问, 引用习惯, 称呼偏好 | 对话结构分析 |
| 观点倾向 | 价值观, 常用论据模式 | LLM摘要提取 |
| 语气词 | 呢/吧/啊/嘛等使用频率 | N-gram统计 |
| 叙事结构 | 总分总/时间线/问题导向 | 篇章结构分析 |

#### 3.2.2 风格编码流程

```
原始语料 (≥ 5000字确保效果)
  │
  ├─→ 维度1: 统计特征提取
  │     ├─ 词频统计 (jieba分词后)
  │     ├─ 句式长度分布
  │     ├─ 标点使用偏好
  │     └─ 语气词频率
  │
  ├─→ 维度2: LLM风格标注
  │     └─ Prompt: "请分析以下文本的写作风格: ..."
  │        输出: 结构化JSON风格档案
  │
  ├─→ 维度3: 风格向量编码
  │     └─ 768维风格向量 → PostgreSQL
  │
  └─→ 风格档案 (Style Profile) → PostgreSQL
```

#### 3.2.3 风格注入

在生成阶段，将风格档案注入到System Prompt中:

```python
STYLE_SYSTEM_PROMPT = """你正在扮演{avatar_name}，请严格遵循以下风格设定：

## 人物背景
{avatar_background}

## 语调特征
- 整体语调: {tone_description}
- 句式偏好: {sentence_style}
  - 平均句长: {avg_sentence_length}字
  - 常用句式: {common_sentence_patterns}

## 词汇风格
- 高频词汇: {high_freq_words}
- 口头禅: {catchphrases}
- 避免使用: {avoided_words}

## 互动风格
- 称呼习惯: {address_style}
- 互动模式: {interaction_pattern}

## 输出约束
- 回答长度: 倾向{preferred_response_length}
- 必须使用口语化表达，切忌AI般的书面语

## 知识边界
- 对于不确定的问题，使用{coping_strategy}方式回应
- 严禁编造事实，不确定时应坦诚表达
"""
```

#### 3.2.4 风格微调

对于预算充足(靠近20,000元)的项目，可使用LoRA微调:

- 基座模型: Qwen3-7B (消费级显卡可部署)
- 微调数据: IP主精选问答对 (50-200对)
- 微调工具: LLaMA-Factory / Unsloth
- 成本: 算力 ~500-1000元 (云GPU按时租赁)
- 部署: vLLM推理加速

### 3.3 Agent框架 (Agent Framework)

#### 3.3.1 框架选型: LangGraph

选择 LangGraph 作为核心Agent编排框架:

- **状态图模型**: 对话流程天然适合有状态图(StateGraph)表达
- **可控性强**: 相比AutoGen的自主多Agent，LangGraph的显式流程更可控
- **流式支持**: 原生支持streaming，适合对话场景
- **工具生态**: 与LangChain工具链无缝集成
- **可自部署**: 无需依赖外部服务

备选方案: Dify (可视化编排, 适合运营人员配置简单场景)

#### 3.3.2 Agent状态图设计

```
┌──────────────────────────────────────────────────┐
│                  AgentStateGraph                 │
│                                                  │
│  ┌──────────┐    ┌──────────────────────┐       │
│  │  START    │───>│  意图识别节点         │       │
│  └──────────┘    │  (Intent Classifier)  │       │
│                  └──────┬───────────────┘       │
│                         │                        │
│         ┌───────────────┼───────────────┐        │
│         ▼               ▼               ▼        │
│  ┌───────────┐  ┌─────────────┐  ┌──────────┐   │
│  │ 免费寒暄   │  │ 付费问答     │  │ 功能指令  │   │
│  │ (Chat)    │  │ (Paid Q&A)  │  │ (Cmd)    │   │
│  └─────┬─────┘  └──────┬──────┘  └────┬─────┘   │
│        │               │               │         │
│        ▼               ▼               ▼         │
│  ┌───────────┐  ┌─────────────┐  ┌──────────┐   │
│  │ 通用LLM    │  │ RAG管道      │  │ 预约/课程 │   │
│  │ 直接回复   │  │ + 付费校验   │  │ 浏览     │   │
│  └─────┬─────┘  └──────┬──────┘  └────┬─────┘   │
│        │               │               │         │
│        │         ┌─────▼─────┐         │         │
│        │         │ 人设一致性 │         │         │
│        │         │  检查节点  │         │         │
│        │         └─────┬─────┘         │         │
│        │               │               │         │
│        ▼               ▼               ▼         │
│  ┌──────────────────────────────────────────┐    │
│  │         响应生成 & 流式输出               │    │
│  │         (Response Generation)            │    │
│  └──────────────────────────────────────────┘    │
└──────────────────────────────────────────────────┘
```

#### 3.3.3 工具集成

| 工具名称 | 功能 | 典型场景 |
|---------|------|---------|
| `search_knowledge` | 搜索个人知识库 | 专业领域问题 |
| `check_calendar` | 查询IP主可预约时间 | 咨询预约 |
| `book_appointment` | 创建预约 | 一对一咨询 |
| `get_course_info` | 获取在线课程信息 | 课程推荐 |
| `record_question` | 记录待回答问题 | 离线处理 |
| `send_notification` | 通知IP主 | 高价值问题 |
| `share_article` | 分享历史文章/视频 | 内容分发 |
| `collect_feedback` | 收集用户反馈 | 质量改进 |

### 3.4 人设一致性监控 (Personality Consistency Monitor)

#### 3.4.1 多维度评分

```
一致性评分 = 0.35*风格向量相似度 + 0.35*LLM判定分 + 0.15*口头禅命中率 + 0.15*用户反馈
```

#### 3.4.2 在线检测流程

| 评分区间 | 处理方式 |
|---------|---------|
| ≥ 0.80 | 正常输出 |
| 0.60-0.80 | 标记审查, 仍输出但记录 |
| < 0.60 | 触发重写 (修改temperature/prompt) |
| < 0.40 | 阻断输出, 使用备用回复 |

#### 3.4.3 离线批量审计

- 每日凌晨批量分析昨日对话
- 生成一致性报告发送给IP主
- IP主可标注"正确/错误"，形成反馈闭环
- 累积标注数据用于风格模型微调

### 3.5 变现层 (Monetization Layer)

#### 3.5.1 变现产品矩阵

| 产品类型 | 定价范围 (RMB) |
|---------|---------------|
| 付费问答 | 5-200元/次 |
| 月度订阅 | 19-199元/月 |
| 在线课程 | 49-499元 |
| 一对一咨询 | 100-1000元/次 |
| 年度会员 | 199-1999元/年 |

#### 3.5.2 分账模型

```yaml
默认分账比例 (可协商):
  平台: 30%
  IP主: 70%

结算周期:
  - 个人用户: 月结 (累计满100元)
  - 机构用户: 月结 (累计满1000元)

提现方式:
  - 微信支付企业付款
  - 银行卡转账
```

#### 3.5.3 支付集成

- **支付渠道**: 微信支付(JSAPI/小程序/H5) + 支付宝
- **风控**: 异常交易检测, 退款管理, 争议处理

---

## 4. 数据架构

### 4.1 核心数据模型

#### 4.1.1 用户/IP主 (users)

```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    open_id         VARCHAR(128) UNIQUE,
    union_id        VARCHAR(128),
    nickname        VARCHAR(64) NOT NULL,
    avatar_url      VARCHAR(512),
    phone           VARCHAR(20),
    role            VARCHAR(20) DEFAULT 'user', -- 'user' | 'ip_owner' | 'admin'
    
    -- IP主专属字段
    real_name       VARCHAR(32),
    id_card         VARCHAR(18) ENCRYPTED,     -- 加密存储
    bio             TEXT,
    expertise_tags  JSONB DEFAULT '[]',
    verified_status VARCHAR(20) DEFAULT 'pending',
    
    -- 钱包
    balance         DECIMAL(12,2) DEFAULT 0,
    total_income    DECIMAL(12,2) DEFAULT 0,
    
    status          VARCHAR(20) DEFAULT 'active',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
```

#### 4.1.2 数字分身 (avatars)

```sql
CREATE TABLE avatars (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id        UUID NOT NULL REFERENCES users(id),
    name            VARCHAR(64) NOT NULL,
    avatar_url      VARCHAR(512),
    greeting        TEXT,
    description     TEXT,
    
    status          VARCHAR(20) DEFAULT 'building',  -- building/active/paused/archived
    visibility      VARCHAR(20) DEFAULT 'public',
    
    style_profile   JSONB,                          -- 完整风格档案JSON
    
    knowledge_stats JSONB DEFAULT '{
        "total_chunks": 0, "total_tokens": 0,
        "content_sources": [], "last_updated": null
    }',
    
    pricing_config  JSONB DEFAULT '{
        "qa_price": 0, "subscription_monthly": 0,
        "subscription_yearly": 0, "consultation_price": 0,
        "free_daily_quota": 3
    }',
    
    system_prompt   TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
```

#### 4.1.3 知识库内容 (knowledge_chunks)

```sql
CREATE TABLE content_sources (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    avatar_id       UUID NOT NULL REFERENCES avatars(id),
    source_type     VARCHAR(20) NOT NULL, -- text/audio/video/url
    source_url      VARCHAR(1024),
    file_path       VARCHAR(1024),         -- MinIO文件路径
    original_text   TEXT,
    word_count      INTEGER,
    duration_secs   INTEGER,
    process_status  VARCHAR(20) DEFAULT 'pending',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE knowledge_chunks (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    avatar_id       UUID NOT NULL REFERENCES avatars(id),
    source_id       UUID REFERENCES content_sources(id),
    chunk_index     INTEGER NOT NULL,
    chunk_text      TEXT NOT NULL,
    token_count     INTEGER,
    embedding_id    VARCHAR(64),            -- Milvus中的对应ID
    content_type    VARCHAR(20),
    topic_tags      JSONB DEFAULT '[]',
    quality_score   FLOAT DEFAULT 1.0,
    usage_count     INTEGER DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

#### 4.1.4 对话记录 (conversations) 与 订单 (orders)

```sql
CREATE TABLE conversations (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    avatar_id         UUID NOT NULL REFERENCES avatars(id),
    user_id           UUID NOT NULL REFERENCES users(id),
    session_id        VARCHAR(64) NOT NULL,
    user_message      TEXT NOT NULL,
    ai_response       TEXT,
    intent            VARCHAR(32),
    consistency_score FLOAT,
    style_deviation   BOOLEAN DEFAULT FALSE,
    is_paid           BOOLEAN DEFAULT FALSE,
    order_id          UUID,
    user_rating       INTEGER,
    token_usage       JSONB,
    latency_ms        INTEGER,
    created_at        TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE orders (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_no        VARCHAR(32) UNIQUE NOT NULL,
    user_id         UUID NOT NULL REFERENCES users(id),
    avatar_id       UUID NOT NULL REFERENCES avatars(id),
    product_type    VARCHAR(20) NOT NULL,  -- qa/subscription/course/consultation
    amount          DECIMAL(10,2) NOT NULL,
    pay_channel     VARCHAR(20),           -- wechat/alipay
    pay_status      VARCHAR(20) DEFAULT 'pending',
    pay_time        TIMESTAMPTZ,
    transaction_id  VARCHAR(64),
    split_ratio     JSONB DEFAULT '{"platform": 30, "ip_owner": 70}',
    split_status    VARCHAR(20) DEFAULT 'pending',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### 4.2 多媒体存储策略 (MinIO)

```
MinIO Bucket设计:
├── raw-content/{avatar_id}/
│   ├── audio/                   # 原始音频文件
│   ├── video/                   # 原始视频文件
│   └── documents/               # 原始文档
├── processed/{avatar_id}/
│   ├── transcripts/             # ASR转写文本
│   ├── thumbnails/              # 视频缩略图
│   └── exports/                 # 导出文件
├── avatars/{avatar_id}/
│   ├── profile.jpg
│   └── tts_voice_samples/       # TTS声音样本
└── temp/                        # 临时文件(24h自动清理)
```

---

## 5. 部署与运维

### 5.1 初期部署架构

```
┌─────────────────────────────────────┐
│         云服务器 (2台)               │
│                                      │
│  Server 1 (4核16G, 500G SSD)        │
│    ├─ Nginx (API网关 + 静态资源)     │
│    ├─ FastAPI 服务 (uvicorn)         │
│    ├─ Celery Worker (内容处理)      │
│    ├─ Redis                          │
│    └─ PostgreSQL                     │
│                                      │
│  Server 2 (4核16G, 500G SSD)        │
│    ├─ Milvus (standalone)            │
│    ├─ Elasticsearch                  │
│    ├─ MinIO                          │
│    └─ RabbitMQ                       │
│                                      │
│  GPU算力 (按需租用):                  │
│    ├─ LLM推理: AutoDL               │
│    ├─ ASR: 阿里云语音服务            │
│    └─ 微调: 按任务租用A100          │
└─────────────────────────────────────┘

初期月成本估算:
  云服务器:      ~2,000元
  GPU算力(共享): ~800元
  带宽与流量:    ~500元
  对象存储:      ~200元
  LLM API:       ~500元
  ASR API:       ~300元
  ─────────────────────
  合计:          ~4,300元/月
```

### 5.2 分预算服务方案

| 预算级别 | 5,000元(基础版) | 10,000元(标准版) | 20,000元(高级版) |
|---------|----------------|-----------------|-----------------|
| 知识库 | 文本+链接采集 | +音频ASR | +视频处理 |
| LLM | DeepSeek API | +自部署7B | +72B模型/独享实例 |
| TTS | 通用配音 | GPT-SoVITS少样本 | CosyVoice专属声线 |
| 一致性 | 向量+规则 | +LLM Judge | +LoRA微调 |
| 交互 | 文字对话 | +语音输入 | +语音输出(拟声) |
| 边界成本/月 | ~30元 | ~80元 | ~200元 |

### 5.3 扩展策略

| 阶段 | 分身数量 | 部署方式 | 关键变化 |
|------|---------|---------|---------|
| Phase 1 | 0-100 | Docker Compose | Milvus Standalone, LLM用API |
| Phase 2 | 100-1000 | K3s K8s | Milvus Cluster, 自部署LLM |
| Phase 3 | 1000+ | 完整K8s | 微服务拆分, 分库分表, 多地域 |

---

## 6. API设计

### 6.1 RESTful API

| 服务 | 核心端点 | 说明 |
|------|---------|------|
| 用户服务 | `/api/v1/users` | 注册、认证、IP主申请、钱包 |
| 数字分身 | `/api/v1/avatars` | CRUD、激活/暂停、发现广场 |
| 内容采编 | `/api/v1/avatars/{id}/content` | 上传、导入URL、知识库重建 |
| 对话服务 | `/api/v1/conversations` | 会话管理、消息发送、评价 |
| 订单支付 | `/api/v1/orders` | 创建订单、支付、退款、分账 |
| 风格管理 | `/api/v1/avatars/{id}/style` | 风格档案、一致性报告、反馈 |

### 6.2 WebSocket实时通信

**端点**: `ws://{host}/ws/chat/{session_id}`

**消息协议**:

客户端 → 服务端: `message`(用户输入) / `stop`(停止生成) / `ping`

服务端 → 客户端: `thinking`(状态提示) → `token`(流式token) → `complete`(完成+元数据) / `payment_required`(付费提示) / `error`

### 6.3 统一响应格式

```json
{
  "code": 0,
  "message": "success",
  "data": { ... },
  "request_id": "uuid-v4",
  "timestamp": 1715356800
}
```

---

## 7. 安全与合规

| 措施 | 实现方式 |
|------|---------|
| 个人信息加密 | 身份证号 AES-256-GCM 加密, 密钥通过KMS管理 |
| 数据隔离 | 按 avatar_id 分区, 用户间数据严格隔离 |
| 传输加密 | 全链路 HTTPS/TLS 1.3 + WSS |
| 数据删除 | 用户注销后30天内物理删除所有数据 |
| 内容审核 | 三级防线: 敏感词实时过滤 → AI审核API → 人工审核 |
| 支付安全 | 回调签名验证, 金额服务端计算, order_no唯一索引防重 |
| 合规依据 | 《个人信息保护法》《数据安全法》 |

---

## 8. 实施路线图

### Phase 1: MVP (4-6周, 2-3人)

```
目标: 创建第一个可交互的数字分身
范围:
  ✓ 用户注册/认证 (微信登录)
  ✓ 文本内容上传 + 知识库构建
  ✓ 基础RAG对话 (DeepSeek API)
  ✓ 风格档案分析(一期: 统计特征)
  ✓ 付费问答 (微信支付H5)
  ✓ Web管理端 + H5用户端
  ────────────────────────────
  交付: 1个导游数字分身 demo
```

### Phase 2: 产品化 (6-10周, 3-4人)

```
目标: 完整的产品体验与运营后台
新增:
  ✓ 音频/视频ASR采集
  ✓ 多格式内容导入
  ✓ 人设一致性监控(v1)
  ✓ 订阅制 + 课程购买
  ✓ 分账结算系统
  ✓ IP主运营后台 + 微信小程序
  ✓ 发现广场
  ────────────────────────────
  交付: 邀请10个IP主内测
```

### Phase 3: 规模化 (10-16周, 4-5人)

```
目标: 平台化运营 + 体验升级
新增:
  ✓ LoRA风格微调
  ✓ TTS声音克隆(GPT-SoVITS)
  ✓ 人设一致性v2(LLM Judge + 反馈闭环)
  ✓ 知识库质量自动评估
  ✓ 推荐算法 + 数据分析仪表盘
  ✓ API开放平台
  ────────────────────────────
  交付: 正式商用上线
```

---

## 项目目录结构

```
ai-digital-twin/
├── backend/
│   ├── services/
│   │   ├── user-service/         # 用户服务
│   │   ├── avatar-service/       # 数字分身服务
│   │   ├── content-service/      # 内容采编服务
│   │   ├── style-service/        # 风格建模服务
│   │   ├── conversation-service/ # 对话服务
│   │   ├── order-service/        # 订单支付服务
│   │   └── discovery-service/    # 发现推荐服务
│   ├── ai/
│   │   ├── agent-orchestrator/   # Agent编排引擎(LangGraph)
│   │   ├── rag-pipeline/         # RAG检索管道
│   │   ├── inference-service/    # 模型推理服务
│   │   ├── consistency-monitor/  # 一致性监控
│   │   └── style-encoder/        # 风格编码器
│   ├── infrastructure/
│   │   ├── database/             # 数据库迁移(alembic)
│   │   ├── cache/                # Redis缓存
│   │   ├── mq/                   # 消息队列
│   │   └── storage/              # MinIO对象存储
│   └── common/
│       ├── auth/                 # 认证授权
│       ├── middleware/           # 中间件
│       ├── exceptions/           # 异常处理
│       └── utils/                # 工具函数
├── frontend/
│   ├── admin/                    # Web管理端 (React + Ant Design)
│   ├── user-web/                 # 用户Web端 (Next.js)
│   └── miniapp/                  # 微信小程序 (Taro)
├── deploy/
│   ├── docker-compose/           # 开发/测试环境
│   ├── k8s/                      # 生产环境
│   └── scripts/                  # 运维脚本
├── docs/                         # 文档
└── Makefile                      # 常用命令
```

---

## 附录: 关键开源项目参考

| 项目 | 仓库 | 用途 |
|------|------|------|
| LangGraph | github.com/langchain-ai/langgraph | Agent状态图编排 |
| Dify | github.com/langgenius/dify | 可视化AI应用(备选) |
| FastGPT | github.com/labring/FastGPT | 知识库问答(备选) |
| Milvus | github.com/milvus-io/milvus | 向量数据库 |
| FunASR | github.com/modelscope/FunASR | 中文语音识别 |
| GPT-SoVITS | github.com/RVC-Boss/GPT-SoVITS | 少样本声音克隆 |
| CosyVoice | github.com/FunAudioLLM/CosyVoice | 阿里语音合成 |
| BGE-M3 | huggingface.co/BAAI/bge-m3 | 多语言Embedding |
| LLaMA-Factory | github.com/hiyouga/LLaMA-Factory | LLM微调工具 |
| Qwen3 | github.com/QwenLM/Qwen3 | 中文LLM基座 |
| DeepSeek | github.com/deepseek-ai/DeepSeek-V3 | 高性价比LLM |
| vLLM | github.com/vllm-project/vllm | LLM推理加速 |
| MinIO | github.com/minio/minio | 对象存储 |
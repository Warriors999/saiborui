# 赛博瑞（Saiborui v2）· AI 原生短视频内容工程引擎

**中文** | [English](README.en.md) | [技术架构与作品集白皮书](docs/PORTFOLIO.md) | [评测基准报告](benchmarks/LATEST_EVAL_REPORT.md)

**赛博瑞（Saiborui v2）** 不是一套单薄的写作提示词，也不是封闭笨重的传统桌面软件，而是一套采用 **「一核三态」** 架构的**全行业短视频内容工程引擎（Agent-Native Content Engineering Engine）**：

- **硬核底盘（Python + Rust Core Engine）**：把大模型单靠聊天做不稳的行业脏活写成确定性代码——**Rust 内核 `LanceDB` 混合检索（向量语义 + BM25 + RRF 重排）**、**Karpathy Wiki 知识复利**、**12 项确定性口播去 AI 味质检关卡**、**`ffmpeg` 切镜节奏拆片**，以及**带机位布光方案的 10 列商单 Excel 分镜表渲染**。
- **形态一：`saiborui studio` 本地交互式 Web 工作台**：浏览器一键启动（内置零 API Key 演示模式），可视化切换创作母体、实时看 5 维质控雷达分、一键导出 `.docx` 提词稿与 `.xlsx` 专业分镜表。
- **形态二：`saiborui mcp` 标准 MCP Server + Agent Skill**：5 行配置直接挂进 **Claude Code、OpenAI Codex、Cursor、Antigravity**，让任何智能体在对话中直接调用你的混合知识库、确定性审稿器与工业分镜导出器。
- **形态三：`saiborui` 模块化 CLI**：支持选题日报、批量审稿、知识库灌入与自动化评测基准。

---

## 一、为什么全行业短视频都能用？（四大创作母体 × 任意领域挂载）

v2 彻底剥离了单一垂直赛道的硬编码绑定，按视听内容的底层叙事结构解耦为 **L0 视听口播底座 + L1 四大全行业创作母体 + L2 可插拔领域知识包**：

| 创作母体 ID | 母体名称 | 口播语速基准 | 覆盖行业与场景 | 内置人设风格 |
| :--- | :--- | :---: | :--- | :--- |
| `review_commercial` | **测评种草与商单转化** | `290 字/分` | 数码、汽车、家电、美妆、SaaS 工具、日常好物测评 | 硬核实测派 / 美学体验派 / 性价比排雷派 |
| `deep_explainer` | **深度解读与商业科普** | `275 字/分` | 商业财经、科技前沿、热点事件拆解、历史人文洞察 | 犀利商业拆解 / 降维图解科普 / 叙事人文洞察 |
| `tutorial_guide` | **实操教程与避坑攻略** | `280 字/分` | AI 与软件工作流、职场技能、摄影剪辑、生活避坑指南 | 极简效率派 / 手把手保姆级 / 实战避坑指南 |
| `story_opinion` | **观点叙事与个人 IP** | `265 字/分` | 创业复盘、行业真话、成长故事、高共鸣口播立人设 | 反常识洞察派 / 真诚复盘叙事 / 高能情绪共鸣 |

> **零代码扩展新行业**：只需在 `packs/domains/` 或 `packs/archetypes/` 下放入 1 个 `.yaml` 文件，无需改动一行 Python 代码即可挂载任意细分行业词库与审稿权重。

---

## 二、10 秒极速安装（零 C++ 编译、零 PyTorch 臃肿依赖）

v2 彻底移除了 v1 中冗余的 `llama-index`、需要 6 GB Windows C++ 编译工具链的 `ChromaDB` 以及 2.5 GB 的 `PyTorch` 强依赖，全面切换至全平台免编译二进制包（`LanceDB` Rust 内核）：

```bash
git clone https://github.com/Warriors999/saiborui.git
cd saiborui

# 方式 A：使用 uv（推荐，约 10 秒完成）
uv pip install -r requirements.txt

# 方式 B：标准 pip（Python 3.12+）
pip install -r requirements.txt

# 可选：复制环境变量模板并填入任意 OpenAI 兼容 API Key（DeepSeek / OpenAI / 千问 / 硅基流动）
cp .env.example .env
```

> **即使不填任何 API Key**，你依然可以直接启动 `saiborui studio` 体验完整四大创作母体、589 条本地混合知识检索、12 项去 AI 味实时质检与 `.docx` / `.xlsx` 分镜导出！

---

## 三、三态快速上手

### 1. 启动可视化本地 Web 工作台（推荐）

```bash
python -m rag_system studio
# 或安装后直接运行：saiborui studio
```
浏览器自动打开 `http://127.0.0.1:8765`：
- 一键载入四大行业母体标杆样例，或直接粘贴任意外部 ChatGPT / Claude 初稿点击 **「一键去 AI 味自动精修」**；
- 实时查看 **LanceDB 混合检索（Vector + BM25 + RRF）** 命中的知识库切片；
- 一键下载排版好的 **Word 提词文稿（`.docx`）** 与 **10 列 A4 横版拍摄分镜表（`.xlsx`，含机位与三点布光方案）**。

### 2. 接入 Claude Code / Codex / Cursor（MCP + Skill 模式）

将以下配置加入你的 MCP 配置文件（如 `.mcp.json` 或 `claude_desktop_config.json`），并可将 `skills/saiborui` 复制到 `.claude/skills/` 或 `.agents/skills/`：

```json
{
  "mcpServers": {
    "saiborui": {
      "command": "python",
      "args": ["-m", "rag_system", "mcp"]
    }
  }
}
```

挂载后，AI 智能体即可直接调用 6 个确定性工程工具：
- `list_content_packs`：查询四大创作母体、人设与领域挂载包
- `search_knowledge`：检索本地 LanceDB 混合知识库与分镜 Wiki
- `generate_video_script`：按母体铁律与混合检索生成初稿并自动过 5 层质检
- `audit_video_script`：对任意口播稿跑 12 项确定性审计（去 AI 八股、软广味、口头禅、呼吸节奏、要点覆盖）
- `export_video_deliverables`：直接生成 `.docx` 提词稿与 10 列 `.xlsx` 拍摄分镜表
- `record_creator_feedback`：将审稿批注沉淀回自进化规则库

### 3. 命令行与自动化批处理（CLI 模式）

```bash
python -m rag_system packs                         # 查看四大创作母体与领域挂载包
python -m rag_system ingest-wiki                   # 将 wiki/ 知识库灌入 LanceDB 混合索引
python -m rag_system search "磁轴键盘 剪辑节奏 钩子"  # 运行向量 + BM25 + RRF 混合检索
python -m rag_system eval                          # 运行可复现的自动化质控评测基准

# 配置 LLM API Key 后执行全链路生成：
python -m rag_system generate \
  -p "9块9咖啡价格战底层账本" \
  -a deep_explainer \
  --domain business_finance \
  -c business_finance \
  -k "门店租金摊薄,自建烘焙供应链,高频交叉复购"
```

---

## 四、可复现的量化评测基准（Eval Benchmark）

运行 `python -3.12 -m rag_system eval` 可在本地 2 秒复现四大母体的 12 项确定性审计对比（详见 [LATEST_EVAL_REPORT.md](benchmarks/LATEST_EVAL_REPORT.md)）：

| 评测阶段 | 平均综合质控分 (0-100) | 12 项全绿达标率 | 核心特征 |
| :--- | :---: | :---: | :--- |
| **1. 裸大模型直出基线 (Raw LLM)** | `29.8` | `0%` | 高频出现“此外/至关重要/标志着”、电商吹捧词、行内价格与长句憋气 |
| **2. 仅过赛博瑞零 Token 规则护栏** | `55.5` | `--` | 不消耗任何大模型 Token，纯靠确定性后处理剔除极限词、口头禅并平衡句长 |
| **3. 赛博瑞 v2 完整引擎终稿** | **`100.0`** | **`100%`** | LanceDB 混合检索注入领域方法论 + 母体铁律生成 + 确定性质检闭环 |

---

## 五、工程目录结构

```text
saiborui/
├── rag_system/
│   ├── packs/              # L0 通用底座 + L1 四大视频母体 + L2 领域知识 YAML 包加载引擎
│   ├── storage/            # Rust 内核 LanceDB 向量存储 + Okapi BM25 + RRF 混合重排
│   ├── embedding/          # 双驱动向量层 (Cloud API / 本地 ONNX FastEmbed / 零下载特征哈希)
│   ├── retrieval/          # 混合检索器与 Karpathy Wiki 自动灌库
│   ├── generation/         # 脚本生成、12 项确定性审计器、Word 与 10 列灯位分镜 Excel 渲染
│   ├── competitive/        # 竞品多模态拆片 (ffmpeg 切镜节奏检测 + 投流假爆款评论相关性识别)
│   ├── topics/             # 多源热搜评分与批注规则自学习闭环
│   ├── studio/             # saiborui studio 本地交互式 FastAPI Web 工作台
│   ├── mcp_server.py       # 标准 MCP Server (支持 MCP SDK v2 / v1)
│   ├── engine.py           # 跨入口统一核心编排服务
│   └── cli/                # 模块化命令行入口
├── skills/saiborui/        # 可直接安装至 Claude Code / Codex 的 Agent Skill
├── benchmarks/             # 可独立复现的自动化评测基准套件
├── tests/                  # 66 项单元与端到端集成测试 (python tests/run_all.py)
├── wiki/                   # 按赛道沉淀的镜头、钩子、剪辑节奏知识页 (589 切片)
└── docs/                   # 架构说明与技术作品集白皮书
```

---

## 六、测试验证与开源许可

```bash
python tests/run_all.py
# RESULTS: 66/66 passed, 0 failed
```

本项目代码采用 [MIT 许可证](LICENSE) 开源。

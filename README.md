# 赛博瑞（Saiborui）· AI 原生短视频内容工程引擎

**中文** | [English](README.en.md) | [技术架构与作品集白皮书](docs/PORTFOLIO.md) | [评测基准报告](benchmarks/LATEST_EVAL_REPORT.md) | [V3 验收记录](docs/V3_READINESS.md)

**社区友链：** [LINUX DO](https://linux.do/)

> **当前 master：V3 功能预览（Studio 3.1.0、制片协议 1.0.0）**。Python 包版本仍为 2.0.0；这是开发分支的功能更新，不是新的正式发布标签。

**赛博瑞（Saiborui）** 不是一套单薄的写作提示词，也不是封闭笨重的传统桌面软件，而是一套采用 **「一核三态」** 架构的**全行业短视频内容工程引擎（Agent-Native Content Engineering Engine）**：

- **硬核底盘（Python + Rust Core Engine）**：把大模型单靠聊天做不稳的行业脏活写成确定性代码——**Rust 内核 `LanceDB` 混合检索（向量语义 + BM25 + RRF 重排）**、**Karpathy Wiki 知识复利**、**12 项确定性口播去 AI 味质检关卡**、**`ffmpeg` 切镜节奏拆片**，以及**带机位布光方案的 10 列商单 Excel 分镜表渲染**。
- **形态一：`saiborui studio` 本地交互式 Web 工作台**：浏览器一键启动（内置零 API Key 演示模式），可视化切换创作母体、实时看 5 维质控雷达分、一键导出 `.docx` 提词稿与 `.xlsx` 专业分镜表。
- **形态二：`saiborui mcp` 标准 MCP Server + Agent Skill**：5 行配置直接挂进 **Claude Code、OpenAI Codex、Cursor、Antigravity**，让任何智能体在对话中直接调用你的混合知识库、确定性审稿器与工业分镜导出器。
- **形态三：`saiborui` 模块化 CLI**：支持选题日报、批量审稿、知识库灌入、自动化评测、制片包编译与发布数据归因。

### V3 新增：从脚本到制片，再到复盘

- **手工成果保护：** 自动修复仅更新文稿，保留已手工编辑的分镜及其顺序、增删、台词；撤销不覆盖后续人工编辑。需要重新排镜时请主动选择「重新同步分镜」，确认后替换。
- **价格归属保护：** 具体金额留在原文，价格检测仍提示人工核对商品、代际、时间、价格类型，再完整移入对应镜头花字；不自动拼接无归属的参考价。规则得分不能凌驾于事实准确性。

- **Production Shot IR：** 将分镜标准化为可编译镜头结构，按口播实拍、B-roll、产品特写、动态图形分流；可选择兼容的 Seedance、Kling 或 Vibe Motion 路径。
- **制片 ZIP：** 输出 `production_ir.json`、`video_prompts.json`、`vibe_motion_scenes.json`、`subtitles.srt`。这些是结构化指令与字幕，不会自动调用视频生成平台或渲染成片。
- **发布复盘：** 导入抖音、B 站、YouTube 指标 JSON；抖音需配置 CLI、YouTube 需配置 API Key 才能真实只读同步，B 站仅支持 JSON。规则候选须显式采纳才写入；内置演练样例不能写入。
- **统一入口：** Studio、CLI 和 MCP 共享制片编译及复盘能力。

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

## 二、安装与零 Key 体验

需要 Python 3.12+、Git。建议在虚拟环境中安装，初次下载安装时间取决于网络。完整 Excel 灯位图导出还需要独立的 [resvg CLI](https://github.com/linebender/resvg/releases) 和系统中文字体（如 Noto Sans CJK SC）；竞品视频拆片另需 ffmpeg。主程序不需要 PyTorch。

```bash
git clone https://github.com/Warriors999/saiborui.git
cd saiborui
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell 则使用：.venv\Scripts\Activate.ps1
python -m pip install -e .
```

使用 uv 的等价方式：`uv venv --python 3.12`，随后 `uv pip install -e .`（在相应虚拟环境内运行后续命令）。

从 resvg 官方 Releases 下载适合系统和 CPU 架构的预构建程序，解压并把程序所在目录加入 PATH，确认 `resvg --version` 正常。无需 Rust 编译工具链；本次 Linux 验收使用 0.46.0。

**零 Key 演示：** 不需要创建 .env 或配置 API。启动 Studio 后载入预设或粘贴草稿，可运行本地检索、确定性审稿、分镜、制片包和发布复盘演练。无 Key 时使用规则/示例生成而非真实 LLM；真实模型或平台同步需自行按 `.env.example` 配置，可能产生对应服务费用。

---

## 三、三态快速上手

### 1. 启动可视化本地 Web 工作台（推荐）

```bash
python -m rag_system studio
# 或安装后直接运行：saiborui studio
```
浏览器自动打开 `http://127.0.0.1:8765`（默认仅监听本机；可加 `--no-open` 禁止自动启动浏览器）：
- 一键载入四大行业母体标杆样例，或直接粘贴任意外部 ChatGPT / Claude 初稿点击 **「一键去 AI 味自动精修」**；
- 实时查看 **LanceDB 混合检索（Vector + BM25 + RRF）** 命中的知识库切片；
- 一键下载排版好的 **Word 提词文稿（`.docx`）** 与 **10 列 A4 横版拍摄分镜表（`.xlsx`，含机位与灯位图，需 resvg）**；
- 在分镜界面编译制片包，在发布复盘内载入演练数据查看归因候选。

### 2. 接入 Claude Code / Codex / Cursor（MCP + Skill 模式）

将以下配置加入支持 MCP 的客户端配置文件（如 `.mcp.json` 或 `claude_desktop_config.json`）。将 command 替换成你实际安装赛博瑞的虚拟环境 Python 绝对路径（在仓库根目录安装），并可将 `skills/saiborui` 复制到 `.claude/skills/` 或 `.agents/skills/`：

```json
{
  "mcpServers": {
    "saiborui": {
      "command": "/absolute/path/to/saiborui/.venv/bin/python",
      "args": ["-m", "rag_system", "mcp"]
    }
  }
}
```

挂载后，AI 智能体即可直接调用 8 个工程工具：
- `list_content_packs`：查询四大创作母体、人设与领域挂载包
- `search_knowledge`：检索本地 LanceDB 混合知识库与分镜 Wiki
- `generate_video_script`：按母体铁律与混合检索生成初稿并自动过 5 层质检
- `audit_video_script`：对任意口播稿跑 12 项确定性审计（去 AI 八股、软广味、口头禅、呼吸节奏、要点覆盖）
- `export_video_deliverables`：直接生成 `.docx` 提词稿与 10 列 `.xlsx` 拍摄分镜表
- `record_creator_feedback`：将审稿批注沉淀回自进化规则库
- `compile_production_bundle`：按 Shot IR 编译制片包
- `analyze_publish_telemetry`：导入指标、分析候选规则；显式确认后才写入

### 3. 命令行与自动化批处理（CLI 模式）

```bash
python -m rag_system packs                         # 查看四大创作母体与领域挂载包
python -m rag_system ingest-wiki                   # 将 wiki/ 知识库灌入 LanceDB 混合索引
python -m rag_system search "磁轴键盘 剪辑节奏 钩子"  # 运行向量 + BM25 + RRF 混合检索
python -m rag_system eval                          # 运行可复现的自动化质控评测基准
saiborui compile-bundle storyboard.json -o production.zip  # 输入包含 shots 的分镜 JSON
saiborui telemetry --input metrics.json --json             # 导入指标，仅分析，不写入规则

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

运行 `python -m rag_system eval` 可离线复现 4 个固定样例的 12 项确定性审计对比（详见 [LATEST_EVAL_REPORT.md](benchmarks/LATEST_EVAL_REPORT.md)）。基线是仓库内置的代表性低质稿，完整管线使用预设与本地检索；未现场请求外部模型，100 分表示这 4 个样例符合规则，不等于所有真实创作的质量或模型胜率。

| 评测阶段 | 平均综合质控分 (0-100) | 12 项全绿达标率 | 核心特征 |
| :--- | :---: | :---: | :--- |
| **1. 固定低质稿基线 (Raw LLM fixture)** | `28.2` | `0%` | 高频出现“此外/至关重要/标志着”、电商吹捧词、行内价格与长句憋气 |
| **2. 仅过赛博瑞零 Token 规则护栏** | `50.0` | `--` | 不消耗任何大模型 Token，纯靠确定性后处理剔除极限词、口头禅并平衡句长 |
| **3. 赛博瑞离线完整管线终稿** | **`100.0`** | **`100%`** | 本地检索 + 四类预设/母体规则 + 确定性质检 |

---

> 本次价格护栏更严格：识别完整小数、千位金额且保留待审价格，所以固定低质稿与自动精修分数较旧版下降；离线预设仍 4/4 达标。

## 五、工程目录结构

```text
saiborui/
├── rag_system/
│   ├── packs/              # L0 通用底座 + L1 四大视频母体 + L2 领域知识 YAML 包加载引擎
│   ├── storage/            # Rust 内核 LanceDB 向量存储 + Okapi BM25 + RRF 混合重排
│   ├── embedding/          # 三种向量路径 (Cloud API / 本地 ONNX FastEmbed / 零下载特征哈希)
│   ├── retrieval/          # 混合检索器与 Karpathy Wiki 自动灌库
│   ├── generation/         # 脚本生成、12 项确定性审计器、Word 与 10 列灯位分镜 Excel 渲染
│   ├── competitive/        # 竞品多模态拆片 (ffmpeg 切镜节奏检测 + 投流假爆款评论相关性识别)
│   ├── topics/             # 多源热搜评分与批注规则自学习闭环
│   ├── production/         # Shot IR、视频提示词、动态图形规范、SRT 和 ZIP 编译
│   ├── connectors/         # JSON 导入、可选的只读同步、复盘归因
│   ├── studio/             # saiborui studio 本地交互式 FastAPI Web 工作台
│   ├── mcp_server.py       # 标准 MCP Server (支持 MCP SDK v2 / v1)
│   ├── engine.py           # 跨入口统一核心编排服务
│   └── cli/                # 模块化命令行入口
├── skills/saiborui/        # 可直接安装至 Claude Code / Codex 的 Agent Skill
├── benchmarks/             # 可独立复现的自动化评测基准套件
├── tests/                  # 111 项单元与集成测试 (python tests/run_all.py)
├── wiki/                   # 按赛道沉淀的镜头、钩子、剪辑节奏知识页 (589 切片)
└── docs/                   # 架构说明与技术作品集白皮书
```

---

## 六、测试验证与开源许可

```bash
python tests/run_all.py
# RESULTS: 111/111 passed, 0 failed
```

本项目公开源码采用 [MIT 许可证](LICENSE)；外部模型、平台、素材和依赖仍遵循其各自条款。2026-12-25 Linux/Python 3.12 的零 Key 验收结果、环境与限制见 [V3 验收记录](docs/V3_READINESS.md)。欢迎通过 GitHub Issues 提交问题或参与改进。

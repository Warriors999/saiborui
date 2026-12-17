---
name: saiborui
description: 调用赛博瑞（Saiborui v2）短视频内容工程引擎完成全行业短视频选题评估、混合知识库检索、口播脚本撰写、12项确定性去AI味质检以及 Word 脚本(.docx)和10列嵌灯位图专业分镜表(.xlsx)交付。当用户需要写抖音/B站/视频号/小红书口播文案、测评脚本、科普解说、实操教程文案、去AI味审稿或生成拍摄分镜表时使用。
---

# 赛博瑞（Saiborui v2）Agent 协同工作流指南

赛博瑞不是单纯的提示词模板，而是一套带 **Rust 内核 LanceDB 混合检索**、**12 项确定性口播审计器** 与 **Office 工业级分镜渲染器** 的本地内容工程引擎。

## 标准五步编排流程

1. **确认创作母体与人设（`list_content_packs`）**
   根据用户需求自动匹配四大全行业视频创作母体之一：
   - `review_commercial`：测评种草与商单转化（数码、汽车、家电、美妆、SaaS、消费品）
   - `deep_explainer`：深度解读与商业科普（科技、财经、热点拆解、行业观察）
   - `tutorial_guide`：实操教程与避坑攻略（软件/AI 教程、职场技能、生活攻略）
   - `story_opinion`：观点叙事与个人 IP（创业复盘、行业真话、情绪共鸣）

2. **混合知识检索（`search_knowledge`）**
   动笔前先检索本地 Karpathy Wiki 与历史定稿切片，获取该赛道的钩子结构、剪辑节奏与拍摄角度。

3. **撰写初稿并强制跑确定性质检（`audit_video_script`）**
   - 你可以直接调用 `generate_video_script`，也可以由你自己执笔撰写初稿；
   - **关键红线**：任何初稿交付给用户前，**必须**调用 `audit_video_script(auto_fix=True)` 跑完 12 项确定性检查（剔除 AI 八股连接词、电商软广味、廉价口头禅、`285 字/分钟` 呼吸节奏校验、口播与屏幕花字分离），确保综合质控分达标。

4. **一键渲染工业级交付件（`export_video_deliverables`）**
   定稿后调用 `export_video_deliverables`，直接为用户生成排版好的 `.docx` 提词器文稿与包含机位布光方案的 10 列 A4 横版 `.xlsx` 拍摄分镜表。

5. **反馈复利（`record_creator_feedback`）**
   当用户提出“开头太拖沓”“不要用这种比喻”等修改批注时，调用 `record_creator_feedback` 将教训永久沉淀进本地规则库。

## MCP 挂载配置示例

```json
{
  "mcpServers": {
    "saiborui": {
      "command": "saiborui",
      "args": ["mcp"]
    }
  }
}
```

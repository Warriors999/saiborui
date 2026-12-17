---
category: "仪表盘"
topic: "dashboard"
created: 2026-06-30
updated: 2026-06-30
tags:
  - "仪表盘"
  - "管线"
  - "日报"
aliases:
  - "dashboard"
  - "仪表盘"
cssclasses:
  - dashboard
---

# 📊 赛博瑞 · 管线仪表盘

> 最后更新: `$= dv.current().file.mtime.toFormat("yyyy-MM-dd HH:mm")`

---

## 🔴 管线健康

```dataview
TABLE
  choice(date(today) - file.mtime <= dur(1 day), "🟢", choice(date(today) - file.mtime <= dur(3 days), "🟡", "🔴")) AS "状态",
  file.mtime AS "最后更新",
  "[[output/daily/20260701_选题日报|→ 打开]]" AS "操作"
FROM "output/daily"
WHERE contains(file.name, "选题日报")
SORT file.mtime DESC
LIMIT 1
```

| 管线 | 状态 | 上次更新 | 备注 |
|------|------|----------|------|
| 每日选题 | 🔧 手动运行 | 见上 | `py -3.12 -m rag_system topic-daily --top-n 15` |
| 竞品学习 | ⏰ 每周六 10:17 | — | [[competitive/管线状态\|→ 查看状态]] |
| 每周选题报告 | 📋 周更 | 6月22日 | 周日自动 |

---

## 📋 今日选题 TOP 5

```dataview
TABLE WITHOUT ID
  row["排名"] AS "#",
  row["话题"] AS "话题",
  row["平台"] AS "平台",
  row["分"] AS "分",
  row["方向"] AS "方向"
FROM "output/daily"
WHERE contains(file.name, "选题日报")
FLATTEN rows
LIMIT 5
```

> 完整榜单: [[../../output/daily/20260701_选题日报|每日选题报告]]

---

## 📈 内容制作流水线

| 阶段 | 数量 | 看板 |
|------|------|------|
| 💡 选题池 | — | [[kanban-board#选题池|→]] |
| ✍️ 脚本中 | — | [[kanban-board#脚本中|→]] |
| 🎬 拍摄中 | — | [[kanban-board#拍摄中|→]] |
| ✂️ 剪辑中 | — | [[kanban-board#剪辑中|→]] |
| ✅ 已发布 | — | [[kanban-board#已发布|→]] |

👉 打开完整看板: [[kanban-board]]

---

## 🗓️ 本周排期

```dataview
TASK
FROM "wiki"
WHERE !completed AND contains(tags, "排期")
SORT created ASC
LIMIT 10
```

---

## 📁 快捷入口

| 目的地 | 链接 |
|--------|------|
| 📁 **产出文件地图** → 所有报告一页找（HTML版） | [🌐 打开](file:///C:/Users/qianjiusui/Desktop/赛博瑞/output/index.html) |
| 📁 文件地图（Obsidian版） | [[output-index]] |
| 📊 管线仪表盘 | [[dashboard]] |
| 📋 内容看板 | [[kanban-board]] |
| 📝 操作日志 | [[log]] |
| 🏠 知识库索引 | [[index]] |

---
category: "索引"
topic: "output-index"
created: 2026-06-30
tags:
  - "索引"
  - "文件导航"
aliases:
  - "文件地图"
  - "output"
---

# 📁 产出文件地图

> **完整版**: [📁 打开完整文件地图（HTML，含所有文件类型）](file:///C:/Users/qianjiusui/Desktop/赛博瑞/output/index.html)
>
> 下面是 Dataview 版本，仅显示 Markdown 文件。点击上方链接打开完整地图——docx、xlsx、pptx、html、png 都有。

---

## 📋 每日选题报告

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.mtime AS "更新时间",
  file.size AS "大小"
FROM "output/daily"
WHERE file.name != "topics_seed" AND file.name != "_topic_cache" AND file.name != "_weekly_audit" AND file.name != "_weekly_topics"
SORT file.mtime DESC
```

---

## 📊 竞品分析报告（Word）

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.mtime AS "更新时间",
  round(file.size / 1024) + " KB" AS "大小"
FROM "output/competitive/reports"
WHERE file.name != ".gitkeep"
SORT file.mtime DESC
```

---

## 📦 竞品分析数据（JSON）

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.mtime AS "更新时间",
  round(file.size / 1024) + " KB" AS "大小"
FROM "output/competitive"
WHERE file.name != ".gitkeep" AND file.ext = "json"
SORT file.mtime DESC
```

---

## 📝 专题选题报告（Word）

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.mtime AS "更新时间"
FROM "output/reports/topic_reports"
WHERE file.ext = "docx"
SORT file.mtime DESC
```

---

## 🎨 演示 / 样式文件

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.mtime AS "更新时间"
FROM "output"
WHERE contains(file.name, "风格调试器") OR contains(file.name, "选题仪表盘")
SORT file.mtime DESC
```

---

## 🗂️ 全部文件（按更新时间）

```dataview
TABLE WITHOUT ID
  file.link AS "文件",
  file.folder AS "目录",
  file.mtime AS "更新时间"
FROM "output"
WHERE file.name != ".gitkeep" AND file.name != "topics_seed" AND !contains(file.folder, "videos")
SORT file.mtime DESC
LIMIT 30
```

---

> 💡 **提示**: VS Code 里 `Ctrl+P` 输入文件名可以更快跳转。

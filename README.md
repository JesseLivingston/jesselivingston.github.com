# 收盘手记

股票与期货的个人笔记站，使用 **Astro** 静态生成，部署在 GitHub Pages：
<https://jesselivingston.github.io>

## 技术栈

- Astro 7（内容集合 + MDX，构建为纯静态 HTML）
- Tailwind CSS 4（`@tailwindcss/vite`）与少量手写样式
- 内置 SVG 行情图组件，无前端图表库依赖
- GitHub Actions 构建并发布，不提交构建产物

## 本地开发

```bash
pnpm install
pnpm dev        # http://localhost:4321
pnpm build      # 产物在 dist/
pnpm preview    # 预览 dist/
```

要求 Node >= 22.23.4（CI 使用 Node 24）。

## 发布流程（重要）

1. 本地运行 `pnpm dev`，在浏览器里预览；
2. 等内容和排版确认无误后，再执行 `pnpm build` 自检；
3. 自检通过后 commit，并 push 到 `master`；
4. GitHub Actions 自动构建并发布。

**在预览确认之前，不要 commit / push。**

## 目录

```
src/
├─ content/posts/      文章（.md / .mdx）
├─ data/               行情数据快照（JSON，按需添加）
├─ components/         Header、Footer、图表等组件
├─ layouts/Base.astro  全站布局
├─ pages/              路由页面
├─ lib/                日期、阅读时长等工具
├─ config.ts           站点名称、导航、栏目配置
├─ content.config.ts   文章 frontmatter 校验
└─ styles/global.css   设计系统与排版
```

## 写一篇新文章

在 `src/content/posts/` 新建 `YYYY-MM-DD-slug.mdx`：

```mdx
---
title: 标题
description: 一句话摘要，用于列表与 SEO
pubDate: 2026-12-08
category: commentary # commentary | review | picks | notes
tags: [沪金, 仓位]
---

正文……
```

文章在构建时按 `pubDate` 倒序排列；`draft: true` 的文章不会进入页面和 RSS。

### 插入行情图

数据放在 `src/data/charts/*.json`，在 MDX 中引入相应组件：

```mdx
import gold from '../../data/charts/au-main.json';
import CandleChart from '../../components/CandleChart.astro';

<CandleChart bars={gold.bars} no="01" title="沪金主连日线" caption="说明文字" source="数据来源" unit="元/克" />
```

`LineChart` 接收 `values` / `labels`，适合基差、比值等曲线；`Sparkline` 用于侧栏迷你走势。

### 生成内容

真实内容的生成流程：

1. 由主项目的计算/生成脚本产出文章 MDX 与小体积图表数据；
2. 图片放到 `public/` 下按年月归档，避免把原始数据目录提交进仓库；
3. 本地预览确认后，再构建、提交和推送。

不要提交 `node_modules/`、`dist/`、`.astro/`，也避免提交大体积原始行情数据。

## 封面图（LiblibAI 星流）

每篇文章的封面用 LiblibAI 生成，提示词和调用代码在主项目根目录（本仓库的上一级）的 `sitegen/`：

1. 把 AccessKey / SecretKey 写到 `sitegen/.env`（不要提交）：
   ```
   LIBLIB_ACCESS_KEY=...
   LIBLIB_SECRET_KEY=...
   ```
2. 每篇文章单独写一个提示词文件：`sitegen/prompts/<slug>.txt`。提示词要具体到人物、服装、场景、光线、镜头、色调、构图，明确成年、非裸露。
3. 先 dry-run 检查：
   ```bash
   python3 sitegen/generate_cover.py --slug <slug> --prompt-file sitegen/prompts/<slug>.txt --dry-run
   ```
4. 实际生成并保存到 `public/covers/<slug>.png`：
   ```bash
   python3 sitegen/generate_cover.py --slug <slug> --prompt-file sitegen/prompts/<slug>.txt
   ```
5. 在文章 frontmatter 里加：
   ```yaml
   cover: /covers/<slug>.png
   coverAlt: 一句话描述
   ```

接口说明见 [LiblibAI API 文档](https://resonate.feishu.cn/wiki/UAMVw67NcifQHukf8fpccgS5n6d)：
`https://openapi.liblibai.cloud`，查询参数签名（HMAC-SHA1 + URL-safe Base64），
文生图 `POST /api/generate/webui/text2img`，轮询 `POST /api/generate/webui/status`。

## 部署

仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。
之后每次 push 到 `master` 会触发 `.github/workflows/deploy.yml`。

## 内容声明

站内内容为个人记录，不构成投资建议。

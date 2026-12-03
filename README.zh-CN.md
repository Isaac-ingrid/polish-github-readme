<p align="right">
  <a href="./README.md">English</a> · <strong>简体中文</strong> · <a href="./skills/polish-github-readme/SKILL.md">SKILL.md</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/hero-light.svg">
    <img src="./assets/readme/zh-CN/hero-light.svg" width="100%" alt="polish-github-readme — 不止做视觉卡片：重构工程表达、打造项目原生配图，并用 Chrome DevTools 真浏览器闭环验收。">
  </picture>
</p>

**`polish-github-readme` 是一个面向 GitHub README 的全流程打磨 Skill。** 它把「文案表达升级、项目原生视觉、真实浏览器质检」合并为同一条工程流水线：先剔除空洞口号与 AI 腔、用具体机制和事实重排阅读顺序，再按需采集真实产品截图或编写可手改的纯 SVG，最后在真实 Chrome 中校验 GitHub 亮/暗双主题、SVG 文字边界与移动端可读性。

<p align="center">
  <a href="#四种执行模式">执行模式</a> ·
  <a href="#工作流程">闭环流程</a> ·
  <a href="#与-chrome-devtools-mcp-的融合">Chrome DevTools 质检</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#目录结构">目录结构</a>
</p>

## 为什么做这个 Skill

许多 README 美化工具只关注生成几张装饰性 SVG 卡片，却让满屏营销套话、内部术语墙和重复描述留在正文里；生成的 SVG 也常在 Windows/macOS 字体差异下出现中文贴边、箭头穿插，或在 GitHub 亮色模式下失去对比度。

`polish-github-readme` 将三件事作为一个整体约束：

- **资深工程师文案优先。** 结论先行、用具体机制和边界替代形容词，通过 `audit_readme.py` 自动扫描中英文 AI 腔与超长列表墙，中英文各自按母语习惯重写而不做生硬直译。
- **真图优先于手画示意图。** 项目已有 Web UI 或演示站时，优先通过 `chrome-devtools-mcp` 提取真实 CSS Token（`get_css_styles`）并抓取干净的元素级实景截图；架构图与流程图则采用轻量确定性纯 SVG。
- **真实 Chrome 自动化质检。** 通过一条 `run_qa.py`（或 `chrome-devtools-mcp`）在 GitHub 亮/暗双主题本地预览中执行 `devtools_qa_probe.js`，自动抓出断图、SVG 文字越界/贴边、文本重叠、`900px`/`360px` 过小字号及 **WCAG 2.1 对比度不足**；配套 `theme_svg.py` 可从单份亮色基准 SVG 一键确定性派生暗色版。

### 文案打磨前后对照示例

| 改写前（常见草稿） | 改写后（`polish-github-readme`） |
| --- | --- |
| *一站式赋能开发者，以革命性架构丝滑重塑下一代多智能体协作体验。* <!-- polish-ignore --> | *在一个网页工作台里协调你各台电脑上的本地 coding agent；代码仓库、密钥与完整会话始终留在原机。* |
| *支持基于 `sh_agent_cooldown` 在 `error:rate_limited` 时进行双粒度挂起并通过零模型定时闹钟恢复。* | *触发配额限流时，会话挂起为 `idle` 而非直接失败，释放仓库队列并在窗口重置后零模型开销自动续跑。* |

## 四种执行模式

按真实需求选择最小改动面——只想润色文字时不强迫画图，只想补配图时不随意改动正文：

| 模式 | 修改内容 | 保持不变 |
| --- | --- | --- |
| **`full`（全套打磨）** | 信息层级、文案表达、双语同步、实景截图 / 原生 SVG 与浏览器质检 | 未经授权绝不提交、推送或发 PR |
| **`copy`（纯改文案）** | 阅读顺序、表达精炼、去 AI 腔、表格化与上手路径优化 | 现有图片与视觉资产不动 |
| **`visual`（仅配图与采集）** | 在 `assets/readme/` 下生成实景截图、纯 SVG 或可选 GIF 演示 | 现有 README 文案与链接不动（除非另行确认嵌入） |
| **`audit`（只读诊断）** | 100 分量表打分 + 最高价值改动清单 + 真实段落改写示范 | 零文件修改（纯只读） |

## 工作流程

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/pipeline-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/pipeline-light.svg">
    <img src="./assets/readme/zh-CN/pipeline-light.svg" width="100%" alt="三阶段闭环打磨流程：第一阶段通过 audit_readme.py 升级文案与信息架构；第二阶段通过 chrome-devtools-mcp 抓取实景图、提取真实 CSS Token 并编写纯 SVG；第三阶段在 Chrome 亮/暗双主题下用 devtools_qa_probe.js 完成自动化几何与字号质检。">
  </picture>
</p>

1. **盘点与首屏诊断** — 通读项目配置、文档与现有设计 Token；若已有公开仓库，可通过 `chrome-devtools-mcp` 在 `1280×800` 下截屏诊断当前首屏折痕表现。
2. **文案重构与表达升级** — 按「价值 → 实景证明 → 核心机制 → 最短上手 → 边界与取舍 → 文档」重组结构，清除 AI 腔与重复承诺，将次要运维命令收进 `<details>` 或外链文档。
3. **采集或绘制原生视觉** — 有运行界面时优先抓取实景元素截图；需要架构/流程说明时编写 `1200` 坐标系纯 SVG，自带亮/暗通用底板与 `<title>`/`<desc>`。
4. **真实浏览器闭环验收** — 运行 `audit_readme.py`，生成双主题预览页，在 Chrome 中执行 `devtools_qa_probe.js` 检查几何边界与字号，并人工复核亮/暗桌面端与移动端截图直至零缺陷。

## 与 `chrome-devtools-mcp` 的融合

本 Skill 直接适配 [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) 的 MCP 工具与 `chrome-devtools` CLI 双通道：

- **线上首屏体检：** 在改写前分别模拟亮/暗主题打开现有 GitHub 首页，定位首屏信息断层。
- **真实设计基因提取：** 对项目本地运行的应用或官网调用 `get_css_styles` / 读取 `:root` 变量，避免拍脑袋配色。
- **元素级实景采图与录屏：** 使用 `take_screenshot --uid` 抓取无调试噪音的干净组件截图，必要时用 `screencast_start` / `screencast_stop` 录制短演示。
- **自动化 DOM 与 SVG 几何探针：** `render_github_preview.py` 会在 `900px` 隐藏测量舞台同步挂载所有本地 SVG，`devtools_qa_probe.js` 通过 `evaluate_script` 精确检测文字越界、贴近卡片边框、文本重叠、断图与渲染字号过小等问题。

当运行环境未配置 `chrome-devtools-mcp` 时，流程会优雅降级为 `audit_readme.py` + 本地无头 Chrome/Edge 截图核验，并在交付报告中如实标注。

## 快速开始

### 1. 接入你的 Coding Agent

将 `skills/polish-github-readme` 复制或软链接到 Agent 的 skills 目录（例如 `~/.gemini/config/skills/polish-github-readme`、`~/.claude/skills/polish-github-readme` 或项目级 `.agents/skills/polish-github-readme`），也可以在对话中直接指定 `skills/polish-github-readme/SKILL.md` 的路径。

### 2. 可选：启用 `chrome-devtools-mcp`

在 MCP 客户端配置中加入（或全局安装 CLI：`npm i -g chrome-devtools-mcp@latest`）：

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

### 3. 一键本地真浏览器质检与双主题 SVG 派生（Python 3.10+，零依赖）

```sh
# 串联静态审计 + Chrome DOM/SVG/WCAG 探针 + 亮/暗/移动端截图
python skills/polish-github-readme/scripts/run_qa.py ./README.zh-CN.md --out-dir .preview --strict

# 从单份亮色基准 SVG 确定性派生对应的暗色版（加 --check 可在 CI 防漂移）
python skills/polish-github-readme/scripts/theme_svg.py assets/readme/zh-CN/hero-light.svg assets/readme/zh-CN/hero-dark.svg --preset swiss-vermilion
```

> [!TIP]
> 在刻意展示反面文案的示例行末尾加上 `<!-- polish-ignore -->`，即可把 `run_qa.py --strict` 或 `audit_readme.py --strict` 零误报接入 GitHub Actions CI。

### 4. 使用提示词示例

- **全套打磨：** `用 polish-github-readme 重构当前仓库的 README.md 和 README.zh-CN.md：精炼工程表达、去掉 AI 腔、补充项目原生 SVG，并在 Chrome 亮/暗模式下做视觉质检。`
- **仅改文案：** `用 polish-github-readme 的 copy 模式帮我打磨 README 的文字表达和阅读顺序，不新建图片。`
- **只读诊断：** `用 polish-github-readme 的 audit 模式给当前 README 按 100 分制体检，给出 3 处具体改写示范，不要修改文件。`

## 目录结构

```text
polish-github-readme/
├── README.md
├── README.zh-CN.md
├── LICENSE
├── assets/readme/
│   ├── en/                              # hero-{light,dark}.svg、pipeline-{light,dark}.svg
│   └── zh-CN/                           # hero-{light,dark}.svg、pipeline-{light,dark}.svg
└── skills/polish-github-readme/
    ├── SKILL.md                         # 四模式核心编排与质量门禁
    ├── agents/openai.yaml               # 跨 Agent 元数据声明
    ├── references/
    │   ├── copywriting-craft.md         # 资深工程师语态、反 AI 腔词表与双语写作规范
    │   ├── content-architecture.md      # 信息层级、折叠规则、非目标与客观对比模板
    │   ├── palette-presets.md           # 4 套实测亮/暗色板与亮暗不对称色彩语义锁
    │   ├── github-showcase-formats.md   # VHS/Freeze 终端录屏、原生 MP4、Alerts、Mermaid 与双列网格
    │   ├── chrome-devtools-workflow.md  # 首屏诊断、CSS Token 与实景采图、QA 闭环
    │   ├── visual-direction.md          # 项目原生视觉提炼与反廉价模板克制原则
    │   ├── svg-and-media-craft.md       # 1200 坐标系字号换算、中文字宽预算与安全 SVG
    │   └── quality-rubric.md            # 100 分只读审计评分表
    └── scripts/
        ├── run_qa.py                    # 一键静态审计 + Chrome DOM/SVG/WCAG 探针与三端截屏
        ├── audit_readme.py              # 链接、SVG、视频、换行符、隐私路径与 AI 腔静态体检
        ├── theme_svg.py                 # 单源亮色 -> 暗色 SVG 确定性派生与防漂移校验
        ├── render_github_preview.py     # 双主题 GitHub HTML（支持 Alerts）+ 900px SVG 测量舞台
        └── devtools_qa_probe.js         # Chrome 实时 DOM/SVG 越界、重叠、字号与 WCAG 对比度探针
```

## 适用边界与致谢

- **适合用于：** 需要兼具工程表达清晰度、真实视觉证明与亮/暗浏览器验证的开源仓库、开发者工具或中英双语项目 README。
- **不适合用于：** 个人 GitHub 主页统计卡片墙、自动生成的纯 API 文档站，或强动效商业落地页。
- **拒绝虚构背书：** 绝不编造 Star 数、基准测试、用户规模或未实测兼容性；自动拦截疑似本机绝对路径泄露。
- **严格写入边界：** 先只读盘点与确认模式，再执行改动；提交、推送与外部 PR 始终需要单独授权。
- **致谢：** 视觉体系理念受 MIT 开源项目 [`beautify-github-readme`](https://github.com/oil-oil/beautify-github-readme) 启发，浏览器实景采集与闭环验收能力围绕 [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) 设计。

## 许可证

本项目采用 [MIT License](LICENSE) 开源。

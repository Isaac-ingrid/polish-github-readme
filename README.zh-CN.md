<p align="right">
  <a href="./README.md">English</a> · <strong>简体中文</strong> · <a href="./skills/polish-github-readme/SKILL.md">SKILL.md</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/hero-light.svg">
    <img src="./assets/readme/zh-CN/hero-light.svg" width="100%" alt="polish-github-readme — 重构工程表达、打造项目原生配图，并用 Chrome DevTools 本地闭环验收 GitHub README。">
  </picture>
</p>

# polish-github-readme

**面向 GitHub README 的全流程打磨 Agent Skill。** 它把文案改写、项目原生配图和本地校验放在同一套流程里：用具体机制与可运行命令替换空泛宣传，只在纯 Markdown 说不清时补充真实截图或双主题纯 SVG，并在交付前输出可复现的静态与浏览器检查结果。

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="#四种执行模式">执行模式</a> ·
  <a href="#三阶段闭环流程">闭环流程</a> ·
  <a href="#验收机制与信任边界">验收与边界</a> ·
  <a href="#核心入口">核心入口</a>
</p>

## 快速开始

通过 Skills CLI 一键安装，或克隆到任意兼容 Agent Skills 规范的客户端（Antigravity、Claude Code、Codex、Cursor）：

```bash
npx skills add Isaac-ingrid/polish-github-readme
# 或手动克隆后将 skills/polish-github-readme/ 复制到客户端的 skills 目录：
git clone https://github.com/Isaac-ingrid/polish-github-readme.git
```

### 首次调用示例

```text
用 polish-github-readme 的 audit 模式按 100 分量表体检当前 README，给出 3 处具体改写示范，不要修改文件。
```

```text
用 polish-github-readme 的 copy 模式去掉 AI 腔、精简上手步骤，保留现有图片不动。
```

```text
用 polish-github-readme 重构当前仓库的 README.md：精炼工程表达、仅补充确有价值的原生配图，并运行本地亮/暗模式验收。
```

*完成标志：* Agent 确认已加载 `polish-github-readme`，遵守所选模式的写入边界，并给出审计评分或 QA 验收状态。

**可选：接入 [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp)**（在宿主 MCP 配置中注册 `npx -y chrome-devtools-mcp@latest`，或全局安装 `npm i -g chrome-devtools-mcp` 并通过 `chrome-devtools --help` 查看参数），用于线上首屏体检、读取运行中应用的计算样式与抓取元素截图；未配置时会自动回退到本地 Chrome/Edge 或静态审计。

<details>
<summary>各宿主手动安装路径与本地脚本 / CI 校验（可选）</summary>

#### 手动安装目录

将完整的 `skills/polish-github-readme/` 目录复制到对应宿主的 skills 目录，确保 `references/` 与 `scripts/` 和 `SKILL.md` 保持同级：

| Agent 宿主 | 项目级目录 | 全局目录（可选） | 验证已发现的方式 |
| --- | --- | --- | --- |
| **Antigravity** | `.agents/skills/polish-github-readme/` | `~/.gemini/config/skills/polish-github-readme/`（或在 `skills.json` 中注册） | 让 Agent 列出可用 skills，确认 `polish-github-readme` 在列 |
| **Claude Code** | `.claude/skills/polish-github-readme/` | `~/.claude/skills/polish-github-readme/` | 查看 `/skills` 或在对话中确认已加载 `polish-github-readme` |
| **Codex** | `.agents/skills/polish-github-readme/` | `~/.agents/skills/polish-github-readme/` | 使用 `$polish-github-readme` 调用或检查已加载 skills |
| **Cursor** | `.cursor/skills/polish-github-readme/`（或 `.agents/skills/polish-github-readme/`） | `~/.cursor/skills/polish-github-readme/` | 在 Agent Skills 设置中查看或在对话中提及 `polish-github-readme` |

在任意目标仓库中使用本 Skill 时，`SKILL.md` 规定 Agent 从**已加载的 `SKILL.md` 所在目录**解析脚本路径，再将目标仓库的 `README.md` 作为参数传入。

#### 验证本机辅助脚本与回归测试（贡献者 / CI，Python 3.10+）

```sh
# 只读静态审计（不启动浏览器，任意仓库安全，零依赖）
python skills/polish-github-readme/scripts/audit_readme.py ./README.zh-CN.md --strict

# 运行全套回归与负向对照测试
python -m unittest discover -s tests -v

# 只读校验亮色主 SVG -> 暗色派生 SVG 是否零漂移（不会覆盖已跟踪资产）
python skills/polish-github-readme/scripts/theme_svg.py assets/readme/zh-CN/hero-light.svg assets/readme/zh-CN/hero-dark.svg --preset swiss-vermilion --check

# 仅限可信本地仓库：静态审计 + 本地 Chrome 亮/暗/移动端探针与截屏
python skills/polish-github-readme/scripts/run_qa.py ./README.zh-CN.md --out-dir ./tmp-qa --strict
```

*完成标志：* `audit_readme.py --strict` 输出 `OK: all static, SVG, link, and copy-craft checks passed.`，`unittest` 全部通过，且 `theme_svg.py --check` 输出 `OK: hero-dark.svg matches hero-light.svg`。

> [!IMPORTANT]
> **本地浏览器预览仅限可信仓库：** 不加 `--skip-browser` 运行 `run_qa.py` 时，脚本会把本地 README HTML 与 SVG 载入本地 Chrome 文档。面对陌生或不可信仓库，请只运行静态 `audit_readme.py` 或 `run_qa.py --skip-browser`。

</details>

## 四种执行模式

每种模式都限定了可修改的文件范围，改文字时不会顺带生成新图，补配图时也不会改动原有正文：

| 模式 | 允许写入范围 | 必跑验收项 | 保持不变 |
| --- | --- | --- | --- |
| **`audit`（只读诊断）** | **目标仓库零写入**（临时产物只放系统临时目录） | `audit_readme.py` + 100 分量表报告 | 目标仓库全部文件 |
| **`copy`（纯改文案）** | 仅限指定语言的 README 文件 | `audit_readme.py --strict` | 现有图片引用与视觉资产 |
| **`visual`（仅配图与采集）** | `assets/readme/` 下资产（仅在确认后改 README 嵌入标签） | `theme_svg.py --check` + `run_qa.py`（可信仓库） | 现有 README 文案与链接 |
| **`full`（全套打磨）** | 指定语言 README + 确有必要的 `assets/readme/` 资产 | `audit_readme.py --strict`、`theme_svg.py --check`、`run_qa.py` | Git 历史（未经单独授权绝不提交、推送或外传附件） |

## 文案打磨前后对照

| 改写前（常见草稿） | 改写后（`polish-github-readme`） |
| --- | --- |
| *一站式赋能开发者，以革命性架构丝滑重塑下一代多智能体协作体验。* <!-- polish-ignore:hype --> | *在一个网页工作台里协调你各台电脑上的本地 coding agent；代码仓库、密钥与完整会话始终留在原机。* |
| *支持基于 `sh_agent_cooldown` 在 `error:rate_limited` 时进行双粒度挂起并通过零模型定时闹钟恢复。* | *触发配额限流时，会话挂起为 `idle` 而非直接失败，释放仓库队列并在窗口重置后零模型开销自动续跑。* |

> [!TIP]
> 在刻意展示反面文案的示例行末尾添加限定作用域的 `<!-- polish-ignore:hype -->`（可选 `:bullet` / `:all`），即可让 `audit_readme.py --strict` 继续严格校验文档其余所有规则。

## 三阶段闭环流程

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/pipeline-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/pipeline-light.svg">
    <img src="./assets/readme/zh-CN/pipeline-light.svg" width="100%" alt="三阶段闭环工作流：第一步使用 audit_readme.py 升级文案与结构；第二步采集实景截图或通过 theme_svg.py 派生双主题纯 SVG；第三步使用 devtools_qa_probe.js 完成本地浏览器探测与双主题验收。">
  </picture>
</p>

1. **先盘点事实：** 通读配置、文档、CLI 帮助与测试，确保每项能力描述都能对应仓库里的真实代码或文档。
2. **先理清结构与证据，再顺文字：** 按「读者适用性 → 证据核对 → 可运行首条命令与 `Done when` → 中英事实对齐 → 去 AI 腔」的顺序改写。
3. **按维护成本选媒介：** 优先使用纯 Markdown、终端输出、实景截图或原生 Mermaid；只在自定义排版确有收益时编写纯 SVG，并以单份 `*-light.svg` 经 `theme_svg.py` 派生 `*-dark.svg`（`--check` 保证 `0` 漂移）。
4. **按范围验收并汇报结果：** 所有仓库都运行静态审计，可信本地仓库再运行浏览器探针；交付时列明退出状态、被系统限制的视口和未测项，不夸大覆盖范围。

## 验收机制与信任边界

`run_qa.py` 会依次运行 `audit_readme.py`、生成经过主动内容净化的本地亮/暗 HTML 预览（`render_github_preview.py`），并在**同一份主题化 HTML** 上对三个矩阵单元同时执行 `devtools_qa_probe.js` 与截图：`desktop-light (1280×900)`、`desktop-dark (1280×900)`、`mobile-dark (390×844)`。

- **900px SVG 舞台与精确 WCAG 2.1 AA：** 本地 SVG 会挂载到 `900px` 测量舞台，检测 `viewBox` 越界、卡片 `<rect>` 四向溢出、文字碰撞、渲染字号，以及按未舍入值判定的 WCAG 2.1 AA 对比度（正文 `>= 4.5:1`，大字 `>= 24px` 或 `>= 18.67px` 粗体 `>= 3.0:1`）。渐变、半透明或无底色矩形的节点会显式计入 `unmeasuredContrast`，不会静默放行。
- **分级结果状态与退出码：**
  - `PASS`（`0`）：静态审计与全部浏览器矩阵单元均按请求视口通过，且 SVG 对比度无未测项。
  - `STATIC_ONLY`（`0`）：跳过浏览器阶段（`--skip-browser`）或未找到本地浏览器（若传入 `--require-browser` 则返回退出码 `1`）。
  - `INCONCLUSIVE`（`0`，加 `--strict-viewport` 时为 `1`）：无硬错误，但操作系统限制了无头浏览器的最小窗口宽度（例如 Windows 下无头 Chrome 请求 `390px` 时实际约为 `~504px`）或存在未测对比度节点。
  - `FAIL`（`1`）：存在静态错误、strict 告警、断图、水平溢出、SVG 越界/重叠、WCAG AA 不达标或缺失必需浏览器。
  - `ERROR`（`2`）：参数非法（例如显式指定不存在的 `--browser` 路径）或工具异常。
- **本地预览边界：** `render_github_preview.py` 是受控的本地亮/暗预览页，不等价于线上 GitHub 的完整 GFM 渲染结果。推送后的线上 GitHub 页面（以及真实手机宽度）仍需作为最终复核。

## 核心入口

| 路径 | 职责 |
| --- | --- |
| [`skills/polish-github-readme/SKILL.md`](./skills/polish-github-readme/SKILL.md) | 四模式工作流、权限门禁、可移植脚本契约与按需加载路由表 |
| [`skills/polish-github-readme/scripts/`](./skills/polish-github-readme/scripts/) | 零依赖质检与双主题工具（`audit_readme.py`、`run_qa.py`、`theme_svg.py`、`render_github_preview.py`、`devtools_qa_probe.js`） |
| [`skills/polish-github-readme/references/`](./skills/polish-github-readme/references/) | 按需加载参考：文案打磨、信息架构、媒介决策、色板、SVG 工艺、DevTools 质检与 100 分量表 |
| [`tests/test_scripts.py`](./tests/test_scripts.py) | 带负向对照用例的自动化回归测试（接入 GitHub Actions CI） |

## 适用边界与致谢

- **适合用于：** 需要清晰上手路径、准确技术表达与亮/暗浏览器检查的开源仓库、CLI 工具、库或中英双语项目 README。
- **不适合用于：** 个人 GitHub 主页统计卡片墙、自动生成的纯 API 文档站，或强动效/WebGL 商业落地页。
- **事实约束：** 不编造 Star 数、基准测试、用户规模或未实测兼容性，并自动提示常见本机家目录路径泄露。
- **外部操作授权：** 提交、推送、创建 PR 以及向 GitHub `user-attachments` 上传视频或附件，均须单独确认。
- **致谢：** 视觉克制理念受 MIT 开源项目 [`beautify-github-readme`](https://github.com/oil-oil/beautify-github-readme) 启发；实景采集与浏览器探针围绕 [`chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) 设计。

## 许可证

本项目采用 [MIT License](LICENSE) 开源。

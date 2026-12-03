# Copywriting & Expression Craft

Visual polish cannot rescue vague, repetitive, or logically weak prose. Evaluate and revise README copy in strict evidence-first priority order.

## 1. Editorial Verification Order (Check in This Sequence)

Never treat a short sentence or a clean cliché-scan as sufficient. Verify these five layers in order:

1. **Reader problem & applicability:** Does the opening tell a cold reader what the project does, who it is for, and when *not* to use it?
2. **Claim-to-evidence alignment:** Does every capability, security guarantee, performance bound, or compatibility statement trace directly to real code, tests, CI, or docs in the repository? Cut or qualify any unsupported claim.
3. **First runnable command & observable outcome:** Does the first Quick Start command state prerequisites, run cleanly without hidden state, and define a concrete `Done when:` check? If an example was not executed in this environment, label it explicitly as unverified.
4. **Cross-language factual alignment:** If the repository maintains bilingual READMEs (e.g., `README.md` + `README.zh-CN.md`), verify that commands, limits, exit codes, and caveats match across languages—without forcing identical sentence trees.
5. **Sentence-level line editing:** Tighten wording, strip AI clichés, split dense bullet walls, and sharpen transitions. Wordlists in Section 3 are advisories only—they catch common fluff, not broken logic.

## 2. The Senior-Engineer Voice

Write like a calm principal engineer explaining a system to a sharp peer who has 30 seconds to decide whether to try it:

- **State the concrete mechanism before the claim.** Say *how* it prevents data loss or skips an LLM call; let the reader conclude that it is fast or safe.
- **Lead with the user's outcome, not internal class names.** Move internal identifiers (`premerge_verify`, `sh_agent_cooldown`) to design docs unless the reader literally types them in a command or config file.
- **Name constraints and non-goals early.** Saying what a tool *does not* do ("read-only by default; never merges PRs", "trusted local repos only for HTML preview") builds more credibility than a tenth feature bullet.
- **Prefer active verbs and short sentences.** One sentence, one fact. Split 80+ word bullets or convert multi-item comparisons into compact tables.

## 3. Anti-AI-Slop & Hype Advisory List

Flag and rewrite empty filler phrases (use `audit_readme.py` as a fast lint pass, never as the sole quality bar):

### English phrases to cut or replace

| Avoid (vague hype / AI cliché) | Replace with concrete substance |
| --- | --- |
| *revolutionize, game-changing, next-gen, cutting-edge* | State the exact architectural difference (e.g., "runs over a single local SQLite file with no broker") |
| *seamless, effortless, blazing-fast, supercharge* | State step count, latency bound, or runtime condition (e.g., "pairs in 2 commands", "0 LLM calls when idle") |
| *leverage, utilize, empower, unlock, harness* | Use plain verbs: **use, run, share, route, block, inspect** |
| *robust, comprehensive, powerful, holistic* | Name what is covered and what fails closed |
| *delve into, elevate, streamline, ecosystem* | Name the exact workflow step, file, or interface |
| *In today's fast-paced world…* / *Not just X, but also Y* | Delete throat-clearing; start with what the tool does |

### Chinese phrases to cut or replace

| 避免（营销腔 / AI 腔） | 替换为具体机制或事实 |
| --- | --- |
| *赋能、全面重塑、革命性、颠覆性、降维打击* | 直接写清改变了哪个环节、省掉了哪一步 |
| *一站式、全链路闭环、极致丝滑、无缝衔接* | 写清实际覆盖的起止边界与连接方式（如「单文件 SQLite 持久化」「纯出站 WebSocket」） |
| *强大、完善、优雅、海量、深度融合* | 列出具体支持范围、上限、策略或实测边界 |
| *不仅……而且……、致力于打造、为开发者保驾护航* | 删去铺垫，首句直给结论与动作 |
| *抓手、底座、范式、心智模型*（非领域专词时） | 换回具体名词：配置项、账本、脚本、接口、工作流 |

## 4. Before / After Rewrite Clinic

### Opening sentence
- **Weak:** *Otto is a powerful, next-generation AI platform that seamlessly empowers developers to orchestrate multiple coding agents across a unified ecosystem.*
- **Polished:** *Otto is a self-hosted coordinator for the coding agents on your computers. You talk to one Steward in a browser; your code, keys, and session logs stay on local disk.*

### Dense technical bullet wall
- **Weak:** *Supports dual-granularity quota cooldowns (`pi:<provider>` and `agent:<kind>`) recorded in `sh_agent_cooldown` when encountering `error:rate_limited` so sessions park in `idle` instead of `broken`, freeing serial repo slots and auto-resuming via zero-LLM alarm when `limitedUntil` expires.*
- **Polished:** *Rate-limit windows pause the session in `idle` instead of failing it, free the repo queue for other work, and auto-resume with zero LLM calls once the quota resets.*

### Onboarding step without a verification signal
- **Weak:** *Run `otto connect` to link your machine and enjoy!*
- **Polished:**
  ```sh
  otto connect <your-url> <one-time-code>
  otto status
  ```
  *Done when: your machine appears online in **Machines** and a small read-only task returns a result.*

### Chinese translationese vs idiomatic Chinese
- **Weak (直译腔):** *Otto 允许你在一个地方管理你的运行在多台电脑上的本地代理，并且确保你的代码永远不会离开你的机器。*
- **Polished (地道中文):** *你只需在一个网页工作台里对话；Steward 负责跨机调度与记忆，代码仓库、本地密钥与完整会话始终留在原机。*

## 5. Bilingual Craft Rules (EN ↔ ZH-CN)

When maintaining both `README.md` and `README.zh-CN.md`:

1. **Align facts, commands, limits, and links—not literal sentence trees.** Both languages must agree on every technical claim, CLI flag, and exit code, while allowing idiomatic phrasing and natural section rhythm.
2. **Write natural Chinese technical prose:**
   - Avoid stacked `的` chains (`你的运行在你的服务器上的……`). Break long modifiers into two crisp clauses.
   - Keep identifiers, CLI flags, and standard terms in English (`worktree`, `SQLite`, `WebSocket`, `PR`, `SKILL.md`).
   - Use full-width Chinese punctuation (`，。、：（）「」`) in prose and consistent spacing around inline code.
3. **Update both languages in the same pass** whenever changing commands, caveats, or guarantees.

## 6. Scannability Rules

- **Lead paragraph:** 2–3 sentences max (<= 55 English words or <= 110 Chinese characters).
- **Feature bullets:** 4–6 bullets max per section; **bold 3–6 word lead-in** + 1–2 concise sentences.
- **Tables over prose walls:** Use a 2–3 column table whenever comparing 3+ adapters, commands, modes, or safety boundaries. Keep cells short for narrow screens.
- **One place per fact:** State each mechanism once in its primary section; link instead of repeating it across three sections.

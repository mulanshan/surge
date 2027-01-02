# Mulanshan Surge Rules

自用 Surge 分流规则与原生 `DOMAIN-SET` 仓库（纯规则公开源）。

- `rule/Surge/`：分流规则集、基础去广告 `DOMAIN-SET`、可复现上游规则镜像与配置模板。
- `local-surge-control/`：本机 Surge CLI / HTTPS HTTP API / MCP 只读巡检与运维工具集。

所有 `.sgmodule` 模块与响应脚本已迁出至独立私有仓库，本公开仓库不再托管任何模块或 JavaScript 脚本（由 CI 门禁强制校验）。

## 目录

- [公开规则使用说明](#公开规则使用说明)
- [rule / Surge（规则集）](#rule--surge)：[基础去广告域名集](#基础去广告域名集) · [自托管生成镜像](#自托管生成镜像) · [AI / LLM / Coding](#ai--llm--coding) · [海外社交平台](#海外社交平台) · [大文件下载与测速](#大文件下载与测速) · [海外网页视频](#海外网页视频) · [Apple 系统服务](#apple-系统服务) · [Amazon / Resolve 规则选择](#amazon--resolve-规则选择) · [豆瓣](#豆瓣) · [TMDb](#tmdb) · [Docker / OCI 镜像拉取](#docker--oci-镜像拉取) · [番茄小说回国分流](#番茄小说回国分流) · [示例配置](#示例配置)
- [日志导出与候选规则开发](#日志导出与候选规则开发)
- [授权与第三方来源](#授权与第三方来源)
- 变更历史：[CHANGELOG.md](CHANGELOG.md)

## 公开规则使用说明

本仓库作为 Mac、iOS、Apple TV 与家庭网关共享的公开 Surge 规则源。`main` 保存通过 CI 语法门禁与哈希校验的规则集快照，所有设备无需鉴权即可通过 GitHub Pages 或 `raw.githubusercontent.com` 稳定拉取并自动热更新。

抓包、请求导出和本地分析报告默认写入 `reports/`、`rule/Surge/reports/` 或临时目录，这些路径已加入 `.gitignore`，避免误把日志和请求内容提交到公开仓库。

- 规则变更、上游同步与回滚流程：[docs/RELEASE_PROCESS.md](docs/RELEASE_PROCESS.md)
- 基础去广告域名集调研边界：[docs/BASIC_ADBLOCK_RESEARCH.md](docs/BASIC_ADBLOCK_RESEARCH.md)
- 运行态审计历史快照：[docs/RUNTIME_AUDIT_2026-07-27.md](docs/RUNTIME_AUDIT_2026-07-27.md)（[2026-07-13](docs/RUNTIME_AUDIT_2026-07-13.md)）
- 变更历史：[CHANGELOG.md](CHANGELOG.md)
- 安全问题报告：[SECURITY.md](SECURITY.md)

## rule / Surge

规则集不包含策略，使用时在主配置 `[Rule]` 里指定策略组。个人规则应放在广泛的 China、Google、Microsoft、GitHub 等社区规则前面。

### 基础去广告域名集

文件：[rule/Surge/adblock.domainset](rule/Surge/adblock.domainset)

推荐在共享主配置 `[Rule]` 中引用（三端自动同步，支持每日静默热更新与 Surge 标准 `REJECT` 防重试风暴保护）：

```ini
DOMAIN-SET,https://mulanshan.github.io/surge/rule/Surge/adblock.domainset,REJECT,extended-matching,"update-interval=86400"
```

当前范围（171 条精确域名 / 后缀）：

- Apple 广告归因与 Search Ads：`api-adservices.apple.com`、`iadsdk.apple.com`、`.qwapi.com`
- Google / AdMob 广告：DoubleClick（`doubleclick.net`、`doubleclick-cn.net`）、Google Ad Services、Google Syndication、`app-ads-services.com` 等
- 腾讯广告 SDK：GDT / 优量汇的明确广告入口（`a/c/mi/rpt/v/win.gdt.qq.com`、`sdk/sdkreport/tangram.e.qq.com` 等）
- 字节 / 穿山甲：专用穿山甲 SDK/DSP 域（`pangolin-sdk-toutiao*`、`pangolin-dsp-toutiao.com`）与日志已确认的广告素材主机
- 国内移动广告交易与聚合 SDK：`tanx.com`、`adukwai.com`、`anythinktech.com` 及快手/Sigmob/百青藤精确 SDK 入口
- 番茄小说：只拦真机日志确认的 `log` / `rtlog` / `mon` 精确主机
- 本机浏览器与海外应用中持续出现的 AppNexus、Integral Ad Science、AdKernel、Teads、`ads-pixiv.net`、`ad-stir.com`、`ads-twitter.com` 等独立广告网络
- 仅使用精确 `DOMAIN` / `DOMAIN-SUFFIX` + Surge 内置 `REJECT`

安全边界：

- 无 JavaScript、无 MITM、无 URL Rewrite、无 Map Local、无 IP/关键词规则
- 不整域拒绝 `qq.com`、`snssdk.com`、`zijieapi.com`、`byteimg.com` 等混合业务域
- 番茄只包含精确日志主机，不包含阅读、图片、听书、视频、账号或支付接口
- 不包含具体第一方业务接口或媒体 CDN
- 不拦截 Sentry/Crashlytics/OpenTelemetry、HTTPDNS、购买、订阅、账号、支付或收据接口
- AppsFlyer、Adjust、`app-measurement.com` 等归因/统计默认不进入基础核心规则

### 自托管生成镜像

目录：[rule/Surge/generated](rule/Surge/generated)

这个目录保存从外部成熟规则源解析、去重并重新标注后的自托管生成镜像。它们不是完全独立原创内容，仍受各上游许可证和署名要求约束。来源、已审查哈希与许可证元数据在
[rule/Surge/sources/managed-rules.yaml](rule/Surge/sources/managed-rules.yaml)，生成脚本是
[scripts/generate-managed-surge-rules.py](scripts/generate-managed-surge-rules.py)。

只读检查当前快照：

```bash
scripts/generate-managed-surge-rules.py --check
scripts/generate-managed-surge-rules.py --check-upstream
```

15 个 Blackmatrix 输入固定到同一个完整 Git commit；11 个 Sukka 输入保存为仓库内精确字节快照。moving URL 只用于漂移告警，不参与可复现构建。接受更新时必须显式指定规则集；远端 GitHub 源还必须提供已审查的 40 位 commit，并同时提交 manifest、upstream snapshot、规则文件和 JSON 元数据。详细流程见 [docs/RELEASE_PROCESS.md](docs/RELEASE_PROCESS.md)。

每个生成文件都会写入：

- 规则用途和建议策略
- 不可变上游 URL 或仓库内 snapshot，以及单独的 tracking URL
- 上游内容 SHA-256
- 上游规则数量
- 合并后的唯一规则数量

域名密集的混合规则集同时生成一个 Surge 原生 `.domainset` 和一个很小的
`.non-domain.list`。主配置让二者相邻并使用同一策略；`no-resolve` 只保留在仍含 IP
规则的残余 `RULE-SET`。原完整 `.list` 继续作为兼容与快速回滚快照，但不会在优化配置中重复加载。

注意：当规则配置引用 `https://mulanshan.github.io/surge/rule/Surge/generated/...`（GitHub Pages）而非 `raw.githubusercontent.com` 时，`main` 合并后存在约 1–5 分钟的 `pages build and deployment` 构建与 CDN 传播窗口。新增或拆分 `.domainset` / `.non-domain.list` 后，请等待新 URL 返回 `HTTP 200` 再在 Mac / iOS / Apple TV 上执行外部资源刷新与配置重载，避免设备在传播窗口内首次拉取 `404` 导致规则集进入未就绪状态并退回兜底策略。

### AI / LLM / Coding

文件：[rule/Surge/generated/openai.list](rule/Surge/generated/openai.list)、[rule/Surge/generated/claude.list](rule/Surge/generated/claude.list) 和 [rule/Surge/ai.list](rule/Surge/ai.list)

```ini
# 放在 Microsoft、China、Google、global 等大规则之前
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/ai.list,us,extended-matching,no-resolve
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/generated/openai.list,us,extended-matching,no-resolve
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/generated/claude.list,us,extended-matching,no-resolve
```

AI 规则按三层保存：

- `rule/Surge/generated/openai.list`：OpenAI / ChatGPT / GPT 专用，单独保留，方便以后按日志独立调整。
- `rule/Surge/generated/claude.list`：Claude / Anthropic 的可复现基线，从完整 commit 和 SHA-256 生成，与网站、API 和附件补充域名统一使用 `us`。
- `rule/Surge/ai.list`：其他 AI 服务的自维护入口，包含 Claude 补充域名、Gemini/NotebookLM、Microsoft/GitHub Copilot、Cursor、Windsurf、Grok/xAI、Hugging Face、推理服务、生成式媒体和常见海外 AI 服务；统一使用明确的 `us` 策略。Muse / Meta AI 自 2026-12-10 起移入 `social.list`，与同一 Meta 账号的其他服务共用社交出口。

`us` 是本环境中具体代理的名字，使用时应替换为自己的美国出口。列表按服务域名维护，不将整个 `.ai` 顶级域、Google、Microsoft 或 GitHub 全部归为 AI。

### 海外社交平台

文件：[rule/Surge/social.list](rule/Surge/social.list)、[rule/Surge/tiktok.list](rule/Surge/tiktok.list)

```ini
# TikTok 香港不可用且为大流量视频，单独走 自动（US → 洛杉矶 → HK）
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/tiktok.list,自动,extended-matching
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/social.list,社交,extended-matching
```

`social.list` 覆盖 Meta 家族（`meta.com`（含 `auth.meta.com` / `accountscenter.meta.com`）、Facebook、Instagram 及短链 `ig.me`、Threads、WhatsApp、Oculus、Muse / Meta AI）、X / Twitter、Reddit 与 Discord 的精确官方域名后缀（不含 `DOMAIN-KEYWORD` 子串扫描）。主配置 `社交` 组采用 `洛杉矶 → US → 新加坡 → HK` 多级 `fallback`（默认走经 `链式入口` 同城 `<1 ms` 落地的 GCP 洛杉矶静态 IP 纯净美西节点 `洛杉矶`，规避主力机房 IP 在 Meta / Instagram 的地区偏移并零消耗计量的中转流量）。全屋终端与服务器容器（经 ATV Surge 统一网关）共用同一 `社交` 出口，保证浏览器经 CookieCloud 同步到服务器的登录态 IP 一致；同一 Meta 账号的社交、Meta AI 与账号中心也因此始终共用一个出口。Grok / xAI 在香港受限，继续留在 `ai.list`。

### 大流量下载、元数据与镜像拉取

文件：[rule/Surge/bulk-download.list](rule/Surge/bulk-download.list)

```ini
# 放在 google / global 之前
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/bulk-download.list,自动,extended-matching
```

合并原 `tmdb.list`、`docker-oci.list`、`dev-mirrors.list`、`download.list`（内容不变，由 `scripts/test_ai_routing.py` 断言为完整超集），统一交给 `自动`（`us` 优先）：

- 影视/音乐元数据：TMDB 网站/API/图片、`fanart.tv`、`omdbapi.com`、`mdblist.com`、`musicbrainz.org`、`theintrodb.org`、`mb3admin.com`
- Docker / OCI：Docker Hub 认证/索引/仓库、`docker.io`/`docker.com`、镜像层 CDN、GHCR
- 构建镜像：Debian/Ubuntu/Alpine/PostgreSQL/PyPI/npm/crates/Go/Rust
- GitHub Releases / raw / codeload / LFS 内容 CDN、Google `gvt1.com`/`gvt2.com`、Speedtest / Cloudflare 测速及高频应用更新

`HK` 出口依赖计量的阿里云 CDT 中转，这些主机若落入 `global` → `Proxy (HK)` 会快速消耗额度。GitHub 网页与 API 保持走 HK 以换取低延迟；Hugging Face 已由 `ai.list` 走 `us`。旧的 4 个文件暂时保留做过渡兼容，稳定后移除。

### 美西优先站点

文件：[rule/Surge/us-priority.list](rule/Surge/us-priority.list)

```ini
# 放在 AI 与 PrivateTracker 规则之前
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/us-priority.list,自动,extended-matching
```

合并原 `us-sites.list` 及实测漏网验证组件：Cloudflare 人机验证组件、`hcaptcha.com`、Stripe 支付组件 CDN（`stripecdn.com`/`stripe.network`）与需同出口的论坛（linux.do / NodeSeek / V2EX）。`static.cloudflareinsights.com` 特意不收录，避免截胡 `generated/openai.list` 的 AI 出口；欧美刮削源已统一迁入 `tw-sites.list` 与主力 DMIT IP 隔离。

### 台湾出口站点与公开 BT 索引

文件：[rule/Surge/tw-sites.list](rule/Surge/tw-sites.list)

```ini
# 放在 PrivateTracker 之后（u2.dmhy.org 是 PT，dmhy.org 走台区）
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/tw-sites.list,台区,extended-matching
```

覆盖观影网、`4ktop.com`、`re0.me`/`hdhive`、色花、`javdb`/`mvdc.top`、动漫花园、欧美非日区刮削源（`theporndb.net`/`r18.dev`/`1pondo.tv` 等 11 站）、海外新闻爬虫源（`zaobao.com`/`zaobao.com.sg`/`mktnews.net`），以及公开 BT 索引与 RSS（Nyaa、1337x、TorrentGalaxy、YTS、EZTV、TokyoTosho、`1lou.me`）。仅走网页/RSS 检索，实际 BT 传输由服务器直连；使用台湾原生家宽（+ GCP 台北备胎）出口，抗 Cloudflare 反爬且彻底与主力 DMIT 出口 IP 隔离。

### 海外网页视频

文件：[rule/Surge/web-video.list](rule/Surge/web-video.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/web-video.list,us,extended-matching,no-resolve
```

覆盖海外大流量网页视频与在线视频 CDN（Pornhub 完整域名与 `phncdn.com`/`phprcdn.com`/`ypncdn.com` 媒体 CDN、麻豆及常见成人网页视频站、Twitch、Vimeo、Dailymotion、Kick），统一走 `us`（DMIT 优化大流量线路），避免网页与视频流 CDN 分裂落入 `global` / `FINAL` 消耗阿里云 ECS 中转流量。全部采用精确 `DOMAIN-SUFFIX` 规则。

### Apple 系统服务

文件：[rule/Surge/generated/apple.list](rule/Surge/generated/apple.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/generated/apple.list,DIRECT,extended-matching
```

这个生成镜像从 blackmatrix7 Apple、Sukka Apple domains、Sukka Apple China domains 和 Sukka Apple
IP 规则合并生成，覆盖 iCloud、CloudKit、App Store、Maps、中国区 Apple 域名和 Apple IP 段。Apple TV
媒体条目单独放在 `generated/apple-tv.list`，必须在 Apple 系统 `DIRECT` 规则之前加载，避免 `TV` 进程和
AppleTV User-Agent 被系统规则抢先命中。

### Amazon / Resolve 规则选择

Amazon 社区规则常见两版：`Amazon.list` 和 `Amazon_Resolve.list`。两者内容基本相同，区别在于
IP-CIDR 规则是否带 `no-resolve`。

- `Amazon.list`：IP-CIDR 带 `no-resolve`，更适合作为默认选择，避免为了匹配 Amazon/AWS IP 段额外解析域名。
- `Amazon_Resolve.list`：IP-CIDR 不带 `no-resolve`，匹配更激进，但 AWS IP 范围很大，容易把跑在 AWS 上的非 Amazon 业务也卷入。

本仓库原则：默认采用带 `no-resolve` 的规则方式；只有日志证明某服务必须靠 IP 段强匹配时，才单独评估
Resolve 版。当前主配置没有引用完整 Amazon 规则，只保留更细的 `generated/prime-video.list`。

### 豆瓣

文件：[rule/Surge/douban.list](rule/Surge/douban.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/douban.list,DIRECT,extended-matching,no-resolve
```

覆盖豆瓣网页、移动网页、App/API 与 `douban.fm` 这些带登录 Cookie 的域名。日常状态下全终端与 mulanshan 服务器容器（经 ATV Surge 统一网关）及 Emby 神医助手统一走家庭宽带 `DIRECT` 直连，保持浏览器与 CookieCloud 同出口 IP；当未来需要大批量刮削时，仅需将此处切回 `台区` 出口即可全局生效。不带 Cookie 的图片 CDN `doubanio.com` 始终走 `DIRECT` 直连。

### 番茄小说回国分流

文件：[rule/Surge/fanqie-novel-cn.list](rule/Surge/fanqie-novel-cn.list)
Loon 文件：[rule/Loon/fanqie-novel-cn.list](rule/Loon/fanqie-novel-cn.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/fanqie-novel-cn.list,China,extended-matching
```

先引用 `rule/Surge/adblock.domainset` 基础去广告域名集，再添加番茄回国分流。如果人在中国大陆、不需要代理回国，策略可以用 `DIRECT`。

Loon 引用时不要加 Surge 的 `extended-matching` 参数，策略名按自己的配置替换，例如：

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Loon/fanqie-novel-cn.list,回国
```

命名为“番茄小说”的中文规则集地址仍然保留：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/%E7%95%AA%E8%8C%84%E5%B0%8F%E8%AF%B4.list
```

### 示例配置

唯一推荐文件：[rule/Surge/generated/rule-section-managed.conf](rule/Surge/generated/rule-section-managed.conf)

这个示例展示已审查镜像、AI、Apple 系统、Apple TV 和流媒体规则的推荐顺序。使用前按自己的策略组名称替换策略名。旧 [rule/Surge/rule-section.conf](rule/Surge/rule-section.conf) 仅为兼容提示，不再作为推荐配置。

权威关系：活跃 Surge profile（iCloud 中的 `DMIT-Common.dconf`）是实际路由的唯一事实来源；本示例文件是与其对齐维护的参考模板，两者不一致时以活跃 profile 为准。

## 日志导出与候选规则开发

脚本：[rule/Surge/scripts/export-fanqie-candidates.sh](rule/Surge/scripts/export-fanqie-candidates.sh)、[rule/Surge/scripts/export-camscanner-candidates.sh](rule/Surge/scripts/export-camscanner-candidates.sh)

默认通过 iPhone Surge HTTPS HTTP API 读取最近请求并生成候选报告；设备地址必须由环境变量或 `--host` 明确提供，仓库不保存家庭 LAN 地址：

```bash
SURGE_REMOTE_HOST=ios-surge.local rule/Surge/scripts/export-fanqie-candidates.sh
```

针对 Surge Mac 6.11+ / Surge iOS 6.0+ 已落盘的 HTTP 抓包会话（避免内存 `recent` 缓冲区冲刷丢失请求），也可通过 `--session latest`（或指定会话名）分页导出完整会话：

```bash
SURGE_REMOTE_HOST=127.0.0.1 SURGE_IOS_PROFILE="$HOME/Library/Mobile Documents/iCloud~com~nssurge~inc/Documents/DMIT-Mac.conf" \
  rule/Surge/scripts/export-fanqie-candidates.sh --session latest
```

输出目录强制为 `0700`，报告文件强制为 `0600`；`reports/` 已加入 `.gitignore`，HTTP API key 通过标准输入交给 `curl`，原始请求默认在临时文件中处理并自动删除。

## 授权与第三方来源

仓库自写代码的授权见 [LICENSE](LICENSE)。`rule/Surge/generated/` 中的生成规则包含来自多个上游项目的衍生内容，不能因为托管在本仓库就视为重新授权；具体来源、许可证和保留要求见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 manifest 元数据。

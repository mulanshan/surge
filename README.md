# Mulanshan Surge

自用 Surge 大仓库。顶层只保留两个主要入口，方便在 GitHub 和移动端文件视图里查找：

- `rewrite/Surge/`：模块、增强、去广告、脚本。
- `rule/Surge/`：分流规则集和规则示例。

原 `mulanshan/surge-rules` 里的分流规则已迁入本仓库；旧仓库已停止使用。新配置统一使用 `mulanshan/surge`。

## 目录

- [公开使用](#公开使用)
- [rewrite / Surge（模块）](#rewrite--surge)：[YouTube](#youtube) · [Instagram](#instagram) · [高德地图](#高德地图) · [扫描全能王](#扫描全能王) · [京东](#京东) · [微信](#微信) · [小红书](#小红书) · [微博](#微博) · [哔哩哔哩](#哔哩哔哩)
- [rule / Surge（规则）](#rule--surge)：[基础去广告域名集](#基础去广告域名集) · [自托管生成镜像](#自托管生成镜像) · [AI / LLM / Coding](#ai--llm--coding) · [海外社交平台](#海外社交平台) · [海外网页视频](#海外网页视频) · [购物与地区支付](#购物与地区支付) · [Apple 系统服务](#apple-系统服务) · [豆瓣](#豆瓣) · [TMDb](#tmdb) · [Docker / OCI](#docker--oci-镜像拉取) · [番茄小说](#番茄小说回国分流) · [示例配置](#示例配置)
- [日志导出与候选规则开发](#日志导出与候选规则开发)
- [授权与第三方来源](#授权与第三方来源)
- 变更历史：[CHANGELOG.md](CHANGELOG.md)

## 公开使用

本仓库直接作为公开 Surge 模块和规则仓库使用。`main` 保存通过 CI 和审查的最新模块定义与规则快照；脚本型稳定模块的 `script-path` 固定到不可变 tag，避免普通提交未经验证就改变设备正在执行的 JavaScript。手机和服务器继续使用 `https://raw.githubusercontent.com/mulanshan/surge/main/...` 模块地址，不需要重装模块。

需要立即刷新时，在 Surge 里更新外部资源或重新加载配置。抓包、请求导出和本地分析报告默认写入 `reports/`、`rule/Surge/reports/` 或临时目录，这些路径已加入 `.gitignore`，避免误把日志和请求内容提交到公开仓库。

- 模块状态与真机验证矩阵：[docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- 分支、不可变 tag、发布和回滚流程：[docs/RELEASE_PROCESS.md](docs/RELEASE_PROCESS.md)
- 当前 Mac / iOS 运行态基线：[docs/RUNTIME_AUDIT_2026-07-27.md](docs/RUNTIME_AUDIT_2026-07-27.md)（历史快照：[2026-07-13](docs/RUNTIME_AUDIT_2026-07-13.md)）
- 发布与变更历史：[CHANGELOG.md](CHANGELOG.md)
- 安全问题报告：[SECURITY.md](SECURITY.md)

## rewrite / Surge

### YouTube

文件：[rewrite/Surge/youtube-self.sgmodule](rewrite/Surge/youtube-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/youtube-self.sgmodule
```

这是当前仓库唯一维护的 YouTube 去广告与后台播放模块。仓库里只保留这一个 YouTube 模块和一个响应脚本：

- 模块：`rewrite/Surge/youtube-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/youtube/youtube-self.response.js`

当前范围：

- 处理 `player` / `get_watch` / `next` 播放链路广告，并尝试后台播放与 PiP
- 对首页/搜索 `browse` / `search`、详情页 `next` 与 `get_watch.contents.next` 按 protobuf 的 `ItemSectionRenderer -> richItemContents` 结构删除整张赞助卡，避免只清空内容后留下灰壳
- 支持 `reel/reel_watch_sequence` Shorts 插播广告剥离与可选底栏入口精简开关（`隐藏上传按钮`、`隐藏Shorts入口`、`隐藏选段入口`，默认均关闭），信息流按零 UTF-8 解码原始字节扫描
- 保留 googlevideo 初始化广告与广告统计 Map Local 拦截

已安装当前订阅的设备只需在 Surge 中更新模块，旧显示名 `YouTube Self` 会变为 `YouTube`；新设备使用上面的固定地址安装一次。其他旧模块，如 `Youtube (Music) Enhance`、`YouTube Self Fast`、`YouTube Self iOS`、`YouTube Self Local`、`YouTube Safe Lite`、`YouTube Readable Enhance`、本地候选模块和抓包/调试模块应停用并移除。更新后确认脚本来自当前已通过真机验证的正式分发 tag `surge-self-v2026.11.25`，query 版本为 `v=20261125-1`。

能力边界（SSAP）：YouTube 自 2024 年起试验并逐步扩大服务端广告注入（SSAI，社区称 SSAP），把广告直接拼进视频流。本模块与所有 protobuf 改写路线一样，只能拦截客户端插入的广告；命中 SSAP 实验的账号或设备会出现"模块开着但仍有广告"，这是预期行为而非模块故障。

安全边界：

- 不使用第三方脚本
- 只从 `mulanshan/surge` 加载 `rewrite/Surge/scripts/youtube/youtube-self.response.js`
- 脚本不发起外部请求
- 不上传请求、响应、账号、cookie 或 token

### Instagram

文件：[rewrite/Surge/instagram-self.sgmodule](rewrite/Surge/instagram-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/instagram-self.sgmodule
```

这是自有可审计的 Instagram 增强模块。2026-07-12 使用 iPhone 上的 Instagram `437.2.0` 复测：原生 App 的 `i.instagram.com` 主链路仍会在 TLS 握手后主动断开，Surge 明确记录 `MITM failed ... certificate pinning`。因此正式模块不强行解密原生 API，而是把当前可工作的 Web Feed 广告清理合并进主安装地址。

- 模块：`rewrite/Surge/instagram-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/instagram/instagram-self.response.js`

当前功能范围：

- 清理 `www.instagram.com` 的 `api/graphql`、`graphql/query`、`api/v1/feed`、`api/v1/discover`、`api/v1/clips` 响应中的明确广告、赞助和付费合作节点
- 按完整 `edge / node / media_or_ad / item` 包装删除广告条目，避免只清空内容后留下空白卡片
- 兼容 `for (;;);` JSON 前缀；没有命中广告时不重写响应体
- 不追加 `i.instagram.com`、`graph.instagram.com`、`gateway.instagram.com`、聊天和媒体 CDN 到 MITM
- 仅拦截同时带 `netseer-ipaddr-assoc` 标记并属于 `fbcdn.net` 的真机已验证辅助探测主机
- `injected_*` 容器只递归删除带明确广告标志的实体，正常推荐与未知结构保持原样
- 保留登录、私信、上传、账号、媒体 CDN 和正常内容流
- 不使用第三方脚本
- 不上传请求、响应、账号、cookie 或 token
- 不整域拒绝 `instagram.com`
- 原生 iOS App 信息流广告与正常内容共用被钉扎的第一方 API；在不越狱、不注入 App 的前提下，Surge 不能只删除这部分广告而不破坏正常联网

调研和真机边界见：[docs/INSTAGRAM_SELF_RESEARCH.md](docs/INSTAGRAM_SELF_RESEARCH.md)。

社区参考结论：

- blackmatrix7 / ios_rule_script 的 Instagram 规则主要是分流域名覆盖：`instagram.com`、`cdninstagram.com`、`instagr.am` 和 `DOMAIN-KEYWORD,instagram`
- 公开搜索到的大合集通常是全平台去广告或全量 MITM 配置，不是 Instagram 专用自维护脚本
- 当前模块不引入第三方成品脚本或现成片段；实现代码全部写在本仓库里

已安装当前订阅的设备直接更新模块即可，显示名会从 `Instagram Self` 变为 `Instagram`；新设备使用同一固定地址安装。

### 高德地图

文件：[rewrite/Surge/amap-self.sgmodule](rewrite/Surge/amap-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/amap-self.sgmodule
```

这是自有可审计的高德地图去广告模块。仓库里只保留这一个高德模块和一个响应脚本：

- 模块：`rewrite/Surge/amap-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/amap/amap-self.response.js`

当前功能范围：

- 清理开屏广告接口 `ws/valueadded/alimama/splash_screen`
- 在消息盒子与通知列表 `ws/msgbox/pull`、`ws/message/notice/list` 中只过滤明确广告实体，保留正常服务通知
- 清理首页广告卡片 `ws/faas/amap-navigation/main-page`
- 清理搜索热词广告配置 `ws/shield/search/new_hotword`
- 清理 DSP/推荐广告配置 `ws/shield/dsp/profile/index/nodefaas`
- 对明确广告/归因接口使用 Map Local 返回空响应
- 覆盖 `m5.amap.com`、`m5-zb.amap.com`、`m5-x.amap.com` 与 `m6.amap.com`，提供 `精简周边与出行推广` 可选开关及仅限 `AMap*` User-Agent 的 `amdc.m.taobao.com` HTTPDNS 阻断规则（不影响淘宝/支付宝）

安全边界：

- 不使用第三方脚本
- 只从 `mulanshan/surge` 加载 `rewrite/Surge/scripts/amap/amap-self.response.js`
- 脚本不发起外部请求
- 不上传请求、响应、账号、cookie 或 token
- 不整域拒绝 `amap.com`
- 不拦截天气、路线规划、导航、搜索主业务和账号接口

已安装当前订阅的设备直接更新模块即可，显示名会从 `高德地图 Self` 变为 `高德地图`；新设备使用同一固定地址安装。

### 扫描全能王

文件：[rewrite/Surge/camscanner-self.sgmodule](rewrite/Surge/camscanner-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/camscanner-self.sgmodule
```

这是自有可审计的扫描全能王 / CamScanner 专用模块。正式显示名统一为“扫描全能王”；固定 URL
保持不变，已安装设备直接更新即可。仓库里只维护这一个当前模块和一个响应脚本：

- 模块：`rewrite/Surge/camscanner-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/camscanner/camscanner-self.response.js`

旧标签 `camscanner-self-v1.0.0` 已标记为 `retired-moved`：远端引用不再指向原始发布状态，不能继续作为安装、校验或回滚地址。仍在使用该 URL 的设备应删除旧订阅，改用上面的 `main` 模块地址，并同时启用“基础去广告模块”。当前扫描全能王脚本属于受 release manifest 校验的统一 `surge-self-vYYYY.MM.DD[.N]` 发布链；回滚只能选择 manifest 中显式标记 `rollback_eligible: true` 的完整 bundle，不能复用或移动旧标签。详细迁移规则见 [docs/RELEASE_PROCESS.md](docs/RELEASE_PROCESS.md)。

当前 `main` 已切换到“基础模块 + 专用模块”分层。已安装“扫描全能王 Self v2”的设备更新原订阅后会显示为“扫描全能王”；旧架构“扫描全能王 Self”仍应停用。已完成 iOS 5.23.0 真机回归并晋升为 `stable`，支持 `open.camscanner.com` 与 `api/api-cs.intsig.net` 双域名族及 `get_startpic` 开屏清理。

当前 `main` 功能范围：

- 拦截扫描全能王第一方广告、统计、崩溃和行为采集域名
- 清理启动弹窗、运营活动、广告配置、页面运营位、新功能弹窗、推荐广告和营销位 JSON 容器
- 对明显广告/统计路径和真机出现的 `upload_ad_record` 使用 Map Local 返回空响应
- 保留账号、云同步、OCR、PDF 转换、购买校验和主业务接口
- Google、腾讯等跨 App 广告域名统一由主配置 `rule/Surge/adblock.domainset` 处理
- AppsFlyer、Adjust、`app-measurement.com`、火山 APM 等归因/遥测默认不再全局拦截

安全边界：

- 不使用第三方脚本
- 只从 `mulanshan/surge` 加载 `rewrite/Surge/scripts/camscanner/camscanner-self.response.js`
- 脚本不发起外部请求
- 不上传请求、响应、账号、cookie 或 token
- 不整域拒绝或 MITM `intsig.net`、`camscanner.com`
- 不修改 `purchase/cs/query_property` 等会员、订阅、订单、额度、收据接口

### 基础去广告域名集

文件：[rule/Surge/adblock.domainset](rule/Surge/adblock.domainset)

推荐在共享主配置 `[Rule]` 中引用（三端自动同步，支持每日静默热更新与 Surge 标准 `REJECT` 防重试风暴保护）：

```ini
DOMAIN-SET,https://mulanshan.github.io/surge/rule/Surge/adblock.domainset,REJECT,extended-matching,"update-interval=86400"
```

原纯域名模块 `rewrite/Surge/basic-adblock.sgmodule` 已退役并转为 Surge 原生 `DOMAIN-SET`（`O(1)` 哈希匹配），避免多设备（Mac / iPhone / Apple TV）模块开关不同步导致漏拦；仅需 `[MITM]` / `[Script]` 的 9 个 App 专用模块保留在 `rewrite/Surge/`（按 `#!category=国内净化` 与 `#!category=海外净化` 分组）。

当前范围（163 条精确域名 / 后缀）：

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
- 不包含扫描全能王、高德、京东、YouTube、Instagram 的第一方业务接口或 CDN
- 不拦截 Sentry/Crashlytics/OpenTelemetry、HTTPDNS、购买、订阅、账号、支付或收据接口
- AppsFlyer、Adjust、`app-measurement.com` 等归因/统计默认不进入基础核心规则
- 专用 App 的路径、响应体和界面广告继续由各自的专用模块处理

### 京东

文件：[rewrite/Surge/jd-self.sgmodule](rewrite/Surge/jd-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/jd-self.sgmodule
```

这是按 YouTube 的单模块、单脚本方式编写的自有京东去广告模块：

- 模块：`rewrite/Surge/jd-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/jd/jd-self.response.js`
- 社区调研与设计边界：`docs/JD_SELF_RESEARCH.md`

当前范围：

- 处理开屏、启动弹窗、首页/我的页营销卡和浮层
- 清理搜索框热词、站内推荐和当前 `uniformRecommend`（兼容旧版 `uniformRecommend0/6`）
- 兼容京东 15.8.50 真机确认的 `/`、`/api`、`/client.action` 三种 API 入口，以及 POST 请求体中的 `functionId`
- 可关闭 `basicConfig` 中的 socket 诊断上报与 HTTPDNS 开关
- 可选择是否清理订单列表/物流页中的推广节点
- URL 正则层通过 ICU 负向预查跳过非白名单带参请求，拒绝 `dns.jd.com` HTTPDNS、随机 `jddebug.com/diagnose` 请求与纯 IPv6 测速探针 `speedv6.m.jd.com`，不整域拦截京东

安全边界：

- 不使用第三方脚本，只从 `mulanshan/surge` 加载自有脚本
- 脚本不发起外部请求，不读取 Cookie，不上传请求、响应、账号或 token
- 未知 `functionId` 立即原样放行，且不解析其响应体
- 不改登录、购物车、商品、价格、订单主体、支付、退款、地址、物流主体、PLUS、会员、优惠券或钱包状态
- 不伪造会员、价格、余额、优惠或订单数据

首版以安全优先：识别不到的广告会原样放行，后续应根据当前京东版本的脱敏真机响应逐项补充明确字段，而不是扩大 MITM 或递归删除范围。

已安装当前订阅的设备直接更新模块即可，显示名会从 `京东 Self` 变为 `京东`；新设备使用同一固定地址安装。

### 微信

文件：[rewrite/Surge/wechat-self.sgmodule](rewrite/Surge/wechat-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/wechat-self.sgmodule
```

这是自有可审计的微信去广告模块（固定到 `surge-self-v2026.11.25`）：

- 清理公众号文章 `/mp/getappmsgad` 与 `/mp/getappmsgext` 返回中的明确广告/推广字段，完整保留阅读数、点赞、合集与赞赏头像
- 对公众号商品推广接口 `/mp/cps_product_info` 进行受控空列表清理（支持 `清理明确广告` 开关）
- 提供可选开关 `隐藏文末推荐流`（默认 `false`），按需精简公众号文末瀑布流与相关推荐（`/mp/masonryfeed`、`/mp/relatedarticle`）
- 精确管理三个小程序/文章内嵌广告素材主机（`wxa/wximg/wxsmw.wxs.qq.com`，支持 `小程序广告素材策略` 切换防激励视频误杀）及前端异常遥测 `badjs.weixinbridge.com`（默认 `REJECT-NO-DROP`）
- 不使用第三方脚本；脚本不联网、不读取 Cookie/token、不上传请求或响应

能力边界：

- 不承诺清除朋友圈、视频号或其他微信原生 Feed 广告；原生信息流结构封装在私有 `MMTLS` 协议内，Surge 无法解密或无痕剥离
- 不整域拒绝 `weixin.qq.com`、`wxs.qq.com`、`servicewechat.com`、`tenpay.com`、`qpic.cn`、`qlogo.cn` 或 `gdtimg.com`
- 不修改消息、联系人、文章正文、评论、赞赏、小程序登录、微信支付、订单或会员状态
- 未知 JSON 结构和非目标路径立即原样放行

模块状态为 `limited`（在标准 HTTPS 公众号与明确广告主机边界内稳定运行）；详细调研、社区方案比较和真机回归清单见
[docs/WECHAT_SELF_RESEARCH.md](docs/WECHAT_SELF_RESEARCH.md)。

### 小红书

文件：[rewrite/Surge/xiaohongshu-self.sgmodule](rewrite/Surge/xiaohongshu-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/xiaohongshu-self.sgmodule
```

这是按“自有单模块 + 单响应脚本 + 不可变发布”维护的小红书正式云端去广告模块：

- 模块：`rewrite/Surge/xiaohongshu-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/xiaohongshu/xiaohongshu-self.response.js`（固定到 `surge-self-v2026.11.25`）
- 调研与安全边界：[docs/XIAOHONGSHU_SELF_RESEARCH.md](docs/XIAOHONGSHU_SELF_RESEARCH.md)

当前范围与安全边界：

- 仅清理白名单 Feed、搜索结果、笔记和开屏响应中带非空 `ads_info`、`is_ad` 等明确结构标志的整条目
- 对 `www.xiaohongshu.com/api/sns/v*/ads/resource` 执行保留 `{code, success, data}` 外壳的受控广告清空，并精确拒绝 `ads-img-al/qc` 与 `ads-video-al/qc` 广告 CDN 主机
- 不修改保存/水印开关、搜索提示、系统配置、会员或账号状态；不整域拒绝 `xiaohongshu.com`
- 不使用第三方脚本，不记录或上传原始请求/响应

### 微博

文件：[rewrite/Surge/weibo-self.sgmodule](rewrite/Surge/weibo-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/weibo-self.sgmodule
```

这是按“自有单模块 + 单响应脚本 + 不可变发布”维护的微博正式云端去广告模块：

- 模块：`rewrite/Surge/weibo-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/weibo/weibo-self.response.js`（固定到 `surge-self-v2026.11.25`）
- 调研与安全边界：[docs/WEIBO_SELF_RESEARCH.md](docs/WEIBO_SELF_RESEARCH.md)

当前范围与安全边界：

- 仅清理白名单信息流、搜索、详情、评论容器中带 `is_ad`、`mblogtypename=广告`、`promotion.type=ad`、`ads_material_info` 等明确标志的条目
- 精确空响应 `uve.weibo.com` 下开屏/实时/预加载广告接口（含 `sdkad.php` 与 `actionad.php`），拒绝 `adpinpai.video.weibocdn.com` 及微博 HTTPDNS（`dns.weibo.cn`、`httpdns.uve.weibo.com`）
- 个人页、账号、会员、私信、通知和钱包接口不在匹配范围内；不伪造会员、皮肤或 App 图标
- 不使用第三方脚本，不记录或上传原始请求/响应

### 哔哩哔哩

文件：[rewrite/Surge/bilibili-self.sgmodule](rewrite/Surge/bilibili-self.sgmodule)

订阅地址：

```text
https://raw.githubusercontent.com/mulanshan/surge/main/rewrite/Surge/bilibili-self.sgmodule
```

这是按“自有单模块 + 单响应脚本 + 不可变发布”维护的哔哩哔哩正式云端去广告模块：

- 模块：`rewrite/Surge/bilibili-self.sgmodule`
- 脚本：`rewrite/Surge/scripts/bilibili/bilibili-self.response.js`（固定到 `surge-self-v2026.11.25`）
- 调研与安全边界：[docs/BILIBILI_SELF_RESEARCH.md](docs/BILIBILI_SELF_RESEARCH.md)

当前范围与安全边界：

- 清理白名单 JSON 接口（开屏 `/x/v2/splash/*`、首页推荐流与竖屏 Story 流 `/x/v2/feed/index*`、搜索推广 `/x/v2/search/square`、直播间广告横幅），精准区分真广告与 `is_ad_loc` 正常推荐视频
- 清理白名单 HTTP/2 一元未压缩 gRPC Protobuf 接口（视频详情与相关推荐 `viewunite.v1` / `view.v1`、评论区商业条 `reply.v1` 并完整保留 UP 主置顶评论 `up_top`、动态流广告卡 `dynamic.v2` `DYNAMIC_TYPE_AD`）
- 精确拒绝 `httpdns.bilivideo.com` 防止绕过域名级 MITM，不整域拒绝 `bilibili.com` 或 `cm.bilibili.com`，不手写宽泛 `UDP REJECT`
- 提供可选参数开关：`隐藏底栏会员购`（默认 `false`）与 `PCDN节点策略`（默认 `REJECT`，需要 PCDN 时可改为 `DIRECT`）
- 账号、大会员、登录、钱包、支付、播放流与弹幕包不在改写范围内；不使用第三方脚本，不记录或上传原始请求/响应

## rule / Surge

规则集不包含策略，使用时在主配置 `[Rule]` 里指定策略组。个人规则应放在广泛的 China、Google、Microsoft、GitHub 等社区规则前面。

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
- 不可变上游 URL或仓库内 snapshot，以及单独的 tracking URL
- 上游内容 SHA-256
- 上游规则数量
- 合并后的唯一规则数量

域名密集的混合规则集同时生成一个 Surge 原生 `.domainset` 和一个很小的
`.non-domain.list`。主配置让二者相邻并使用同一策略；`no-resolve` 只保留在仍含 IP
规则的残余 `RULE-SET`。原完整 `.list` 继续作为兼容与快速回滚快照，但不会在优化配置中重复加载。

这样外部规则变动时，可以先由 `--check` 阻止漂移进入生产，再用 Git diff 查看具体变化并决定是否接受。当前主配置可逐步把
`blackmatrix7` / `ruleset.skk.moe` 的 URL 替换为 `mulanshan/surge` 下的 generated URL。示例片段见：
[rule/Surge/generated/rule-section-managed.conf](rule/Surge/generated/rule-section-managed.conf)。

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

建议将 AI 服务的具体域名规则放在 Google、Microsoft、China、global 等大规则前面，避免被宽泛分类分配到其他出口。
补充列表与 OpenAI、Claude 基线统一使用 `us`，保留各自的维护来源。

`us` 是本环境中具体代理的名字，使用时应替换为自己的美国出口。列表按服务域名维护，不将整个 `.ai` 顶级域、Google、Microsoft 或 GitHub 全部归为 AI。私有配置可以将已审查域名规则内联为 `DOMAIN-SUFFIX,...,us`，这样本地扩充可立即生效，无需等待公开订阅发布或缓存刷新。

### 海外社交平台

文件：[rule/Surge/social.list](rule/Surge/social.list)、[rule/Surge/tiktok.list](rule/Surge/tiktok.list)

```ini
# TikTok 香港不可用且为大流量视频，单独走 us（主配置为 视频 组）
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/tiktok.list,us,extended-matching,no-resolve
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/social.list,HK,extended-matching,no-resolve
```

`social.list` 覆盖 Meta 家族（`meta.com`（含 `auth.meta.com` / `accountscenter.meta.com`）、Facebook、Instagram 及短链 `ig.me`、Threads、WhatsApp、Oculus、Muse / Meta AI）、X / Twitter、Reddit 与 Discord 的精确官方域名后缀（不含 `DOMAIN-KEYWORD` 子串扫描）。自 2026-12-10 起主配置 `社交` 组默认走 `HK`（中转链路延迟约 44 ms，对比 `us` 约 168 ms）。全屋终端与 mulanshan 服务器容器（统一接入 ATV Surge `192.168.50.107:6152`）共用同一 `社交` 出口，保证浏览器经 CookieCloud 同步到服务器的登录态 IP 一致；同一 Meta 账号的社交、Meta AI 与账号中心也因此始终共用一个出口。Grok / xAI 在香港受限，继续留在 `ai.list`。

### 大文件下载与测速

文件：[rule/Surge/download.list](rule/Surge/download.list)

```ini
# 放在 google / global 之前
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/download.list,自动,extended-matching,no-resolve
```

`HK` 出口依赖两台阿里云 CDT 中转（每台每月 200 GB，按公网出方向计费）。GitHub Releases / raw / codeload / LFS 等内容 CDN、Google `gvt1.com` / `gvt2.com` 二进制分发以及 Speedtest / Cloudflare 测速原本会落入 `global` → `Proxy (HK)`，此列表把它们交给 `自动`（`us` 优先）。GitHub 网页与 API 保持走 HK 以换取低延迟；Hugging Face 已由 `ai.list` 走 `us`，不重复收录。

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

覆盖豆瓣网页、移动网页、App/API 与 `douban.fm` 这些带登录 Cookie 的域名。日常状态下全终端与 mulanshan 服务器容器（经 ATV Surge 统一网关）及 Emby 神医助手统一走家庭宽带 `DIRECT` 直连，保持浏览器与 CookieCloud 同出口 IP；当未来需要大批量刮削时，仅需将此处切回台湾 `台北` 出口即可全局生效。不带 Cookie 的图片 CDN `doubanio.com` 始终走 `DIRECT` 直连。

### TMDb

文件：[rule/Surge/tmdb.list](rule/Surge/tmdb.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/tmdb.list,us,extended-matching,no-resolve
```

覆盖 The Movie Database 网站、API、图片资源域名，以及同走网关代理的配套影视/音乐元数据刮削接口（`fanart.tv`、`omdbapi.com`、`mdblist.com`、`musicbrainz.org`）。当前活跃配置（`DMIT-Common.dconf`）与参考模板统一走单跳高速出口 `us`（全屋终端与 mulanshan 服务器共享）；使用时按自己的策略组替换。

### Docker / OCI 镜像拉取

文件：[rule/Surge/docker-oci.list](rule/Surge/docker-oci.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/docker-oci.list,自动,extended-matching,no-resolve
```

分流对象：

- Docker Hub 认证、索引、仓库和网页入口：`auth.docker.io`、`registry-1.docker.io`、`index.docker.io`、`registry.hub.docker.com`、`hub.docker.com`
- Docker 官方域名族：`docker.io`、`docker.com`
- Docker 镜像层下载 CDN：`production.cloudflare.docker.com`、`cloudflarestorage.com`
- GitHub Container Registry 和包容器下载域名：`ghcr.io`、`pkg-containers.githubusercontent.com`

适合在拉取 Docker / OCI 镜像时走可访问 Docker Hub 和 GHCR 的策略组。当前本机 Surge 配置使用 `自动` 策略。

### 番茄小说回国分流

文件：[rule/Surge/fanqie-novel-cn.list](rule/Surge/fanqie-novel-cn.list)
Loon 文件：[rule/Loon/fanqie-novel-cn.list](rule/Loon/fanqie-novel-cn.list)

```ini
RULE-SET,https://raw.githubusercontent.com/mulanshan/surge/main/rule/Surge/fanqie-novel-cn.list,China,extended-matching
```

先启用“基础去广告模块”，再添加番茄回国分流。番茄广告/日志使用基础模块中的精确域名规则，
不再使用番茄专用模块，也不在主配置中额外维护番茄广告 ruleset。
如果人在中国大陆、不需要代理回国，策略可以用 `DIRECT`。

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

权威关系：活跃 Surge profile（iCloud 中的 DMIT-Common.dconf）是实际路由的唯一事实来源；本示例文件是与其对齐维护的参考模板，两者不一致时以活跃 profile 为准。

### 日志导出与候选规则开发

脚本：[rule/Surge/scripts/export-fanqie-candidates.sh](rule/Surge/scripts/export-fanqie-candidates.sh)

默认通过 iPhone Surge HTTPS HTTP API 读取最近请求并生成候选报告；设备地址必须由环境变量或 `--host` 明确提供，仓库不保存家庭 LAN 地址。脚本默认从 iOS 的 `DMIT.conf` 读取独立 API key，也可用 `SURGE_IOS_PROFILE` 覆盖；不会复用 Mac `DMIT-Mac.conf` 的 key：

```bash
SURGE_REMOTE_HOST=ios-surge.local rule/Surge/scripts/export-fanqie-candidates.sh
```

针对 Surge Mac 6.11+ / Surge iOS 6.0+ 已落盘的 HTTP 抓包会话（避免内存 `recent` 缓冲区冲刷丢失请求），也可通过 `--session latest`（或指定会话名）分页导出完整会话：

```bash
SURGE_REMOTE_HOST=127.0.0.1 SURGE_IOS_PROFILE="$HOME/Library/Mobile Documents/iCloud~com~nssurge~inc/Documents/DMIT-Mac.conf" \
  rule/Surge/scripts/export-fanqie-candidates.sh --session latest
```

也可以复盘之前保存的 `dump request` JSON：

```bash
rule/Surge/scripts/export-fanqie-candidates.sh --input /private/tmp/ios-surge-requests-20260606-151744.json
```

输出目录会强制为 `0700`，报告文件强制为 `0600`；`reports/fanqie/` 已忽略，不会误提交到公开仓库。HTTP API key 通过标准输入交给 `curl`，不会作为命令行参数暴露；HTTPS 默认校验证书，可在系统尚未信任 Surge CA 时显式设置 `SURGE_HTTP_CA`。原始请求默认只在临时文件中处理并自动删除，`--input` 也不会再复制一份 raw；只有人工审查确实需要时才使用 `--keep-raw`，使用后应尽快删除。主要文件：

- `*.summary.tsv`：域名、次数、规则、策略、是否拒绝的聚合表
- `*.candidate-rules.list`：只包含高置信新候选，加入基础或专用模块前必须人工复核
- `*.report.md`：按 `candidate-reject`、`observe`、`existing-rule` 分类的审查报告

开发原则：

- 新域名先进入候选或观察，不直接整域拦截
- 跨 App 广告网络和真机确认的番茄精确日志主机进入 `rule/Surge/adblock.domainset`
- 番茄主业务、账号、内容、图片、视频和路径级候选不进入基础模块
- `bytegecko`、`douyinpic`、`ecombdimg`、`ydycdn` 等 CDN/图片/动态资源域名默认观察，确认和广告强相关后再精确单域拦截

扫描全能王也有独立的候选导出脚本：

```bash
SURGE_REMOTE_HOST=ios-surge.local rule/Surge/scripts/export-camscanner-candidates.sh
```

也可以复盘之前保存的 `dump request` JSON：

```bash
rule/Surge/scripts/export-camscanner-candidates.sh --input /private/tmp/ios-surge-requests.json
```

输出采用与番茄脚本相同的 `0700`/`0600` 权限、TLS 校验和默认不保留 raw 策略，并写入已忽略的 `reports/camscanner/`。开发原则：

- `purchase`、`receipt`、`order`、`payment`、`subscription`、`vip`、`premium`、`property`、`quota`、`account` 等购买/账号敏感路径一律跳过
- 新域名先进入候选或观察，不直接整域拦截 `intsig.net`、`camscanner.com`
- 静态资源、云同步、OCR、PDF 转换和文档接口默认观察，确认和广告强相关后再精确处理

## 授权与第三方来源

仓库自写代码的授权见 [LICENSE](LICENSE)。`rule/Surge/generated/` 中的生成规则包含来自多个上游项目的衍生内容，不能因为托管在本仓库就视为重新授权；具体来源、许可证和保留要求见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 manifest 元数据。

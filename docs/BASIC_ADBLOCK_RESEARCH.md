# 基础去广告模块：调研、日志证据与维护边界

更新时间：2026-12-04

## 结论

仓库自 2026-12-04 起将纯域名基础去广告层正式收敛为 Surge 原生 `DOMAIN-SET`：`rule/Surge/adblock.domainset`（原纯规则模块 `rewrite/Surge/basic-adblock.sgmodule` 已退役删除，仅含 `[MITM]` / `[Script]` 的 App 专用模块保留在 `rewrite/Surge/`）。它只做域名级 `REJECT`（无 JavaScript、MITM、URL Rewrite、Map Local、IP 规则或宽泛关键词），由 `DMIT-Common.dconf` 统一挂载，Mac / iOS / Apple TV 全屋网关三端自动同步并支持 `update-interval=86400` 静默更新。
2026-07-13 的网页强化版把规则从 44 条扩展到 94 条；2026-11-13 结合 iPhone 与 Mac 实时
`traffic-stat-host` / `rule match` 审计及 anti-AD、AdGuard DNS、HaGeZi Pro 三方交叉复核，
进一步将规则扩展到 **119 条**：补齐了真机实测漏网并误走代理的字节穿山甲轮换域、国内主流移动广告
交易/聚合 SDK 域名与海外独立广告投放域，同时在 Surge Mac 与 Surge iOS 双端同步启用。没有把第三方清单直接混载进运行时。

番茄小说按规则类型直接并入基础模块，只保留精确 `log` / `rtlog` / `mon` 主机，不建立专用模块。
YouTube、Instagram、高德地图、扫描全能王、京东等确实需要路径或响应体处理的 App 继续使用专用模块。
旧番茄 Self 的 URL Rewrite 与 MITM 随专用模块删除而取消；这是有意缩小证书解密范围，代价是部分路径级广告
可能不再处理，后续只根据脱敏真机日志补充安全的精确域名规则。

早期兼容模块 `rewrite/Surge/fanqie-novel-adblock.sgmodule`（2026-11-11 退役）与 `rewrite/Surge/basic-adblock.sgmodule`（2026-12-04 退役）均已删除，通用广告域名唯一入口为 `rule/Surge/adblock.domainset`。旧 `rule/Surge/fanqie-novel-adblock.list` 只为已有规则引用兼容保留，内容同步收敛为已确认的番茄精确日志主机，主配置不再引用。

## Surge 官方约束

- [Module](https://manual.nssurge.com/others/module.html)：模块是主配置补丁，模块规则插入主配置
  `[Rule]` 顶部；模块规则只能使用 `DIRECT`、`REJECT`、`REJECT-TINYGIF`。模块启用状态不会跨设备同步。
- [Rule](https://manual.nssurge.com/rule.html)：规则自上而下匹配，首条命中即结束。基础模块必须避免
  把混合业务域名放到顶部误杀。
- [Domain-based Rule](https://manual.nssurge.com/rule/domain-based.html)：`extended-matching` 和
  `DOMAIN-SET` 适合大规模域名匹配；当前自有规则量很小，因此直接使用可审计的精确
  `DOMAIN` / `DOMAIN-SUFFIX`。
- [Reject Policy](https://manual.nssurge.com/policy/reject.html)：常规场景优先使用 `REJECT`。
  `REJECT-DROP` 不在模块允许的策略范围内，`REJECT-TINYGIF` 也不适合 JSON/API。
- [URL Rewrite](https://manual.nssurge.com/http-processing/url-rewrite.html)、
  [Map Local](https://manual.nssurge.com/http-processing/mock.html) 与
  [MITM](https://manual.nssurge.com/http-processing/mitm.html)：HTTPS 路径处理依赖 MITM，证书钉扎、
  QUIC 回落和错误响应形状都可能破坏 App，因此全部留给专用模块。
- [URL Scheme](https://manual.nssurge.com/others/url-scheme.html)：新模块可用
  `surge:///install-module?url=...` 安装；启用后仍须逐台设备确认。

首版也不使用 `pre-matching`。它会在 DNS/TCP 阶段以更高优先级拒绝连接，误杀后更难由后续规则纠正。

## 社区方案核对

下列方案只用于范围、误杀和维护方式对照，没有把第三方清单复制或运行时混载进本模块：

| 方案 | 2026-07-12 核对结果 | 本仓库决定 |
| --- | --- | --- |
| [blackmatrix7 AdvertisingLite](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Surge/AdvertisingLite) | 38,069 条规则，另有广域 Rewrite/MITM 模块 | 不引入 1,229 条 URL Rewrite 与 902 个 MITM hostname；避免移动端误杀和证书问题 |
| [Sukka reject](https://github.com/SukkaW/Surge) | 基础 Domain-set 约 115,510 条，并另分 non-IP、drop、no-drop、URL regex、IP | 不把广告、隐私、反挖矿、恶意网址、HTTPDNS 等不同目标合并进基础层 |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | Surge Domain-set 约 98,803 条，有长期白名单和误杀讨论 | 用作候选复核，不直接复制近十万条聚合数据 |
| [app2smile rules](https://github.com/app2smile/rules) | 通用广告联盟与起点、B 站、贴吧等专用模块分开 | 采用“基础网络层 + 专用 App 模块”的分层思路，不复制第三方脚本 |
| [AdGuard DNS filter](https://github.com/AdguardTeam/AdGuardSDNSFilter) + [HaGeZi Pro](https://github.com/hagezi/dns-blocklists) | 与 anti-AD 交叉核验常见程序化广告、推荐广告和弹窗网络 | 只把三方一致且用途独立的域名手工写入自有模块；不远程加载这些列表 |

社区历史误杀也用于确定排除边界，例如 `imasdk.googleapis.com` 可能影响视频播放、
`activity.windows.com` 可能影响 Microsoft 同步、`mmstat.com` 可能影响登录/验证码。
这些混合用途域名不会因为名称像统计或广告就加入基础模块。

## 本机 Surge 日志证据

### Google 广告网络

- iPhone 最近请求中出现 `pagead2.googlesyndication.com/pagead/js/adsbygoogle.js`。
- Mac TrafficStat 2026-06：`doubleclick.net` 294 次、`googleadservices.com` 103 次、
  `googlesyndication.com` 82 次。
- Mac TrafficStat 2026-07：三者分别 85、13、15 次；来源包含 Chrome，也出现于其他 App 的 Web 内容。

因此 Google 广告域从扫描全能王专用模块中的“通用能力”提升到基础层。扫描全能王模块同步移除
Google、腾讯、AppsFlyer、Adjust 等全局第三方规则，只保留自身第一方接口与响应处理。新分层实例
当时显示为“扫描全能王 Self v2”，用于和设备上可能缓存的旧模块区分；当前正式显示名已统一为“扫描全能王”。

2026-07-13 在 iPhone 打开扫描全能王后抓取 45 秒，共出现 114 条新请求：

- `a.gdt.qq.com` 40/40、`sdk.e.qq.com` 22/22 由基础去广告模块拒绝。
- `open.camscanner.com` 的 13 条广告配置、广告数据、广告控制和广告记录请求由当时的扫描全能王 Self v2（现名“扫描全能王”）
  使用 Map Local 返回空响应；`apm-collector-uc.intsig.net/ip` 同样由专用模块处理。
- 扫描全能王 API、下载、静态资源、文档和会员相关流量保持 `DIRECT`，未发现第一方业务接口被基础模块误拒。
- `apmplus.volces.com` 的 2 条遥测请求继续 `DIRECT`；遥测不等于核心广告，不因此扩大基础拦截范围。

### 腾讯与字节广告 SDK

- 扫描全能王日志确认 `a.gdt.qq.com`、`sdk.e.qq.com` 的 `/sdk`、`/perf`、`/event`、`/ola/v2` 请求。
- 番茄历史日志中 `dig.bdurl.net` 多轮稳定命中，汇总拒绝 110 次。
- `ads5-normal-lq.zijieapi.com` 有真机命中；`ma.zijieapi.com` 虽高频，但更像共享遥测，未进入核心规则。
- 旧模块的穿山甲路径明确指向 `/obj/ad-app-package/`、`/obj/ad-pattern/` 和
  `/api/ad/union/sdk/`。基础模块只拒绝名称和用途均明确的广告专用主机，不再 MITM
  `is.snssdk.com` 或混合内容 CDN。

### 浏览器广告网络

Mac 月度统计还持续出现 `adnxs.com`、`adnxs-simple.com`、`adsafeprotected.com`、
`ad-score.com`、`ad-m.net`、`adkernel.com`、`teads.tv` 与 `googleadsserving.cn`。
这些都是独立广告网络域名，适合基础层精确拒绝。

### 2026-07-13 网页强化真机证据

iPhone 上的基础模块已启用，生效配置也完整包含原有 44 条规则，但最近 50 条网页请求仍有一批
广告相关主机按 `FINAL` 放行。新增规则优先覆盖两类：

- 通用程序化广告与推荐网络：Amazon Ads、Criteo、OpenX、Outbrain、PubMatic、Rubicon、
  Taboola、TripleLift 等。每个加入的整域都同时出现在 anti-AD、AdGuard DNS 和 HaGeZi Pro。
- 当前页面实际出现的广告脚本、像素和跳转入口：`tsyndicate.com`、`uuidksinc.net`、
  `mavrtracktor.com`、`godkc.com`、`rallytrck.website`、`snaptrckr.fun` 等；来源不足以支持
  整域判断的轮换主机只加入精确 `DOMAIN`。

同批出现但没有加入的包括页面主站、Cloudflare Challenge、播放器、推荐接口、图片/视频 CDN，
以及 Google Analytics / Tag Manager。它们分别承担正文、防机器人、播放或站点功能，不能只凭
“在有广告的页面出现”就判定为广告。`QUIC-BLOCK`、Sentry、Crashlytics、OpenTelemetry 也继续排除。

### 2026-11-13 Mac / iPhone 双端流量与代理防漏审计

2026-11-13 对 Surge iOS 5.23.0 与 Surge Mac 6.9.1 进行 `traffic-stat-host` 与 `rule match` 交叉排查，确认两项核心改进：

1. **Mac 端启用补齐**：Mac 此前未启用 `基础去广告模块`，导致月度放行 `doubleclick.net` 与 `googleadservices.com`；模块为纯域名级 `REJECT`，双端同步启用无任何证书或脚本开销。
2. **漏网独立广告域与代理流量止血**：iPhone 流量统计发现一批纯广告专用域未命中 `china-direct`，反而掉入 `FINAL` 消耗香港代理流量，同时三方规则源（anti-AD、AdGuard DNS、HaGeZi Pro）均将其列为独立广告基础设施：
   - 字节穿山甲专用域：将原 `api-access.pangolin-sdk-toutiao*.com` 单主机升级为 `DOMAIN-SUFFIX`（覆盖同域其他 SDK 节点），并新增轮换域 `pangolin-sdk-toutiao1.com` 与竞价域 `pangolin-dsp-toutiao.com`。
   - 国内广告交易与聚合 SDK：新增 `tanx.com`（阿里妈妈 TanX，独立于 `mmstat.com`）、`adukwai.com`（快手广告联盟）、`anythinktech.com`（TopOn 聚合广告），以及优量汇/快手/Sigmob/百青藤精确 SDK 节点（`v/win/c/rpt.gdt.qq.com`、`tangram/sdkreport.e.qq.com`、`open.e.kuaishou.com`、`dc.sigmob.cn`、`mobads.baidu.com`、`mobads-logs.baidu.com`、`wn.pos.baidu.com`）。
   - 海外应用与网页独立广告域：新增 `app-ads-services.com`（Google AdMob 广告专用域）、`ads-pixiv.net`（不影响 `pximg.net` 插画加载）、`ad-stir.com`、`ads-twitter.com`、`paypal-ads.com`、`openxcdn.net`、`mfadsrvr.com`、`ad-delivery.net`、`ad.gt`。
   - 继续严格排除：`mmstat.com`（淘宝滑块验证）、`imasdk.googleapis.com`（网页播放器起播）、`volces.com`（通用 APM）与 `pgdt.gtimg.cn`（微信朋友圈裂图白框），并写入 `scripts/check-basic-adblock.py` 禁止词集合自动门禁。

## 明确排除

- 番茄第一方：精确 `log/rtlog/mon` 主机进入基础规则；主业务、图片和音视频域名仍不进入。
- 字节混合用途：`snssdk.com`、`zijieapi.com`、`byteimg.com`、`bytegecko.com`、
  `douyinpic.com`、`ecombdapi.com`、`ecombdimg.com`、直播/小游戏/动态资源。
- 专用 App：`intsig.net`、`camscanner.com`、`amap.com`、京东、YouTube、Instagram 第一方域名与接口。
- 诊断与配置：Sentry、Crashlytics、Datadog、OpenTelemetry、`oaistatsig.com`。
- 购买与归因：收据、订单、订阅、支付、AppsFlyer、Adjust、`app-measurement.com`。
- 系统与网络：Apple 分析、HTTPDNS、DoH、PCDN、恶意网址、反挖矿；这些应是独立可选模块，而不是基础广告层。

## 维护流程

1. 从 Surge 日志只聚合域名、次数、策略和规则，不公开 URL 参数、Cookie、账号或 token。
2. 候选必须满足：本机真实出现且用途明确，或得到至少两个成熟社区来源交叉确认且不存在混合业务证据。
3. 除已审计的无业务日志主机外，第一方 App 接口、路径规则、响应体清理和任何 MITM 不进入基础模块。
4. 修改后运行 `python3 scripts/check-basic-adblock.py`，确认已退役的旧兼容模块未重新出现、没有高风险域名和禁止节。
5. 先在 `main` 验证，再更新外部资源；Mac、iPhone、iPad 分别检查 `available` 与 `enabled`。
6. 出现误杀时直接从基础模块删除该规则。不要用模块内 `DIRECT` 白名单掩盖，因为这会绕过主配置原有分流策略。

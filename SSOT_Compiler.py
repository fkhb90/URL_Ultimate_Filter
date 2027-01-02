#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
URL Ultimate Filter - SSOT Compiler & Matrix Test Suite
-------------------------
當前版本：V47.13 (2027-01-02)
最新架構更新：
- [BugFix] iHerb 訂單追蹤與目錄事件端點（`pal-central.app.iherb.com/api/.../orders/.../tracking`、`catalog.app.iherb.com/api/events`）及 `mozilla.cloudflare-dns.com/dns-query` 被通用路徑規則誤封；以 `PATH_EXEMPTIONS` 精確主機＋精確路徑放行，其他主機與路徑維持原判定。
- [Privacy] 依使用者授權新增九組精確主機＋精確路徑 403 封鎖（`EARLY_EXACT_PATH_BLOCK_REGEX` 精確主機查找，不繼承子網域；在 query 判斷閘門前以 pathOnly 比對，query 衝突不再讓九個目標先回 204）：`ai.amap.com /v1/ai_rec/home_qs`、`m5.amap.com` 四個路徑（`/ws/faas/amap-navigation/main-page-aiqs`、`/ws/faas/amap-navigation/main-page-assets`、`/ws/faas/amap-navigation/task-platform/get-tasks`、`/ws/valueadded/weather/v2`）、`center.amap.com /ws/message/notice/list`、`lang.alicdn.com /versioninfo/mcms/amap_sharetrip_luban/amap_sharetrip_luban.json`、`cgi.connect.qq.com /v5/open/get_sdk_config`、`xpis-xcdn.youku.com /xcdn/xpis/login`；支付寶主機不在封鎖範圍。反斜線 authority、重複斜線、dot-segment 為非標準表示且上游 server 解析未證實，不在承諾內，也不做全域正規化。

近期更新摘要 (完整歷史軌跡請參閱 CHANGELOG.md)：
- V47.13 (2027-01-02): BugFix — 精確 host＋path 豁免 iHerb 訂單追蹤／目錄事件與 mozilla.cloudflare-dns.com DoH，其他 host／path 維持原判定。
- V47.12 (2026-12-29): BugFix — 酷澎主站指定混淆 JS 路徑的 `fbq` 子字串誤封；以精確路徑豁免放行，其他路徑與全域規則不變。
- V47.11 (2026-12-29): BugFix — 逐字豁免 OpenCode 指定資源 URL，不涵蓋 query 或其他檔名。
- V47.10 (2026-12-25): Privacy — 新增九組精確主機＋精確路徑 403 封鎖，所有 query 均 403、不繼承子網域，排除支付寶。
- V47.09 (2026-12-23): BugFix — 重新封鎖 Coupang cmapi batchTracking、abtest/tracking 與 target-promotion-nudging 三個端點。









"""


import hashlib
import argparse
import html as html_lib
import json
import os
import sys
import tempfile
import textwrap
import re
from datetime import datetime
from collections import defaultdict
from dataclasses import dataclass, asdict, replace
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
BASE_DIR = Path(__file__).resolve().parent
VERSION = "47.13"
RELEASE_DATE = "2027-01-02"

CURRENT_RELEASE_NOTES = """
- [BugFix] iHerb 訂單追蹤 `pal-central.app.iherb.com/api/<...>/orders/<...>/tracking` 與目錄事件 `catalog.app.iherb.com/api/events` 被 L1 `/track`、`/events` 誤封；以 `PATH_EXEMPTIONS` 精確主機＋精確路徑放行。
- [BugFix] `mozilla.cloudflare-dns.com/dns-query` 被 PATH_BLOCK `dns-query` 誤封；以 `PATH_EXEMPTIONS` 精確主機＋精確路徑放行，其他主機與路徑維持封鎖。
- [Test] 覆蓋兩組目標 URL、query 變體、追蹤參數清理、尾斜線、子路徑、編碼字元、子網域、相似主機與其他網域的控制組。
"""


# ==========================================
#  1. SINGLE SOURCE OF TRUTH (RULES DATABASE)
# ==========================================

RULES_DB = {
    # Mutable policy collections: keep these in the cache fingerprint and rule counts.
    'EXACT_URL_EXEMPTIONS': [
        'https://opencode.ai/console/assets/track-BVkSEMDE.js',
        'https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize',
        'https://events.tk3c.com/events_net/maintain/index.html',
    ],
    'OAUTH_PATH_REGEX': ['/(login|oauth|oauth2|authorize|signin|session)(/|$)'],
    'PARAMS_GLOBAL_REGEX': ['^utm_\\w+', '^ig_[\\w_]+', '^asa_\\w+', '^tt_[\\w_]+', '^li_[\\w_]+'],
    'PARAMS_PREFIXES_REGEX': ['_ga_', '^tt_[\\w_]+', '^li_[\\w_]+'],
    'PARAMS_COSMETIC': ['fb_ref', 'fb_source', 'from', 'ref', 'share_id'],
    'PARAMS_WHITELIST': ['code', 'id', 'p', 'page', 'product_id', 'q', 'query', 'search', 'session_id', 'state', 'token', 'format', 'lang', 'locale', 'salt', 's'],
    'PATH_BLOCK_REGEX': ['^/(\\w+/)?ads?/', '/(ad|banner|tracker)\\.(js|gif|png)(\\?|$)'],
    'PATH_HEURISTIC_REGEX': ['[?&](ad|ads|campaign|tracker)_[a-z]+='],
    'API_SIGNATURE_BYPASS_REGEX': ['/(api|graphql|trpc|rest)/', '\\.(json|xml)$'],
    'EXCEPTIONS_PREFIXES': ['/favicon', '/assets/', '/static/', '/images/', '/img/', '/js/', '/css/'],
    'EXCEPTIONS_SUBSTRINGS': ['cdn-cgi'],
    'EXCEPTIONS_SEGMENTS': ['assets', 'static', 'images', 'img', 'css', 'js'],
    'SIGNATURE_PARAMS': ['signature', 'sig', 'hmac'],
    'EARLY_EXACT_PATH_BLOCK_REGEX': {
        'ai.amap.com': ['^/v1/ai_rec/home_qs$'],
        'm5.amap.com': [
            '^/ws/faas/amap-navigation/main-page-aiqs$',
            '^/ws/faas/amap-navigation/main-page-assets$',
            '^/ws/faas/amap-navigation/task-platform/get-tasks$',
            '^/ws/valueadded/weather/v2$',
        ],
        'center.amap.com': ['^/ws/message/notice/list$'],
        'lang.alicdn.com': ['^/versioninfo/mcms/amap_sharetrip_luban/amap_sharetrip_luban[.]json$'],
        'cgi.connect.qq.com': ['^/v5/open/get_sdk_config$'],
        'xpis-xcdn.youku.com': ['^/xcdn/xpis/login$'],
    },
    'LATE_EXACT_PATH_BLOCK_REGEX': {
        'cmapi.tw.coupang.com': ['/.*-ads/'],
        'tr.snapchat.com': ['^/p/?$'],
        'brain.adbot.tw': ['^/js/bootstrap[.]min[.]js$'],
    },
    'EXACT_DROP_PATHS': ['/cdn-cgi/rum', '/cdn-cgi/rum/'],

    "OAUTH_SAFE_HARBOR_DOMAINS": [
        'accounts.google.com', 'accounts.google.com.tw', 'accounts.youtube.com',
        'appleid.apple.com', 'idmsa.apple.com',
        'facebook.com', 'www.facebook.com', 'm.facebook.com',
        'login.microsoftonline.com', 'login.live.com',
        'github.com', 'api.twitter.com', 'api.x.com',
        'member.tw.coupang.com'
    ],
    "PARAM_CLEANING_EXEMPTED_DOMAINS": {
        "EXACT": [
            'shopback.com.tw', 'extrabux.com', 'buy.line.me'
        ],
        "WILDCARDS": [
            'feedly.com', 'shopee.tw', 
            's3.amazonaws.com', 'storage.googleapis.com', 'core.windows.net',
            'api.line.me', 'api.newebpay.com', 'api.tappayapis.com',
            'api.stripe.com', 'api.github.com', 'api.twitch.tv',
            'cdn.discordapp.com', 'slack.com', 'cloudfunctions.net'
        ]
    },
    "SILENT_REWRITE_DOMAINS": {
        "EXACT": [],
        "WILDCARDS": ['591.com.tw', '104.com.tw']
    },
    "SCOPED_PARAM_EXEMPTIONS": {
        "104.com.tw": {
            "/api/": ["device_id", "client_id"],
            "/apis/": ["device_id"],  
            "/v2/api/": ["device_id"],
            "/2.0/": ["device_id"],
            "!/2.0/ad/": ["device_id"]
        }
    },
    # Exact query keys stripped only on these hosts and their subdomains.
    # Must run before PARAMS_WHITELIST; `s` is globally retained everywhere else.
    "PARAMS_HOST_SCOPED": {
        "x.com": ["s", "a"],
        "twitter.com": ["s", "a"],
    },
    "ABSOLUTE_BYPASS_DOMAINS": {
        "EXACT": [
            'api.ecpay.com.tw', 'payment.ecpay.com.tw', 'api.map.ecpay.com.tw', 'api.jkos.com'
        ],
        "WILDCARDS": [
            'cathaybk.com.tw', 'ctbcbank.com', 'esunbank.com.tw', 'fubon.com', 'taishinbank.com.tw',
            'richart.tw', 'bot.com.tw', 'cathaysec.com.tw', 'chb.com.tw', 'citibank.com.tw',
            'dawho.tw', 'dbs.com.tw', 'firstbank.com.tw', 'hncb.com.tw', 'hsbc.co.uk', 'hsbc.com.tw',
            'landbank.com.tw', 'megabank.com.tw', 'scsb.com.tw', 'sinopac.com', 'sinotrade.com.tw',
            'standardchartered.com.tw', 'tcb-bank.com.tw', 'paypal.com', 'stripe.com',
            'taiwanpay.com.tw', 'twca.com.tw', 'twmp.com.tw', 'pay.taipei',
            'momopay.com.tw', 'mymobibank.com.tw',
            'post.gov.tw', 'nhi.gov.tw', 'mohw.gov.tw', 'tdcc.com.tw'
        ]
    },
    "PRIORITY_BLOCK_DOMAINS": [
        'cdn-path.com', 'doorphone92.com', 'easytomessage.com',
        'penphone92.com', 'sir90hl.com', 'uymgg1.com',
        'admob.com', 'ads.google.com', 'adservice.google.com', 'adservice.google.com.tw',
        'doubleclick.net', 'googleadservices.com', 'googlesyndication.com',
        'crashlyticsreports-pa.googleapis.com', 'firebaselogging-pa.googleapis.com', 'growth-pa.googleapis.com', 'ogads-pa.googleapis.com',
        'imasdk.googleapis.com', 'measurement.adservices.google.com', 'privacysandbox.googleapis.com',
        'business.facebook.com', 'connect.facebook.net', 'graph.facebook.com',
        '2o7.net', 'adobedc.net', 'demdex.net', 'everesttech.net', 'omtrdc.net',
        '3lift.com', 'adnxs.com', 'advertising.com', 'amazon-adsystem.com',
        'bidswitch.net', 'indexexchange.com', 'media.net', 'sharethrough.com', 'teads.tv',
        'crwdcntrl.net', 'exelator.com', 'eyeota.com', 'krxd.net', 'lotame.com',
        'liadm.com', 'rlcdn.com', 'tapad.com',
        'contextweb.com', 'mathtag.com', 'rfihub.com',
        'adcolony.com', 'applovin.com', 'chartboost.com', 'ironsrc.com',
        'pangle.io', 'popads.net', 'tapjoy.com', 'unityads.unity3d.com', 'vungle.com',
        'outbrain.com', 'taboola.com',
        'app-measurement.com', 'branch.io', 'singular.net',
        'ad.etmall.com.tw', 'ad.line.me', 'ad-history.line.me',
        'ads.linkedin.com', 'ads.tiktok.com', 'analytics.tiktok.com',
        'ads-api.twitter.com', 'ads-api.x.com',
        'cdn.segment.com', 'clarity.ms', 'fullstory.com',
        'inmobi.com', 'inner-active.mobi', 'launchdarkly.com', 'split.io',
        'iadsdk.apple.com', 'metrics.icloud.com',
        'ad.impactify.io', 'impactify.media',
        'adsv.omgrmn.tw', 'browser.sentry-cdn.com', 'caid.china-caa.org',
        'events.tiktok.com', 'ibytedtos.com',
        'log.tiktokv.com', 'log16-normal-c-useast1a.tiktokv.com',
        'mon.tiktokv.com', 'mon-va.tiktokv.com',
        'analysis.shein.com', 'dc.shein.com', 'st.shein.com', 'report.temu.com',
        'alimama.com', 'hm.baidu.com', 'mmstat.com', 'pos.baidu.com', 'sm.cn',
        'sofire.baidu.com', 'sp0.baidu.com', 'sp1.baidu.com', 'tanx.com',
        'uc.cn', 'ucweb.com', 'uczzd.cn', 'ynuf.alipay.com',
        'cms-statistics.quark.cn', 'stat.quark.cn', 'unpm-upaas.quark.cn',
        'browser.360.cn', 's.360.cn', 'shouji.360.cn', 'stat.360.cn',
        'inte.sogou.com', 'lu.sogou.com', 'pb.sogou.com', 'ping.sogou.com',
        'analytics.shopee.tw', 'apm.tracking.shopee.tw', 'dem.shopee.com',
        'dmp.shopee.tw', 'live-apm.shopee.tw', 'log-collector.shopee.tw',
        'analysis.momoshop.com.tw', 'ecdmp.momoshop.com.tw', 'event.momoshop.com.tw',
        'log.momoshop.com.tw', 'pixel.momoshop.com.tw', 'rtb.momoshop.com.tw',
        'sspap.momoshop.com.tw', 'trace.momoshop.com.tw', 'trk.momoshop.com.tw',
        'jslog.coupang.com', 'mercury.coupang.com', 'pixel.dcard.tw', 'giocdn.com',
        'ad.gamer.com.tw', 'ad-geek.net', 'ad-hub.net', 'ad-serv.teepr.com', 'ad-tracking.dcard.tw',
        'analysis.tw', 'appier.net', 'b.bridgewell.com', 'cacafly.com', 'clickforce.com.tw',
        'fast-trk.com', 'funp.com', 'guoshipartners.com', 'imedia.com.tw', 'is-tracking.com',
        'itad.linetv.tw', 'likr.tw', 'scupio.com', 'sitetag.us',
        'tagtoo.co', 'tenmax.io', 'trk.tw', 'urad.com.tw', 'vpon.com',
        'adnext-a.akamaihd.net', 'toots-a.akamaihd.net',
        'analytics.twitter.com',
        'edge-analytics.amazonaws.com', 'edge-tracking.cloudflare.com',
        'insight.linkedin.com', 'px.ads.linkedin.com',
        'cdn.amplitude.com', 'cdn.eu.amplitude.com',
        'cdn.mxpnl.com', 'decide.mixpanel.com',
        'heapanalytics.com', 'heap-api.com',
        'cdn.rudderlabs.com', 'segmentapis.com',
        'tr.line.me', 'onevision.com.tw', 'pixanalytics.com', 'pixplug.in'
    ],
    "PRIORITY_PATH_EXEMPTIONS": {
        'dem.shopee.com': ['RE:^/dem/janus/v1/app-auth/login/?$']
    },
    "REDIRECTOR_HOSTS": [
        'adf.ly', 'ay.gy', 'gloyah.net', 'j.gs', 'q.gs', 'zo.ee',
        'direct-link.net', 'file-link.net', 'filemedia.net', 'link-center.net',
        'link-hub.net', 'link-target.net', 'link-to.net', 'linkvertise.com',
        'linkvertise.download', 'up-to-down.net',
        'links-loot.com', 'linksloot.net', 'loot-link.com', 'loot-links.com',
        'lootdest.com', 'lootdest.info', 'lootdest.org', 'lootlabs.gg', 'lootlink.org', 'lootlinks.co',
        'boost.ink', 'booo.st', 'bst.gg', 'bst.wtf', 'letsboost.net', 'mboost.me',
        'rekonise.com', 'sub2get.com', 'sub2unlock.com', 'sub4unlock.io', 'subfinal.com',
        'filecrypt.cc', 'filecrypt.co', 'keeplinks.org', 'lockr.so',
        'adpaylink.com', 'adshrink.com', 'adyou.me', 'clicksfly.com', 'cutwin.com',
        'cuty.io', 'droplink.co', 'exe.io', 'linkpays.in',
        'paster.so', 'pubiza.com', 'safelinku.com', 'shorte.st', 'shortzon.com',
        'shrink.pe', 'shrinkearn.com', 'shrinkme.io', 'shrtfly.com', 'smoner.com',
        'try2link.com', 'uii.io', 'v2links.com', 'work.ink', 'za.gl',
        '1ink.cc', 'adfoc.us', 'adsafelink.com', 'adshnk.com', 'adz7short.space', 'aylink.co',
        'bc.vc', 'bcvc.ink', 'birdurls.com', 'ceesty.com',
        'clik.pw', 'clk.sh', 'cpmlink.net', 'cpmlink.pro',
        'cutpaid.com', 'dlink3.com', 'dz4link.com', 'earnlink.io', 'exe-links.com', 'exeo.app',
        'fc-lc.com', 'fir3.net', 'gestyy.com',
        'gitlink.pro', 'gplinks.co', 'hotshorturl.com', 'icutlink.com', 'kimochi.info',
        'kingofshrink.com', 'linegee.net', 'link1s.com', 'linkmoni.com', 'linkpoi.me', 'linkshrink.net',
        'linksly.co', 'lnk2.cc', 'mangalist.org', 'megalink.pro', 'met.bz',
        'oke.io', 'oko.sh', 'oni.vn', 'onlinefreecourse.net',
        'ouo.io', 'ouo.press', 'pahe.plus', 'payskip.org', 'pingit.im',
        'shortlinkto.biz', 'shortmoz.link', 'shrt10.com', 'similarsites.com',
        'smilinglinks.com', 'spacetica.com', 'spaste.com', 'stfly.me', 'stfly.xyz', 'supercheats.com',
        'techgeek.digital', 'techstudify.com', 'techtrendmakers.com', 'thinfi.com',
        'tnshort.net', 'tribuntekno.com', 'turdown.com', 'tutwuri.id',
        'urlcash.com', 'urlcash.org', 'vinaurl.net', 'vzturl.com', 'xpshort.com', 'zegtrends.com'
    ],
    "REDIRECT_EXTRACT_HOSTS": [
        'go.skimresources.com'
    ],
    "HARD_WHITELIST": {
        "EXACT": [
            'iappapi.investing.com', 'cdn.oaistatic.com', 'files.oaiusercontent.com', 
            'claude.ai', 'gemini.google.com', 'perplexity.ai', 'www.perplexity.ai',
            'pplx-next-static-public.perplexity.ai', 'private-us-east-1.monica.im', 'api.felo.ai',
            'qianwen.aliyun.com', 'static.stepfun.com', 'api.openai.com', 'a-api.anthropic.com',
            'api.feedly.com', 'sandbox.feedly.com', 'cloud.feedly.com', 'translate.google.com', 'translate.googleapis.com',
            'inbox.google.com', 'reportaproblem.apple.com',
            'sso.godaddy.com', 'api.login.yahoo.com', 
            'firebaseappcheck.googleapis.com', 'firebaseinstallations.googleapis.com',
            'firebaseremoteconfig.googleapis.com', 'accounts.felo.me',
            'api.etmall.com.tw',
            'tw.fd-api.com', 'tw.mapi.shp.yahoo.com', 
            'code.createjs.com', 'raw.githubusercontent.com',
            'userscripts.adtidy.org', 'api.github.com', 'api.vercel.com',
            'gateway.facebook.com', 'graph.instagram.com', 'graph.threads.net', 'i.instagram.com',
            'api.discord.com', 'api.twitch.tv', 'api.line.me', 'today.line.me',
            'pro.104.com.tw', 'appapi.104.com.tw', 'datadog.pool.ntp.org', 'ewp.uber.com', 'copilot.microsoft.com',
            'firebasedynamiclinks.googleapis.com', 'obs-tw.line-apps.com', 'obs.line-scdn.net',
            'legy.line-apps.com',
            'apis.mail.aol.com'
        ],
        "WILDCARDS": [
            'sendgrid.net', 'agirls.aotter.net', 'query1.finance.yahoo.com', 'query2.finance.yahoo.com',
            'mitake.com.tw', 'money-link.com.tw', '591.com.tw', '104.com.tw',
            'icloud.com', 'apple.com', 'whatsapp.net', 'update.microsoft.com', 'windowsupdate.com',
            'atlassian.net', 'auth0.com', 'okta.com', 'nextdns.io',
            'archive.is', 'archive.li', 'archive.ph', 'archive.today', 'archive.vn', 'cc.bingj.com',
            'perma.cc', 'timetravel.mementoweb.org', 'web-static.archive.org', 'web.archive.org',
            'googlevideo.com', 'app.goo.gl', 'goo.gl', 'browserleaks.com'
        ]
    },
    "SOFT_WHITELIST": {
        "EXACT": [
            'gateway.shopback.com.tw', 'api.anthropic.com', 'api.cohere.ai', 'api.digitalocean.com',
            'api.fastly.com', 'api.heroku.com', 'api.hubapi.com', 'api.mailgun.com', 'api.netlify.com',
            'api.pagerduty.com', 'api.sendgrid.com', 'api.telegram.org', 'api.zendesk.com', 'duckduckgo.com',
            'secure.gravatar.com', 'api.asana.com',
            'api.dropboxapi.com', 'api.figma.com', 'api.notion.com', 'api.trello.com', 'api.cloudflare.com',
            'auth.docker.io', 'database.windows.net', 'login.docker.com', 'api.irentcar.com.tw',
            'usiot.roborock.com',
            'prism.ec.yahoo.com', 'graphql.ec.yahoo.com', 'visuals.feedly.com', 'api.revenuecat.com',
            'api-paywalls.revenuecat.com', 'account.uber.com', 'xlb.uber.com', 'cmapi.tw.coupang.com',
            'api.ipify.org', 'gcp-data-api.ltn.com.tw', 's.pinimg.com', 'cdn.shopify.com'
        ],
        "WILDCARDS": [
            'chatgpt.com', 'shopee.com', 'shopeemobile.com', 'shopee.io',
            'youtube.com', 'facebook.com', 'instagram.com', 'twitter.com', 'x.com', 'tiktok.com', 'spotify.com',
            'netflix.com', 'disney.com', 'linkedin.com', 'discord.com', 'googleapis.com', 'book.com.tw',
            'citiesocial.com', 'coupang.com', 'iherb.biz', 'iherb.com', 'm.youtube.com', 'momo.dm',
            'momoshop.com.tw', 'pxmart.com.tw', 'pxpayplus.com', 'shopback.com.tw', 'akamaihd.net',
            'amazonaws.com', 'cloudflare.com', 'cloudfront.net', 'fastly.net', 'fbcdn.net', 'gstatic.com',
            'jsdelivr.net', 'cdnjs.cloudflare.com', 'twimg.com', 'unpkg.com', 'ytimg.com', 'new-reporter.com',
            'wp.com', 'flipboard.com', 'inoreader.com', 'itofoo.com', 'newsblur.com', 'theoldreader.com',
            'azurewebsites.net', 'cloudfunctions.net', 'digitaloceanspaces.com', 'github.io', 'gitlab.io',
            'netlify.app', 'oraclecloud.com', 'pages.dev', 'vercel.app', 'windows.net', 'threads.net',
            'threads.com', 'slack.com', 'feedly.com',
            'ak.sv', 'bayimg.com', 'beeimg.com', 'binbox.io', 'casimages.com', 'cocoleech.com',
            'cubeupload.com', 'dlupload.com', 'fastpic.org', 'fotosik.pl', 'gofile.download', 'ibb.co',
            'imagebam.com', 'imageban.ru', 'imageshack.com', 'imagetwist.com', 'imagevenue.com', 'imgbb.com',
            'imgbox.com', 'imgflip.com', 'imx.to', 'indishare.org', 'infidrive.net', 'k2s.cc', 'katfile.com',
            'mirrored.to', 'multiup.io', 'nmac.to', 'noelshack.com', 'pic-upload.de', 'pixhost.to',
            'postimg.cc', 'prnt.sc', 'sfile.mobi', 'thefileslocker.net', 'turboimagehost.com', 'uploadhaven.com',
            'uploadrar.com', 'usersdrive.com', '__sbcdn'
        ]
    },
    "BLOCK_DOMAINS": [
        'http-intake.logs.us5.datadoghq.com',
        'collector-pxljub4etb.perimeterx.net',
        'anymind360.com', 'vt.quark.cn', 'iqr.chinatimes.com', 'ecount.ctee.com.tw', 'sdk.gamania.dev',
        'udc.yahoo.com', 'csc.yahoo.com', 'beap.gemini.yahoo.com', 'opus.analytics.yahoo.com', 'noa.yahoo.com',
        'sspap.pchome.tw', 'rtb.pchome.tw', 'log.pchome.com.tw', 'ad.pchome.com.tw',
        'vm5apis.com', 'vlitag.com', 'intentarget.com', 'innity.net', 'ad-specs.guoshippartners.com',
        'cdn.ad.plus', 'cdn.doublemax.net', 'udmserve.net', 'signal-snacks.gliastudios.com', 'adc.tamedia.com.tw',
        'log.zoom.us', 'metrics.uber.com', 'event-tracker.uber.com', 'tracking.ibt.uber.com', 'cn-geo1.uber.com',
        'udp.yahoo.com', 'analytics.yahoo.com', 'effirst.com', 'px.effirst.com', 'simonsignal.com', 
        'analytics.etmall.com.tw',
        'bam.nr-data.net', 'bam-cell.nr-data.net', 'lrkt-in.com',
        'admsmaterial.businessweekly.com.tw',
        'cdn.lr-ingest.com', 'r.lr-ingest.io', 'api-iam.intercom.io', 'openfpcdn.io', 'fingerprintjs.com',
        'fundingchoicesmessages.google.com', 'hotjar.com', 'segment.io', 'mixpanel.com', 'amplitude.com',
        'crazyegg.com', 'bugsnag.com', 'sentry.io', 'newrelic.com', 'logrocket.com', 'fpjs.io', 'adunblock1.static-cloudflare.workers.dev',
        'guce.oath.com', 'app-site-association.cdn-apple.com', 'cdn-edge-tracking.com',
        'edge-telemetry.akamai.com',
        'edgecompute-analytics.com', 'monitoring.edge-compute.io', 'realtime-edge.fastly.com',
        'log.felo.ai', 'event.sc.gearupportal.com', 'pidetupop.com', 'adform.net',
        'adsrvr.org', 'analytics.line.me', 'analytics.slashdotmedia.com', 'analytics.strava.com',
        'api.pendo.io', 'c.clarity.ms', 'c.segment.com',
        'chartbeat.com', 'clicktale.net', 'clicky.com', 'comscore.com', 'customer.io',
        'data.investing.com', 'datadoghq.com', 'dynatrace.com', 'fullstory.com', 'heap.io', 'inspectlet.com',
        'iterable.com', 'keen.io', 'kissmetrics.com', 'loggly.com', 'matomo.cloud', 'mgid.com',
        'mouseflow.com', 'mparticle.com', 'mlytics.com', 'nr-data.net', 'oceanengine.com', 'openx.net',
        'optimizely.com', 'piwik.pro', 'posthog.com', 'quantserve.com', 'revcontent.com', 'rudderstack.com',
        'segment.com', 'semasio.net', 'snowplowanalytics.com', 'statcounter.com',
        'statsig.com', 'static.ads-twitter.com', 'sumo.com', 'sumome.com', 'tealium.com', 'track.hubspot.com',
        'js-na2.hsadspixel.net',
        'track.tiara.daum.net', 'stat.tiara.daum.net', 'track.tiara.kakao.com', 'vwo.com', 'yieldlab.net',
        'fingerprint.com', 'doubleverify.com', 'iasds.com', 'moat.com', 'moatads.com',
        'sdk.iad-07.braze.com', 'serving-sys.com', 'tw.ad.doubleverify.com', 'agkn.com', 'id5-sync.com',
        'liveramp.com', 'permutive.com', 'tags.tiqcdn.com', 'klaviyo.com', 'marketo.com', 'mktoresp.com',
        'pardot.com', 'instana.io', 'launchdarkly.com', 'raygun.io', 'navify.com', 'cnzz.com', 'umeng.com',
        'talkingdata.com', 'mdap.alipay.com', 'loggw-ex.alipay.com', 'dypnsapi-dualstack.aliyuncs.com',
        'pgdt.gtimg.cn', 'afd.baidu.com', 'als.baidu.com', 'cpro.baidu.com', 'dlswbr.baidu.com',
        'duclick.baidu.com', 'feed.baidu.com', 'h2tcbox.baidu.com', 'hm.baidu.com', 'hmma.baidu.com',
        'mobads-logs.baidu.com', 'mobads.baidu.com', 'nadvideo2.baidu.com', 'nsclick.baidu.com', 'sp1.baidu.com',
        'voice.baidu.com', '3gimg.qq.com', 'fusion.qq.com', 'ios.bugly.qq.com', 'lives.l.qq.com',
        'monitor.uu.qq.com', 'pingma.qq.com', 'sdk.e.qq.com', 'wup.imtt.qq.com', 'appcloud.zhihu.com',
        'appcloud2.in.zhihu.com', 'crash2.zhihu.com', 'mqtt.zhihu.com', 'sugar.zhihu.com', 'agn.aty.sohu.com',
        'apm.gotokeep.com', 'apm.volccdn.com', 'gator.volces.com',
        'tr.ds.kakao.com', 'lf3-data.volccdn.com',
        'anonymous-communication.ghostery.net',
        'cn-huabei-1-lg.xf-yun.com', 'log.b612kaji.com', 'pc-mon.snssdk.com',
        'sensorsdata.cn', 'stat.m.jd.com', 'trackapp.guahao.cn', 'traffic.mogujie.com', 'wmlog.meituan.com',
        'zgsdk.zhugeio.com', 'admaster.com.cn', 'adview.cn', 'alimama.com',
        'gridsum.com', 'growingio.com', 'kuaishou.com', 'miaozhen.com', 'mmstat.com',
        'pangolin-sdk-toutiao.com', 'talkingdata.cn', 'tanx.com', 'umeng.cn', 'umeng.co', 'umengcloud.com',
        'youmi.net', 'zhugeio.com', 'appnext.hs.llnwd.net', 'fusioncdn.com',
        'abema-adx.ameba.jp', 'ad.12306.cn', 'ad.360in.com', 'adroll.com', 'ads.yahoo.com',
        'adserver.yahoo.com', 'appnexus.com', 'bluekai.com', 'casalemedia.com', 'doubleclick.net',
        'googleadservices.com', 'googlesyndication.com', 'outbrain.com', 'taboola.com', 'rubiconproject.com',
        'pubmatic.com', 'openx.com', 'smartadserver.com', 'spotx.tv', 'yandex.ru', 'addthis.com',
        'onesignal.com', 'sharethis.com', 'bat.bing.com', 'clarity.ms',
        'elads.kocpc.com.tw', 'eservice.emarsys.net', 'at-display-as.deliveryhero.io',
        'stun.services.mozilla1.com',
        'analysis.chatglm.cn',
        'ader.naver.com',
        'wcs.naver.net',
        'analytics.naver.com',
        'searchad-phinf.pstatic.net'
    ],
    "BLOCK_DOMAINS_WILDCARDS": [
        'sentry.io', 'pidetupop.com', 'cdn-net.com', 'lr-ingest.io',
        'aotter.net', 'ssp.yahoo.com', 'pbs.yahoo.com', 'ay.delivery',
        'cootlogix.com', 'ottadvisors.com', 'newaddiscover.com', 'app-ads-services.com',
        'app-measurement.com', 'adjust.com', 'adjust.net', 'appsflyer.com', 'onelink.me',
        'branch.io', 'app.link', 'kochava.com', 'scorecardresearch.com', 'rayjump.com',
        'airbridge.io', 'abr.ge', 'deeplink.page',
        'mintegral.net', 'tiktokv.com', 'byteoversea.com', 'snssdk.com', 'criteo.com', 'criteo.net',
        'zztfly.com', 'qchannel01.cn', 'qchannel03.cn',
        'adservices.google.com', 'ad2n.com', 'vpon.com', 'tenmax.io', 'clickforce.com.tw', 
        'onead.com.tw', 'bridgewell.com', 'tagtoo.co', 'scupio.com', 'adbottw.net',
        'useinsider.com', 'insiderone.com',
        'treasuredata.com', 'treasure-data.com',
        'tagtoo.com.tw', 'scupio.net', 'clickforce.net',
        'log.aliyuncs.com', 'sls.aliyuncs.com',
        'jpush.cn', 'jpush.io', 'jiguang.cn', 'igexin.com', 'getui.com', 'getui.net', 'gepush.com',
        'veta.naver.com', 'goqual.com', 'alibabachengdun.com',
        'saf.aliyuncs.com', 'adapty.io', 'howxm.com', 'adhacker.online', 'apitd.net'
    ],
    "BLOCK_DOMAINS_REGEX": [
        r'^ads?\d*\.(?:ettoday\.net|ltn\.com\.tw)$',
        r'^browser-intake-[\w.-]*datadoghq\.(?:com|eu|us)$',
        r'(?:^|\.)adunblock\d*.*\.workers\.dev$',
        r'^ads-i\d+\.xhscdn\.com$'
    ],
    "CRITICAL_PATH_GENERIC": [
        '/accounts/CheckConnection', '/0.gif', '/1.gif', '/pixel.gif', '/beacon.gif', '/ping.gif',
        '/track.gif', '/dot.gif', '/clear.gif', '/empty.gif', '/shim.gif', '/spacer.gif', '/imp.gif',
        '/impression.gif', '/view.gif', '/sync.gif', '/sync.php', '/match.gif', '/match.php',
        '/utm.gif', '/event.gif', '/bk', '/bk.gif', '/collect', '/events',
        '/track', '/beacon', '/pixel', '/v1/collect', '/v1/events',
        '/v1/track', '/v1/report', '/v1/logs', '/api/v1/logs', 
        '/appbase_report_log', '/stat_log', '/trackcode/', '/v2/collect', '/v2/events', '/v2/track',
        '/tp2', '/api/v1/collect', '/api/v1/events', '/api/v1/track', '/api/v1/telemetry',
        '/v1/event', '/api/stats/ads', '/api/stats/atr', '/api/stats/qoe',
        '/api/stats/playback', '/pagead/gen_204', '/pagead/paralleladview', '/tiktok/pixel/events', 
        '/linkedin/insight/track', '/api/fingerprint', '/v1/fingerprint', '/cdn/fp/', '/api/collect', 
        '/api/track', '/tr/', '/api/v1/event', '/rest/n/log', '/action-log',
        '/ramen/v1/events', '/_events', '/report/v1/log', '/app/mobilelog', '/api/web/ad/', 
        '/cdn/fingerprint/', '/api/device-id', '/api/visitor-id', '/ads/ga-audiences', '/doubleclick/', 
        '/google-analytics/', '/googleadservices/', '/googlesyndication/', '/googletagmanager/', 
        '/tiktok/track/', '/__utm.gif', '/j/collect', '/r/collect', '/api/batch', '/api/events', 
        '/api/v2/event', '/api/v2/events', '/collect?',
        '/data/collect', '/events/track', '/ingest/', '/ingest/otel', '/intake', '/p.gif', '/rec/bundle', '/t.gif', 
        '/track/', '/v1/pixel', '/v3/track', '/2/client/addlog_batch',
        '/plugins/easy-social-share-buttons/', '/event_report', '/log/aplus', '/v.gif', '/ad-sw.js', 
        '/ads-sw.js', '/ad-call', '/adx/', '/adsales/', '/adserver/', '/adsync/', '/adtech/', 
        '/abtesting/', '/b/ss', '/feature-flag/', '/i/adsct', '/track/m', '/track/pc', '/user-profile/', 
        'cacafly/track', '/api/v1/t', '/sa.gif', '/api/v2/rum', '/batch_resolve',
        '/acookie/', '/cookie-sync/',
        '/pixel.webp', '/beacon.webp', '/track.webp', '/0.webp', '/1.webp',
        '/pixel.svg', '/beacon.svg', '/track.svg',
        '/pixel.avif', '/beacon.avif',
        '/pixel.ico', '/beacon.ico'
    ],
    "CRITICAL_PATH_SCRIPT_ROOTS": [
        '/prebid', '/sentry.', 'sentry-', '/analytics.', 'ga-init.', 'gtag.', 'gtm.', 'ytag.',
        'connect.js', '/fbevents.', '/fbq.', '/pixel.', 'tiktok-pixel.', 'ttclid.', 'insight.min.',
        '/amplitude.', '/braze.', '/chartbeat.', '/clarity.', '/comscore.', '/crazyegg.', '/customerio.',
        '/fullstory.', '/heap.', '/hotjar.', '/inspectlet.', '/iterable.', '/logrocket.', '/matomo.',
        '/mixpanel.', '/mouseflow.', '/optimizely.', '/piwik.', '/posthog.', '/quant.', '/quantcast.',
        '/segment.', '/statsig.', '/vwo.', '/ad-manager.', '/ad-player.', '/ad-sdk.', '/adloader.',
        '/adroll.', '/adsense.', '/advideo.', '/apstag.', '/criteo-loader.', '/criteo.',
        '/doubleclick.', '/mgid.', '/outbrain.', '/pubmatic.', '/revcontent.', '/taboola.',
        'ad-full-page.', 'api_event_tracking', 'itriweblog.', 'adobedtm.', 'dax.js', 'utag.', 'visitorapi.',
        'newrelic.', 'nr-loader.', 'perf.js', 'essb-core.', '/intercom.', '/pangle.', '/tagtoo.',
        'tiktok-analytics.', 'aplus.', 'aplus_wap.', '/ec.js', '/gdt.', '/hm.js', '/u.js', '/um.js', '/bat.js', 
        'beacon.min.', 'plausible.outbound', 'abtasty.', 'ad-core.', 'ad-lib.', 'adroll_pro.', 'ads-beacon.',
        'autotrack.', 'beacon.', 'capture.', '/cf.js', 'cmp.js', 'collect.js', 'link-click-tracker.',
        'main-ad.', 'scevent.min.', 'showcoverad.', 'sp.js', 'tracker.js', 'tracking-api.',
        'tracking.js', 'user-id.', 'user-timing.', 'wcslog.', 'jslog.min.', 'device-uuid.',
        '/plugins/advanced-ads', '/plugins/adrotate',
        'gad_script.', '/atrk.', '/ai.0.', '/_vercel/insights/', '/_vercel/speed-insights/'
    ],
    "CRITICAL_PATH_SCRIPT_REGEX_RAW": [
        r"\/wp-content\/plugins\/[^\/]+\/.*(?:ads|ad-inserter|advanced-ads|ipa|quads)\.js(?:\?|$)",
        r"\/pagead\/js\/adsbygoogle\.js(?:\?|$)",
        r"\/ads\.js(?:\?|$)",
        r"\/adrotate\.js(?:\?|$)"
    ],
    "CRITICAL_PATH_MAP": {
        'legy.line-apps.com': ['DROP_RE:^/pgw/lg/v1/user/client-log(?:[?]|$)'],
        'hightouch-events.com': ['DROP:/'],
        'mobile-data.onetrust.io': ['RE:^/cfw/cmp/v1/banner/?(?:[?]|$)'],
        'statsig.anthropic.com': ['DROP:/v1/rgstr'],
        'claude.ai': ['DROP:/api/event_logging/'],
        'api.anthropic.com': ['DROP:/api/event_logging/'],
        'url8792.mail.anthropic.com': ['DROP_RE:^/wf/open(?:[?]|$)'],
        'www.meta.ai': ['DROP:/monitoring', 'DROP:/api/analytics'],
        'grok.com': ['DROP:/monitoring', 'DROP_RE:^/api/log_metric(?:\\?|$)'],
        'easervice.edenred.com.tw': ['DROP_RE:^/api/v2/app/addappsystemoperatelog(?:\\?|$)'],
        'chat.mistral.ai': ['DROP:/api/trpc/event.'],
        'logx.optimizely.com': ['DROP:/v1/events'],
        'cpdl-deferrer.91app.com': ['DROP:deferrer-log'],
        'siftscience.com': ['DROP:/v3/accounts/', 'DROP:/mobile_events'],
        'o.alicdn.com': ['/tongyi-fe/lib/cnzz/c.js', '/tongyi-fe/lib/cnzz/z.js'],
        'qwen-api.zaodian.com': ['/api/app/template/v1/feed'],
        'file.chinatimes.com': ['/ad-param.json'],
        'health.tvbs.com.tw': ['/health-frontend-js/ad-read-page.js'],
        'static.ctee.com.tw': ['/js/ad2019.min.js', '/js/third-party-sticky-ad-callback.min.js'],
        'www.businesstoday.com.tw': ['RE:^/api/article/ad_text(?:[?]|$)'],
        'api.askmiso.com': ['RE:^/v1/interactions/?(?:[?]|$)'],
        'x.com': ['DROP_RE:^/(?:i|1)/csp_reports?(?:\\?|$)', 'RE:^/i/api/1\\.1/promoted_content/log\\.json(?:\\?|$)', 'RE:^/i/api/1\\.1/graphql/error_log\\.json(?:\\?|$)', 'RE:^/i/api/1\\.1/videoads/v2/prerolls\\.json(?:\\?|$)'],
        'w3-reporting.reddit.com': ['DROP_RE:^/reports(?:\\?|$)'],
        'web-security-reports.services.atlassian.com': ['DROP_RE:^/expect-ct-report(?:/|\\?|$)'],
        'www.youtube.com': ['/ptracking', '/api/stats/atr', '/api/stats/qoe', '/api/stats/playback', '/youtubei/v1/log_event', '/youtubei/v1/log_interaction'],
        'm.youtube.com': ['/ptracking', '/api/stats/atr', '/api/stats/qoe', '/api/stats/playback', '/youtubei/v1/log_event', '/youtubei/v1/log_interaction'],
        'youtubei.googleapis.com': ['/youtubei/v1/log_event', '/youtubei/v1/log_interaction', '/api/stats/', '/youtubei/v1/notification/record_interactions'],
        'www.perplexity.ai': ['RE:^/api/auth/phone-verification/status(?:\\?|$)'],
        'googlevideo.com': ['/ptracking', '/videoplayback?ptracking='],
        'csp.withgoogle.com': ['DROP:/csp/'],
        'api.uber.com': ['/ramen/v1/events', '/v3/mobile-event', '/advertising/v1/', '/eats/advertising/', '/rt/users/v1/device-info'],
        'help.uber.com': ['DROP:/_track'],
        'appapi.klook.com': ['DROP:/v1/adsrv/', 'DROP:/v1/usrcsrv/splash/ads'],
        'api.ubereats.com': ['/v1/eats/advertising', '/ramen/v1/events'],
        'cn-geo1.uber.com': ['/ramen/v1/events', '/v3/mobile-event', '/monitor/v2/logs'],
        'tw.mapi.shp.yahoo.com': ['/w/analytics', '/v1/instrumentation', '/ws/search/tracking', '/dw/tracker'],
        'tw.buy.yahoo.com': ['/b/ss/', '/ws/search/tracking', '/activity/record'],
        'unwire.hk': ['/mkgqaa1mfbon.js'],
        'asset2.coupangcdn.com': ['/jslog.min.js'],
        'firebasedynamiclinks.googleapis.com': ['/v1/installattribution'],
        'api.rc-backup.com': ['/adservices_attribution'],
        'api.revenuecat.com': ['/adservices_attribution'],
        'api-d.dropbox.com': ['/send_mobile_log'],
        'www.google.com': ['/log', '/pagead/1p-user-list/'],
        'play.google.com': ['/log'],
        'js.stripe.com': ['/fingerprinted/'],
        'chatgpt.com': ['/ces/statsc/flush', '/v1/rgstr', 'DROP:/ces/v1/m', 'DROP:/ces/v1/t'],
        'c.umsns.com': ['DROP:/slink_logs'],
        'edith.xiaohongshu.com': ['DROP_RE:^/api/sns/v\\d+/note/metrics_report(?:[/?#]|$)', 'DROP_RE:^/api/usergrowth/behavior/report(?:[/?#]|$)'],
        'edith.rnote.com': ['DROP_RE:^/api/sns/v\\d+/note/metrics_report(?:[/?#]|$)', 'DROP_RE:^/api/usergrowth/behavior/report(?:[/?#]|$)'],
        'referee.rnote.com': ['DROP_RE:^/v1/stateReport(?:[/?#]|$)'],
        'tw.fd-api.com': ['DROP:/api/v5/action-log'],
        'chatbot.shopee.tw': ['/report/v1/log'],
        'data-rep.livetech.shopee.tw': ['/dataapi/dataweb/event/'],
        'shopee.tw': ['/dataapi/dataweb/event/', '/abtest/traffic/'],
        'api.tongyi.com': ['/qianwen/event/track'],
        'gw.alipayobjects.com': ['/config/loggw/'],
        'dataplane.rum.us-east-1.amazonaws.com': ['/appmonitors/d62f41fc-afe2-438a-98a2-e30154e389e0'],
        'slack.com': ['/api/profiling.logging.enablement', '/api/telemetry', 'DROP:/clog/track/', 'DROP:/api/eventlog.history'],
        'slackb.com': ['DROP:/'],
        'discord.com': ['DROP:/api/v10/science', 'DROP:/api/v9/science'],
        'browser.events.data.microsoft.com': ['DROP:/'],
        'mobile.events.data.microsoft.com': ['DROP:/'],
        'self.events.data.microsoft.com': ['DROP:/'],
        'watson.telemetry.microsoft.com': ['DROP:/'],
        'jpush.cn': ['DROP:/'],
        'jpush.io': ['DROP:/'],
        'jiguang.cn': ['DROP:/'],
        'igexin.com': ['DROP:/'],
        'getui.com': ['DROP:/'],
        'getui.net': ['DROP:/'],
        'gepush.com': ['DROP:/'],
        'analysis.chatglm.cn': ['DROP:/'],
        'mp.weixin.qq.com': ['DROP:/mp/appmsgreport', 'DROP:/mp/jsmonitor', 'DROP:/mp/wapcommrepor'],
        'graphql.ec.yahoo.com': ['/app/sas/v1/fullsitepromotions'],
        'prism.ec.yahoo.com': ['/api/prism/v2/streamwithads'],
        'analytics.google.com': ['/g/collect', '/j/collect'],
        'region1.analytics.google.com': ['/g/collect'],
        'stats.g.doubleclick.net': ['/g/collect', '/j/collect'],
        'www.google-analytics.com': ['/debug/mp/collect', '/g/collect', '/j/collect', '/mp/collect'],
        'google.com': ['/ads', '/pagead'],
        'facebook.com': ['/tr', '/tr/'],
        'ads.tiktok.com': ['/i18n/pixel'],
        'business-api.tiktok.com': ['/open_api', '/open_api/v1.2/pixel/track', '/open_api/v1.3/event/track', '/open_api/v1.3/pixel/track'],
        'analytics.linkedin.com': ['/collect'],
        'px.ads.linkedin.com': ['/collect'],
        'ads.bing.com': ['/msclkid'],
        'ads.linkedin.com': ['/li/track'],
        'ads.yahoo.com': ['/pixel'],
        'amazon-adsystem.com': ['/e/ec'],
        'api.amplitude.com': ['/2/httpapi'],
        'api2.amplitude.com': ['/2/httpapi', '/batch'],
        'api.eu.amplitude.com': ['/2/httpapi'],
        'api.hubspot.com': ['/events'],
        'api-js.mixpanel.com': ['/track'],
        'api.mixpanel.com': ['/track'],
        'api.segment.io': ['/v1/page', '/v1/track'],
        'c.segment.com': ['/v1/track', '/v1/page', '/v1/identify'],
        'heap.io': ['/api/track'],
        'in.hotjar.com': ['/api/v2/client'],
        'scorecardresearch.com': ['/beacon.js'],
        'segment.io': ['/v1/track'],
        'tr.snap.com': ['/v2/conversion'],
        'ads-api.tiktok.com': ['/api/v2/pixel'],
        'ads.pinterest.com': ['/v3/conversions/events'],
        'analytics.snapchat.com': ['/v1/batch'],
        'cnzz.com': ['/stat.php'],
        'gdt.qq.com': ['/gdt_mview.fcg'],
        'hm.baidu.com': ['/hm.js'],
        'cloudflareinsights.com': ['/cdn-cgi/rum'],
        'static.cloudflareinsights.com': ['/beacon.min.js'],
        'bat.bing.com': ['/action'],
        'metrics.vitals.vercel-insights.com': ['/v1/metrics'],
        'monorail-edge.shopifysvc.com': ['/v1/produce'],
        'vitals.vercel-insights.com': ['/v1/vitals'],
        'va.vercel-scripts.com': ['/v1/script.js', '/v1/script.debug.js', '/v1/speed-insights/script.js', '/v1/speed-insights/script.debug.js'],
        'cdn.vercel-insights.com': ['/v1/script.js', '/v1/script.debug.js'],
        'vitals.vercel-analytics.com': ['/v1/vitals'],
        'us.i.posthog.com': ['/batch', '/decide', '/i/v0/e', '/capture', 'DROP_RE:^/e(?:/|\\?|$)'],
        'eu.i.posthog.com': ['/batch', '/decide', '/i/v0/e', '/capture', 'DROP_RE:^/e(?:/|\\?|$)'],
        'us-assets.i.posthog.com': ['/static/array.js'],
        'eu-assets.i.posthog.com': ['/static/array.js'],
        'in.appcenter.ms': ['DROP_RE:^/logs(?:/|\\?|$)'],
        'scripts.simpleanalyticscdn.com': ['/latest.js', '/proxy.js', '/auto-events.js'],
        'queue.simpleanalyticscdn.com': ['/noscript.gif', '/events'],
        'simpleanalyticsexternal.com': ['/proxy.js'],
        'cdn.usefathom.com': ['/script.js'],
        'api.pirsch.io': ['/pa.js', '/api/v1/hit'],
        'assets.dcard.tw': ['/scripts/web-ad-tracking-sdk/'],
        'assets.giocdn.com': ['/2.1/gio.js', '/cdp/1.0/gio.js'],
        'd.line-scdn.net': ['/n/line_tag/'],
        'cdn.treasuredata.com': ['/sdk/'],
        'in.treasuredata.com': ['/js/v3/event/'],
        's.pixanalytics.com': ['/c.js'],
        'pbd.yahoo.com': ['/data/logs'],
        'plausible.io': ['/api/event'],
        'analytics.tiktok.com': ['/i18n/pixel/events.js'],
        'a.clarity.ms': ['/collect'],
        'd.clarity.ms': ['/collect'],
        'l.clarity.ms': ['/collect'],
        'ct.pinterest.com': ['/v3'],
        'events.redditmedia.com': ['/v1'],
        's.pinimg.com': ['/ct/core.js'],
        'www.redditstatic.com': ['/ads/pixel.js'],
        'vk.com': ['/rtrg'],
        'instagram.com': ['/logging_client_events'],
        'mall.shopee.tw': ['/userstats_record/batchrecord'],
        'patronus.idata.shopeemobile.com': ['/log-receiver/api/v1/0/tw/event/batch', '/event-receiver/api/v4/tw'],
        'dp.tracking.shopee.tw': ['/v4/event_batch'],
        'live-apm.shopee.tw': ['/apmapi/v1/event'],
        'cmapi.tw.coupang.com': ['/featureflag/batchtracking', '/sdp-atf-ads/', '/sdp-btf-ads/', '/home-banner-ads/', '/category-banner-ads/', '/plp-ads/', '/ad-info'],
        'disqus.com': ['/api/3.0/users/events', '/j/', '/tracking_pixel/'],
        'yahooapis.jp': ['/v2/acookie/lookup', '/acookie/'],
        'nlog.naver.com': ['DROP:/'],
        'ncpt.naver.com': ['DROP:/client-logger/'],
        'wcs.naver.com': ['DROP:/m', 'DROP:/b'],
        'lcs.naver.com': ['DROP:/m'],
        'cologger.shopping.naver.com': ['DROP:/'],
        'inspector-collector.m.naver.com': ['DROP:/'],
        'kr-col-ext.nelo.navercorp.com': ['DROP:/'],
        'cr.shopping.naver.com': ['DROP:/'],
        'api-biz-catcher.naver.com': ['DROP:/'],
        'ssl.pstatic.net': ['/adimg3.search/adpost/', '/tveta/libs/glad/', '/melona/libs/gfp-nac-module/'],
        'ntm.pstatic.net': ['DROP:/'],
        'map.pstatic.net': ['DROP:/evtp/', 'DROP:/nvbpc/wmts/adm/'],
        'fp.amap.com': ['DROP:/ws/shield/location/fp/report'],
        'awaken.amap.com': ['DROP:/ws/h5_log'],
        'm5.amap.com': ['DROP:/ws/shield/nest/updatable/v1/log', 'DROP_RE:^/ws/shield/nest/updatable/v\\d+/log(?:[/?#]|$)', 'DROP:/ws/feature/preheat/bootevent', 'DROP:/ws/shield/frogserver/', 'DROP:/ws/shield/search/data_report', '/ws/valueadded/alimama/splash_screen', '/ws/shield/search_poi/tips_adv', 'DROP:/ws/amc/', 'DROP:/ws/feature/gbfs/batchcalcbyfeaturecode/', 'DROP:/ws/aos/voice/ip_info/', 'DROP:/ws/ipx/', 'DROP:/ws/search/voice/guide_query', 'DROP:/ws/promote/', 'DROP:/ws/render/weatherservice/'],
        'm5-zb.amap.com': ['DROP:/ws/security/account/device_reporting', 'DROP:/ws/car/user/performance/rules', 'DROP:/ws/boss/', 'DROP:/ws/ccoupon/', 'DROP:/ws/vip/jointly-channel', 'DROP:/ws/galaxy/'],
        'm5-x.amap.com': ['DROP:/ws/shield/amapstream/upload'],
        'info.amap.com': ['DROP:/ws/shield/galaxy/data'],
        'passport.amap.com': ['DROP:/ws/auth/session-report'],
        'adiu.amap.com': ['DROP:/'],
        'logs.amap.com': ['DROP:/'],
        'dualstack-logs.amap.com': ['DROP:/'],
        'amap-aos-info-nogw.amap.com': ['/ws/aos/alimama/', '/ws/aos/alimama/splash_screen'],
        'wb.amap.com': ['DROP:/channel.php'],
        'mps.amap.com': ['DROP:/ws/mps/lyrdata/'],
        'api.bilibili.com': ['DROP:/x/frontend/finger/'],
        'resend.com': ['dead-clicks-autocapture'],
        'applog-perf.lc.quark.cn': ['DROP:/'],
        'puds.ucweb.com': ['DROP:/'],
        'adashx4yt.m.taobao.com': ['DROP:/'],
        'amdc.m.taobao.com': ['DROP:/'],
        'acs.m.taobao.com': ['DROP:/'],
        'cgicol.amap.com': ['DROP:/'],
        'grid.amap.com': ['DROP:/'],
        'tm.amap.com': ['DROP:/'],
        'adashx.ut.amap.com': ['DROP:/'],
        'optimus-ads.amap.com': ['DROP:/'],
        'store.is.autonavi.com': ['DROP:/api/'],
        'render-prod-tile.amap.com': ['DROP:/ws/render/bmd/'],
        'render-prod-backup-tile.amap.com': ['DROP:/ws/render/bmd/'],
        'render.amap.com': ['DROP:/ws/render/tmc/'],
        'log.wowpass.io': ['DROP:/'],
        'api.airbridge.io': ['DROP:/'],
        'core.airbridge.io': ['DROP:/'],
        'center.amap.com': ['DROP:/ws/amc/', 'DROP:/ws/share/mainpage/lbs/info', 'DROP:/ws/user/task/'],
        'g.alicdn.com': ['/alilog/'],
        'prodregistryv2.org': ['DROP:/v1/rgstr'],
        'apis.naver.com': ['/papago/papago_app/promotions'],
        'chat.deepseek.com': ['DROP:/api/v0/ip_to_country_code'],
        't1.daumcdn.net': ['/tessera/s.gif'],
        '139.95.0.151': ['DROP:/amdc/mobiledispatch'],
        'mail.aol.com': ['DROP_RE:^/m/log(\\?|$)'],
        'network-a.bazaarvoice.com': ['DROP_RE:^/a[.]gif(?:/|[?]|$)'],
        'apps.bazaarvoice.com': ['DROP_RE:^/analytics(?:/|[?]|$)'],
        'www.costco.com.tw': ['DROP_RE:^/storefront-logs(?:[/?]|$)'],
        'api3.cursor.sh': ['DROP_RE:^/tev1/v1/rgstr(?:\\?|$)'],
    },
    "HIGH_CONFIDENCE": [
        '/ad/', '/ads/', '/adv/', '/advert/', '/banner/', '/pixel/', '/tracker/', '/interstitial/', '/midroll/', '/popads/', '/preroll/', '/postroll/'
    ],
    "PATH_BLOCK": [
        'china-caa', '/advertising/', '/affiliate/', '/videoads/',
        '/popup/', '/promoted/', '/sponsor/', '/vclick/', '/ads-self-serve/', '/httpdns/', '/d?dn=', '/resolve?host=',
        '/query?host=', '__httpdns__', 'dns-query', '112wan', '2mdn', '51y5', '51yes', '789htbet', '96110',
        'acs86', 'ad-choices', 'ad-logics', 'adash', 'adashx', 'adcash', 'adcome', 'addsticky', 'addthis',
        'adform', 'adhacker', 'adinfuse', 'adjust', 'admarvel', 'admaster', 'admation', 'admdfs', 'admicro',
        'admob', 'adnewnc', 'adpush', 'adpushup', 'adroll', 'adsage', 'adsame', 'adsense', 'adsensor',
        'adserver', 'adservice', 'adsh', 'adskeeper', 'adsmind', 'adsmogo', 'adsnew', 'adsrvmedia', 'adsrvr',
        'adsserving', 'adsterra', 'adsupply', 'adsupport', 'adswizz', 'adsystem', 'adtilt', 'adtima', 'adtrack',
        'advert', 'advertise', 'advertisement', 'advertiser', 'adview', 'ad-video', 'advideo', 'adware',
        'adwhirl', 'adwords', 'adzcore', 'affiliate', 'alexametrics', 'allyes', 'amplitude',
        'analysys', 'analytics', 'aottertrek', 'appadhoc', 'appads', 'appboy', 'appier', 'applovin', 'appsflyer',
        'apptimize', 'apsalar', 'baichuan', 'bango', 'bangobango', 'bidvertiser', 'bingads', 'bkrtx', 'bluekai',
        'breaktime', 'bugsense', 'burstly', 'cedexis', 'chartboost', 'circulate', 'click-fraud', 'clkservice',
        'cnzz', 'cognitivlabs', 'collect', 'crazyegg', 'crittercism', 'cross-device', 'dealerfire', 'dfp',
        'dienst', 'djns', 'dlads', 'dnserror', 'domob', 'doubleclick', 'doublemax', 'dsp', 'duapps', 'duomeng',
        'dwtrack', 'egoid', 'emarbox', 'en25', 'eyeota', 'fenxi', 'fingerprinting', 'flurry', 'fwmrm',
        'getadvltem', 'getexceptional', 'googleads', 'googlesyndication', 'greenplasticdua', 'growingio',
        'guanggao', 'guomob', 'guoshipartners', 'heapanalytics', 'hotjar', 'hsappstatic', 'hubspot', 'igstatic',
        'inmobi', 'innity', 'instabug', 'intercom', 'izooto', 'jpush', 'juicer', 'jumptap', 'kissmetrics',
        'lianmeng', 'litix', 'localytics', 'logly', 'mailmunch', 'malvertising', 'matomo', 'medialytics',
        'meetrics', 'mgid', 'mifengv', 'mixpanel', 'mobaders', 'mobclix', 'mobileapptracking', '/monitoring/',
        'mvfglobal', 'networkbench', 'newrelic', 'omgmta', 'omniture', 'onead', 'openinstall', 'openx',
        'optimizely', 'outstream', 'partnerad', 'pingfore', 'piwik', 'pixanalytics', 'playtomic', 'polyad',
        'popin', 'popin2mdn', 'programmatic', 'pushnotification', 'quantserve', 'quantumgraph', 'queryly',
        'rayjump', 'retargeting', 'ronghub', 'scorecardresearch', 'scupio', 'securepubads', 'sensor',
        'sentry', 'shence', 'shenyun', 'shoplytics', 'shujupie', 'smartadserver', 'smartbanner', 'snowplow',
        'socdm', 'sponsors', 'spy', 'spyware', 'statcounter', 'stathat', 'sticky-ad', 'storageug', 'straas',
        'studybreakmedia', 'stunninglover', 'supersonicads', 'syndication', 'taboola', 'tagtoo', 'talkingdata',
        'tanx', 'tapjoy', 'tapjoyads', 'tenmax', 'tapfiliate', 'tingyun', 'tiqcdn', 'tlcafftrax', 'toateeli',
        'tongji', '/trace/', 'tracker', 'trackersimulator', 'trafficjunky', 'trafficmanager', 'tubemogul',
        'uedas', 'umeng', 'umtrack', 'unidesk', 'usermaven', 'usertesting', 'vast', 'venraas', 'vilynx',
        'vpaid', 'vpon', 'vungle', 'whalecloud', 'wistia', 'wlmonitor', 'woopra', 'xxshuyuan', 'yandex', 'zaoo',
        'zarget', 'zgdfz6h7po', 'zgty365', 'zhengjian', 'zhengwunet', 'zhuichaguoji', 'zjtoolbar', 'zzhyyj',
        '/ad-choices', '/ad-click', '/ad-code', 'ad-conversion', '/ad-engagement', 'ad-engagement', '/ad-event',
        '/ad-events', '/ad-exchange', 'ad-impression', '/ad-impression', '/ad-inventory', '/ad-loader',
        '/ad-logic', '/ad-manager', '/ad-metrics', '/ad-network', '/ad-placement', '/ad-platform', '/ad-request',
        '/ad-response', '/ad-script', '/ad-server', '/ad-slot', '/ad-specs', '/ad-system', '/ad-tag', '/ad-tech',
        'ad-telemetry', '/ad-telemetry', '/ad-unit', 'ad-verification', '/ad-verification', '/ad-view',
        'ad-viewability', '/ad-viewability', '/ad-wrapper', '/adframe/', '/adrequest/', '/adretrieve/',
        '/adserve/', '/adserving/', '/fetch_ads/', '/getad/', '/getads/', 'ad-break', 'ad_event', 'ad_logic',
        'ad_pixel', 'ad-call', 'adsbygoogle', 'amp-ad', 'amp-analytics', 'amp-auto-ads', 'amp-sticky-ad',
        'amp4ads', 'apstag', 'google_ad', 'pagead', 'pwt.js', '/analytic/', '/analytics/', '/api/v2/rum',
        '/audit/', '/beacon/', '/collect?', '/collector/', 'g/collect', '/insight/', '/intelligence/',
        '/measurement', 'mp/collect', '/report/', '/reporting/', '/reports/',
        '/unstable/produce_batch', '/v1/produce', '/bugsnag/', '/crash/', 'debug/mp/collect', '/error/',
        '/envelope', '/exception/', '/stacktrace/', 'performance-tracking', 'real-user-monitoring',
        'web-vitals', 'audience', 'attribution', 'behavioral-targeting', 'cohort', 'cohort-analysis',
        'data-collection', 'data-sync', 'fingerprint', 'session-replay', 'third-party-cookie',
        'user-analytics', 'user-behavior', 'user-cohort', 'user-segment', 'comscore', 'fbevents',
        'fbq', 'google-analytics', 'osano', 'sailthru', 'utag.js', '/apmapi/',
        'canvas-fingerprint', 'canvas-fp', '/canvas-fp/', 'webgl-fingerprint', 'webgl-fp', '/webgl-fp/', 'audio-fingerprint', 'audio-fp', 'font-fingerprint', 'font-detect-fp'
    ],
    "PRIORITY_DROP": [
        '/otel/v1/logs', '/otel/v1/traces', '/otel/v1/metrics', '/agent/v1/logs',
        '/v1/telemetry', '/v1/metrics', '/v1/traces', '/telemetry/'
    ],
    "DROP": [
        '?diag=', '?log=', '-log.', '/diag/', '/log/', '/logging/', '/logs/', 'adlog',
        'ads-beacon', 'airbrake', 'amp-analytics', '/batch/', '/batch?', 'beacon', 'client-event',
        'collector', 'crashlytics', 'csp-report', 'data-pipeline', 'error-monitoring',
        'error-report', 'heartbeat', 'ingest', 'intake', 'live-log', 'log-event', 'logevents',
        'loggly', 'log-hl', 'realtime-log', '/rum/', 'server-event', 'uploadmobiledata',
        'web-beacon', 'web-vitals', 'crash-report', 'diagnostic.log', 'profiler', 'stacktrace', 'trace.json',
        '/error_204', 'a=logerror', '/client/events', 'userbehaviorlog'
    ],
    "PARAMS_GLOBAL": [
        'dev_id', 'device_id', 'gclid', 'fbclid', 'ttclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term',
        'utm_content', 'yclid', 'mc_cid', 'mc_eid', 'srsltid', 'dclid', 'gclsrc', 'twclid', 'lid',
        '_branch_match_id', '_ga', '_gl', '_gid', '_openstat', 'admitad_uid', 'aiad_clid', 'awc', 'btag',
        'cjevent', 'cmpid', 'cuid', 'external_click_id', 'gad_source', 'gbraid', 'gps_adid', 'iclid',
        'igshid', 'irclickid', 'is_retargeting', 'ko_click_id', 'li_fat_id', 'mibextid', 'msclkid',
        'oprtrack', 'rb_clickid', 'sscid', 'trk', 'usqp', 'vero_conv', 'vero_id', 'wbraid', 'wt_mc',
        'xtor', 'ysclid', 'zanpid', 'yt_src', 'yt_ad', 's_kwcid', 'sc_cid', 'log_level',
        'gad_campaignid', 'sccid', '__hsfp', '__hssc', '__hstc'
    ],
    "PARAMS_PREFIXES": [
        '__cf_', '_bta', '_ga_', '_gat_', '_gid_', '_hs', '_oly_', 'action_', 'ad_', 'adjust_', 
        'aff_', 'af_', 'alg_', 'at_', 'bd_', 'bsft_', 'campaign_', 'cj', 'cm_', 'content_', 
        'creative_', 'fb_', 'from_', 'gcl_', 'guce_', 'hmsr_', 'hsa_', 'ir_', 'itm_', 'li_', 
        'matomo_', 'medium_', 'mkt_', 'ms_', 'mt_', 'mtm', 'pk_', 'piwik_', 'placement_', 
        'ref_', 'share_', 'source_', 'space_', 'term_', 'trk_', 'tt_', 'ttc_', 'vsm_', 'li_fat_', 'linkedin_'
    ],
    "EXCEPTIONS_SUFFIXES": [
        '.css', '.js', '.jpg', '.jpeg', '.gif', '.png', '.ico', '.svg', '.webp', '.woff', '.woff2', '.ttf',
        '.eot', '.mp4', '.mp3', '.mov', '.m4a', '.json', '.xml', '.yaml', '.yml', '.toml', '.ini',
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.zip', '.rar'
    ],
    "PATH_EXEMPTIONS": {
        "EXACT:cht.tw": ["RE:^/x/(?![.]+/?$)[A-Za-z0-9._~-]+/?$"],
        "external-content.duckduckgo.com": ["RE:^/iu/$"],
        "grok.com": ["RE:^/_data/v1/events$"],
        "api2.cursor.sh": ["RE:^/aiserver\\.v1\\.backgroundcomposerservice/registerpushnotificationtoken/?$"],
        "eapisgp1.pcloud.com": ["RE:^/eventslast/?$"],
        "id.atlassian.com": ["RE:^/login(?:/|$)"],
        "www.patreon.com": ["RE:^/api/launcher_feed/v1(?:/|$)", "RE:^/api/tracking(?:/|$)"],
        "storm.mg": ["/_nuxt/track"],
        "pxbox.es.pxmart.com.tw": ["/_nuxt3/"],
        "cart.momoshop.com.tw": ["/api/shoppingcart/"],
        "shopee.tw": ["/api/v4/search/search_items", "/api/v4/pdp/get", "RE:^/verify/traffic/?$"],
        "uber.com": ["/go/_events"],
        "payments.uber.com": ["/api/gettransactions", "/api/walletcyclingconfigget", "/_events", "/events"],
        "cmapi.tw.coupang.com": ["/vendor-items/", "/option-list", "/add-to-cart", "/v3/events/types/pushonoff/"],
        "assets.coupangcdn.com": ["RE:^/front/mycoupang-ssr/_next/static/chunks/"],
        "coupangcdn.com": ["/image/ccm/banner/", "/image/cmg/oms/banner/"],
        "loyalty.tw.coupang.com": ["/m/loyalty/withdraw-request/popup/benefit"],
        "www.tw.coupang.com": ["RE:^/qjlugqmc4vvat45mda/cb1ns0e5yu9r/c1pqdwe/t3g/lbxfbq2acag$"],
        "m.media-amazon.com": ["/images/g/01/amazonexports/events/"],
        "www.google.com": ["RE:^/url/?$", "RE:^/search/?$", "RE:^/s2/favicons(?:/|$)"],
        "lh3.googleusercontent.com": ["/a-/"],
        "play.googleapis.com": ["/log/batch"],
        "threads.com": ["RE:^/(?:@[^/]+/)?post/[^/]+(?:/|$)"],
        "threads.net": ["RE:^/(?:@[^/]+/)?post/[^/]+(?:/|$)"],
        "citiesocial.com": ["/collection/"],
        "ghostery.com": ["/adblocker/"],
        "volccdn.com": ["/data-static/log-sdk/"],
        "chat2-api.qianwen.com": ["/api/v1/session/delete/batch"],
        "traffic-dist.map.naver.com": ["/v3/events/"],
        "events.mlh.com": ["RE:^/events(?:/|$)"],
        "mobile-api.g2a.com": ["/api/v1/transactions/"],
        "abs.twimg.com": ["RE:^/responsive-web/client-web/ondemand\\.inlineplayeranalytics(?:[./?]|$)"],
        "pbs.twimg.com": ["/media/"],
        "chatgpt.com": ["/cdn/assets/", "/codex/cloud/sett", "/backend-api/o11y/v1/traces"],
        "commandcode.ai": ["/assets/"],
        "www.youtube.com": ["/redirect", "RE:^/s/_/ytmainappweb(?:/|$)"],
        "api.production.hushed.com": ["/v1/maelstrom/events"],
        "x.com": ["RE:^/i/api/graphql/", "/account/authenticate_web_view", "RE:^/i/api/1\\.1/strato/.*pushnotifications/clients/permissionsstate$", "RE:^/i/api/1\\.1/live_video_stream/status/[^/?]+$"],
        "cursor.com": ["RE:^/agents-static/_next/static/immutable/chunks/"],
        "EXACT:pal-central.app.iherb.com": ["RE:^/api/[^/]+/orders/[^/]+/tracking$"],
        "EXACT:catalog.app.iherb.com": ["RE:^/api/events$"],
        "EXACT:mozilla.cloudflare-dns.com": ["RE:^/dns-query$"]
    }
}

# 規則資料庫統計摘要（自動計算，供跨版本比對規則數量增減）
RULES_STATS = {
    "block_domains":    len(RULES_DB["BLOCK_DOMAINS"]) + len(RULES_DB["BLOCK_DOMAINS_WILDCARDS"]) + len(RULES_DB["BLOCK_DOMAINS_REGEX"]),
    "critical_paths":   len(RULES_DB["CRITICAL_PATH_GENERIC"]) + sum(len(v) for v in RULES_DB["CRITICAL_PATH_MAP"].values()),
    "path_keywords":    len(RULES_DB["PATH_BLOCK"]) + len(RULES_DB["HIGH_CONFIDENCE"]),
    "drop_keywords":    len(RULES_DB["DROP"]) + len(RULES_DB["PRIORITY_DROP"]) + len(RULES_DB["EXACT_DROP_PATHS"]),
    "param_rules":      len(RULES_DB["PARAMS_GLOBAL"]) + len(RULES_DB["PARAMS_PREFIXES"]) + sum(len(v) for v in RULES_DB["PARAMS_HOST_SCOPED"].values()),
    "whitelist":        len(RULES_DB["SOFT_WHITELIST"]["EXACT"]) + len(RULES_DB["SOFT_WHITELIST"]["WILDCARDS"])
                        + len(RULES_DB["HARD_WHITELIST"]["EXACT"]) + len(RULES_DB["HARD_WHITELIST"]["WILDCARDS"]),
}
def _count_rule_entries(value: Any) -> int:
    """Count stored leaf rules, including scoped rules; not unique match outcomes."""
    if isinstance(value, dict):
        return sum(_count_rule_entries(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return sum(_count_rule_entries(v) for v in value)
    return 1


TOTAL_RULE_COUNT = _count_rule_entries(RULES_DB)
RULES_STATS['other'] = TOTAL_RULE_COUNT - sum(RULES_STATS.values())

# ==========================================
#  2. JS COMPILER & FORMATTER (SHARED)
# ==========================================

def _js_str_escape(s: str) -> str:
    """Escape string contents, including JS line terminators and control characters."""
    return json.dumps(s, ensure_ascii=True)[1:-1].replace("'", "\\'")

def format_js_array(lst: List[str], indent: int = 4, items_per_line: int = 6) -> str:
    if not lst: return "[]"
    chunks = [lst[i:i + items_per_line] for i in range(0, len(lst), items_per_line)]
    lines = [(" " * indent) + ", ".join(f"'{_js_str_escape(x)}'" for x in chunk) for chunk in chunks]
    return "[\n" + ",\n".join(lines) + "\n" + (" " * (indent - 2)) + "]"

def format_js_set(lst: List[str], indent: int = 4, items_per_line: int = 6) -> str:
    if not lst: return "new Set([])"
    return f"new Set({format_js_array(lst, indent, items_per_line)})"


def format_js_regex_array(patterns: List[str]) -> str:
    return '[' + ', '.join(f'new RegExp({json.dumps(p)}, "i")' for p in patterns) + ']'

def format_js_map(dct: Dict[str, List[str]], indent: int = 4) -> str:
    if not dct: return "new Map([])"
    entries = []
    for k, v in dct.items():
        val_str = format_js_set(v, indent + 4, items_per_line=4)
        entries.append(f"{' ' * indent}['{_js_str_escape(k)}', {val_str}]")
    joined_entries = ",\n".join(entries)
    return f"new Map([\n{joined_entries}\n{' ' * (indent - 2)}])"

def format_js_prefix_buckets(lst: List[str], indent: int = 4) -> str:
    if not lst: return "new Map()"
    buckets = defaultdict(list)
    for p in lst:
        if p: buckets[p[0]].append(p)
    entries = []
    for k in sorted(buckets.keys()):
        val_str = format_js_array(buckets[k], indent + 4, items_per_line=6)
        entries.append(f"{' ' * indent}['{_js_str_escape(k)}', {val_str}]")
    joined_entries = ",\n".join(entries)
    return f"new Map([\n{joined_entries}\n{' ' * (indent - 2)}])"

def format_scoped_exemptions(dct: Dict[str, Dict[str, List[str]]], indent: int = 4) -> str:
    if not dct: return "new Map()"
    domain_entries = []
    for domain, path_dict in dct.items():
        path_entries = []
        for path, params in path_dict.items():
            param_set_str = format_js_set(params, indent + 8, items_per_line=4)
            path_entries.append(f"{' ' * (indent + 4)}['{_js_str_escape(path)}', {param_set_str}]")
        joined_paths = ",\n".join(path_entries)
        path_map_str = f"new Map([\n{joined_paths}\n{' ' * (indent + 4)}])"
        domain_entries.append(f"{' ' * indent}['{_js_str_escape(domain)}', {path_map_str}]")
    joined_domains = ",\n".join(domain_entries)
    return f"new Map([\n{joined_domains}\n{' ' * (indent - 2)}])"

def _escape_regex(s: str) -> str:
    import re as _re
    return _re.sub(r'([.*+?^${}()|[\]\\/])', r'\\\1', s)

def _compile_keywords_to_regex(keywords: List[str], raw_regexes: List[str] = None) -> str:
    escaped = [_escape_regex(k) for k in keywords] if keywords else []
    raw = raw_regexes if raw_regexes else []
    combined = escaped + raw
    if not combined:
        return "/(?!x)x/i"
    return f"/({('|'.join(combined))})/i"

def get_js_rules_definition(platform_desc: str) -> str:
    regex_joined = ', '.join([f"/{r}/i" for r in RULES_DB['BLOCK_DOMAINS_REGEX']])
    critical_keywords = RULES_DB['CRITICAL_PATH_GENERIC'] + RULES_DB['CRITICAL_PATH_SCRIPT_ROOTS']
    critical_raw = RULES_DB.get('CRITICAL_PATH_SCRIPT_REGEX_RAW', [])
    critical_path_regex = _compile_keywords_to_regex(critical_keywords, critical_raw)
    
    return f"""/**
 * @file    URL-Ultimate-Filter-{platform_desc}.js
 * @version {VERSION}
 * @date    {RELEASE_DATE}
 * @rules   {TOTAL_RULE_COUNT} total ({RULES_STATS['block_domains']} domains, {RULES_STATS['critical_paths']} critical paths, {RULES_STATS['path_keywords']} path keywords, {RULES_STATS['param_rules']} param rules)
 * @build   SSOT Compiler — Dual-Target Compilation
 */

const CONFIG = {{ DEBUG_MODE: false }};
const SCRIPT_VERSION = '{VERSION}';
const SCRIPT_BUILD = 'V{VERSION} ({RELEASE_DATE}) | {TOTAL_RULE_COUNT} rules | __SSOT_TEST_COUNT__ tests';
const EMPTY_SET = new Set();

const OAUTH_SAFE_HARBOR = {{
    DOMAINS: {format_js_set(RULES_DB['OAUTH_SAFE_HARBOR_DOMAINS'])},
    PATHS_REGEX: {format_js_regex_array(RULES_DB['OAUTH_PATH_REGEX'])},
}};

const PARAM_CLEANING_EXEMPTED_DOMAINS = {{
    EXACT: {format_js_set(RULES_DB['PARAM_CLEANING_EXEMPTED_DOMAINS']['EXACT'])},
    WILDCARDS: {format_js_set(RULES_DB['PARAM_CLEANING_EXEMPTED_DOMAINS']['WILDCARDS'])}
}};

const SILENT_REWRITE_DOMAINS = {{
    EXACT: {format_js_set(RULES_DB['SILENT_REWRITE_DOMAINS']['EXACT'])},
    WILDCARDS: {format_js_set(RULES_DB['SILENT_REWRITE_DOMAINS']['WILDCARDS'])}
}};

const ABSOLUTE_BYPASS_DOMAINS = {{
    EXACT: {format_js_set(RULES_DB['ABSOLUTE_BYPASS_DOMAINS']['EXACT'])},
    WILDCARDS: {format_js_set(RULES_DB['ABSOLUTE_BYPASS_DOMAINS']['WILDCARDS'])}
}};

const RULES = {{
  PRIORITY_BLOCK_DOMAINS: {format_js_set(RULES_DB['PRIORITY_BLOCK_DOMAINS'])},
  REDIRECTOR_HOSTS: {format_js_set(RULES_DB['REDIRECTOR_HOSTS'])},
  REDIRECT_EXTRACT_HOSTS: {format_js_set(RULES_DB['REDIRECT_EXTRACT_HOSTS'])},

  HARD_WHITELIST: {{
    EXACT: {format_js_set(RULES_DB['HARD_WHITELIST']['EXACT'])},
    WILDCARDS: {format_js_set(RULES_DB['HARD_WHITELIST']['WILDCARDS'])}
  }},

  SOFT_WHITELIST: {{
    EXACT: {format_js_set(RULES_DB['SOFT_WHITELIST']['EXACT'])},
    WILDCARDS: {format_js_set(RULES_DB['SOFT_WHITELIST']['WILDCARDS'])}
  }},

  BLOCK_DOMAINS: {format_js_set(RULES_DB['BLOCK_DOMAINS'])},
  BLOCK_DOMAINS_WILDCARDS: {format_js_set(RULES_DB['BLOCK_DOMAINS_WILDCARDS'])},

  BLOCK_DOMAINS_REGEX: [
    {regex_joined}
  ],

  CRITICAL_PATH: {{
    MAP: {format_js_map(RULES_DB['CRITICAL_PATH_MAP'])}
  }},

  KEYWORDS: {{
    HIGH_CONFIDENCE: {format_js_array(RULES_DB['HIGH_CONFIDENCE'])},
    PATH_BLOCK: {format_js_array(RULES_DB['PATH_BLOCK'])},
    PRIORITY_DROP: {format_js_set(RULES_DB['PRIORITY_DROP'])},
    DROP: {format_js_set(RULES_DB['DROP'])}
  }},

  EXACT_DROP_PATHS: {format_js_set(RULES_DB['EXACT_DROP_PATHS'])},
  EARLY_EXACT_PATH_BLOCK_REGEX: {format_js_map(RULES_DB['EARLY_EXACT_PATH_BLOCK_REGEX'])},
  LATE_EXACT_PATH_BLOCK_REGEX: {format_js_map(RULES_DB['LATE_EXACT_PATH_BLOCK_REGEX'])},
  PARAMS: {{
    SIGNATURE_NAMES: {format_js_set(RULES_DB['SIGNATURE_PARAMS'])},
    GLOBAL: {format_js_set(RULES_DB['PARAMS_GLOBAL'])},
    GLOBAL_REGEX: {format_js_regex_array(RULES_DB['PARAMS_GLOBAL_REGEX'])},
    PREFIX_BUCKETS: {format_js_prefix_buckets(RULES_DB['PARAMS_PREFIXES'])},
    PREFIXES_REGEX: {format_js_regex_array(RULES_DB['PARAMS_PREFIXES_REGEX'])},
    COSMETIC: {format_js_set(RULES_DB['PARAMS_COSMETIC'])},
    WHITELIST: {format_js_set(RULES_DB['PARAMS_WHITELIST'])},
    EXEMPTIONS: new Map(),
    SCOPED_EXEMPTIONS: {format_scoped_exemptions(RULES_DB['SCOPED_PARAM_EXEMPTIONS'])},
    HOST_SCOPED: {format_js_map(RULES_DB['PARAMS_HOST_SCOPED'])}
  }},

  REGEX: {{
    PATH_BLOCK: {format_js_regex_array(RULES_DB['PATH_BLOCK_REGEX'])},
    HEURISTIC: {format_js_regex_array(RULES_DB['PATH_HEURISTIC_REGEX'])},
    API_SIGNATURE_BYPASS: {format_js_regex_array(RULES_DB['API_SIGNATURE_BYPASS_REGEX'])},
  }},

  EXCEPTIONS: {{
    EXACT_URLS: {format_js_set(RULES_DB['EXACT_URL_EXEMPTIONS'])},
    SUFFIXES: {format_js_set(RULES_DB['EXCEPTIONS_SUFFIXES'])},
    PREFIXES: {format_js_set(RULES_DB['EXCEPTIONS_PREFIXES'])},
    SUBSTRINGS: {format_js_set(RULES_DB['EXCEPTIONS_SUBSTRINGS'])},
    SEGMENTS: {format_js_set(RULES_DB['EXCEPTIONS_SEGMENTS'])},
    PATH_EXEMPTIONS: {format_js_map(RULES_DB['PATH_EXEMPTIONS'])},
    PRIORITY_PATH_EXEMPTIONS: {format_js_map(RULES_DB['PRIORITY_PATH_EXEMPTIONS'])}
  }}
}};

const PRECOMPILED_SCANNERS = {{
  HIGH_CONFIDENCE: {_compile_keywords_to_regex(RULES_DB['HIGH_CONFIDENCE'])},
  PATH_BLOCK: {_compile_keywords_to_regex(RULES_DB['PATH_BLOCK'])},
  CRITICAL_PATH: {critical_path_regex}
}};
"""

def get_js_engine_logic() -> str:
    return r"""
class CompiledScanner {
  constructor(regex) { this.regex = regex; }
  matches(text) {
    if (!text) return false;
    return this.regex.test(text);
  }
}

class HighPerformanceLRUCache {
  constructor(limit = 512) { this.limit = limit; this.cache = new Map(); }
  get(key) {
    if (!this.cache.has(key)) return null;
    const entry = this.cache.get(key);
    if (Date.now() > entry.expiry) { this.cache.delete(key); return null; }
    this.cache.delete(key); this.cache.set(key, entry);
    return entry.value;
  }
  set(key, value, ttl = 300000) {
    if (this.cache.has(key)) {
      this.cache.delete(key);
    } else if (this.cache.size >= this.limit) {
      const now = Date.now();
      let evicted = false;
      for (const [k, v] of this.cache) {
        if (now > v.expiry) { this.cache.delete(k); evicted = true; break; }
      }
      if (!evicted) this.cache.delete(this.cache.keys().next().value);
    }
    this.cache.set(key, { value, expiry: Date.now() + ttl });
  }
}

const highConfidenceScanner = new CompiledScanner(PRECOMPILED_SCANNERS.HIGH_CONFIDENCE);
const pathScanner = new CompiledScanner(PRECOMPILED_SCANNERS.PATH_BLOCK);
const criticalPathScanner = new CompiledScanner(PRECOMPILED_SCANNERS.CRITICAL_PATH);
const COMBINED_PATH_REGEX = [...RULES.REGEX.PATH_BLOCK, ...RULES.REGEX.HEURISTIC];
const COMBINED_PATH_SCANNER = new RegExp(COMBINED_PATH_REGEX.map(r => r.source).join('|'), 'i');
const OAUTH_PATHS_REGEX = OAUTH_SAFE_HARBOR.PATHS_REGEX;
const API_SIGNATURE_BYPASS_REGEX = RULES.REGEX.API_SIGNATURE_BYPASS;
const EARLY_EXACT_PATH_BLOCK_REGEX = new Map(
  Array.from(RULES.EARLY_EXACT_PATH_BLOCK_REGEX, ([host, patterns]) =>
    [host, Array.from(patterns, p => new RegExp(p, 'i'))]));
const LATE_EXACT_PATH_BLOCK_REGEX = new Map(
  Array.from(RULES.LATE_EXACT_PATH_BLOCK_REGEX, ([host, patterns]) =>
    [host, Array.from(patterns, p => new RegExp(p, 'i'))]));
const BLOCK_DOMAINS_REGEX = RULES.BLOCK_DOMAINS_REGEX;

const STATIC_EXTENSIONS = new Set();
const STATIC_FILENAMES = new Set();
for (const s of RULES.EXCEPTIONS.SUFFIXES) {
  if (!s) continue;
  if (s.startsWith('.')) STATIC_EXTENSIONS.add(s);
  else STATIC_FILENAMES.add(s);
}

const stats = { blocks: 0, allows: 0, toString: () => `Blocked: ${stats.blocks}, Allowed: ${stats.allows}` };
const criticalMapCache = new HighPerformanceLRUCache(256);
const hostProfileCache = new HighPerformanceLRUCache(256);

function matchesAnyRegex(regexList, text) {
  for (let i = 0; i < regexList.length; i++) {
    if (regexList[i].test(text)) return true;
  }
  return false;
}

// No URL/URLSearchParams dependency: Surge's JS host need not expose web APIs.
function parseRequestUrl(url) {
  const match = /^https?:\/\/([^/?#]*)([^#]*)/i.exec(url);
  if (!match) return null;
  const rawAuthority = match[1];
  let authority = match[1];
  authority = authority.substring(authority.lastIndexOf('@') + 1);
  let hostname;
  if (authority.startsWith('[')) {
    const end = authority.indexOf(']');
    if (end < 0) return null;
    hostname = authority.substring(0, end + 1);
  } else {
    hostname = authority.replace(/:\d*$/, '');
    try { hostname = decodeURIComponent(hostname); } catch (_) { return null; }
    hostname = hostname.replace(/\.$/, '');
  }
  hostname = hostname.toLowerCase();
  if (!hostname) return null;
  const rawPath = match[2].startsWith('/') ? match[2] : '/' + match[2];
  const qi = rawPath.indexOf('?');
  return { hostname, rawAuthority, rawPath, rawPathOnly: qi < 0 ? rawPath : rawPath.substring(0, qi) };
}

function decodePath(text) {
  try {
    let decoded = decodeURIComponent(text);
    if (decoded.includes('%')) {
      try { decoded = decodeURIComponent(decoded); } catch (_) {}
    }
    return decoded.toLowerCase();
  } catch (_) { return text.toLowerCase(); }
}

function decodeParamName(key) {
  try { return decodeURIComponent(key.replace(/\+/g, ' ')).toLowerCase(); }
  catch (_) { return key.toLowerCase(); }
}

function isDomainMatch(setExact, wildcardsSet, hostname) {
  if (setExact.has(hostname)) return true;
  if (wildcardsSet.has(hostname)) return true;
  var pos = hostname.indexOf('.');
  while (pos >= 0) {
    if (wildcardsSet.has(hostname.substring(pos + 1))) return true;
    pos = hostname.indexOf('.', pos + 1);
  }
  return false;
}

function resolvePathExemptions(hostname) {
  let matches = null;
  for (const [domainOrPrefix, exemptedPaths] of RULES.EXCEPTIONS.PATH_EXEMPTIONS) {
    if (domainOrPrefix.startsWith('EXACT:')) {
      if (hostname === domainOrPrefix.substring(6)) {
        if (!matches) matches = [];
        matches.push(exemptedPaths);
      }
      continue;
    }
    let isMatch = false;
    if (domainOrPrefix.endsWith('.') && /^\d/.test(domainOrPrefix)) {
      isMatch = hostname.startsWith(domainOrPrefix);
    } else {
      isMatch = (hostname === domainOrPrefix || hostname.endsWith('.' + domainOrPrefix));
    }
    if (isMatch) {
      if (!matches) matches = [];
      matches.push(exemptedPaths);
    }
  }
  return matches;
}

function resolvePriorityPathExemptions(hostname) {
  const exemptedPaths = RULES.EXCEPTIONS.PRIORITY_PATH_EXEMPTIONS.get(hostname);
  return exemptedPaths ? [exemptedPaths] : null;
}

function resolveScopedParamExemptions(hostname) {
  let domainExemptions = RULES.PARAMS.SCOPED_EXEMPTIONS.get(hostname);
  if (domainExemptions) return domainExemptions;
  for (const [domain, paths] of RULES.PARAMS.SCOPED_EXEMPTIONS) {
    if (hostname.endsWith('.' + domain)) return paths;
  }
  return null;
}

function resolveHostScopedParams(hostname) {
  const scoped = RULES.PARAMS.HOST_SCOPED.get(hostname);
  if (scoped) return scoped;
  for (const [domain, params] of RULES.PARAMS.HOST_SCOPED) {
    if (hostname.endsWith('.' + domain)) return params;
  }
  return null;
}

function getHostProfile(hostname) {
  const cached = hostProfileCache.get(hostname);
  if (cached !== null) return cached;

  const profile = {
    isOAuthSafeHarbor: OAUTH_SAFE_HARBOR.DOMAINS.has(hostname) && hostname !== 'accounts.youtube.com',
    isParamCleaningExempted: isDomainMatch(PARAM_CLEANING_EXEMPTED_DOMAINS.EXACT, PARAM_CLEANING_EXEMPTED_DOMAINS.WILDCARDS, hostname),
    isSilentRewriteDomain: isDomainMatch(SILENT_REWRITE_DOMAINS.EXACT, SILENT_REWRITE_DOMAINS.WILDCARDS, hostname),
    isAbsoluteBypass: isDomainMatch(ABSOLUTE_BYPASS_DOMAINS.EXACT, ABSOLUTE_BYPASS_DOMAINS.WILDCARDS, hostname),
    isPriorityBlocked: isDomainMatch(EMPTY_SET, RULES.PRIORITY_BLOCK_DOMAINS, hostname),
    isRedirector: RULES.REDIRECTOR_HOSTS.has(hostname),
    isRedirectExtract: RULES.REDIRECT_EXTRACT_HOSTS.has(hostname),
    isSoftWhitelisted: isDomainMatch(RULES.SOFT_WHITELIST.EXACT, RULES.SOFT_WHITELIST.WILDCARDS, hostname),
    isHardWhitelisted: isDomainMatch(RULES.HARD_WHITELIST.EXACT, RULES.HARD_WHITELIST.WILDCARDS, hostname),
    isBlockedDomain: isDomainMatch(RULES.BLOCK_DOMAINS, RULES.BLOCK_DOMAINS_WILDCARDS, hostname) || matchesAnyRegex(BLOCK_DOMAINS_REGEX, hostname),
    pathExemptions: resolvePathExemptions(hostname),
    priorityPathExemptions: resolvePriorityPathExemptions(hostname),
    scopedParamExemptions: resolveScopedParamExemptions(hostname)
  };

  hostProfileCache.set(hostname, profile, 300000);
  return profile;
}

const HELPERS = {
  isStaticFile: (pathLowerMaybeWithQuery) => {
    if (!pathLowerMaybeWithQuery) return false;
    const queryIndex = pathLowerMaybeWithQuery.indexOf('?');
    const cleanPath = queryIndex >= 0 ? pathLowerMaybeWithQuery.substring(0, queryIndex) : pathLowerMaybeWithQuery;
    const lastDot = cleanPath.lastIndexOf('.');
    if (lastDot !== -1) {
      const ext = cleanPath.substring(lastDot);
      if (STATIC_EXTENSIONS.has(ext)) return true;
    }
    for (const fn of STATIC_FILENAMES) {
      if (cleanPath.endsWith(fn)) return true;
    }
    return false;
  },

  isPathExplicitlyAllowed: (pathLower) => {
    for (const prefix of RULES.EXCEPTIONS.PREFIXES) if (pathLower.startsWith(prefix)) return true;
    for (const sub of RULES.EXCEPTIONS.SUBSTRINGS) if (pathLower.includes(sub)) return true;
    for (const seg of RULES.EXCEPTIONS.SEGMENTS) if (pathLower.includes('/' + seg + '/')) return true;
    return false;
  },

  isPathExemptedForDomain: (matchedExemptions, pathLower, rawPathOnlyLower) => {
    if (!matchedExemptions) return false;
    const queryIndex = pathLower.indexOf('?');
    const pathOnly = queryIndex >= 0 ? pathLower.substring(0, queryIndex) : pathLower;
    for (let i = 0; i < matchedExemptions.length; i++) {
      for (const exemptedPath of matchedExemptions[i]) {
        if (exemptedPath.startsWith('RE:')) {
          const pattern = exemptedPath.substring(3);
          let re = pathExemptionRegexCache.get(pattern);
          if (re === undefined) {
            try { re = new RegExp(pattern, 'i'); } catch (_) { re = null; }
            pathExemptionRegexCache.set(pattern, re);
          }
          if (re && re.test(rawPathOnlyLower)) return true;
          continue;
        }
        if (pathOnly.includes(exemptedPath)) return true;
      }
    }
    return false;
  },

  isScopedParamAllowed: (domainExemptions, pathLower, lowerKey) => {
    if (!domainExemptions) return false;

    for (const [pathStr, allowedParamsSet] of domainExemptions) {
      if (pathStr.startsWith('!')) {
        const actualPath = pathStr.substring(1);
        if (pathLower.includes(actualPath) && allowedParamsSet.has(lowerKey)) {
          return false;
        }
      }
    }

    for (const [pathStr, allowedParamsSet] of domainExemptions) {
      if (!pathStr.startsWith('!')) {
        if (pathLower.includes(pathStr) && allowedParamsSet.has(lowerKey)) {
          return true;
        }
      }
    }

    return false;
  },

  cleanTrackingParams: (urlStr, hostname, pathLower, hostProfile) => {
    if (!urlStr.includes('?')) return null;
    const parsed = parseRequestUrl(urlStr);
    if (!parsed) return null;
    const pathOnly = decodePath(parsed.rawPathOnly);
    if (hostProfile.isOAuthSafeHarbor) return null;
    if (matchesAnyRegex(OAUTH_PATHS_REGEX, pathOnly)) return null;
    if (hostProfile.isParamCleaningExempted) return null;

    let rewriteType = '302';
    if (matchesAnyRegex(API_SIGNATURE_BYPASS_REGEX, pathOnly) ||
        hostname.startsWith('api.') || hostname.startsWith('appapi.') ||
        hostProfile.isSilentRewriteDomain) {
      rewriteType = 'REWRITE';
    }

    try {
      const _qi = urlStr.indexOf('?');
      if (_qi < 0) return null;
      const _hi = urlStr.indexOf('#');
      if (_hi >= 0 && _hi < _qi) return null;
      const base = urlStr.substring(0, _qi);
      let qs = _hi >= 0 ? urlStr.substring(_qi + 1, _hi) : urlStr.substring(_qi + 1);
      const hash = _hi >= 0 ? urlStr.substring(_hi) : '';

      if (!qs) return null;
      // Support legacy semicolon separators without changing retained query bytes.
      const pairs = qs.split(/[&;]/);
      const separators = qs.match(/[&;]/g) || [];
      // Check real raw query keys, never decoded values containing a fake '&sig='.
      if (pairs.some(pair => {
        const eq = pair.indexOf('=');
        return RULES.PARAMS.SIGNATURE_NAMES.has(decodeParamName(eq >= 0 ? pair.substring(0, eq) : pair));
      })) return null;
      const kept = [];
      const scopedParamExemptions = hostProfile.scopedParamExemptions;
      const hostScopedStrip = resolveHostScopedParams(hostname);
      let changed = false;

      for (let i = 0; i < pairs.length; i++) {
        const pair = pairs[i];
        const entry = { pair, separator: i > 0 ? separators[i - 1] : '' };
        if (!pair) { kept.push(entry); continue; }
        const eqIdx = pair.indexOf('=');
        const key = eqIdx >= 0 ? pair.substring(0, eqIdx) : pair;
        const lowerKey = decodeParamName(key);

        if (hostScopedStrip && hostScopedStrip.has(lowerKey)) { changed = true; continue; }

        if (RULES.PARAMS.WHITELIST.has(lowerKey) || HELPERS.isScopedParamAllowed(scopedParamExemptions, pathOnly, lowerKey)) {
          kept.push(entry); continue;
        }

        if (RULES.PARAMS.GLOBAL.has(lowerKey) || RULES.PARAMS.COSMETIC.has(lowerKey)) { changed = true; continue; }

        let prefixHit = false;
        if (lowerKey) {
          const bucket = RULES.PARAMS.PREFIX_BUCKETS.get(lowerKey[0]);
          if (bucket) {
            for (let j = 0; j < bucket.length; j++) {
              if (lowerKey.startsWith(bucket[j])) { prefixHit = true; break; }
            }
          }
        }
        if (prefixHit) { changed = true; continue; }

        if (matchesAnyRegex(RULES.PARAMS.GLOBAL_REGEX, lowerKey) || matchesAnyRegex(RULES.PARAMS.PREFIXES_REGEX, lowerKey)) {
          changed = true; continue;
        }

        kept.push(entry);
      }

      if (!changed) return null;
      // Rewrites already change the URL, so drop empty pairs instead of leaving '?&a' or 'a&'.
      const newQs = kept.filter(entry => entry.pair).map((entry, i) => (i ? entry.separator : '') + entry.pair).join('');
      return { url: newQs ? base + '?' + newQs + hash : base + hash, type: rewriteType };
    } catch (_) { return null; }
  }
};

function getCriticalBlockedPaths(hostname) {
  const cached = criticalMapCache.get(hostname);
  if (cached !== null) return cached;
  let setOrUndef = RULES.CRITICAL_PATH.MAP.get(hostname);
  if (!setOrUndef) {
    for (const [domain, paths] of RULES.CRITICAL_PATH.MAP) {
      if (hostname.endsWith('.' + domain)) { setOrUndef = paths; break; }
    }
  }
  const value = setOrUndef ? setOrUndef : false;
  criticalMapCache.set(hostname, value, 300000);
  return value;
}

const criticalMapRuleRegexCache = new Map();
const pathExemptionRegexCache = new Map();

function matchCriticalMapRule(rule, pathLower) {
  if (!rule) return { matched: false, isDrop: false };

  if (rule.startsWith('DROP_RE:') || rule.startsWith('RE:')) {
    const isDrop = rule.startsWith('DROP_RE:');
    const pattern = rule.substring(isDrop ? 8 : 3);
    let re = criticalMapRuleRegexCache.get(pattern);
    if (re === undefined) {
      try { re = new RegExp(pattern, 'i'); } catch (_) { re = null; }
      criticalMapRuleRegexCache.set(pattern, re);
    }
    if (!re) return { matched: false, isDrop };
    return { matched: re.test(pathLower), isDrop };
  }

  const isDrop = rule.startsWith('DROP:');
  const checkPath = isDrop ? rule.substring(5) : rule;
  return { matched: pathLower.includes(checkPath), isDrop };
}

function _performCleaning(url, hostname, pathLower, hostProfile) {
  const cleanResult = HELPERS.cleanTrackingParams(url, hostname, pathLower, hostProfile);
  if (cleanResult) {
    stats.allows++;
    if (cleanResult.type === 'REWRITE') return { url: cleanResult.url };
    return { response: { status: 302, headers: { Location: cleanResult.url } } };
  }
  return null;
}

function processRequest(request) {
  const url = request && request.url;
  if (!url) return null;

  try {
    const parsed = parseRequestUrl(url);
    if (!parsed) return null;
    const { hostname, rawPath, rawPathOnly } = parsed;
    const hostProfile = getHostProfile(hostname);
    const rawPathOnlyLower = rawPathOnly.toLowerCase();
    const pathOnly = decodePath(rawPathOnly);
    const pathLower = decodePath(rawPath);

    if (pathOnly.includes('/accounts/checkconnection')) {
      return { response: { status: 204 } };
    }

    const isPriorityPathExempted = HELPERS.isPathExemptedForDomain(
      hostProfile.priorityPathExemptions, pathLower, rawPathOnlyLower);
    if (hostProfile.isPriorityBlocked && !isPriorityPathExempted) {
      const _earlyMap = getCriticalBlockedPaths(hostname);
      if (_earlyMap) {
        for (const bp of _earlyMap) {
          const matched = matchCriticalMapRule(bp, pathLower);
          if (matched.matched && matched.isDrop) {
            stats.blocks++;
            return { response: { status: 204 } };
          }
        }
      }
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by P0' } };
    }

    if (hostProfile.isRedirectExtract) {
      let extractedUrl = null;
      const redirectPath = parsed.rawPath.substring(1);
      const isSafeTarget = target => !/[\u0000-\u0020\u007f]/.test(target) && parseRequestUrl(target) !== null;
      if (redirectPath) {
        try {
          const decoded = decodeURIComponent(redirectPath);
          if (isSafeTarget(decoded)) extractedUrl = decoded;
        } catch (_) {}
      }
      if (!extractedUrl && parsed.rawPath.includes('?')) {
        const qs = parsed.rawPath.substring(parsed.rawPath.indexOf('?') + 1);
        const pairs = qs.split('&');
        for (let i = 0; i < pairs.length; i++) {
          const pair = pairs[i];
          if (pair.startsWith('url=')) {
            try {
              const val = decodeURIComponent(pair.substring(4));
              if (isSafeTarget(val)) { extractedUrl = val; break; }
            } catch (_) {}
          }
        }
      }
      if (extractedUrl) {
        stats.allows++;
        return { response: { status: 302, headers: { Location: extractedUrl } } };
      }
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked Redirector Asset' } };
    }

    if (hostProfile.isRedirector) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked Redirector' } };
    }

    // V47.10 nine exact host+path blocks run before query-inclusive gates
    // (CRITICAL_PATH_MAP, PRIORITY_DROP, High Confidence, L1 scanners), so a
    // conflicting query cannot turn the promised 403 into a 204. Lookup is
    // exact-host Map.get and pathOnly; no extra normalization is applied.
    const earlyHostPatterns = EARLY_EXACT_PATH_BLOCK_REGEX.get(hostname);
    if (earlyHostPatterns && matchesAnyRegex(earlyHostPatterns, pathOnly)) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by Exact Host Path' } };
    }

    const blockedPaths = getCriticalBlockedPaths(hostname);
    if (blockedPaths && blockedPaths !== false) {
      for (const badPath of blockedPaths) {
        if (badPath) {
          const matched = matchCriticalMapRule(badPath, pathLower);
          if (matched.matched) {
            stats.blocks++;
            if (matched.isDrop) return { response: { status: 204 } };
            return { response: { status: 403, body: 'Blocked by Map' } };
          }
        }
      }
    }

    // --- Priority-correct allow-before-block ordering (V45.36 fix) ---
    // OAuth / Absolute / HardWhitelist MUST outrank wildcard domain block
    if (hostProfile.isOAuthSafeHarbor) {
      stats.allows++;
      return null;
    }

    if (hostProfile.isAbsoluteBypass) {
      stats.allows++;
      return null;
    }

    if (hostProfile.isHardWhitelisted) {
      stats.allows++;
      return _performCleaning(url, hostname, pathLower, hostProfile);
    }

    // Domain block — only fires when no higher-priority allow matched
    if (hostProfile.isBlockedDomain) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by Domain' } };
    }

    // Literal URL exceptions do not cover query, host, or case variants.
    if (RULES.EXCEPTIONS.EXACT_URLS.has(url)) {
      stats.allows++;
      return _performCleaning(url, hostname, pathLower, hostProfile);
    }

    // A backslash in authority can make this parser's host differ from the URL handler's host.
    if (!parsed.rawAuthority.includes('\\') &&
        HELPERS.isPathExemptedForDomain(hostProfile.pathExemptions, pathLower, rawPathOnlyLower)) {
      stats.allows++;
      return _performCleaning(url, hostname, pathLower, hostProfile);
    }

    if (RULES.EXACT_DROP_PATHS.has(rawPathOnly)) {
      stats.blocks++;
      return { response: { status: 204 } };
    }

    const isSoftWhitelisted = hostProfile.isSoftWhitelisted;
    const isExplicitlyAllowed = HELPERS.isPathExplicitlyAllowed(pathOnly);
    const isStatic = HELPERS.isStaticFile(pathOnly);

    if (!isExplicitlyAllowed && !isStatic) {
      for (const k of RULES.KEYWORDS.PRIORITY_DROP) {
        if (pathLower.includes(k)) {
          stats.blocks++;
          return { response: { status: 204 } };
        }
      }
    }

    if (!isExplicitlyAllowed && highConfidenceScanner.matches(pathLower)) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by High Confidence Keyword' } };
    }

    if (criticalPathScanner.matches(pathLower)) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by L1 (Script/Path)' } };
    }

    const lateHostPatterns = LATE_EXACT_PATH_BLOCK_REGEX.get(hostname);
    if (lateHostPatterns && matchesAnyRegex(lateHostPatterns, pathOnly)) {
      stats.blocks++;
      return { response: { status: 403, body: 'Blocked by Exact Host Path' } };
    }

    if (!(isSoftWhitelisted && isStatic) && !isExplicitlyAllowed && !isStatic) {
      if (pathScanner.matches(pathLower)) {
        stats.blocks++;
        return { response: { status: 403, body: 'Blocked by Keyword' } };
      }
      if (COMBINED_PATH_SCANNER.test(pathLower)) {
        stats.blocks++;
        return { response: { status: 403, body: 'Blocked by Regex' } };
      }
    }

    if (!isExplicitlyAllowed && !isStatic) {
      for (const k of RULES.KEYWORDS.DROP) {
        if (pathLower.includes(k)) {
          stats.blocks++;
          return { response: { status: 204 } };
        }
      }
    }

    return _performCleaning(url, hostname, pathLower, hostProfile);

  } catch (err) {
    if (CONFIG.DEBUG_MODE) console.log(`[Error] ${err}`);
  }
  stats.allows++;
  return null;
}

const BENCHMARK_CASES = [
  { label: 'P0 Block', url: 'https://ads.google.com/pagead/adview?utm_source=test&id=1' },
  { label: 'Map Drop', url: 'https://slackb.com/traces/v1/list_of_spans/json' },
  { label: 'Silent Rewrite', url: 'https://guide.104.com.tw/career/compare/major/?utm_source=104&utm_medium=whitebar' },
  { label: 'Static Allow', url: 'https://static.104.com.tw/104main/jb/area/manjb/home/json/jobNotify/ad.json?v=1772752285970' },
  { label: 'Critical Path', url: 'https://www.youtube.com/api/stats/qoe?event=1&cpn=2' },
  { label: 'Soft WL Clean', url: 'https://chatgpt.com/backend-api/conversation?utm_source=test&model=gpt-5' },
  { label: 'Path Exempt', url: 'https://foo.shopee.tw/api/v4/pdp/get?adsid=1&device_id=2' },
  { label: 'Coupang Block', url: 'https://cmapi.tw.coupang.com/api/v1/test-ads/item?x=1' },
  { label: 'Param Exempt', url: 'https://subdomain.feedly.com/v3/streams/contents?token=1&utm_source=dropme' },
  { label: 'Static Prefix', url: 'https://example.com/assets/app.js?fbclid=123&utm_source=abc' }
];
const BENCHMARK_STORE_PREFIX = 'url-ultimate-filter.benchmark.';

function benchmarkNow() {
  if (typeof performance !== 'undefined' && performance && typeof performance.now === 'function') {
    return performance.now();
  }
  return Date.now();
}

function shouldRunBenchmark() {
  return typeof $argument !== 'undefined' &&
    typeof $argument === 'string' &&
    $argument.toLowerCase().indexOf('benchmark') >= 0;
}

function medianOfNumbers(values) {
  const sorted = values.slice().sort((a, b) => a - b);
  return sorted[sorted.length >> 1];
}

function getPreviousVersion(versionText) {
  const match = /^(\d+)\.(\d+)$/.exec(versionText);
  if (!match) return null;

  let major = parseInt(match[1], 10);
  let minor = parseInt(match[2], 10);
  const width = match[2].length;

  if (minor > 0) {
    minor -= 1;
  } else if (major > 0) {
    major -= 1;
    minor = Math.pow(10, width) - 1;
  } else {
    return null;
  }

  return `${major}.${String(minor).padStart(width, '0')}`;
}

function readBenchmarkRecord(versionText) {
  if (typeof $persistentStore === 'undefined' || !$persistentStore || typeof $persistentStore.read !== 'function') {
    return null;
  }

  try {
    const raw = $persistentStore.read(BENCHMARK_STORE_PREFIX + versionText);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return parsed && parsed.version === versionText ? parsed : null;
  } catch (_) {
    return null;
  }
}

function writeBenchmarkRecord(record) {
  if (typeof $persistentStore === 'undefined' || !$persistentStore || typeof $persistentStore.write !== 'function') {
    return false;
  }

  try {
    return !!$persistentStore.write(JSON.stringify(record), BENCHMARK_STORE_PREFIX + record.version);
  } catch (_) {
    return false;
  }
}

function formatDelta(currentValue, previousValue) {
  if (typeof previousValue !== 'number') return 'baseline missing';
  const delta = currentValue - previousValue;
  const percent = previousValue !== 0 ? (delta / previousValue) * 100 : null;
  const sign = delta > 0 ? '+' : '';
  if (percent === null) return `${sign}${delta.toFixed(2)} us`;
  return `${sign}${delta.toFixed(2)} us (${sign}${percent.toFixed(1)}%)`;
}

function runBenchmarkSuite() {
  const warmupIterations = 20;
  const iterationsPerPass = 100;
  const measuredPasses = 7;
  const statsSnapshot = { blocks: stats.blocks, allows: stats.allows };
  const results = [];

  try {
    for (let caseIndex = 0; caseIndex < BENCHMARK_CASES.length; caseIndex++) {
      const benchmarkCase = BENCHMARK_CASES[caseIndex];
      const request = { url: benchmarkCase.url };

      for (let i = 0; i < warmupIterations; i++) processRequest(request);

      const samplesMs = [];
      for (let pass = 0; pass < measuredPasses; pass++) {
        const startedAt = benchmarkNow();
        for (let i = 0; i < iterationsPerPass; i++) processRequest(request);
        samplesMs.push(benchmarkNow() - startedAt);
      }

      const medianMs = medianOfNumbers(samplesMs);
      results.push({
        label: benchmarkCase.label,
        medianUsPerRequest: (medianMs * 1000) / iterationsPerPass
      });
    }
  } finally {
    stats.blocks = statsSnapshot.blocks;
    stats.allows = statsSnapshot.allows;
  }

  const overallMedian = medianOfNumbers(results.map(r => r.medianUsPerRequest));
  const currentRecord = {
    version: SCRIPT_VERSION,
    overallMedianUs: overallMedian,
    cases: results.reduce((acc, item) => {
      acc[item.label] = item.medianUsPerRequest;
      return acc;
    }, {}),
    timestamp: Date.now()
  };
  const previousVersion = getPreviousVersion(SCRIPT_VERSION);
  const previousRecord = previousVersion ? readBenchmarkRecord(previousVersion) : null;
  writeBenchmarkRecord(currentRecord);

  const contentLines = [
    `V${SCRIPT_VERSION} Surge Benchmark`,
    `Cases: ${BENCHMARK_CASES.length}, Warmup: ${warmupIterations}, Passes: ${measuredPasses}x${iterationsPerPass}`
  ];

  if (previousVersion) {
    if (previousRecord) {
      contentLines.push(`Median: ${overallMedian.toFixed(2)} us/request (vs V${previousVersion}: ${formatDelta(overallMedian, previousRecord.overallMedianUs)})`);
    } else {
      contentLines.push(`Median: ${overallMedian.toFixed(2)} us/request`);
      contentLines.push(`vs V${previousVersion}: baseline missing on this device`);
    }
  } else {
    contentLines.push(`Median: ${overallMedian.toFixed(2)} us/request`);
  }

  for (let i = 0; i < results.length; i++) {
    const current = results[i];
    if (previousRecord && typeof previousRecord.cases[current.label] === 'number') {
      contentLines.push(`${i + 1}. ${current.label}: ${current.medianUsPerRequest.toFixed(2)} us (vs V${previousVersion}: ${formatDelta(current.medianUsPerRequest, previousRecord.cases[current.label])})`);
    } else {
      contentLines.push(`${i + 1}. ${current.label}: ${current.medianUsPerRequest.toFixed(2)} us`);
    }
  }

  const content = contentLines.join('\n');
  if (typeof $notification !== 'undefined' && $notification && typeof $notification.post === 'function') {
    try { $notification.post('URL Ultimate Filter', 'Surge Benchmark Completed', content); } catch (_) {}
  }
  return { title: 'URL Ultimate Filter Benchmark', content };
}
"""

def compile_surge() -> str:
    js = get_js_rules_definition("Surge") + get_js_engine_logic()
    wrapper = """
if (typeof $request !== 'undefined') {
  $done(processRequest($request) || {});
} else {
  if (typeof $done !== 'undefined') {
    if (shouldRunBenchmark()) $done(runBenchmarkSuite());
    else $done({ title: 'URL Ultimate Filter', content: `V${SCRIPT_VERSION} Active\\n${stats.toString()}` });
  }
}
"""
    return js + wrapper

def compile_tampermonkey() -> str:
    header = f"""// ==UserScript==
// @name         URL Ultimate Filter V{VERSION}
// @namespace    http://tampermonkey.net/
// @version      {VERSION}
// @date         {RELEASE_DATE}
// @description  SSOT 前端防護盾牌 V{VERSION} ({RELEASE_DATE}) | {TOTAL_RULE_COUNT} rules — 極簡盾牌 UI，獨立計數器，點擊外部自動收合。
// @rules        {TOTAL_RULE_COUNT} total ({RULES_STATS['block_domains']} domains · {RULES_STATS['critical_paths']} critical · {RULES_STATS['param_rules']} param)
// @author       Jerry
// @match        *://*/*
// @run-at       document-start
// @grant        GM_registerMenuCommand
// ==/UserScript==

(function() {{
    'use strict';
"""
    js = get_js_rules_definition("Tampermonkey") + get_js_engine_logic()
    
    interceptor_logic = r"""
    const tmStats = {
        blocked: new Map(),
        dropped: new Map(),
        cleaned: new Map(),
        allowed: new Map(),
        countBlocked: 0,
        countDropped: 0,
        countCleaned: 0,
        countAllowed: 0,
        
        recordBlock: function(u) { 
            this.countBlocked++;
            let c = 1;
            if(this.blocked.has(u)) { c = this.blocked.get(u) + 1; this.blocked.delete(u); }
            else if(this.blocked.size >= 50) this.blocked.delete(this.blocked.keys().next().value);
            this.blocked.set(u, c); 
            requestUpdate(); 
        },
        recordDrop: function(u) { 
            this.countDropped++;
            let c = 1;
            if(this.dropped.has(u)) { c = this.dropped.get(u) + 1; this.dropped.delete(u); }
            else if(this.dropped.size >= 50) this.dropped.delete(this.dropped.keys().next().value);
            this.dropped.set(u, c); 
            requestUpdate(); 
        },
        recordClean: function(o, n) { 
            this.countCleaned++;
            let c = 1;
            if(this.cleaned.has(o)) { c = this.cleaned.get(o).count + 1; this.cleaned.delete(o); }
            else if(this.cleaned.size >= 50) this.cleaned.delete(this.cleaned.keys().next().value);
            this.cleaned.set(o, {newUrl: n, count: c}); 
            requestUpdate(); 
        },
        recordAllow: function(u) {
            this.countAllowed++;
            let c = 1;
            if(this.allowed.has(u)) { c = this.allowed.get(u) + 1; this.allowed.delete(u); }
            else if(this.allowed.size >= 50) this.allowed.delete(this.allowed.keys().next().value);
            this.allowed.set(u, c);
            if(expanded && activeTab === 'allowed') requestUpdate(); 
        }
    };

    let uiContainer, fab, panel, listContainer;
    let expanded = false;
    let activeTab = null;
    let shieldVisible = true;
    let updatePending = false;

    function escapeHtml(value) {
        return String(value).replace(/[&<>"']/g, ch => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[ch]));
    }

    function getActionUrl(action) {
        if (!action) return null;
        if (action.url) return action.url;
        const response = action.response;
        return response && response.status === 302 && response.headers ? response.headers.Location : null;
    }

    function resolveInputUrl(input, base = document.baseURI || location.href) {
        return new URL(input && typeof input.url === 'string' ? input.url : String(input), base).href;
    }

    function isRequestInput(input) {
        // instanceof rejects valid Request objects created in another iframe realm.
        return input && typeof input.url === 'string' && typeof input.clone === 'function';
    }

    if (typeof GM_registerMenuCommand !== 'undefined') {
        GM_registerMenuCommand("🛡️ 切換 URL 盾牌顯示/隱藏", () => {
            shieldVisible = !shieldVisible;
            if (uiContainer) uiContainer.style.display = shieldVisible ? 'block' : 'none';
        });
    }

    function initUI() {
        if (document.getElementById('ssot-ui-root')) return;
        
        uiContainer = document.createElement('div');
        uiContainer.id = 'ssot-ui-root';
        uiContainer.style.cssText = 'position:fixed; bottom:20px; right:20px; z-index:2147483647; font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; display: block;';
        
        fab = document.createElement('div');
        fab.innerHTML = '\u{1F6E1}\uFE0F';
        fab.title = 'URL Ultimate Filter';
        fab.style.cssText = 'width:28px; height:28px; border-radius:50%; background:#0f172a; border: 1px solid #334155; display:flex; align-items:center; justify-content:center; font-size:14px; cursor:pointer; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.5); user-select:none; transition: all 0.2s ease-out; opacity: 0.6;';
        fab.onmouseover = () => { fab.style.transform = 'scale(1.1)'; fab.style.opacity = '1'; };
        fab.onmouseout = () => { fab.style.transform = 'scale(1)'; fab.style.opacity = '0.6'; };
        fab.onclick = () => { 
            expanded = true; 
            activeTab = null;
            renderUI(); 
        };
        
        panel = document.createElement('div');
        panel.style.cssText = 'display:none; position:absolute; bottom:0; right:0; width:400px; background:#0f172a; border: 1px solid #334155; border-radius:12px; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.5); overflow:hidden; flex-direction:column; color:#f8fafc;';
        
        const header = document.createElement('div');
        header.style.cssText = 'display:flex; justify-content:space-between; align-items:center; padding:12px 16px; background:#1e293b; border-bottom:1px solid #334155; user-select:none;';
        header.innerHTML = `<div style="font-weight:600; display:flex; align-items:center; gap:8px; color:#6366F1;"><span style="font-size:15px;">\u{1F6E1}\uFE0F</span> URL Ultimate Filter V${SCRIPT_VERSION}</div>`;
        panel.appendChild(header);
        
        const tabsRow = document.createElement('div');
        tabsRow.style.cssText = 'display:flex; padding:8px; gap:6px; background:#0f172a; border-bottom:1px solid #334155;';
        
        const createTab = (id, label, color) => {
            const t = document.createElement('div');
            t.id = `ssot-tab-${id}`;
            t.title = `點擊展開/收合 ${label} 列表`;
            t.style.cssText = `flex:1; text-align:center; padding:8px 2px; cursor:pointer; border-radius:6px; transition:all 0.2s; border-bottom:2px solid transparent; user-select:none; background:transparent;`;
            t.innerHTML = `<div style="color:${color}; font-weight:700; font-size:16px; line-height:1.2;" id="ssot-cnt-${id}">0</div><div style="color:#94a3b8; font-size:10px; margin-top:2px; font-weight:600; text-transform:uppercase;">${label}</div>`;
            t.onclick = () => { 
                if (activeTab === id) {
                    expanded = false;
                    activeTab = null;
                } else {
                    activeTab = id;
                }
                renderUI(); 
            };
            return t;
        };
        
        tabsRow.appendChild(createTab('blocked', 'Blocked', '#ef4444'));
        tabsRow.appendChild(createTab('dropped', 'Dropped', '#8b5cf6'));
        tabsRow.appendChild(createTab('cleaned', 'Cleaned', '#10b981'));
        tabsRow.appendChild(createTab('allowed', 'Allowed', '#cbd5e1'));
        panel.appendChild(tabsRow);
        
        listContainer = document.createElement('div');
        listContainer.id = 'ssot-list-container';
        listContainer.style.cssText = 'display:none; max-height:280px; overflow-y:auto; padding:0; background:#020617; overscroll-behavior: contain;';
        
        listContainer.onclick = (e) => e.stopPropagation();
        panel.appendChild(listContainer);
        
        uiContainer.appendChild(fab);
        uiContainer.appendChild(panel);
        (document.body || document.documentElement).appendChild(uiContainer);
        
        renderUI();
    }

    document.addEventListener('click', (e) => {
        if (expanded && uiContainer && !uiContainer.contains(e.target)) {
            expanded = false;
            activeTab = null;
            renderUI();
        }
    });

    function requestUpdate() {
        if (!updatePending) {
            updatePending = true;
            requestAnimationFrame(() => {
                updatePending = false;
                if (expanded) renderUI(); 
            });
        }
    }

    function renderUI() {
        if (!uiContainer) return;
        uiContainer.style.display = shieldVisible ? 'block' : 'none';
        if (!shieldVisible) return;

        if (!expanded) {
            fab.style.display = 'flex';
            panel.style.display = 'none';
            return;
        }

        fab.style.display = 'none';
        panel.style.display = 'flex';

        document.getElementById('ssot-cnt-blocked').innerText = tmStats.countBlocked;
        document.getElementById('ssot-cnt-dropped').innerText = tmStats.countDropped;
        document.getElementById('ssot-cnt-cleaned').innerText = tmStats.countCleaned;
        document.getElementById('ssot-cnt-allowed').innerText = tmStats.countAllowed;

        ['blocked', 'dropped', 'cleaned', 'allowed'].forEach(t => {
            const el = document.getElementById(`ssot-tab-${t}`);
            if (!el) return;
            if (activeTab === t) {
                el.style.backgroundColor = '#1e293b';
                const colors = { blocked:'#ef4444', dropped:'#8b5cf6', cleaned:'#10b981', allowed:'#cbd5e1' };
                el.style.borderBottom = `2px solid ${colors[t]}`;
            } else {
                el.style.backgroundColor = 'transparent';
                el.style.borderBottom = '2px solid transparent';
            }
        });

        if (!activeTab) {
            listContainer.style.display = 'none';
            listContainer.innerHTML = '';
        } else {
            listContainer.style.display = 'block';
            let listHtml = '';
            const itemStyle = 'padding:8px 12px; border-bottom:1px solid #1e293b; font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size:11px; word-break:break-all; line-height:1.4;';
            const badgeStyle = 'padding:2px 6px; border-radius:10px; font-size:10px; font-weight:bold; height:fit-content; white-space:nowrap; margin-left:8px;';
            
            if (activeTab === 'blocked') {
                if (tmStats.blocked.size === 0) listHtml = `<div style="padding:16px; text-align:center; color:#64748b; font-size:12px;">無攔截紀錄</div>`;
                else listHtml = Array.from(tmStats.blocked.entries()).reverse().map(([u, c]) => `<div style="${itemStyle} color:#fca5a5;">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <span>${escapeHtml(u)}</span>
                        ${c > 1 ? `<span style="${badgeStyle} background:#7f1d1d; color:#fecaca;">x${c}</span>` : ''}
                    </div>
                </div>`).join('');
            } else if (activeTab === 'dropped') {
                if (tmStats.dropped.size === 0) listHtml = `<div style="padding:16px; text-align:center; color:#64748b; font-size:12px;">無拋棄紀錄</div>`;
                else listHtml = Array.from(tmStats.dropped.entries()).reverse().map(([u, c]) => `<div style="${itemStyle} color:#c4b5fd;">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <span>${escapeHtml(u)}</span>
                        ${c > 1 ? `<span style="${badgeStyle} background:#4c1d95; color:#ddd6fe;">x${c}</span>` : ''}
                    </div>
                </div>`).join('');
            } else if (activeTab === 'cleaned') {
                if (tmStats.cleaned.size === 0) listHtml = `<div style="padding:16px; text-align:center; color:#64748b; font-size:12px;">無淨化紀錄</div>`;
                else listHtml = Array.from(tmStats.cleaned.entries()).reverse().map(([o, data]) => `<div style="${itemStyle}">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:4px;">
                        <div style="text-decoration:line-through; color:#475569;">${escapeHtml(o)}</div>
                        ${data.count > 1 ? `<span style="${badgeStyle} background:#064e3b; color:#a7f3d0;">x${data.count}</span>` : ''}
                    </div>
                    <div style="color:#6ee7b7;">➔ ${escapeHtml(data.newUrl)}</div>
                </div>`).join('');
            } else if (activeTab === 'allowed') {
                if (tmStats.allowed.size === 0) listHtml = `<div style="padding:16px; text-align:center; color:#64748b; font-size:12px;">無放行紀錄</div>`;
                else listHtml = Array.from(tmStats.allowed.entries()).reverse().map(([u, c]) => `<div style="${itemStyle} color:#94a3b8;">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <span>${escapeHtml(u)}</span>
                        ${c > 1 ? `<span style="${badgeStyle} background:#334155; color:#cbd5e1;">x${c}</span>` : ''}
                    </div>
                </div>`).join('');
            }
            listContainer.innerHTML = listHtml;
        }
    }

    function applyFilter(url) {
        if (!url || typeof url !== 'string' || !/^https?:\/\//i.test(url)) return null;
        return processRequest({ url: url });
    }

    // --- Clipboard Interceptor 模組 ---
    function cleanTextUrls(text) {
        if (!text || typeof text !== 'string') return { text, modified: false };
        const urlRegex = /(https?:\/\/[a-zA-Z0-9\-._~:/?#[\]@!$&'()*+,;=%]+)/gi;
        let modified = false;
        let cleanedText = text.replace(urlRegex, (match) => {
            let url = match;
            let trailing = '';
            while (url.length > 0 && /[.,;?!。，、！？」』】]$/.test(url)) {
                trailing = url.slice(-1) + trailing;
                url = url.slice(0, -1);
            }
            try {
                const absoluteUrl = resolveInputUrl(url);
                const action = applyFilter(absoluteUrl);
                const cleanedUrl = getActionUrl(action);
                if (cleanedUrl && absoluteUrl !== cleanedUrl) {
                    tmStats.recordClean(absoluteUrl, cleanedUrl);
                    if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 📋 Clipboard Cleaned: ${absoluteUrl} -> ${cleanedUrl}`);
                    modified = true;
                    return cleanedUrl + trailing;
                }
            } catch(e) {}
            return match; 
        });
        return { text: cleanedText, modified: modified };
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
        const origWriteText = navigator.clipboard.writeText.bind(navigator.clipboard);
        try {
            navigator.clipboard.writeText = function(text) {
                const result = cleanTextUrls(text);
                return origWriteText(result.text);
            };
        } catch (_) {} // An optional locked clipboard hook must not stop network protection.
    }

    document.addEventListener('copy', (e) => {
        if (e.clipboardData && e.clipboardData.getData('text/plain')) return;
        const selection = document.getSelection();
        if (!selection || selection.isCollapsed) return;
        const selectedText = selection.toString();
        const result = cleanTextUrls(selectedText);
        if (result.modified && e.clipboardData) {
            e.preventDefault();
            e.clipboardData.setData('text/plain', result.text);
        }
    }, true);
    // --- Clipboard Interceptor 模組結束 ---

    // --- Property Setter Hook (動態腳本屬性攔截器) ---
    // Loaders waiting on onload/onerror must settle even though the assignment is suppressed.
    // A dropped script mimics an empty 204 load; an empty image body still fails to decode.
    // A later src change supersedes the queued event, so fallbacks are not misreported.
    // Property assignments and setAttribute('src') advance a private generation synchronously
    // (WeakMap: works on frozen elements and never touches page-visible state); the attribute
    // snapshot also catches other attribute paths, which a blocked assignment never changes.
    const srcGenerations = new WeakMap();
    function bumpSrcGeneration(element) {
        try { srcGenerations.set(element, (srcGenerations.get(element) || 0) + 1); } catch (_) {}
    }
    function readSrcAttribute(element) {
        try { return element.getAttribute('src'); } catch (_) { return null; }
    }
    function signalBlockedLoad(element, isDrop) {
        if (element.tagName === 'IFRAME') return;
        const type = isDrop && element.tagName === 'SCRIPT' ? 'load' : 'error';
        const generation = srcGenerations.get(element);
        const attribute = readSrcAttribute(element);
        setTimeout(() => {
            if (srcGenerations.get(element) !== generation || readSrcAttribute(element) !== attribute) return;
            try { element.dispatchEvent(new Event(type)); } catch (_) {}
        }, 0);
    }

    function hookProperty(elementClass, propertyName) {
        const origDesc = Object.getOwnPropertyDescriptor(elementClass.prototype, propertyName);
        if (origDesc && origDesc.set && origDesc.configurable) {
            Object.defineProperty(elementClass.prototype, propertyName, {
                set: function(val) {
                    if (val && typeof val === 'string') {
                        try {
                            const absoluteUrl = resolveInputUrl(val);
                            const action = applyFilter(absoluteUrl);
                            if (action && action.response) {
                                if (action.response.status === 403) {
                                    tmStats.recordBlock(absoluteUrl);
                                    if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 🚫 Property Hook Blocked: ${absoluteUrl}`);
                                    bumpSrcGeneration(this);
                                    signalBlockedLoad(this, false);
                                    return; // 物理阻斷賦值，瀏覽器完全不發送請求
                                } else if (action.response.status === 204) {
                                    tmStats.recordDrop(absoluteUrl);
                                    if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 👻 Property Hook Dropped: ${absoluteUrl}`);
                                    bumpSrcGeneration(this);
                                    signalBlockedLoad(this, true);
                                    return; // 物理阻斷賦值，瀏覽器完全不發送請求
                                }
                            }
                            const cleanedUrl = getActionUrl(action);
                            if (cleanedUrl && absoluteUrl !== cleanedUrl) {
                                tmStats.recordClean(absoluteUrl, cleanedUrl);
                                val = cleanedUrl;
                            }
                        } catch(e) {}
                    }
                    // Only a write the browser accepted (e.g. not rejected by Trusted Types) supersedes a queued event.
                    const result = origDesc.set.call(this, val);
                    bumpSrcGeneration(this);
                    return result;
                },
                get: origDesc.get,
                configurable: origDesc.configurable,
                enumerable: origDesc.enumerable
            });
        }
    }
    // 攔截三大核心注入點，解決 MutationObserver 的時間差盲區
    hookProperty(HTMLScriptElement, 'src');
    hookProperty(HTMLImageElement, 'src');
    hookProperty(HTMLIFrameElement, 'src');
    // setAttribute/setAttributeNS('src', ...) bypass the property setter; even a write of the same value
    // supersedes a queued synthetic event. Synchronous, unlike MutationObserver records that may predate
    // it, and only after the native write succeeds.
    function hookSrcAttributeWriter(methodName, isSrcWrite) {
        if (typeof Element === 'undefined' || typeof Element.prototype[methodName] !== 'function') return;
        const original = Element.prototype[methodName];
        try {
            Element.prototype[methodName] = function() {
                const result = original.apply(this, arguments);
                if (isSrcWrite(arguments)) bumpSrcGeneration(this);
                return result;
            };
        } catch (_) {} // Locked prototype: the attribute snapshot still covers value changes.
    }
    hookSrcAttributeWriter('setAttribute', args => String(args[0]).toLowerCase() === 'src');
    // setAttributeNS keeps the qualified name's case, so 'SRC' is a different attribute than src.
    hookSrcAttributeWriter('setAttributeNS', args =>
        (args[0] === null || args[0] === undefined || args[0] === '') && String(args[1]) === 'src');
    // --- Property Setter Hook 結束 ---

    let _pendingDrops = 0;
    const MAX_PENDING_DROPS = 64; 
    const origFetch = window.fetch;
    // Mocked responses must honour AbortSignal like a native fetch.
    function getFetchSignal(args) {
        try {
            if (args[1] && args[1].signal) return args[1].signal;
            if (isRequestInput(args[0]) && args[0].signal) return args[0].signal;
        } catch (_) {}
        return null;
    }
    function abortReason(signal) {
        return signal.reason !== undefined ? signal.reason : new DOMException('The operation was aborted.', 'AbortError');
    }
    window.fetch = async function(...args) {
        let url = '';
        try { url = resolveInputUrl(args[0]); } catch (_) {}
        if (url) {
            const action = applyFilter(url);
            if (action) {
                if (action.response) {
                    if (action.response.status === 403) {
                        tmStats.recordBlock(url);
                        if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 🚫 Blocked: ${url}`);
                        const signal = getFetchSignal(args);
                        if (signal && signal.aborted) return Promise.reject(abortReason(signal));
                        return Promise.reject(new Error("Blocked by URL Ultimate Filter SSOT"));
                    } else if (action.response.status === 204) {
                        tmStats.recordDrop(url);
                        if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 👻 Dropped (Delayed Mock): ${url}`);
                        const signal = getFetchSignal(args);
                        if (signal && signal.aborted) return Promise.reject(abortReason(signal));
                        const mock204 = () => new Response(null, { status: 204, statusText: 'No Content' });
                        if (_pendingDrops >= MAX_PENDING_DROPS) return Promise.resolve(mock204());
                        const delay = Math.floor(Math.random() * 100) + 50;
                        _pendingDrops++;
                        return new Promise((resolve, reject) => {
                            const onAbort = () => {
                                clearTimeout(timer);
                                _pendingDrops--;
                                reject(abortReason(signal));
                            };
                            const timer = setTimeout(() => {
                                if (signal) signal.removeEventListener('abort', onAbort);
                                _pendingDrops--;
                                resolve(mock204());
                            }, delay);
                            if (signal) signal.addEventListener('abort', onAbort, { once: true });
                        });
                    } else if (action.response.status === 302 && action.response.headers && action.response.headers.Location) {
                        const cleanedUrl = action.response.headers.Location;
                        tmStats.recordClean(url, cleanedUrl);
                        if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] ✏️ Fetch Cleaned (302): ${url} -> ${cleanedUrl}`);
                        if (isRequestInput(args[0])) args[0] = new Request(cleanedUrl, args[0]);
                        else args[0] = cleanedUrl;
                    }
                } else if (action.url) {
                    tmStats.recordClean(url, action.url);
                    if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] ✏️ Rewrote: ${url} -> ${action.url}`);
                    if (isRequestInput(args[0])) args[0] = new Request(action.url, args[0]);
                    else args[0] = action.url;
                } else {
                    tmStats.recordAllow(url);
                }
            } else {
                tmStats.recordAllow(url);
            }
        }
        return origFetch.apply(this, args);
    };

    const origOpen = XMLHttpRequest.prototype.open;
    const xhrMockProperties = ['readyState', 'status', 'statusText', 'response', 'responseText',
        'responseURL', 'getAllResponseHeaders', 'getResponseHeader'];
    XMLHttpRequest.prototype.open = function(method, url, ...rest) {
        if (this._ssotMocked) {
            for (const key of xhrMockProperties) delete this[key];
            this._ssotMocked = false;
        }
        this._ssotGeneration = (this._ssotGeneration || 0) + 1;
        this._ssotAsync = rest[0] !== false;
        this._ssotAction = null;
        this._ssotUrl = '';
        if (url) {
            try {
                let absoluteUrl = resolveInputUrl(url);
                this._ssotUrl = absoluteUrl;
                const action = applyFilter(absoluteUrl);
                if (action) {
                    if (action.response) {
                        if (action.response.status === 403) {
                            tmStats.recordBlock(absoluteUrl);
                            this._ssotAction = 403;
                        } else if (action.response.status === 204) {
                            tmStats.recordDrop(absoluteUrl);
                            this._ssotAction = 204;
                        } else if (action.response.status === 302 && action.response.headers && action.response.headers.Location) {
                            const cleanedUrl = action.response.headers.Location;
                            tmStats.recordClean(absoluteUrl, cleanedUrl);
                            url = cleanedUrl;
                        }
                    } else if (action.url) {
                        tmStats.recordClean(absoluteUrl, action.url);
                        url = action.url;
                    } else {
                        tmStats.recordAllow(absoluteUrl);
                    }
                } else {
                    tmStats.recordAllow(absoluteUrl);
                }
            } catch(e){}
        }
        return origOpen.call(this, method, url, ...rest);
    };

    const origSend = XMLHttpRequest.prototype.send;
    const origAbort = XMLHttpRequest.prototype.abort;
    XMLHttpRequest.prototype.abort = function(...args) {
        const abortPendingMock = this._ssotMocked && this._ssotPending ? this._ssotAbortMock : null;
        this._ssotGeneration = (this._ssotGeneration || 0) + 1;
        this._ssotPending = false;
        // Keep _ssotAction: the native request is still opened with the filtered URL,
        // so a later send() on this instance must stay blocked/dropped instead of leaking.
        // Mock properties stay until open(), so send() after abort() throws like native UNSENT.
        const result = origAbort.apply(this, args);
        if (abortPendingMock) abortPendingMock();
        else if (this._ssotMocked) this._ssotResetMock();
        return result;
    };
    XMLHttpRequest.prototype.send = function(...args) {
        if (this._ssotAction === 403 || this._ssotAction === 204) {
            if (this._ssotMocked) throw new DOMException('Request already sent', 'InvalidStateError');
            const isDrop = this._ssotAction === 204;
            const mockUrl = this._ssotUrl;
            let completed = false;
            let mockState = 1;
            let responseObject = null;
            const descriptors = {
                readyState: { get: () => mockState },
                status: { get: () => completed && isDrop ? 204 : 0 },
                statusText: { get: () => completed && isDrop ? 'No Content' : '' },
                response: { get: () => {
                    const type = this.responseType || 'text';
                    if (type === 'text') return '';
                    if (!completed || !isDrop || type === 'json' || type === 'document') return null;
                    if (responseObject === null) {
                        if (type === 'arraybuffer') responseObject = new ArrayBuffer(0);
                        else if (type === 'blob') responseObject = new Blob([]);
                    }
                    return responseObject;
                } },
                responseText: { get: () => {
                    if (this.responseType && this.responseType !== 'text') throw new DOMException('Invalid responseType', 'InvalidStateError');
                    return '';
                } },
                responseURL: { get: () => completed && isDrop ? mockUrl : '' },
                getAllResponseHeaders: { value: () => completed && isDrop ? 'content-length: 0\r\n' : '' },
                getResponseHeader: { value: (name) => null }
            };
            for (const descriptor of Object.values(descriptors)) descriptor.configurable = true;
            Object.defineProperties(this, descriptors);
            this._ssotMocked = true;
            this._ssotResetMock = () => { completed = false; mockState = 0; };
            // A blocked synchronous request behaves like a native network error.
            if (!isDrop && !this._ssotAsync) {
                mockState = 4;
                this._ssotPending = false;
                throw new DOMException('Blocked by URL Ultimate Filter SSOT', 'NetworkError');
            }
            this._ssotPending = true;
            // Spec abort sequence for a pending mock: DONE + events, then UNSENT.
            this._ssotAbortMock = () => {
                mockState = 4;
                this.dispatchEvent(new Event('readystatechange'));
                this.dispatchEvent(new Event('abort'));
                this.dispatchEvent(new Event('loadend'));
                mockState = 0;
            };
            const generation = this._ssotGeneration;
            const fireXhrEvents = () => {
                if (generation !== this._ssotGeneration) return;
                completed = true;
                mockState = 4;
                this._ssotPending = false;
                this.dispatchEvent(new Event('readystatechange'));
                this.dispatchEvent(new Event(isDrop ? 'load' : 'error'));
                this.dispatchEvent(new Event('loadend'));
            };
            // Like a native network error, a blocked async request completes after send() returns.
            if (!isDrop) { setTimeout(fireXhrEvents, 0); return; }
            if (!this._ssotAsync || _pendingDrops >= MAX_PENDING_DROPS) { fireXhrEvents(); return; }
            const delay = Math.floor(Math.random() * 100) + 50;
            _pendingDrops++;
            setTimeout(() => {
                _pendingDrops--;
                fireXhrEvents();
            }, delay);
            return;
        }
        return origSend.apply(this, args);
    };

    if (navigator.sendBeacon) {
        const origSendBeacon = navigator.sendBeacon.bind(navigator);
        const beaconInterceptor = function(url, data) {
            if (url) {
                try {
                    let absoluteUrl = resolveInputUrl(url);
                    const action = applyFilter(absoluteUrl);
                    if (action && action.response) {
                        if (action.response.status === 403) {
                            tmStats.recordBlock(absoluteUrl);
                            if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 🚫 Beacon Blocked: ${absoluteUrl}`);
                            return false;
                        } else if (action.response.status === 204) {
                            tmStats.recordDrop(absoluteUrl);
                            if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 👻 Beacon Dropped (Fake Success): ${absoluteUrl}`);
                            return true;
                        }
                    }
                    const cleanedUrl = getActionUrl(action);
                    if (cleanedUrl && cleanedUrl !== absoluteUrl) {
                        tmStats.recordClean(absoluteUrl, cleanedUrl);
                        url = cleanedUrl;
                    }
                } catch(e){}
            }
            return origSendBeacon(url, data);
        };

        const desc = Object.getOwnPropertyDescriptor(navigator, 'sendBeacon');
        const isLocked = desc && (desc.configurable === false || desc.writable === false);

        if (!isLocked) {
            try {
                navigator.sendBeacon = beaconInterceptor;
            } catch(e) {}
        }

        if (navigator.sendBeacon !== beaconInterceptor && typeof Proxy !== 'undefined') {
            try {
                const originalNavigator = navigator;
                // A locked own property cannot be replaced by a Proxy get trap on that same target.
                const navProxy = new Proxy(Object.create(Object.getPrototypeOf(originalNavigator)), {
                    get(target, prop) {
                        if (prop === 'sendBeacon') return beaconInterceptor;
                        const val = Reflect.get(originalNavigator, prop, originalNavigator);
                        return typeof val === 'function' ? val.bind(originalNavigator) : val;
                    }
                });
                Object.defineProperty(window, 'navigator', {
                    get: () => navProxy,
                    configurable: true
                });
                if (CONFIG.DEBUG_MODE) console.log('[SSOT-TM] ⚔️ sendBeacon Anti-Tampering: Proxy Defusion Active');
            } catch(e) {
                if (CONFIG.DEBUG_MODE) console.log('[SSOT-TM] ⚠️ sendBeacon Anti-Tampering: Proxy fallback failed, beacon may leak');
            }
        }
    }
    
    const patchedIframeWindows = new WeakMap();
    function patchIframeBeacon(iframe) {
        try {
            const iframeWin = iframe.contentWindow;
            if (!iframeWin || !iframeWin.navigator) return;
            const iframeDocument = iframeWin.document;
            if (patchedIframeWindows.get(iframeWin) === iframeDocument) return;
            patchedIframeWindows.set(iframeWin, iframeDocument);
            const iframeBase = () => iframeWin.document.baseURI || iframeWin.location.href;
            if (iframeWin.navigator.sendBeacon) {
                const iframeOrigBeacon = iframeWin.navigator.sendBeacon.bind(iframeWin.navigator);
                try {
                    iframeWin.navigator.sendBeacon = function(url, data) {
                        if (url) {
                            try {
                                let absoluteUrl = resolveInputUrl(url, iframeBase());
                                const action = applyFilter(absoluteUrl);
                                if (action && action.response) {
                                    if (action.response.status === 403) {
                                        tmStats.recordBlock(absoluteUrl);
                                        if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 🚫 iframe Beacon Blocked: ${absoluteUrl}`);
                                        return false;
                                    } else if (action.response.status === 204) {
                                        tmStats.recordDrop(absoluteUrl);
                                        if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 👻 iframe Beacon Dropped: ${absoluteUrl}`);
                                        return true;
                                    }
                                }
                                const cleanedUrl = getActionUrl(action);
                                if (cleanedUrl && cleanedUrl !== absoluteUrl) {
                                    tmStats.recordClean(absoluteUrl, cleanedUrl);
                                    url = cleanedUrl;
                                }
                            } catch(e){}
                        }
                        return iframeOrigBeacon(url, data);
                    };
                } catch (_) {} // Keep the fetch hook available when this optional property is locked.
            }
            if (iframeWin.fetch) {
                const iframeOrigFetch = iframeWin.fetch;
                iframeWin.fetch = function(...args) {
                    let url = '';
                    try { url = resolveInputUrl(args[0], iframeBase()); } catch (_) {}
                    if (url) {
                        const action = applyFilter(url);
                        if (action && action.response) {
                            if (action.response.status === 403) {
                                tmStats.recordBlock(url);
                                return Promise.reject(new Error("Blocked by SSOT iframe sandbox"));
                            } else if (action.response.status === 204) {
                                tmStats.recordDrop(url);
                                return Promise.resolve(new Response(null, { status: 204, statusText: 'No Content' }));
                            }
                        }
                        const cleanedUrl = getActionUrl(action);
                        if (cleanedUrl && cleanedUrl !== url) {
                            tmStats.recordClean(url, cleanedUrl);
                            if (isRequestInput(args[0])) args[0] = new iframeWin.Request(cleanedUrl, args[0]);
                            else args[0] = cleanedUrl;
                        }
                    }
                    return iframeOrigFetch.apply(this, args);
                };
            }
        } catch(e) {}
    }

    const watchedIframes = new WeakSet();
    function watchIframe(iframe) {
        if (watchedIframes.has(iframe)) return;
        watchedIframes.add(iframe);
        iframe.addEventListener('load', () => patchIframeBeacon(iframe));
    }

    const origCreateElement = document.createElement.bind(document);
    document.createElement = function(tagName, options) {
        const el = origCreateElement(tagName, options);
        if (tagName && tagName.toLowerCase() === 'iframe') {
            watchIframe(el);
        }
        return el;
    };
    try {
        const existingIframes = document.querySelectorAll('iframe');
        for (const iframe of existingIframes) {
            watchIframe(iframe);
            patchIframeBeacon(iframe);
        }
    } catch(e) {}

    document.addEventListener('click', (e) => {
        const target = e.target && typeof e.target.closest === 'function' ? e.target.closest('a[ping]') : null;
        if (target) {
            target.removeAttribute('ping');
            if (CONFIG.DEBUG_MODE) console.log(`[SSOT-TM] 🔪 Ping Attribute Defused on click`);
        }
    }, true);

    function defuseAllPingAttributes(root) {
        try {
            const anchors = (root || document).querySelectorAll('a[ping]');
            for (const a of anchors) {
                a.removeAttribute('ping');
            }
        } catch(e) {}
    }

    const CSS_BG_URL_RE = /url\s*\(\s*['"]?(https?:\/\/[^'")\s]+)['"]?\s*\)/gi;
    function defuseCssBgTrackers(node) {
        try {
            if (!node || !node.style || !node.style.backgroundImage) return;
            const bgVal = node.style.backgroundImage;
            const cleanedBg = bgVal.replace(CSS_BG_URL_RE, (match, url) => {
                const action = applyFilter(url);
                if (action && action.response && (action.response.status === 403 || action.response.status === 204)) {
                    if (action.response.status === 403) tmStats.recordBlock(url);
                    else tmStats.recordDrop(url);
                    return 'none';
                }
                const cleanedUrl = getActionUrl(action);
                if (cleanedUrl && cleanedUrl !== url) {
                    tmStats.recordClean(url, cleanedUrl);
                    return 'url(' + JSON.stringify(cleanedUrl) + ')';
                }
                return match;
            });
            if (cleanedBg !== bgVal) node.style.backgroundImage = cleanedBg;
        } catch(e) {}
    }

    const observer = new MutationObserver((mutations) => {
        for (const mutation of mutations) {
            const isAttributes = mutation.type === 'attributes';
            const roots = isAttributes ? [mutation.target] : Array.from(mutation.addedNodes);
            for (const root of roots) {
                const nodes = [root];
                if (!isAttributes && root.querySelectorAll) nodes.push(...root.querySelectorAll('script[src], img[src], iframe[src]'));
                for (const node of nodes) {
                    if (node.nodeType !== 1) continue;

                    if (node.tagName === 'A' && node.hasAttribute('ping')) {
                        node.removeAttribute('ping');
                    } else if (!isAttributes && node.querySelectorAll) {
                        defuseAllPingAttributes(node);
                    }

                    defuseCssBgTrackers(node);
                    if (!isAttributes && node.querySelectorAll) {
                        try {
                            const styled = node.querySelectorAll('[style*="background"]');
                            for (const el of styled) defuseCssBgTrackers(el);
                        } catch(e) {}
                    }

                    if (node.tagName === 'IFRAME') {
                        watchIframe(node);
                        patchIframeBeacon(node);
                    }
                
                    // 保留 MutationObserver 作為安全網 (針對不支援 property hook 的邊界情況)
                    if (node.tagName === 'SCRIPT' || node.tagName === 'IMG' || node.tagName === 'IFRAME') {
                        if (node.src) {
                            try {
                                const action = applyFilter(node.src);
                                if (action && action.response) {
                                    if (action.response.status === 403) {
                                        tmStats.recordBlock(node.src);
                                        node.remove();
                                    } else if (action.response.status === 204) {
                                        tmStats.recordDrop(node.src);
                                        node.remove();
                                    }
                                }
                                const cleanedUrl = getActionUrl(action);
                                if (cleanedUrl && node.src !== cleanedUrl) {
                                    tmStats.recordClean(node.src, cleanedUrl);
                                    node.src = cleanedUrl;
                                } else if (!action) {
                                    tmStats.recordAllow(node.src);
                                }
                            } catch(e){}
                        }
                    }
                }
            }
        }
    });
    
    function startObserver() {
        defuseAllPingAttributes(document);
        observer.observe(document, { childList: true, subtree: true, attributes: true, attributeFilter: ['ping', 'style', 'src'] });
    }
    startObserver();
    function safeInitUI() {
        try { initUI(); } catch (e) { console.warn('[SSOT-TM] UI init failed; filtering remains active.', e); }
    }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            startObserver();
            safeInitUI();
        });
    } else {
        safeInitUI();
    }
})();
"""
    return header + js + interceptor_logic


# ==========================================
#  3. TEST SUITE & HTML REPORTS
# ==========================================

RES_ALLOW = "ALLOW (Null)"
RES_CLEAN_302 = "CLEAN (302)"
RES_REWRITE = "REWRITE (URL)"
RES_DROP_204 = "DROP (204)"
RES_BLOCK_403 = "BLOCK (403)"

@dataclass(frozen=True)
class TestCase:
    category: str
    url: str
    expected: str
    expected_feature: Optional[str] = None
    is_e2e: bool = False
    e2e_target_url: Optional[str] = None
    expected_url: Optional[str] = None

@dataclass
class TestOutcome:
    case: TestCase
    actual: str
    details: str
    is_pass: bool

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Regression Report - {version_name}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {{ --primary: #4F46E5; --success: #10B981; --danger: #EF4444; --warning: #F59E0B; --surface: #FFFFFF; --bg: #F3F4F6; --text-main: #111827; --text-sub: #6B7280; --border: #E5E7EB; }}
        * {{ box-sizing: border-box; outline: none; }}
        body {{ font-family: 'Inter', sans-serif; background-color: var(--bg); color: var(--text-main); margin: 0; padding: 0; }}
        .app-container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
        .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; background: var(--surface); padding: 20px 24px; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        .header h1 {{ margin: 0; font-size: 24px; font-weight: 700; color: var(--text-main); }}
        .header .meta {{ font-size: 14px; color: var(--text-sub); display: flex; gap: 16px; align-items: center; }}
        .badge-status {{ padding: 6px 12px; border-radius: 99px; font-weight: 600; font-size: 13px; letter-spacing: 0.5px; }}
        .status-pass {{ background: #D1FAE5; color: #065F46; }}
        .status-fail {{ background: #FEE2E2; color: #991B1B; }}
        .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-bottom: 24px; }}
        .card {{ background: var(--surface); border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border: 1px solid var(--border); transition: transform 0.2s; }}
        .card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 6px rgba(0,0,0,0.05); }}
        .kpi-label {{ font-size: 14px; color: var(--text-sub); font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; }}
        .kpi-value {{ font-size: 32px; font-weight: 700; margin-top: 8px; color: var(--text-main); }}
        .kpi-icon {{ float: right; font-size: 24px; opacity: 0.2; }}
        .text-success {{ color: var(--success); }}
        .text-danger {{ color: var(--danger); }}
        .text-warning {{ color: var(--warning); }}
        
        .charts-container {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); gap: 20px; margin-bottom: 24px; }}
        .chart-wrapper {{ position: relative; height: 300px; width: 100%; min-width: 0; overflow: hidden; }}
        @media (max-width: 1024px) {{ .charts-container {{ grid-template-columns: minmax(0, 1fr); }} }}
        
        .section-title {{ font-size: 18px; font-weight: 600; margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }}
        .section-title i {{ color: var(--primary); }}
        .table-container {{ background: var(--surface); border-radius: 12px; border: 1px solid var(--border); overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        table {{ width: 100%; border-collapse: collapse; }}
        th {{ background: #F9FAFB; padding: 12px 24px; text-align: left; font-size: 12px; font-weight: 600; text-transform: uppercase; color: var(--text-sub); border-bottom: 1px solid var(--border); user-select: none; }}
        td {{ padding: 16px 24px; border-bottom: 1px solid var(--border); font-size: 14px; color: var(--text-main); vertical-align: top; }}
        tr:last-child td {{ border-bottom: none; }}
        tr:hover td {{ background: #F9FAFB; }}
        .url-cell {{ font-family: 'JetBrains Mono', monospace; font-size: 13px; color: var(--primary); word-break: break-all; max-width: 450px; }}
        .url-cell a {{ color: inherit; text-decoration: none; }}
        .url-cell a:hover {{ text-decoration: underline; }}
        .badge {{ padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: 600; display: inline-block; }}
        .bg-pass {{ background: #ECFDF5; color: #047857; }}
        .bg-fail {{ background: #FEF2F2; color: #B91C1C; }}
        .category-tag {{ background: #EEF2FF; color: #4338CA; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 500; white-space: nowrap; }}
        .toolbar {{ padding: 16px 24px; border-bottom: 1px solid var(--border); display: flex; gap: 16px; flex-wrap: wrap; background: #fff; }}
        .search-box {{ flex: 1; position: relative; min-width: 200px; }}
        .search-box i {{ position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: var(--text-sub); }}
        .search-box input {{ width: 100%; padding: 10px 10px 10px 40px; border: 1px solid var(--border); border-radius: 8px; font-size: 14px; transition: all 0.2s; }}
        .search-box input:focus {{ border-color: var(--primary); box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1); }}
        .filter-select {{ padding: 10px 16px; border: 1px solid var(--border); border-radius: 8px; font-size: 14px; color: var(--text-main); background: #fff; cursor: pointer; }}
        .filter-select:hover {{ border-color: #D1D5DB; }}
        .footer {{ text-align: center; margin-top: 40px; color: var(--text-sub); font-size: 13px; }}
    </style>
</head>
<body>
    <div class="app-container">
        <header class="header">
            <div>
                <h1>Regression Report <span style="color:var(--primary); font-size: 0.8em;">({version_name})</span></h1>
                <div class="meta">
                    <span><i class="far fa-clock"></i> {gen_time}</span>
                    <span><i class="fas fa-bolt"></i> SSOT Dynamic Matrix (Dual-Target)</span>
                    <span style="color: var(--primary); font-weight: 600;"><i class="fas fa-vial"></i> 總共測試了 {total} 個 CASES</span>
                </div>
            </div>
            <div class="badge-status {overall_status_class}">{overall_status_text}</div>
        </header>
        <div class="kpi-grid">
            <div class="card"><i class="fas fa-list kpi-icon"></i><div class="kpi-label">Total Cases</div><div class="kpi-value">{total}</div></div>
            <div class="card"><i class="fas fa-percentage kpi-icon"></i><div class="kpi-label">Pass Rate</div><div class="kpi-value {rate_color_class}">{rate}%</div></div>
            <div class="card"><i class="fas fa-check-circle kpi-icon text-success"></i><div class="kpi-label">Passed</div><div class="kpi-value text-success">{passed}</div></div>
            <div class="card"><i class="fas fa-times-circle kpi-icon text-danger"></i><div class="kpi-label">Failed</div><div class="kpi-value text-danger">{failed}</div></div>
        </div>
        
        <div class="charts-container">
            <div class="card"><div class="section-title"><i class="fas fa-chart-pie"></i> Result Distribution</div><div class="chart-wrapper"><canvas id="pieChart"></canvas></div></div>
            <div class="card"><div class="section-title"><i class="fas fa-chart-bar"></i> Category Breakdown</div><div class="chart-wrapper"><canvas id="barChart"></canvas></div></div>
        </div>

        <div class="card" style="padding: 0; overflow: hidden;">
            <div class="toolbar">
                <div class="section-title" style="margin: 0; margin-right: 20px;"><i class="fas fa-table"></i> Detailed Logs</div>
                <div class="search-box"><i class="fas fa-search"></i><input type="text" id="searchInput" placeholder="Search..." onkeyup="filterTable()"></div>
                <select id="categoryFilter" class="filter-select" onchange="filterTable()"><option value="all">All Categories</option>{category_options}</select>
                <select id="statusFilter" class="filter-select" onchange="filterTable()"><option value="all">All Status</option><option value="PASS">Passed</option><option value="FAIL">Failed</option></select>
            </div>
            <div style="overflow-x: auto;">
                <table id="logTable">
                    <thead><tr><th width="12%">Category</th><th width="45%">URL / Test Case</th><th width="8%">Result</th><th width="10%">Expected</th><th width="10%">Actual</th><th width="15%">Details</th></tr></thead>
                    <tbody>{table_rows}</tbody>
                </table>
            </div>
            <div id="noResults" style="text-align: center; padding: 40px; color: var(--text-sub); display: none;">No matching records found.</div>
        </div>
        <div class="footer">Generated by SSOT Compiler • {version_name}</div>
    </div>
    
    <script>
        const chartData = {json_chart_data};
        const initialStatusFilter = "{initial_status_filter}";
        
        window.addEventListener('load', function() {{
            if (initialStatusFilter !== 'all') {{
                const statusSelect = document.getElementById('statusFilter');
                if (statusSelect) {{ statusSelect.value = initialStatusFilter; filterTable(); }}
            }}
            
            new Chart(document.getElementById('pieChart').getContext('2d'), {{ 
                type: 'doughnut', 
                data: {{ 
                    labels: ['Passed', 'Failed'], 
                    datasets: [{{ data: [chartData.passed, chartData.failed], backgroundColor: ['#10B981', '#EF4444'], borderWidth: 0 }}] 
                }}, 
                options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: 'bottom' }} }}, cutout: '70%' }} 
            }});
            
            new Chart(document.getElementById('barChart').getContext('2d'), {{ 
                type: 'bar', 
                data: {{ 
                    labels: chartData.categories, 
                    datasets: [
                        {{ label: 'Passed', data: chartData.cat_passed, backgroundColor: '#10B981', borderRadius: 4 }}, 
                        {{ label: 'Failed', data: chartData.cat_failed, backgroundColor: '#EF4444', borderRadius: 4 }}
                    ] 
                }}, 
                options: {{ 
                    responsive: true, maintainAspectRatio: false, indexAxis: 'y', 
                    scales: {{ x: {{ stacked: true, grid: {{ display: false }} }}, y: {{ stacked: true, grid: {{ borderDash: [2, 2] }} }} }}, 
                    plugins: {{ legend: {{ position: 'bottom' }} }} 
                }} 
            }});
        }});
        
        function filterTable() {{
            const searchInput = document.getElementById('searchInput').value.toLowerCase();
            const catFilter = document.getElementById('categoryFilter').value;
            const statusFilter = document.getElementById('statusFilter').value;
            const rows = document.getElementById('logTable').getElementsByTagName('tr');
            let visibleCount = 0;
            for (let i = 1; i < rows.length; i++) {{
                const row = rows[i];
                const category = row.getAttribute('data-category');
                const status = row.getAttribute('data-status');
                const text = row.innerText.toLowerCase();
                if (text.includes(searchInput) && (catFilter === 'all' || category === catFilter) && (statusFilter === 'all' || status === statusFilter)) {{ 
                    row.style.display = ''; visibleCount++; 
                }} else {{ 
                    row.style.display = 'none'; 
                }}
            }}
            document.getElementById('noResults').style.display = visibleCount === 0 ? 'block' : 'none';
        }}
    </script>
</body>
</html>
"""

# Bulk smoke-test helpers only: wildcard whitelist and literal keyword precedence.
# They do NOT model exact allowlists, OAuth/absolute bypass, path exemptions,
# static/explicit-allow flags, or raw regexes. Never use as the decision-chain oracle.
# Every behavior change also needs independent, explicitly expected golden cases.
def is_domain_whitelisted(domain: str) -> bool:
    for pd in RULES_DB["PRIORITY_BLOCK_DOMAINS"]:
        if domain == pd or domain.endswith('.' + pd):
            return False
            
    all_wildcards = RULES_DB["HARD_WHITELIST"]["WILDCARDS"] + RULES_DB["SOFT_WHITELIST"]["WILDCARDS"]
    for wl in all_wildcards:
        if domain == wl or domain.endswith('.' + wl):
            return True
    return False

_ALL_BLOCK_KEYWORDS = [
    k.lower() for k in (
        RULES_DB["HIGH_CONFIDENCE"]
        + RULES_DB["CRITICAL_PATH_GENERIC"]
        + RULES_DB["CRITICAL_PATH_SCRIPT_ROOTS"]
        + RULES_DB["PATH_BLOCK"]
    )
]

def is_path_keyword_blocked(path: str) -> bool:
    path_lower = path.lower()
    for k in _ALL_BLOCK_KEYWORDS:
        if k in path_lower:
            return True
    return False

def generate_full_coverage_cases() -> List[TestCase]:
    cases: List[TestCase] = []
    print(f"[TEST GENERATOR] Auto-expanding Python RULES_DB to Matrix Test Suite...")

    dynamic_soft_wl = RULES_DB["SOFT_WHITELIST"]["WILDCARDS"][0] if RULES_DB["SOFT_WHITELIST"]["WILDCARDS"] else "youtube.com"
    dynamic_hard_wl = RULES_DB["HARD_WHITELIST"]["WILDCARDS"][0] if RULES_DB["HARD_WHITELIST"]["WILDCARDS"] else "apple.com"
    exempt_domain_exact = RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["EXACT"][0] if RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["EXACT"] else "shopback.com.tw"

    for d in RULES_DB["PRIORITY_BLOCK_DOMAINS"]:
        cases.append(TestCase("Auto: Priority", f"https://{d}/api", RES_BLOCK_403, "Blocked by L2"))
    
    _map_drop_domains = {d for d, paths in RULES_DB["CRITICAL_PATH_MAP"].items() if any(p == 'DROP:/' for p in paths)}

    for d in RULES_DB["BLOCK_DOMAINS"]:
        has_map_drop = d in _map_drop_domains
        expected = RES_ALLOW if is_domain_whitelisted(d) else (RES_DROP_204 if has_map_drop else RES_BLOCK_403)
        cases.append(TestCase("Auto: Domain Block", f"https://{d}/test", expected, "Blocked by Domain" + (" (MAP DROP)" if has_map_drop else "")))
    for d in RULES_DB["BLOCK_DOMAINS_WILDCARDS"]:
        has_map_drop = d in _map_drop_domains
        expected_exact = RES_ALLOW if is_domain_whitelisted(d) else (RES_DROP_204 if has_map_drop else RES_BLOCK_403)
        cases.append(TestCase("Auto: Domain Block WC (Exact)", f"https://{d}/test", expected_exact, "Blocked by Wildcard Domain" + (" (MAP DROP)" if has_map_drop else "")))
        sub = f"sub.{d}"
        expected_sub = RES_ALLOW if is_domain_whitelisted(sub) else (RES_DROP_204 if has_map_drop else RES_BLOCK_403)
        cases.append(TestCase("Auto: Domain Block WC (Sub)", f"https://{sub}/test", expected_sub, "Blocked by Wildcard Subdomain" + (" (MAP DROP)" if has_map_drop else "")))

    for d in RULES_DB["REDIRECTOR_HOSTS"]:
        cases.append(TestCase("Auto: Redirector", f"https://{d}/target", RES_BLOCK_403, "Blocked Redirector"))

    for d in RULES_DB["REDIRECT_EXTRACT_HOSTS"]:
        cases.append(TestCase("Auto: Redirect Extract (Target)", f"https://{d}/https%3A%2F%2Fwww.example.com%2Fpage", RES_CLEAN_302, "Redirect Extract: decoded target URL → 302"))
        cases.append(TestCase("Auto: Redirect Extract (Asset Block)", f"https://{d}/style.css", RES_BLOCK_403, "Redirect Extract: non-URL asset blocked → 403"))
        cases.append(TestCase("Auto: Redirect Extract (Query Param)", f"https://{d}/?id=725X1342&url=https%3A%2F%2Fwww.example.com%2Fpage&xs=1", RES_CLEAN_302, "Redirect Extract: ?url= query param → 302"))

    _cpm_keys = set(RULES_DB["CRITICAL_PATH_MAP"].keys())
    for hostname, paths in RULES_DB["CRITICAL_PATH_MAP"].items():
        # Determine if any parent domain is also in MAP (subdomain would inherit parent, not this entry)
        _hostname_parts = hostname.split('.')
        _parent_in_map = any(
            '.'.join(_hostname_parts[i:]) in _cpm_keys
            for i in range(1, len(_hostname_parts))
        )
        for p in paths:
            if p.startswith("DROP_RE:") or p.startswith("RE:"):
                is_drop_regex = p.startswith("DROP_RE:")
                pattern = p[8:] if is_drop_regex else p[3:]
                sample_path = None
                if "updatable/v\\d+/log" in pattern:
                    sample_path = "/ws/shield/nest/updatable/v77/log"
                if not sample_path:
                    continue
                url_base = f"https://{hostname}{sample_path}"
                expected = RES_DROP_204 if is_drop_regex else RES_BLOCK_403
                cases.append(TestCase("Auto: Critical Map (Regex)", url_base, expected, "Regex routing on CRITICAL_PATH_MAP"))
                if not _parent_in_map:
                    sub_url = f"https://sub.{hostname}{sample_path}"
                    cases.append(TestCase("Auto: Critical Map Subdomain (Regex)", sub_url, expected, f"子域名繼承 MAP Regex 規則: sub.{hostname}"))
            elif p.startswith("DROP:"):
                clean_path = p[5:]
                url_base = f"https://{hostname}" + (clean_path if clean_path.startswith("/") else f"/{clean_path}")
                cases.append(TestCase("Auto: Critical Map (Drop Routing)", url_base, RES_DROP_204, "Action Routing 支援 DROP 權重解析"))
                if not _parent_in_map:
                    sub_url = f"https://sub.{hostname}" + (clean_path if clean_path.startswith("/") else f"/{clean_path}")
                    cases.append(TestCase("Auto: Critical Map Subdomain (Drop)", sub_url, RES_DROP_204, f"子域名繼承 MAP DROP 規則: sub.{hostname}"))
            else:
                url_base = f"https://{hostname}" + (p if p.startswith("/") else f"/{p}")
                expected = RES_DROP_204 if "CheckConnection" in p else RES_BLOCK_403
                cases.append(TestCase("Auto: Critical Map", url_base, expected, "Blocked by Map"))
                if not _parent_in_map:
                    sub_url = f"https://sub.{hostname}" + (p if p.startswith("/") else f"/{p}")
                    cases.append(TestCase("Auto: Critical Map Subdomain", sub_url, expected, f"子域名繼承 MAP 封鎖規則: sub.{hostname}"))

    for s in RULES_DB["CRITICAL_PATH_SCRIPT_ROOTS"]:
        cases.append(TestCase("Auto: Script Root Block", f"https://example.com/js/{s}1.0.js", RES_BLOCK_403, "Blocked by Root Keyword"))

    for k in RULES_DB["HIGH_CONFIDENCE"]:
         path_seg = f"{k}test.webp" if k.startswith("/") else f"/path/{k}/file.webp"
         cases.append(TestCase("Matrix: High Conf (Neutral)", f"https://example.com{path_seg}", RES_BLOCK_403, "High Conf Block"))
         cases.append(TestCase("Matrix: High Conf (Soft WL)", f"https://{dynamic_soft_wl}{path_seg}", RES_BLOCK_403, "High Conf Overrides Soft WL"))
         cases.append(TestCase("Matrix: High Conf (Hard WL)", f"https://{dynamic_hard_wl}{path_seg}", RES_ALLOW, "Hard WL Overrides Everything"))

    for k in RULES_DB["PATH_BLOCK"]:
         path_seg = f"{k}test" if k.startswith("/") else f"/path/{k}/file"
         cases.append(TestCase("Matrix: Keyword (Neutral)", f"https://example.com{path_seg}", RES_BLOCK_403, "Keyword Block"))
         cases.append(TestCase("Matrix: Keyword (Soft WL)", f"https://{dynamic_soft_wl}{path_seg}", RES_BLOCK_403, "Soft WL still blocks non-static Keywords"))

    _priority_drop_lower = [k.lower() for k in RULES_DB["PRIORITY_DROP"]]
    for p in RULES_DB["CRITICAL_PATH_GENERIC"]:
        path_lower_check = (p if p.startswith('/') else '/' + p).lower()
        priority_drop_fires_first = any(k in path_lower_check for k in _priority_drop_lower)
        if priority_drop_fires_first or "CheckConnection" in p:
            expected = RES_DROP_204
        else:
            expected = RES_BLOCK_403
        cases.append(TestCase("Auto: Critical Path", f"https://example.com{p if p.startswith('/') else '/' + p}", expected, "Blocked by L1"))

    static_suffixes = RULES_DB["EXCEPTIONS_SUFFIXES"]
    _critical_lower = [c.lower() for c in RULES_DB["CRITICAL_PATH_GENERIC"] + RULES_DB["CRITICAL_PATH_SCRIPT_ROOTS"]]
    for k in RULES_DB["DROP"] + RULES_DB["PRIORITY_DROP"]:
        if any(k.endswith(s) for s in static_suffixes if s.startswith('.')): continue
        test_path = f"/log/{k.replace('/', '')}"
        test_path_lower = test_path.lower()
        # Skip if a CRITICAL_PATH (L1 block) or PATH_BLOCK keyword fires before DROP
        if any(c in test_path_lower for c in _critical_lower): continue
        if is_path_keyword_blocked(test_path): continue
        cases.append(TestCase("Auto: Keyword Drop", f"https://example.com{test_path}", RES_DROP_204, "Silent Drop"))

    for p in RULES_DB["PARAMS_GLOBAL"]:
         test_path = f"/?{p}=test"
         # If the param name itself is a path-block keyword, the engine blocks before cleaning
         expected_neutral = RES_BLOCK_403 if is_path_keyword_blocked(test_path) else RES_CLEAN_302
         cases.append(TestCase("Privacy: Clean (Neutral)", f"https://example.com{test_path}", expected_neutral, "Param Cleaning"))
         cases.append(TestCase("Privacy: Clean (Hard WL)", f"https://{dynamic_hard_wl}{test_path}", RES_CLEAN_302, "Hard WL Parameter Cleaning"))
         expected_shop = RES_BLOCK_403 if is_path_keyword_blocked(test_path) else RES_ALLOW
         cases.append(TestCase("Privacy: Exemption (Shop)", f"https://{exempt_domain_exact}{test_path}", expected_shop, "Exempted from cleaning"))

    cases.append(TestCase("Matrix: Double Decode Escape", "https://example.com/%2561%2564/banner.webp", RES_BLOCK_403, "Blocked by High Confidence Override (Double Decoded)"))
    cases.append(TestCase("Edge: HTTPDNS Direct IP", "https://143.92.88.1/shopee/batch_resolve_with_info?timestamp=1772072185", RES_BLOCK_403, "Blocked by L1 Critical Path"))
    cases.append(TestCase("Feature: Heuristic API Silent Rewrite", "https://unknown-ecommerce.com/graphql/user?fbclid=test", RES_REWRITE, "GraphQL path uses Silent Rewrite to clean tracking parameters safely"))
    cases.append(TestCase("Privacy: Telemetry Drop (YT)", "https://www.youtube.com/error_204?cosver=18.7.1.22H31&cmodel=iPhone16%2C1&a=logerror", RES_DROP_204, "Silent Drop for High Precision Telemetry"))
    cases.append(TestCase("Privacy: WP Ad Plugin (L1 Scanner)", "https://www.koc.com.tw/wp-content/plugins/advanced-ads-responsive/public/assets/js/script.js?ver=1.10.2", RES_BLOCK_403, "Must be blocked by L1 Scanner ignoring static whitelist"))
    cases.append(TestCase("AdBlock: Video Ad Subdomain", "https://news2.newaddiscover.com/videoads/?ca=71&cb=1772287290", RES_BLOCK_403, "Blocked Video Ad Subdomain via Regex"))
    cases.append(TestCase("Privacy: Universal Link Silent Rewrite", "https://www.591.com.tw/2S?salt=STrc0&s=al&utm_source=line", RES_REWRITE, "Used Silent Rewrite to clean params without 302 breaking Deep Link"))
    cases.append(TestCase("Privacy: API Silent Rewrite (591 BFF)", "https://bff-house.591.com.tw/v1/touch/sale/detail?utm_source=test&device_id=b26dd90d", RES_REWRITE, "Cleaned device_id and utm_ using Silent Rewrite without triggering CORS 302"))
    cases.append(TestCase("AdBlock: App Ads Services", "https://odm.app-ads-services.com/v1/track", RES_BLOCK_403, "Block known pure app advertising/tracking network"))
    cases.append(TestCase("Privacy: OTel Log Drop", "https://pbd.yahoo.com/otel/v1/logs", RES_DROP_204, "V44.37 OTLP Log Silent Drop (Elevated precedence)"))
    cases.append(TestCase("Privacy: Generic Log Block", "https://example.com/api/v1/logs", RES_BLOCK_403, "V44.37 Generic v1 logs 403 Block via L1 Scanner"))
    cases.append(TestCase("BugFix: Canvas Test Tool", "https://browserleaks.com/canvas", RES_ALLOW, "V44.38 Exempt browserleaks.com from PATH_BLOCK 'canvas' keyword"))
    cases.append(TestCase("Fix: 104 App internal /ad/ path", "https://appapi.104.com.tw/2.0/ad/search/hashtag?device_type=0&device_id=6CCC0850&ad_type=full", RES_REWRITE, "Bypasses HIGH_CONFIDENCE /ad/ block via HARD_WHITELIST and strips device_id silently"))
    cases.append(TestCase("Privacy: Exemption (API Auth)", "https://api.feedly.com/v3/streams?device_id=abc&source=ios", RES_ALLOW, "Exempted to protect HMAC signatures"))
    cases.append(TestCase("Edge: Absolute Bypass (Finance)", "https://api.ecpay.com.tw/pay?source=web&ref=123", RES_ALLOW, "Absolute bypass stops scanning immediately"))
    cases.append(TestCase("BugFix: API Login Collision", "https://api.signin.104.com.tw/v2/api/login/valid-account", RES_ALLOW, "Prevent /api/log from falsely killing /api/login endpoints"))
    cases.append(TestCase("BugFix: Threads Path Exemption", "https://www.threads.com/@n_ys_m/post/DIaU/abc", RES_ALLOW, "Bypass L1/L2 path scanners using PATH_EXEMPTIONS"))
    cases.append(TestCase("BugFix: P0 Subdomain Inheritance", "https://px.ads.linkedin.com/test", RES_BLOCK_403, "Validate P0 wildcards logic correctly inherits down to subdomains"))

    cases.append(TestCase("Matrix: Scoped Exemption (Positive)", "https://appapi.104.com.tw/api/login?device_id=A1B2", RES_ALLOW, "參數與路徑皆吻合，精準放行"))
    cases.append(TestCase("Matrix: Scoped Exemption (Domain Mismatch)", "https://api.example.com/api/profile?device_id=A1B2", RES_REWRITE, "路徑與參數吻合但網域非授權目標，剝離參數"))
    cases.append(TestCase("Matrix: Scoped Exemption (Param Mismatch)", "https://appapi.104.com.tw/api/profile?utm_source=fb", RES_REWRITE, "命中路徑但該參數不在白名單內，剝離參數"))
    cases.append(TestCase("Matrix: Scoped Exemption (Cross Mixed)", "https://appapi.104.com.tw/api/data?device_id=A1B2&fbclid=XYZ", RES_REWRITE, "混雜合法與非法參數，執行局部淨化"))
    cases.append(TestCase("Edge: HMAC Signature Bypass", "https://api.example.com/data?utm_source=test&signature=12345abcde", RES_ALLOW, "防護數位簽章免遭剝離導致 403"))
    cases.append(TestCase("Edge: Non-Standard Separator", "https://example.com/page?utm_source=fb;fbclid=123", RES_CLEAN_302, "解析分號作為分隔符，一般網域觸發 302 淨化"))

    cases.append(TestCase("BugFix: Coupang Banner Image (Legacy)", "https://image2.coupangcdn.com/image/ccm/banner/e5d4619754089a7b25a763ac8700bc01.jpg", RES_ALLOW, "Exempted from HIGH_CONFIDENCE /banner/ block via PATH_EXEMPTIONS"))
    cases.append(TestCase("BugFix: Coupang Banner Image (New OMS)", "https://image11.coupangcdn.com/image/cmg/oms/banner/9133e5bb-7468-4613-90f3-9ee18cafa072_720x1900.png", RES_ALLOW, "Exempted from HIGH_CONFIDENCE /banner/ block via PATH_EXEMPTIONS"))
    cases.append(TestCase("Privacy: Coupang JSError Log", "https://asset2.coupangcdn.com/customjs/jserror/2.5.1/jslog.min.js", RES_BLOCK_403, "Blocked by CRITICAL_PATH_SCRIPT_ROOTS"))
    # --- V47.09 依使用者要求重新封鎖 Coupang cmapi 三個端點（撤回 V47.05/V47.06/V47.07 豁免）---
    cases.append(TestCase("Privacy: Coupang FeatureFlag Telemetry", "https://cmapi.tw.coupang.com/modular/v1/endpoints/12900/ff/v1/featureFlag/batchTracking", RES_BLOCK_403, "Blocked by CRITICAL_PATH_MAP precise targeting"))
    cases.append(TestCase("Privacy: Coupang FeatureFlag BatchTracking query reblocked", "https://cmapi.tw.coupang.com/modular/v1/endpoints/12900/ff/v1/featureFlag/batchTracking?a=1", RES_BLOCK_403, "V47.09 恢復 CRITICAL_PATH_MAP 子字串規則；無 query 與帶 query 皆封鎖"))
    cases.append(TestCase("Privacy: Coupang FeatureFlag other endpoint id reblocked", "https://cmapi.tw.coupang.com/modular/v1/endpoints/12901/ff/v1/featureFlag/batchTracking", RES_BLOCK_403, "V47.09 其他 endpoint id 仍由 CRITICAL_PATH_MAP 封鎖"))
    cases.append(TestCase("Privacy: Coupang FeatureFlag child host reblocked", "https://sub.cmapi.tw.coupang.com/modular/v1/endpoints/12900/ff/v1/featureFlag/batchTracking", RES_BLOCK_403, "V47.09 CRITICAL_PATH_MAP 網域鍵以子網域形式繼承封鎖"))
    cases.append(TestCase("Privacy: Coupang FeatureFlag encoded slash reblocked", "https://cmapi.tw.coupang.com/modular/v1/endpoints/12900/ff/v1/featureFlag%2FbatchTracking", RES_BLOCK_403, "V47.09 pathLower 解碼後命中 /featureflag/batchtracking"))
    cases.append(TestCase("Privacy: Coupang ABTest Tracking reblocked", "https://cmapi.tw.coupang.com/v3/abtest/tracking", RES_BLOCK_403, "V47.09 移除 EXACT_URL_EXEMPTIONS 逐字放行，L1 /track 子字串恢復封鎖"))
    cases.append(TestCase("Privacy: Coupang ABTest Tracking query reblocked", "https://cmapi.tw.coupang.com/v3/abtest/tracking?x=1", RES_BLOCK_403, "V47.09 query 變體同樣由 L1 /track 封鎖"))
    cases.append(TestCase("Privacy: Coupang ABTest Tracking sibling reblocked", "https://cmapi.tw.coupang.com/v3/abtest/tracking-extra", RES_BLOCK_403, "V47.09 相鄰路徑仍由 L1 /track 封鎖"))
    cases.append(TestCase("Privacy: Coupang Target Promotion Nudging reblocked", "https://cmapi.tw.coupang.com/modular/v1/endpoints/555/target-promotion-nudging?displayedNudges=5427_1212_CE_L180D_SDP_View&viewCountWithinTimePeriod=1&clientState=LOGIN_PROMPT_VISIBLE,EASY_LOGIN_NUDGE_VISIBLE&dailyAppLaunchCountInLogin=14&canSaveAccount=false&hasSavedAccount=true&hasEasyLoginAccount=true&lingoPopupVariant=A&needShowNudgeInWowFreeSession=false&isFirstLaunch=false&pushNotificationStatus=authorized", RES_BLOCK_403, "V47.09 移除 EXACT host PATH_EXEMPTIONS；query 內 pushNotificationStatus 恢復命中 L1 pushnotification 關鍵字"))
    cases.append(TestCase("Privacy: Coupang Target Promotion Nudging bare path control", "https://cmapi.tw.coupang.com/modular/v1/endpoints/555/target-promotion-nudging", RES_ALLOW, "V47.09 無 query 時不含 pushnotification 關鍵字，維持原樣放行（非本次封鎖目標）"))
    cases.append(TestCase("Privacy: Coupang Target Promotion Nudging subdomain reblocked", "https://sub.cmapi.tw.coupang.com/modular/v1/endpoints/555/target-promotion-nudging?pushNotificationStatus=authorized", RES_BLOCK_403, "V47.09 子網域同樣由 pushnotification 關鍵字封鎖"))
    cases.append(TestCase("Privacy: Coupang Target Promotion Nudging other endpoint id reblocked", "https://cmapi.tw.coupang.com/modular/v1/endpoints/556/target-promotion-nudging?pushNotificationStatus=authorized", RES_BLOCK_403, "V47.09 其他 endpoint id 同樣由 pushnotification 關鍵字封鎖"))
    cases.append(TestCase("Privacy: Coupang Home Banner Ads unchanged", "https://cmapi.tw.coupang.com/home-banner-ads/v1", RES_BLOCK_403, "V47.09 同主機其他 CRITICAL_PATH_MAP 規則不受影響"))
    # --- V47.13 iHerb order tracking/catalog events and Mozilla DoH exact-host path exemptions ---
    _v4713_iherb_tracking = "/api/a/orders/a/tracking"
    _v4713_iherb_events = "/api/events"
    _v4713_doh_path = "/dns-query"
    cases.append(TestCase("BugFix: V47.13 iHerb order tracking allow", f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}", RES_ALLOW, "V47.13 訂單追蹤端點由 L1 /track 誤封；精確主機＋路徑豁免放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb order tracking query allow", f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}?page=1", RES_ALLOW, "V47.13 一般 query 仍命中同一豁免並放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb order tracking tracking clean", f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}?utm_source=test&page=1", RES_REWRITE, "V47.13 路徑豁免後仍執行追蹤參數清理；/api/ 路徑觸發靜默重寫", expected_url=f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}?page=1"))
    cases.append(TestCase("BugFix: V47.13 iHerb order tracking case port allow", f"https://PAL-CENTRAL.APP.IHERB.COM:443{_v4713_iherb_tracking}", RES_ALLOW, "V47.13 主機大小寫與埠號正規化後仍命中精確豁免"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking trailing slash blocked", f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}/", RES_BLOCK_403, "V47.13 錨定尾端，尾斜線不豁免且仍命中 L1 /track"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking child blocked", f"https://pal-central.app.iherb.com{_v4713_iherb_tracking}/child", RES_BLOCK_403, "V47.13 錨定尾端，子路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking encoded char blocked", "https://pal-central.app.iherb.com/api/a/orders/a/track%69ng", RES_BLOCK_403, "V47.13 原始路徑編碼不符錨定豁免，解碼後仍命中 L1 /track"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking other host blocked", "https://example.com/api/a/orders/a/tracking", RES_BLOCK_403, "V47.13 豁免限精確主機，其他網域同路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking subdomain blocked", "https://sub.pal-central.app.iherb.com/api/a/orders/a/tracking", RES_BLOCK_403, "V47.13 精確主機查找不繼承子網域"))
    cases.append(TestCase("Boundary: V47.13 iHerb order tracking lookalike blocked", "https://xpal-central.app.iherb.com/api/a/orders/a/tracking", RES_BLOCK_403, "V47.13 相似主機不命中精確豁免"))
    cases.append(TestCase("Boundary: V47.13 iHerb other path unaffected", "https://pal-central.app.iherb.com/api/a/orders/a/status", RES_ALLOW, "V47.13 同主機其他路徑維持原樣放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb catalog events allow", f"https://catalog.app.iherb.com{_v4713_iherb_events}", RES_ALLOW, "V47.13 目錄事件端點由 L1 /events 誤封；精確主機＋路徑豁免放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb catalog events query allow", f"https://catalog.app.iherb.com{_v4713_iherb_events}?page=2", RES_ALLOW, "V47.13 一般 query 仍命中同一豁免並放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb catalog events tracking clean", f"https://catalog.app.iherb.com{_v4713_iherb_events}?utm_source=test&page=2", RES_REWRITE, "V47.13 路徑豁免後仍執行追蹤參數清理；/api/ 路徑觸發靜默重寫", expected_url=f"https://catalog.app.iherb.com{_v4713_iherb_events}?page=2"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog events trailing slash blocked", f"https://catalog.app.iherb.com{_v4713_iherb_events}/", RES_BLOCK_403, "V47.13 錨定尾端，尾斜線維持 L1 /events 封鎖"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog events child blocked", f"https://catalog.app.iherb.com{_v4713_iherb_events}/child", RES_BLOCK_403, "V47.13 錨定尾端，子路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog events other host blocked", "https://example.com/api/events", RES_BLOCK_403, "V47.13 豁免限精確主機，其他網域同路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog events subdomain blocked", "https://sub.catalog.app.iherb.com/api/events", RES_BLOCK_403, "V47.13 精確主機查找不繼承子網域"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog events lookalike blocked", "https://xcatalog.app.iherb.com/api/events", RES_BLOCK_403, "V47.13 相似主機不命中精確豁免"))
    cases.append(TestCase("Boundary: V47.13 iHerb catalog other path unaffected", "https://catalog.app.iherb.com/api/other", RES_ALLOW, "V47.13 同主機其他路徑維持原樣放行"))
    cases.append(TestCase("BugFix: V47.13 iHerb turn-off tracking unchanged", "https://checkout8-api.iherb.biz/pal/api/a/customer/me/turn-off-tracking", RES_ALLOW, "V47.13 原有未受影響分支維持放行"))
    cases.append(TestCase("BugFix: V47.13 Mozilla DoH allow", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}?name=apv3.stel.com", RES_ALLOW, "V47.13 DoH 路徑由 PATH_BLOCK dns-query 誤封；精確主機＋路徑豁免放行"))
    cases.append(TestCase("BugFix: V47.13 Mozilla DoH query allow", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}?name=example.com&type=A", RES_ALLOW, "V47.13 一般 DoH query 仍命中同一豁免並放行"))
    cases.append(TestCase("BugFix: V47.13 Mozilla DoH tracking clean", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}?name=example.com&utm_source=test", RES_CLEAN_302, "V47.13 路徑豁免後仍執行追蹤參數清理", expected_url=f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}?name=example.com"))
    cases.append(TestCase("BugFix: V47.13 Mozilla DoH case port allow", f"https://MOZILLA.CLOUDFLARE-DNS.COM:443{_v4713_doh_path}?name=example.com", RES_ALLOW, "V47.13 主機大小寫與埠號正規化後仍命中精確豁免"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH trailing slash blocked", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}/?name=example.com", RES_BLOCK_403, "V47.13 錨定尾端，尾斜線維持 PATH_BLOCK dns-query 封鎖"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH child blocked", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}/child", RES_BLOCK_403, "V47.13 錨定尾端，子路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH suffix blocked", f"https://mozilla.cloudflare-dns.com{_v4713_doh_path}-extra", RES_BLOCK_403, "V47.13 錨定尾端，相鄰後綴維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH prefixed path blocked", f"https://mozilla.cloudflare-dns.com/foo{_v4713_doh_path}?name=example.com", RES_BLOCK_403, "V47.13 錨定開頭，前綴路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH other host blocked", "https://example.com/dns-query?name=example.com", RES_BLOCK_403, "V47.13 豁免限精確主機，其他網域同路徑維持封鎖"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH subdomain blocked", "https://sub.mozilla.cloudflare-dns.com/dns-query?name=example.com", RES_BLOCK_403, "V47.13 精確主機查找不繼承子網域"))
    cases.append(TestCase("Boundary: V47.13 Mozilla DoH lookalike blocked", "https://xmozilla.cloudflare-dns.com/dns-query?name=example.com", RES_BLOCK_403, "V47.13 相似主機不命中精確豁免"))
    # --- V47.12 Coupang opaque JS path fbq collision and anchored controls ---
    _v4712_coupang_path = "/qJLUGqmC4VVat45MdA/cb1NS0E5Yu9r/c1pQdwE/T3g/lbxFBQ2ACAg"
    _v4712_coupang_url = f"https://www.tw.coupang.com{_v4712_coupang_path}?v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc&t=517211457"
    cases.append(TestCase("BugFix: Coupang opaque JS fbq collision allow", _v4712_coupang_url, RES_ALLOW, "V47.12 路徑片段 lbxFBQ2ACAg 偶然含 fbq；主機精確路徑豁免放行，非 Facebook Pixel 端點"))
    cases.append(TestCase("Boundary: Coupang opaque JS no query allow", f"https://www.tw.coupang.com{_v4712_coupang_path}", RES_ALLOW, "V47.12 豁免以路徑錨定，無 query 仍放行"))
    cases.append(TestCase("Boundary: Coupang opaque JS v only allow", f"https://www.tw.coupang.com{_v4712_coupang_path}?v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc", RES_ALLOW, "V47.12 僅 v 參數仍由同一路徑豁免放行"))
    cases.append(TestCase("Boundary: Coupang opaque JS t only allow", f"https://www.tw.coupang.com{_v4712_coupang_path}?t=517211457", RES_ALLOW, "V47.12 僅 t 參數仍由同一路徑豁免放行"))
    cases.append(TestCase("Boundary: Coupang opaque JS tracking clean", f"https://www.tw.coupang.com{_v4712_coupang_path}?utm_source=test&v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc", RES_CLEAN_302, "V47.12 路徑豁免後仍執行追蹤參數清理", expected_url=f"https://www.tw.coupang.com{_v4712_coupang_path}?v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc"))
    cases.append(TestCase("Boundary: Coupang opaque JS case port allow", f"https://WWW.TW.COUPANG.COM:443{_v4712_coupang_path.upper()}?v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc&t=517211457", RES_ALLOW, "V47.12 主機大小寫、埠號與路徑大小寫正規化後仍命中同一錨定豁免"))
    cases.append(TestCase("Boundary: Coupang opaque JS child segment blocked", f"https://www.tw.coupang.com{_v4712_coupang_path}/extra", RES_BLOCK_403, "V47.12 錨定尾端，附加子路徑不豁免且仍含 fbq"))
    cases.append(TestCase("Boundary: Coupang opaque JS prefixed path blocked", f"https://www.tw.coupang.com/x{_v4712_coupang_path}", RES_BLOCK_403, "V47.12 錨定開頭，前綴路徑不豁免且仍含 fbq"))
    cases.append(TestCase("Boundary: Coupang opaque JS sibling token blocked", "https://www.tw.coupang.com/qJLUGqmC4VVat45MdA/cb1NS0E5Yu9r/c1pQdwE/T3g/lbxFBQ2ACAh", RES_BLOCK_403, "V47.12 相鄰不透明 token 不在精確豁免內，仍由 PATH_BLOCK fbq 封鎖"))
    cases.append(TestCase("Boundary: Coupang opaque JS encoded char blocked", "https://www.tw.coupang.com/qJLUGqmC4VVat45MdA/cb1NS0E5Yu9r/c1pQdwE/T3g/lbx%46BQ2ACAg?v=619357f4-09f5-ed13-c9bd-bb6aa2503ddc", RES_BLOCK_403, "V47.12 編碼字元不符原始路徑錨定豁免；解碼後仍命中 fbq，維持封鎖"))
    cases.append(TestCase("Boundary: Coupang opaque JS other host blocked", f"https://example.com{_v4712_coupang_path}", RES_BLOCK_403, "V47.12 豁免限 www.tw.coupang.com，其他網域相同路徑仍由 fbq 封鎖"))
    cases.append(TestCase("Boundary: Coupang opaque JS sibling host blocked", f"https://sub.tw.coupang.com{_v4712_coupang_path}", RES_BLOCK_403, "V47.12 豁免不擴大至其他酷澎主機，仍由 fbq 封鎖"))
    # --- V47.11 OpenCode literal URL exemption and baseline controls ---
    cases.append(TestCase("BugFix: OpenCode exact asset allow", "https://opencode.ai/console/assets/track-BVkSEMDE.js", RES_ALLOW, "使用者指定完整 URL 逐字放行"))
    cases.append(TestCase("Boundary: OpenCode bare query blocked", "https://opencode.ai/console/assets/track-BVkSEMDE.js?", RES_BLOCK_403, "不同原始 URL 保留 L1 封鎖"))
    cases.append(TestCase("Boundary: OpenCode encoded query blocked", "https://opencode.ai/console/assets/track-BVkSEMDE.js?x=%2Ftrack", RES_BLOCK_403, "編碼 query 維持原判定"))
    cases.append(TestCase("Boundary: OpenCode sibling asset blocked", "https://opencode.ai/console/assets/track-BVkSEMDF.js", RES_BLOCK_403, "相鄰檔名維持封鎖"))
    cases.append(TestCase("Boundary: OpenCode child host blocked", "https://sub.opencode.ai/console/assets/track-BVkSEMDE.js", RES_BLOCK_403, "子網域維持封鎖"))
    cases.append(TestCase("Boundary: Other host asset blocked", "https://example.com/console/assets/track-BVkSEMDE.js", RES_BLOCK_403, "其他網域維持封鎖"))

    # --- V47.10 九組精確主機＋精確路徑封鎖（EARLY_EXACT_PATH_BLOCK_REGEX；精確主機查找不繼承子網域，早於 query 判斷閘門）---
    _v4710_targets = [
        ("ai.amap.com", "/v1/ai_rec/home_qs", "/v1/ai_rec/other"),
        ("m5.amap.com", "/ws/faas/amap-navigation/main-page-aiqs", "/ws/faas/amap-navigation/main-page-other"),
        ("m5.amap.com", "/ws/faas/amap-navigation/main-page-assets", "/ws/faas/amap-navigation/main-page-other"),
        ("m5.amap.com", "/ws/faas/amap-navigation/task-platform/get-tasks", "/ws/faas/amap-navigation/task-platform/get-other"),
        ("m5.amap.com", "/ws/valueadded/weather/v2", "/ws/valueadded/weather/v1"),
        ("center.amap.com", "/ws/message/notice/list", "/ws/message/notice/other"),
        ("lang.alicdn.com", "/versioninfo/mcms/amap_sharetrip_luban/amap_sharetrip_luban.json", "/versioninfo/mcms/amap_sharetrip_luban/other.json"),
        ("cgi.connect.qq.com", "/v5/open/get_sdk_config", "/v5/open/get_other"),
        ("xpis-xcdn.youku.com", "/xcdn/xpis/login", "/xcdn/xpis/logout"),
    ]
    _v4710_query_conflicts = [
        ("otel_metrics_priority_drop", "next=/otel/v1/metrics"),
        ("otel_traces_priority_drop", "next=/otel/v1/traces"),
        ("banner_high_confidence", "next=/banner/"),
        ("collect_critical_path", "next=/collect"),
        ("telemetry_priority_drop", "next=/telemetry/"),
        ("v1_metrics_priority_drop", "next=/v1/metrics"),
        ("amap_critical_map_drop", "next=/ws/amc/"),
    ]
    for _host, _path, _other_path in _v4710_targets:
        cases.append(TestCase(f"Privacy: V47.10 exact path block {_host}{_path}", f"https://{_host}{_path}", RES_BLOCK_403, "V47.10 精確主機＋精確路徑 403（Blocked by Exact Host Path）"))
        cases.append(TestCase(f"Privacy: V47.10 exact path query block {_host}{_path}", f"https://{_host}{_path}?a=1&utm_source=test&fbclid=abc", RES_BLOCK_403, "V47.10 一般／追蹤 query 均回 403（Blocked by Exact Host Path），早於參數清理"))
        cases.append(TestCase(f"Privacy: V47.10 exact path host case port block {_host}{_path}", f"https://{_host.upper()}:443{_path}?a=1", RES_BLOCK_403, "V47.10 主機大小寫與埠號正規化後仍封鎖"))
        cases.append(TestCase(f"Privacy: V47.10 exact path encoded separators block {_host}{_path}", f"https://{_host}/{_path[1:].replace('/', '%2F')}", RES_BLOCK_403, "V47.10 runtime decodePath（最多兩次）將 %2F 還原為斜線後命中；僅描述本 runtime 判定，不代表上游 server 路徑解析已證實"))
        cases.append(TestCase(f"Privacy: V47.10 exact path double-encoded separators block {_host}{_path}", f"https://{_host}/{_path[1:].replace('/', '%252F')}", RES_BLOCK_403, "V47.10 runtime decodePath 兩次解碼將 %252F 還原為斜線後命中；僅描述本 runtime 判定，不代表上游 server 解析已證實，且不擴大精確路徑規則"))
        for _conflict_name, _conflict_query in _v4710_query_conflicts:
            cases.append(TestCase(f"Privacy: V47.10 exact path query conflict {_conflict_name} {_host}{_path}", f"https://{_host}{_path}?{_conflict_query}", RES_BLOCK_403, f"V47.10 query 觸發 {_conflict_name} 時仍回 403（Blocked by Exact Host Path），早於 CRITICAL_PATH_MAP／PRIORITY_DROP／High Confidence／L1 掃描，不得先被改為 204 或其他判定"))
        cases.append(TestCase(f"BugFix: V47.10 subdomain not inherited {_host}{_path}", f"https://sub.{_host}{_path}", RES_ALLOW, "V47.10 精確主機 Map.get 查找不繼承子網域，維持原樣放行"))
        cases.append(TestCase(f"BugFix: V47.10 lookalike host not matched {_host}{_path}", f"https://x{_host}{_path}", RES_ALLOW, "V47.10 相似主機不命中精確主機查找"))
        cases.append(TestCase(f"BugFix: V47.10 sibling suffix not matched {_host}{_path}", f"https://{_host}{_path}-extra", RES_ALLOW, "V47.10 錨定精確路徑，相鄰尾綴維持放行"))
        cases.append(TestCase(f"BugFix: V47.10 trailing slash not matched {_host}{_path}", f"https://{_host}{_path}/", RES_ALLOW, "V47.10 錨定精確路徑，尾斜線維持放行"))
        cases.append(TestCase(f"BugFix: V47.10 child path not matched {_host}{_path}", f"https://{_host}{_path}/child", RES_ALLOW, "V47.10 錨定精確路徑，子路徑維持放行"))
        cases.append(TestCase(f"BugFix: V47.10 prefixed path not matched {_host}{_path}", f"https://{_host}/x{_path}", RES_ALLOW, "V47.10 錨定精確路徑，前綴路徑維持放行"))
        cases.append(TestCase(f"BugFix: V47.10 other path same host unaffected {_host}{_path}", f"https://{_host}{_other_path}", RES_ALLOW, "V47.10 同主機其他功能路徑維持放行"))
        cases.append(TestCase(f"BugFix: V47.10 other host same path unaffected {_host}{_path}", f"https://example.com{_path}", RES_ALLOW, "V47.10 精確主機查找不影響其他網域同路徑"))
        cases.append(TestCase(f"BugFix: V47.10 query containing target path unaffected {_host}{_path}", f"https://example.com/other?next={_path}", RES_ALLOW, "V47.10 規則只比對 pathOnly，非目標路徑 query 挾帶目標路徑不封鎖"))
    cases.append(TestCase("BugFix: V47.10 Alipay control untouched mgw", "https://mobilegw.alipay.com/mgw.htm", RES_ALLOW, "V47.10 支付寶主機不在封鎖範圍，維持放行"))
    cases.append(TestCase("BugFix: V47.10 Alipay control untouched path shape", "https://mobilegw.alipay.com/v1/ai_rec/home_qs", RES_ALLOW, "V47.10 支付寶主機即使同路徑形狀也不命中精確主機查找"))
    # 其他 LATE 規則優先次序與早閘門範圍控制組（V47.10 review fix）
    cases.append(TestCase("BugFix: V47.10 other LATE rule snapchat keeps query priority", "https://tr.snapchat.com/p/?next=%2Fotel%2Fv1%2Fmetrics", RES_DROP_204, "其他 LATE 規則維持原優先次序：query PRIORITY_DROP 仍在 LATE 精確路徑前回 204"))
    cases.append(TestCase("BugFix: V47.10 other LATE rule coupang keeps query priority", "https://cmapi.tw.coupang.com/arbitrary-ads/item?next=%2Fotel%2Fv1%2Fmetrics", RES_DROP_204, "其他 LATE 規則維持原優先次序：query PRIORITY_DROP 仍在 LATE 前回 204"))
    cases.append(TestCase("BugFix: V47.10 other LATE rule AdBot script unchanged", "https://brain.adbot.tw/js/bootstrap.min.js", RES_BLOCK_403, "其他 LATE 規則（AdBot）維持 403"))
    cases.append(TestCase("BugFix: V47.10 non-target path on target host keeps query priority", "https://m5.amap.com/ws/faas/amap-navigation/main-page-other?next=%2Fotel%2Fv1%2Fmetrics", RES_DROP_204, "早閘門僅匹配九個精確路徑；同主機非目標路徑仍照原順序由 PRIORITY_DROP 回 204"))
    cases.append(TestCase("BugFix: V47.10 non-target host target path keeps query priority", "https://example.com/v1/ai_rec/home_qs?next=%2Fotel%2Fv1%2Fmetrics", RES_DROP_204, "早閘門僅匹配精確主機；非目標主機同路徑仍照原順序由 PRIORITY_DROP 回 204"))
    cases.append(TestCase("BugFix: V47.10 non-target host banner query unchanged", "https://example.com/other?next=%2Fbanner%2F", RES_BLOCK_403, "非目標主機／路徑的 High Confidence query 行為不變"))
    cases.append(TestCase("Privacy: Favicon Proxy Exemption", "https://www.google.com/s2/favicons?domain=mcp.hubspot.com&sz=64", RES_ALLOW, "Bypass PATH_BLOCK 'hubspot' keyword via PATH_EXEMPTIONS"))

    cases.append(TestCase("Privacy: Shopee Event Telemetry", "https://patronus.idata.shopeemobile.com/event-receiver/api/v4/tw", RES_BLOCK_403, "Blocked by CRITICAL_PATH_MAP (V44.68 Baseline)"))
    cases.append(TestCase("BugFix: Shopee PDP Regex Exemption", "https://mall.shopee.tw/api/v4/pdp/get?_pft=1047551&ads_id=159771735", RES_ALLOW, "Bypass heuristic regex block via PATH_EXEMPTIONS"))
    cases.append(TestCase("Privacy: Shopee AB Test Telemetry", "https://shopee.tw/api/v4/abtest/traffic/get_client_experiments", RES_BLOCK_403, "Blocked by CRITICAL_PATH_MAP precise targeting"))

    cases.append(TestCase("Privacy: Slack Telemetry Drop", "https://clorastech.slack.com/clog/track/?data=1", RES_DROP_204, "V44.88 Action Routing 支援 DROP 權重解析並驗證 204"))

    # --- V44.79 104 APP 反向排除機制測試 ---
    cases.append(TestCase("Strategy: 104 App Track API", "https://appapi.104.com.tw/2.0/track/company/post/view?device_id=TEST_ID", RES_ALLOW, "寬鬆放行 /2.0/ 目錄下未知業務路徑之 device_id"))
    cases.append(TestCase("Strategy: 104 App Subscription API", "https://appapi.104.com.tw/2.0/subscription/news?device_id=TEST_ID", RES_ALLOW, "寬鬆放行 /2.0/ 目錄下未知業務路徑之 device_id"))
    cases.append(TestCase("Strategy: 104 App Ad Override", "https://appapi.104.com.tw/2.0/ad/search/hashtag?device_id=TEST_ID", RES_REWRITE, "驗證 !/2.0/ad/ 絕對否決標籤成功狙擊廣告模組"))

    # --- V44.80 風傳媒 ChunkLoadError 防護 ---
    cases.append(TestCase("BugFix: Storm Media ChunkLoadError", "https://www.storm.mg/_nuxt/track.20260312-151014.BRJtw5_7.js", RES_ALLOW, "放行風傳媒追蹤腳本以避免 Vue Router 觸發 404 重定向防護網"))

    # --- V44.82 Uber Eats GraphQL 批次請求破圖修復測試 ---
    cases.append(TestCase("BugFix: Uber Eats GraphQL Batching", "https://helix-go-webview.uber.com/go/_events", RES_ALLOW, "放行 Uber Eats GraphQL 遙測與業務混合端點以修復菜單破圖"))
    
    # --- V44.83 Foodpanda 動作路由 (靜默拋棄) 測試 ---
    cases.append(TestCase("Strategy: Foodpanda Action Log Drop", "https://tw.fd-api.com/api/v5/action-log?device_id=test", RES_DROP_204, "將 Foodpanda 遙測升級為 204 靜默拋棄，徹底避免 APP 重試風暴"))

    # --- V44.87 Yahoo! JAPAN 跨站點 Cookie 同步測試 ---
    cases.append(TestCase("Privacy: Audience Cookie Sync", "https://aai.yahooapis.jp/v2/acookie/lookup?appid=TEST&type=2&priority=0", RES_BLOCK_403, "精準攔截 Yahoo JP 跨站點 Cookie 同步 API，避免誤殺整段網域"))
    cases.append(TestCase("Edge: Yahoo API Safe Harbor", "https://map.yahooapis.jp/search/local/V1/localSearch?appid=TEST", RES_ALLOW, "確保 yahooapis.jp 的正常地圖 API 不被誤殺"))

    # --- V44.89 Teams & Discord 204 DROP 測試 ---
    cases.append(TestCase("Strategy: Teams Event Telemetry Drop", "https://browser.events.data.microsoft.com/OneCollector/1.0", RES_DROP_204, "將 Teams 高頻遙測從 P0 網域轉移至 204 DROP 拋棄"))
    cases.append(TestCase("Strategy: Discord Science Telemetry Drop", "https://discord.com/api/v9/science", RES_DROP_204, "將 Discord v9/v10 科學大數據遙測轉換為 204 靜默拋棄"))

    # --- V44.94 slackb.com 全域 204 DROP 測試 ---
    cases.append(TestCase("Strategy: Slackb Traces Drop", "https://slackb.com/traces/v1/list_of_spans/json", RES_DROP_204, "slackb.com 純遙測域名從 P0 BLOCK 升級為全域 204 DROP，消除 Slack 重試風暴"))
    cases.append(TestCase("Strategy: Slackb Any Path Drop", "https://slackb.com/api/v1/events", RES_DROP_204, "slackb.com 所有路徑均 DROP:/  全域捕捉"))
    cases.append(TestCase("Strategy: Slackb Root Drop", "https://slackb.com/test", RES_DROP_204, "slackb.com 根路徑亦觸發 204 DROP"))

    # --- V44.92 Slack EventLog 204 DROP + BusinessToday GAD 腳本攔截測試 ---
    cases.append(TestCase("Strategy: Slack EventLog History Drop", "https://slack.com/api/eventlog.history", RES_DROP_204, "精準攔截 Slack 事件日誌 API，204 靜默拋棄避免企業軟體重試風暴"))
    cases.append(TestCase("AdBlock: BusinessToday GAD Script", "https://www.businesstoday.com.tw/lazyweb/web/js/gad/gad_script.js?v=431414276", RES_BLOCK_403, "L1 Scanner 無條件攔截 gad_script. 廣告腳本，不受 /js/ 靜態豁免影響"))
    cases.append(TestCase("BugFix: BusinessToday Google News Image", "https://www.businesstoday.com.tw/lazyweb/web/img/google%20news-2.jpg", RES_ALLOW, "Google News 品牌圖片為正常靜態資源，.jpg + /img/ 路徑應放行"))

    # --- V44.96+ 104 APP /apis/ 命名空間豁免測試 ---
    cases.append(TestCase("BugFix: 104 App /apis/ Exact Match", "https://appapi.104.com.tw/apis/resume/v3/list/front?device_type=0&device_id=TEST_ID", RES_ALLOW, "精準命中局部豁免，保留 device_id"))
    cases.append(TestCase("BugFix: 104 App /apis/ Unauthorized Param", "https://appapi.104.com.tw/apis/resume/v3/list/front?device_id=TEST_ID&utm_source=fb", RES_REWRITE, "保留 device_id，精確剝離未授權之 utm_source"))
    cases.append(TestCase("BugFix: 104 App /apis/ Case Insensitive", "https://appapi.104.com.tw/APIs/resume/v3/list?device_id=TEST", RES_ALLOW, "大小寫不敏感，強制小寫化後匹配放行"))
    cases.append(TestCase("Strategy: 104 App /apis/ad/ Future Block", "https://appapi.104.com.tw/apis/ad/banner?device_id=TEST", RES_ALLOW, "若未來新增廣告端點，預設放行 device_id（可透過 !/apis/ad/ 否決）"))
    
    # --- V45.01 Anthropic (Claude) 第一方代理遙測攔截測試 ---
    cases.append(TestCase("Strategy: Anthropic Statsig Drop", "https://statsig.anthropic.com/v1/rgstr", RES_DROP_204, "V45.01 將 Anthropic 第一方代理遙測端點設定為 204 靜默拋棄以避免重試風暴"))

    # --- V45.02 Clipboard Interceptor (剪貼簿攔截器) Feedly URL 測試 ---
    cases.append(TestCase("Privacy: Feedly Share UTM Strip", "https://unwire.hk/2026/03/23/article/fun-tech/?utm_source=feedly&utm_medium=rss", RES_CLEAN_302, "驗證來自 Feedly App 帶有 UTM 參數的髒連結，在放入剪貼簿前能被 SSOT 引擎精確剝離"))

    # --- V45.03 台灣在地聯播網與 WordPress 盲區縫合測試 ---
    cases.append(TestCase("AdBlock: Taiwan RTB (Ad2iction)", "https://cdn2.ad2n.com/", RES_BLOCK_403, "精準封鎖艾迪英特廣告商 CDN 遞送端點"))
    cases.append(TestCase("AdBlock: WP Ads Plugin (Quick AdSense)", "https://axiang.cc/wp-content/plugins/quick-adsense-reloaded/assets/js/ads.js?ver=2.0.98.1", RES_BLOCK_403, "完美縫合 WordPress 外掛的 assets/js 靜態保護傘，強制攔截惡意 ads.js"))
    cases.append(TestCase("AdBlock: Ad Inserter Plugin", "https://example.com/wp-content/plugins/ad-inserter/js/ad-inserter.js", RES_BLOCK_403, "透過 Raw Regex 精準命中 ad-inserter 外掛特徵"))
    cases.append(TestCase("AdBlock: adsbygoogle Nested Path", "https://axiang.cc/%22https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=123", RES_BLOCK_403, "透過 Raw Regex 成功識別前端渲染錯誤造成的 adsbygoogle 路徑嵌套漏洞"))
    cases.append(TestCase("Safe: Non-Ad Script (uploads.js)", "https://example.com/assets/js/uploads.js?v=1", RES_ALLOW, r"驗證 Raw Regex 邊界符號 (?:\\?|$) 有效，確保不會因為字尾包含 ads.js 而誤殺正常的上傳模組"))

    # --- V45.05 網域輪替防護與 Adbot 在地聯播網測試 ---
    cases.append(TestCase("AdBlock: Anti-Adblock Rotation", "https://adunblock2.static-cloudflare.workers.dev/script.js", RES_BLOCK_403, "攔截 Serverless 反廣告攔截腳本的動態網域輪替"))
    cases.append(TestCase("AdBlock: Anti-Adblock Ext", "https://adunblock99-beta.static-cloudflare.workers.dev/script.js", RES_BLOCK_403, "驗證放寬後的正則能捕捉 adunblock 變體"))
    cases.append(TestCase("AdBlock: Micro Local RTB", "https://cell1.adbottw.net/dy/native/?ca=achang.tw_rec", RES_BLOCK_403, "精準攔截台灣在地微型原生廣告聯播網 (Adbot)"))

    cases.append(TestCase("E2E: Payload Fetch", "https://static.104.com.tw/104main/jb/area/manjb/home/json/jobNotify/ad.json?v=1772752285970", RES_ALLOW, "確保第一階段資料層 UI 放行不破圖"))
    cases.append(TestCase("E2E: Internal Nav Rewrite", "https://static.104.com.tw/ad.json", RES_REWRITE, "模擬擷取 JSON 後點擊，觸發第二階段靜默重寫", is_e2e=True, e2e_target_url="https://guide.104.com.tw/career/compare/major/?utm_source=104&utm_medium=whitebar"))
    cases.append(TestCase("E2E: Malicious Payload Block", "https://static.104.com.tw/ad.json", RES_BLOCK_403, "模擬 JSON 內遭植入第三方追蹤並點擊，觸發 L1 攔截", is_e2e=True, e2e_target_url="https://googleadservices.com/track/click"))
    cases.append(TestCase("E2E: URL Fragment Bypass", "https://static.104.com.tw/ad.json", RES_ALLOW, "模擬 HTTP Hash 參數剝離物理限制", is_e2e=True, e2e_target_url="https://guide.104.com.tw/#/test?fbclid=123"))

    # --- V45.18-19 遙測拋棄機制 ---
    cases.append(TestCase("Privacy: Optimizely Event Telemetry (iHerb)", "https://logx.optimizely.com/v1/events", RES_DROP_204, "iHerb App 瘋狂打的 Optimizely 事件端點，MAP DROP 前置攔截避免 403 重試風暴"))
    cases.append(TestCase("Privacy: Alexa Metrics (CDN Parasite)", "https://d31qbv1cthcecs.cloudfront.net/atrk.js", RES_BLOCK_403, "精準命中 L1 掃描，強制阻斷寄生於 CDN 的追蹤腳本"))
    cases.append(TestCase("Privacy: 91APP Telemetry Drop", "https://cpdl-deferrer.91app.com/api/v1/deferrer-log?env=prod&size=393x852", RES_DROP_204, "V45.19 將 91APP 專有遙測升級為 204 靜默拋棄，阻斷硬體指紋收集"))
    cases.append(TestCase("Safe: 91APP Business API", "https://shopapi.91app.com/v1/cart/items", RES_ALLOW, "V45.19 確保 91APP 的正常電商業務端點不被誤殺"))

    # --- V45.20 雙軌阻擋策略 (App Insights & Sift Science) ---
    cases.append(TestCase("Privacy: App Insights Script", "https://az416426.vo.msecnd.net/scripts/a/ai.0.js", RES_BLOCK_403, "V45.20 物理阻斷微軟 App Insights 遙測腳本"))
    cases.append(TestCase("Privacy: Sift Science Drop", "https://api3.siftscience.com/v3/accounts/64e6742e35ba4d3981f27c05/mobile_events", RES_DROP_204, "V45.20 靜默拋棄 Sift Science 行為生物特徵遙測"))

    # --- V45.21 Vercel Insights 第一方代理防護 ---
    cases.append(TestCase("Privacy: Vercel Insights Script", "https://www.xanswer.com/_vercel/insights/script.js", RES_BLOCK_403, "V45.21 第一方代理防護：L1 掃描器精準突破 script.js 靜態保護傘實施 403 阻斷"))
    cases.append(TestCase("Privacy: Vercel Speed Insights", "https://www.xanswer.com/_vercel/speed-insights/vitals", RES_BLOCK_403, "V45.21 阻斷 Core Web Vitals 第一方代理回傳端點"))
    cases.append(TestCase("Safe: Common script.js", "https://www.xanswer.com/assets/js/script.js", RES_ALLOW, "V45.21 確保常規命名之 script.js 依然受惠於靜態豁免不被誤殺"))
    cases.append(TestCase("Safe: Next.js Core Chunks", "https://www.xanswer.com/_next/static/chunks/main.js", RES_ALLOW, "V45.21 確保 Next.js 核心水合 (Hydration) 靜態資源安全放行"))

    # --- V45.22 Vercel 遙測 CDN 全域封堵 + 現代圖片格式追蹤像素 ---
    cases.append(TestCase("Privacy: Vercel Scripts CDN (Analytics)", "https://va.vercel-scripts.com/v1/script.js", RES_BLOCK_403, "V45.22 封堵 Vercel 主要 CDN 供應的 Web Analytics 追蹤腳本"))
    cases.append(TestCase("Privacy: Vercel Scripts CDN (Speed Insights)", "https://va.vercel-scripts.com/v1/speed-insights/script.js", RES_BLOCK_403, "V45.22 封堵 Vercel CDN 供應的 Speed Insights 性能遙測腳本"))
    cases.append(TestCase("Privacy: Vercel Scripts CDN (Debug)", "https://va.vercel-scripts.com/v1/script.debug.js", RES_BLOCK_403, "V45.22 封堵 Vercel CDN 的 debug 模式追蹤腳本"))
    cases.append(TestCase("Privacy: Vercel Insights CDN (HTML)", "https://cdn.vercel-insights.com/v1/script.js", RES_BLOCK_403, "V45.22 封堵 HTML-only 整合使用的 Vercel Insights CDN 腳本"))
    cases.append(TestCase("Privacy: Vercel Analytics Vitals", "https://vitals.vercel-analytics.com/v1/vitals", RES_BLOCK_403, "V45.22 封堵 Vercel Speed Insights 替代性 vitals 回報域名"))
    cases.append(TestCase("Privacy: WebP Tracking Pixel", "https://tracker.example.com/pixel.webp", RES_BLOCK_403, "V45.22 現代圖片格式追蹤像素防護：WebP 偽裝"))
    cases.append(TestCase("Privacy: SVG Tracking Beacon", "https://tracker.example.com/beacon.svg", RES_BLOCK_403, "V45.22 現代圖片格式追蹤像素防護：SVG 偽裝"))

    # --- V45.23 第一方代理遙測偽裝：跨平台分析服務 CDN 封堵 ---
    cases.append(TestCase("Privacy: PostHog US Ingestion", "https://us.i.posthog.com/batch", RES_BLOCK_403, "V45.23 封堵 PostHog 美區事件攝取端點，阻斷第一方代理回傳"))
    cases.append(TestCase("Privacy: PostHog EU Ingestion", "https://eu.i.posthog.com/i/v0/e", RES_BLOCK_403, "V45.23 封堵 PostHog 歐區 v0 事件攝取端點"))
    cases.append(TestCase("Privacy: PostHog US Assets", "https://us-assets.i.posthog.com/static/array.js", RES_BLOCK_403, "V45.23 封堵 PostHog 美區 SDK 靜態腳本 CDN"))
    cases.append(TestCase("Privacy: PostHog EU Assets", "https://eu-assets.i.posthog.com/static/array.js", RES_BLOCK_403, "V45.23 封堵 PostHog 歐區 SDK 靜態腳本 CDN"))
    cases.append(TestCase("Privacy: Simple Analytics CDN", "https://scripts.simpleanalyticscdn.com/latest.js", RES_BLOCK_403, "V45.23 封堵 Simple Analytics 腳本 CDN"))
    cases.append(TestCase("Privacy: Simple Analytics Queue", "https://queue.simpleanalyticscdn.com/noscript.gif", RES_BLOCK_403, "V45.23 封堵 Simple Analytics 無腳本追蹤像素"))
    cases.append(TestCase("Privacy: Simple Analytics Proxy", "https://simpleanalyticsexternal.com/proxy.js", RES_BLOCK_403, "V45.23 封堵 Simple Analytics 外部代理腳本"))
    cases.append(TestCase("Privacy: Fathom CDN Script", "https://cdn.usefathom.com/script.js", RES_BLOCK_403, "V45.23 封堵 Fathom Analytics CDN 追蹤腳本"))
    cases.append(TestCase("Privacy: Pirsch Analytics API", "https://api.pirsch.io/pa.js", RES_BLOCK_403, "V45.23 封堵 Pirsch Analytics API 追蹤腳本"))
    cases.append(TestCase("Privacy: Pirsch Analytics Hit", "https://api.pirsch.io/api/v1/hit", RES_BLOCK_403, "V45.23 封堵 Pirsch Analytics 頁面瀏覽回報端點"))

    # --- V45.24 台灣特有第一方代理遙測偽裝封堵 ---
    cases.append(TestCase("Privacy: Dcard Ads Pixel", "https://pixel.dcard.tw/event?client_id=abc123", RES_BLOCK_403, "V45.24 封堵 Dcard 廣告追蹤像素端點 (台灣最大匿名論壇)"))
    cases.append(TestCase("Privacy: Dcard Ads SDK", "https://assets.dcard.tw/scripts/web-ad-tracking-sdk/latest.js", RES_BLOCK_403, "V45.24 封堵 Dcard 廣告追蹤 SDK 腳本 CDN"))
    cases.append(TestCase("Safe: Dcard Static Assets", "https://assets.dcard.tw/images/logo.svg", RES_ALLOW, "V45.24 確保 Dcard 正常靜態資源 (圖片/CSS) 不被誤殺"))
    cases.append(TestCase("Privacy: Insider Tracking", "https://eva.api.useinsider.com/ins.js?id=10001", RES_BLOCK_403, "V45.24 封堵 Insider 個人化追蹤腳本 (台灣 EVA Air/Carrefour/Watsons 等品牌使用)"))
    cases.append(TestCase("Privacy: Insider API Track", "https://momo.api.useinsider.com/track", RES_BLOCK_403, "V45.24 封堵 Insider 事件回報端點 (台灣 momo 使用)"))
    cases.append(TestCase("Privacy: GrowingIO CDN Script", "https://assets.giocdn.com/2.1/gio.js", RES_BLOCK_403, "V45.24 封堵 GrowingIO 分析腳本 CDN"))
    cases.append(TestCase("Privacy: GrowingIO CDP Script", "https://assets.giocdn.com/cdp/1.0/gio.js", RES_BLOCK_403, "V45.24 封堵 GrowingIO CDP 分析腳本 CDN"))

    # --- V45.25 主流分析平台逃逸 CDN 域名封堵 ---
    cases.append(TestCase("Privacy: Amplitude CDN Script", "https://cdn.amplitude.com/script/abc123key.js", RES_BLOCK_403, "V45.25 封堵 Amplitude 腳本 CDN (從主域名 BLOCK_DOMAINS 逃逸的子域名)"))
    cases.append(TestCase("Privacy: Amplitude EU CDN", "https://cdn.eu.amplitude.com/script/abc123key.js", RES_BLOCK_403, "V45.25 封堵 Amplitude EU 區腳本 CDN"))
    cases.append(TestCase("Privacy: Amplitude API2", "https://api2.amplitude.com/2/httpapi", RES_BLOCK_403, "V45.25 封堵 Amplitude 替代 API 端點 (api2 非 api)"))
    cases.append(TestCase("Privacy: Amplitude Batch API", "https://api2.amplitude.com/batch", RES_BLOCK_403, "V45.25 封堵 Amplitude 批次上傳 API"))
    cases.append(TestCase("Privacy: Amplitude EU API", "https://api.eu.amplitude.com/2/httpapi", RES_BLOCK_403, "V45.25 封堵 Amplitude EU 區 API 端點"))
    cases.append(TestCase("Privacy: Mixpanel CDN", "https://cdn.mxpnl.com/libs/mixpanel-2-latest.min.js", RES_BLOCK_403, "V45.25 封堵 Mixpanel 腳本 CDN (完全不同域名 mxpnl.com)"))
    cases.append(TestCase("Privacy: Mixpanel Decide", "https://decide.mixpanel.com/decide?verbose=1", RES_BLOCK_403, "V45.25 封堵 Mixpanel decide 配置端點"))
    cases.append(TestCase("Privacy: Heap Analytics CDN", "https://cdn.heapanalytics.com/js/heap-abc123.js", RES_BLOCK_403, "V45.25 封堵 Heap 腳本 CDN (不同於 heap.io)"))
    cases.append(TestCase("Privacy: Heap API CDN", "https://cdn.us.heap-api.com/config/abc123.json", RES_BLOCK_403, "V45.25 封堵 Heap API CDN 配置端點"))
    cases.append(TestCase("Privacy: RudderStack CDN", "https://cdn.rudderlabs.com/v1.1/rudder-analytics.min.js", RES_BLOCK_403, "V45.25 封堵 RudderStack SDK CDN (不同於 rudderstack.com)"))
    cases.append(TestCase("Privacy: Segment EU API", "https://eu1.api.segmentapis.com/v1/track", RES_BLOCK_403, "V45.25 封堵 Segment EU API (不同於 segment.com/segment.io)"))

    # --- V45.26 台灣地區擴充：LINE Tag / Treasure Data / Pixnet / 台灣廣告聯播網替代域名 ---
    cases.append(TestCase("Privacy: LINE Tag Script", "https://d.line-scdn.net/n/line_tag/public/release/v1/lt.js", RES_BLOCK_403, "V45.26 精準路徑攔截 LINE Tag 追蹤腳本 (不封鎖整個 line-scdn.net CDN)"))
    cases.append(TestCase("Safe: LINE Sticker CDN", "https://d.line-scdn.net/sticker/12345/main.png", RES_ALLOW, "V45.26 確保 LINE 貼圖/內容 CDN 不被誤殺"))
    cases.append(TestCase("Privacy: LINE Conversion Pixel", "https://tr.line.me/tag.gif?pid=abc123", RES_BLOCK_403, "V45.26 封堵 LINE 轉換追蹤像素端點"))
    cases.append(TestCase("Privacy: Treasure Data CDN", "https://cdn.treasuredata.com/sdk/4.4/td.min.js", RES_BLOCK_403, "V45.26 封堵 Treasure Data JS SDK CDN (台灣企業級 CDP)"))
    cases.append(TestCase("Privacy: Treasure Data Ingest", "https://in.treasuredata.com/js/v3/event/abc123", RES_BLOCK_403, "V45.26 封堵 Treasure Data 資料攝取端點"))
    cases.append(TestCase("Privacy: Treasure Data Alt", "https://cdp.in.treasure-data.com/v1/collect", RES_BLOCK_403, "V45.26 封堵 Treasure Data 替代域名"))
    cases.append(TestCase("Privacy: InsiderOne API", "https://developers.insiderone.com/api/track", RES_BLOCK_403, "V45.26 封堵 Insider 新品牌域名 (繞過 useinsider.com 封鎖)"))
    cases.append(TestCase("Privacy: Tagtoo TW DXP", "https://dxp.tagtoo.com.tw/api/event", RES_BLOCK_403, "V45.26 封堵 Tagtoo 台灣主域名 (僅 tagtoo.co 被封鎖)"))
    cases.append(TestCase("Privacy: Scupio Alt Domain", "https://ad.scupio.net/prebid", RES_BLOCK_403, "V45.26 封堵 Scupio/Bridgewell 替代域名"))
    cases.append(TestCase("Privacy: ClickForce Alt", "https://track.clickforce.net/pixel", RES_BLOCK_403, "V45.26 封堵 ClickForce 替代域名"))
    cases.append(TestCase("Privacy: OneAD OneVision", "https://pixel.onevision.com.tw/track", RES_BLOCK_403, "V45.26 封堵 OneAD OneVision 子品牌追蹤"))
    cases.append(TestCase("Privacy: Pixnet Analytics", "https://s.pixanalytics.com/c.js", RES_BLOCK_403, "V45.26 封堵 Pixnet 部落格分析 CDN 腳本"))
    cases.append(TestCase("Privacy: Pixnet Plugin", "https://referer.pixplug.in/static/r.js", RES_BLOCK_403, "V45.26 封堵 Pixnet 來源追蹤插件"))

    # --- V45.27 阿里雲 SLS 遙測盲區封堵 + Google Play 遙測路徑攔截 ---
    cases.append(TestCase("Privacy: Alibaba SLS Telemetry", "https://zpqy.cn-wulanchabu.log.aliyuncs.com/logstores/web-tracking/track?APIVersion=0.6.0", RES_BLOCK_403, "V45.27 封堵阿里雲 SLS (Simple Log Service) 遙測端點 — 烏蘭察布區域實例"))
    cases.append(TestCase("Privacy: Alibaba SLS Shanghai", "https://myproject.cn-shanghai.log.aliyuncs.com/logstores/access-log/track", RES_BLOCK_403, "V45.27 阿里雲 SLS 萬用字元覆蓋所有區域 (上海實例)"))
    cases.append(TestCase("Privacy: Alibaba SLS Hangzhou", "https://app-analytics.cn-hangzhou.log.aliyuncs.com/logstores/user-behavior/track", RES_BLOCK_403, "V45.27 阿里雲 SLS 使用者行為追蹤 (杭州實例)"))
    cases.append(TestCase("Privacy: Alibaba SLS Global", "https://overseas.ap-southeast-1.log.aliyuncs.com/logstores/events/track", RES_BLOCK_403, "V45.27 阿里雲 SLS 海外區域覆蓋 (新加坡實例)"))
    cases.append(TestCase("Privacy: Alibaba SLS Ingest", "https://data.cn-beijing.sls.aliyuncs.com/logstores/telemetry/track", RES_BLOCK_403, "V45.27 封堵阿里雲 SLS 替代端點 (sls.aliyuncs.com)"))
    cases.append(TestCase("Safe: Alibaba Cloud Non-SLS", "https://oss-cn-hangzhou.aliyuncs.com/bucket/image.jpg", RES_ALLOW, "V45.27 確保阿里雲 OSS 等非 SLS 服務不被誤殺"))
    cases.append(TestCase("Safe: Qianwen AI Whitelist", "https://qianwen.aliyun.com/chat", RES_ALLOW, "V45.27 確保通義千問 AI 硬白名單不受影響 (aliyun.com ≠ aliyuncs.com)"))
    cases.append(TestCase("Privacy: Google Play Telemetry", "https://play.google.com/log?hasfast=true&authuser=0&format=json", RES_BLOCK_403, "V45.27 封堵 Google Play Store 遙測日誌端點 (/log)"))
    cases.append(TestCase("Privacy: Google Play Log Auth", "https://play.google.com/log?hasfast=true&auth=SAPISIDHASH%2Ba182854a&format=json", RES_BLOCK_403, "V45.27 封堵 Google Play 帶 SAPISIDHASH 認證令牌的遙測請求"))
    cases.append(TestCase("Safe: Google Play Store", "https://play.google.com/store/apps/details?id=com.example.app", RES_ALLOW, "V45.27 確保 Google Play 商店正常頁面不被誤殺"))

    # --- V45.28 中國推送 SDK 靜默拋棄升級：防止重試風暴 ---
    cases.append(TestCase("Privacy: JPush SDK Drop", "https://sdk-jmlink.jpush.cn/v1/push?device_id=abc123", RES_DROP_204, "V45.28 極光推送 SDK 升級為 204 靜默拋棄，防止 AlarmManager 重試風暴"))
    cases.append(TestCase("Privacy: JPush User API Drop", "https://user.jpush.cn/v3/device?registration_id=test", RES_DROP_204, "V45.28 極光推送用戶 API 靜默拋棄 (子域名繼承 MAP DROP)"))
    cases.append(TestCase("Privacy: JPush Hash Subdomain Drop", "https://ce3e75d5.jpush.cn/v3/push?uid=test", RES_DROP_204, "V45.28 極光推送動態哈希子域名靜默拋棄"))
    cases.append(TestCase("Privacy: JPush Config Drop", "https://config.jpush.cn/v3/configs?appkey=test", RES_DROP_204, "V45.28 極光推送配置拉取端點靜默拋棄"))
    cases.append(TestCase("Privacy: JPush IO SIS Drop", "https://sis.jpush.io/v1/connect?appkey=test", RES_DROP_204, "V45.32 極光推送 SIS 會話服務 (jpush.io TLD) 靜默拋棄"))
    cases.append(TestCase("Privacy: JPush CN Short Drop", "https://s.jpush.cn/v1/push?rid=test", RES_DROP_204, "V45.32 極光推送短域名已被 jpush.cn 萬用字元覆蓋"))
    cases.append(TestCase("Privacy: Jiguang SDK Drop", "https://sdk.jiguang.cn/v1/report?device=test", RES_DROP_204, "V45.28 極光母品牌 SDK 靜默拋棄"))
    cases.append(TestCase("Privacy: GeTui SDK Drop", "https://gs.getui.com/gbd.action?appid=test", RES_DROP_204, "V45.28 個推 SDK 靜默拋棄 (原 BLOCK_DOMAINS 精確匹配升級)"))
    cases.append(TestCase("Privacy: GeTui Alt Drop", "https://sdk.getui.net/v2/push?cid=test", RES_DROP_204, "V45.28 個推替代域名靜默拋棄"))
    cases.append(TestCase("Privacy: iGexin SDK Drop", "https://sdk.igexin.com/v1/push?appid=test", RES_DROP_204, "V45.28 個推舊品牌 (iGexin) 靜默拋棄"))
    cases.append(TestCase("Privacy: GePush SDK Drop", "https://api.gepush.com/v2/push?token=test", RES_DROP_204, "V45.28 個推推送域名靜默拋棄"))

    # --- V45.29 ChatGLM BDMS 追蹤像素靜默拋棄 ---
    cases.append(TestCase("Privacy: ChatGLM BDMS Pixel Drop", "https://analysis.chatglm.cn/bdms/p.gif?t=1712649600&uid=abc123", RES_DROP_204, "V45.29 智譜清言 BDMS 追蹤像素升級為 204 靜默拋棄，阻斷 SDK 重試風暴"))
    cases.append(TestCase("Privacy: ChatGLM Analytics API Drop", "https://analysis.chatglm.cn/api/v1/event?type=pageview", RES_DROP_204, "V45.29 智譜清言分析 API 端點靜默拋棄"))
    cases.append(TestCase("Privacy: ChatGLM Analytics Collect Drop", "https://analysis.chatglm.cn/collect?data=encoded_payload", RES_DROP_204, "V45.29 智譜清言數據收集端點靜默拋棄"))
    cases.append(TestCase("Safe: ChatGLM Main Service", "https://chatglm.cn/main/alltoolsdetail", RES_ALLOW, "V45.29 確保智譜清言 AI 主服務不受影響 (僅封 analysis. 子域名)"))

    # --- V45.30 微信公眾號遙測精準路徑攔截 ---
    cases.append(TestCase("Privacy: WeChat Article Report Drop", "https://mp.weixin.qq.com/mp/appmsgreport?action=page_time_5s&__biz=MzkwMDU2MTEwMg==&uin=&key=&pass_ticket=&wxtoken=777&devicetype=&clientversion=false", RES_DROP_204, "V45.30 微信公眾號文章閱讀時長回報 (5 秒心跳) 靜默拋棄"))
    cases.append(TestCase("Privacy: WeChat JS Monitor Drop", "https://mp.weixin.qq.com/mp/jsmonitor?idkey=1234_5678&st=1712649600", RES_DROP_204, "V45.30 微信公眾號 JS 效能監控端點靜默拋棄"))
    cases.append(TestCase("Privacy: WeChat WAP Report Drop", "https://mp.weixin.qq.com/mp/wapcommreport?wxtoken=777&report_type=1", RES_DROP_204, "V45.30 微信公眾號 WAP 通用遙測回報靜默拋棄"))
    cases.append(TestCase("Privacy: WeChat Appmsg Report Variant", "https://mp.weixin.qq.com/mp/appmsgreport?action=page_end&__biz=MzkwMDU2MTEwMg==", RES_DROP_204, "V45.30 微信文章回報 action 變體 (page_end) 同樣攔截"))
    cases.append(TestCase("Safe: WeChat Article Content", "https://mp.weixin.qq.com/s/AbCdEfGhIjKlMnOpQrStUv", RES_ALLOW, "V45.30 確保微信公眾號文章內容正常瀏覽不受影響"))
    cases.append(TestCase("Safe: WeChat Article Profile", "https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=MzkwMDU2MTEwMg==", RES_ALLOW, "V45.30 確保微信公眾號主頁不被誤殺"))

    # --- V45.36 優先級倒置修復與白名單複合性邊界測試 ---
    # 核心迴歸：agirls.aotter.net 同時命中 HARD_WHITELIST.WILDCARDS 與 BLOCK_DOMAINS_WILDCARDS(aotter.net)
    cases.append(TestCase("BugFix: HardWL vs BlockDomain (agirls.aotter.net)", "https://agirls.aotter.net/post/2026-test-article", RES_ALLOW, "V45.36 硬白名單放行權重高於萬用字元網域封殺，修正優先級倒置"))
    cases.append(TestCase("BugFix: HardWL Subdomain vs BlockDomain", "https://cdn.agirls.aotter.net/images/cover.jpg", RES_ALLOW, "V45.36 硬白名單萬用字元子域名繼承放行，不受 aotter.net 封殺影響"))
    cases.append(TestCase("BugFix: BlockDomain Still Works (aotter.net)", "https://track.aotter.net/event?uid=abc", RES_BLOCK_403, "V45.36 非白名單的 aotter.net 子域名仍正確封殺"))
    cases.append(TestCase("BugFix: BlockDomain Exact (aotter.net)", "https://aotter.net/sdk/v3", RES_BLOCK_403, "V45.36 aotter.net 本身不在硬白名單，應封殺"))
    # 複合性邊界：其他同時存在於 HARD_WHITELIST 與 BLOCK_DOMAINS 的域名
    cases.append(TestCase("Matrix: HardWL Priority (sendgrid.net)", "https://email.sendgrid.net/wf/click?upn=test", RES_ALLOW, "V45.36 sendgrid.net 硬白名單覆蓋潛在封殺"))
    # AbsoluteBypass 優先級驗證
    cases.append(TestCase("Matrix: AbsBypass vs BlockDomain", "https://api.ecpay.com.tw/track?fbclid=test", RES_ALLOW, "V45.36 絕對放行優先於網域封殺"))
    # SoftWhitelist 語意回歸驗證：不再作為 block 的 guard，僅用於路徑掃描豁免
    cases.append(TestCase("Matrix: SoftWL No Block Guard", "https://duckduckgo.com/tracking-pixel.gif", RES_BLOCK_403, "V45.36 軟白名單不再繞過網域封殺（duckduckgo 非 blocked 但 path 命中 L1）"))

    # --- V45.37 Naver 廣告遞送引擎封鎖 + 遙測靜默拋棄 ---
    cases.append(TestCase("Safe: Naver Main Service", "https://m.naver.com/", RES_ALLOW, "V45.37 Naver 主服務正常瀏覽不受廣告與遙測規則干擾"))
    cases.append(TestCase("AdBlock: Naver GFP Ad API (Subdomain)", "https://nam.veta.naver.com/gfp/v1?u=m_naver_home_feed", RES_BLOCK_403, "V45.37 Naver GFP 廣告遞送 API 命中 veta.naver.com 萬用字元封殺"))
    cases.append(TestCase("Privacy: Naver nlog Telemetry Drop", "https://nlog.naver.com/log/event", RES_DROP_204, "V45.37 Naver 遙測日誌 MAP DROP 全域靜默拋棄，防止 SDK 重試風暴"))
    cases.append(TestCase("Privacy: Naver nlog Subdomain Drop", "https://sub.nlog.naver.com/api/v1", RES_DROP_204, "V45.37 nlog.naver.com 子域名繼承 MAP DROP 規則"))
    cases.append(TestCase("AdBlock: Naver GFP Static Disguise", "https://nam.veta.naver.com/gfp/v1/banner.jpg", RES_BLOCK_403, "V45.37 網域層級封殺優先於 .jpg 靜態副檔名豁免，偽裝靜態資源無法逃逸"))

    # --- V45.38 Naver Ad Delivery Engine + Client Performance Tracking ---
    cases.append(TestCase("AdBlock: Naver Ad Delivery Engine", "https://ader.naver.com/v1/ygM_hm75gBObJZcEnY-MlmUqPOJXWIHDnBwWo8S1W37WrgvKjJjlbt08n9QtXtEACOQHfnEMzQ83MO7xOZokzy-Ez0HoJ-NO3lAdeho_DXzfG0NII0v6xEtAhxIM6hik", RES_BLOCK_403, "V45.38 Naver 廣告遞送伺服器 /v1/[哈希Token] 精確封鎖"))
    cases.append(TestCase("Privacy: Naver Client Logger Drop", "https://ncpt.naver.com/client-logger/accessLog", RES_DROP_204, "V45.38 Naver 用戶端效能追蹤 /client-logger/ 路徑精準 204 DROP"))
    cases.append(TestCase("AdBlock: Naver ader Static Disguise", "https://ader.naver.com/assets/banner.png", RES_BLOCK_403, "V45.38 廣告遞送伺服器偽裝靜態資源無法逃逸，網域封殺優先"))
    cases.append(TestCase("Safe: Naver ncpt Non-Telemetry Path", "https://ncpt.naver.com/api/config", RES_ALLOW, "V45.38 ncpt.naver.com 非遙測路徑不命中 /client-logger/ 規則，正常放行"))

    # --- V45.39 Naver 追蹤基礎設施全面封堵 ---
    # 腳本層
    cases.append(TestCase("AdBlock: Naver WCS Script CDN", "https://wcs.naver.net/wcslog.js", RES_BLOCK_403, "V45.39 Naver Analytics SDK 腳本 CDN 封鎖 (AdGuard 同款規則 ||wcs.naver.net/wcslog.js)"))
    cases.append(TestCase("AdBlock: Naver WCS Script Versioned", "https://wcs.naver.net/rc-0.7.0-beta/wcslog.js", RES_BLOCK_403, "V45.39 版本化 wcslog.js 路徑同樣命中 BLOCK_DOMAINS 封殺"))
    # 資料收集層 — wcs.naver.com
    cases.append(TestCase("Privacy: Naver WCS Pixel Drop", "https://wcs.naver.com/m?u=https%3A%2F%2Fnaver.com&sr=1920x1080&bw=1440", RES_DROP_204, "V45.39 Naver Analytics 追蹤像素 /m (image/gif) 精準 DROP"))
    cases.append(TestCase("Privacy: Naver WCS Analytics POST Drop", "https://wcs.naver.com/b", RES_DROP_204, "V45.39 Naver Analytics 分析提交端點 /b (POST 204) 精準 DROP"))
    # 資料收集層 — lcs.naver.com
    cases.append(TestCase("Privacy: Naver LCS Performance Telemetry Drop", "https://lcs.naver.com/m?u=https%3A%2F%2Fcomic.naver.com&navigationStart=1712649600", RES_DROP_204, "V45.39 Naver LCS 效能計時遙測 /m 端點 DROP (navigationStart 等 DOMTiming 資料)"))
    cases.append(TestCase("Safe: Naver LCS Non-Telemetry Path", "https://lcs.naver.com/api/v2/config", RES_ALLOW, "V45.39 lcs.naver.com 非遙測路徑不命中 /m 規則，保留可用性"))
    # 平台層 — analytics.naver.com
    cases.append(TestCase("AdBlock: Naver Analytics Platform", "https://analytics.naver.com/v1/collect?site=test", RES_BLOCK_403, "V45.39 Naver Analytics 平台端點封鎖"))
    # 購物/行動服務層
    cases.append(TestCase("Privacy: Naver Shopping Cologger Drop", "https://cologger.shopping.naver.com/v1/log?event=view", RES_DROP_204, "V45.39 Naver 購物行為日誌回傳 DROP"))
    cases.append(TestCase("Privacy: Naver Shopping CR Conversion Drop", "https://cr.shopping.naver.com/conversion/track?orderId=abc123", RES_DROP_204, "V45.39 Naver 購物轉換追蹤 DROP (明確由使用者指定封鎖)"))
    cases.append(TestCase("Privacy: Naver Mobile Inspector Drop", "https://inspector-collector.m.naver.com/collect?type=perf", RES_DROP_204, "V45.39 Naver 行動端效能資料收集器 DROP"))

    # --- V45.40 Naver 廣告腳本 + BizCatcher 點擊追蹤封鎖 ---
    cases.append(TestCase("AdBlock: Naver Maps Ad Script", "https://ssl.pstatic.net/adimg3.search/adpost/js/ad.js", RES_BLOCK_403, "V45.40 封鎖 Naver Maps 廣告點擊追蹤腳本 ad.js，切斷廣告歸因鏈路"))
    cases.append(TestCase("Privacy: Naver BizCatcher Click Drop", "https://api-biz-catcher.naver.com/api/v1/callInfos/add?adId=123&bizType=LOCAL", RES_DROP_204, "V45.40 靜默拋棄 Naver BizCatcher 廣告點擊/通話互動遙測"))
    cases.append(TestCase("Safe: pstatic SPI Social Plugin", "https://ssl.pstatic.net/spi/js/release/ko_KR/splugin.m.js?1480556", RES_ALLOW, "V45.40 pstatic.net /spi/ 社交外掛為正常資源，不受 /adimg3.search/ 路徑封鎖影響"))
    cases.append(TestCase("Safe: pstatic Static Asset", "https://ssl.pstatic.net/static/common/img/naver_logo.png", RES_ALLOW, "V45.40 pstatic.net /static/ 通用靜態資源正常放行"))

    # --- V45.41 Naver Maps 廣告圖片 CDN + NTM 標籤管理器封鎖 ---
    # Apollo State 逆向分析：RestaurantAdSummary.adImages → searchad-phinf.pstatic.net
    cases.append(TestCase("AdBlock: Naver SearchAd Photo CDN", "https://searchad-phinf.pstatic.net/MjAyMjExMDRfMTUy/MDAxNjY3NTM2NjIyMDYx.png", RES_BLOCK_403, "V45.41 Naver 搜尋廣告圖片 CDN 封鎖 — RestaurantAdSummary.adImages 圖片來源，斷開廣告卡片視覺呈現"))
    # ntm.pstatic.net = Naver Tag Manager（Naver 版 GTM），防止廣告/分析標籤動態注入
    cases.append(TestCase("Privacy: Naver NTM Tag Manager Drop", "https://ntm.pstatic.net/scripts/ntm_c92712568d67.js", RES_DROP_204, "V45.41 Naver Tag Manager 標籤管理器腳本 DROP — 防止廣告/遙測標籤動態注入"))

    # --- V45.44 Ghostery CDN filter list 資源豁免 ---
    # URL1: /ublock-badware/ 含 PATH_BLOCK 關鍵字 'adware' 子字串（b+adware）→ 403 Blocked by Keyword
    # URL2: /trackerdbMv3/ 含 CRITICAL_PATH_GENERIC '/track' 子字串 → 403 Blocked by L1
    cases.append(TestCase("BugFix: Ghostery filter list JSON", "https://cdn.ghostery.com/adblocker/configs/trackerdbMv3/allowed-lists.json", RES_ALLOW, "V45.44 /trackerdbMv3/ 含 '/track' 子串命中 criticalPathScanner (L1)；PATH_EXEMPTIONS /adblocker/ 短路豁免"))
    cases.append(TestCase("BugFix: Ghostery diff resource", "https://cdn.ghostery.com/adblocker/resources/ublock-badware/112a64e240606b34b114113a715020b1915d79a279ac317f28796951f9aec048/diffs/d094e59955e7ecf554b128dd1232d29dcbe3e5c304c4e14a122138b933f102fa", RES_ALLOW, "V45.44 /ublock-badware/ 含 PATH_BLOCK 'adware' 子字串（b+adware 命中）→ 403 Blocked by Keyword；PATH_EXEMPTIONS /adblocker/ 短路豁免"))

    # --- V45.42 citiesocial Headless API /collection/ 誤殺修正 ---
    # 雙重保險：DROP 移除 'collect'/'collect?' + PATH_EXEMPTIONS 豁免 citiesocial.com /collection/
    # 場景 A：無追蹤參數 → PATH_EXEMPTION 命中後 _performCleaning 無變更 → 直接放行
    cases.append(TestCase("BugFix: citiesocial collection no-param passthrough", "https://www.citiesocial.com/collection/popular", RES_ALLOW, "V45.42 /collection/ 路徑含 'collect' 子串；PATH_EXEMPTIONS 豁免後無參數直接放行，不觸發 DROP 204"))
    # 場景 B：帶追蹤參數 → PATH_EXEMPTION 命中後流入 _performCleaning；api. 子域名升級為 REWRITE 靜默剝離
    cases.append(TestCase("BugFix: citiesocial API collection silent rewrite", "https://api.citiesocial.com/collection/products?utm_source=ig&fbclid=test", RES_REWRITE, "V45.42 api.citiesocial.com /collection/ 帶追蹤參數 → PATH_EXEMPTION 豁免 + api. 子域名觸發靜默重寫（REWRITE），追蹤參數剝離不暴露 302"))

    # --- V45.46 高德地圖 (amap.com) 遙測端點封鎖 ---
    cases.append(TestCase("Privacy: Amap FP Location Report Drop", "https://fp.amap.com/ws/shield/location/fp/report?ent=2&csid=5DA6023F-B342-4B5F-94C7-0490BBE3FB05", RES_DROP_204, "V45.46 高德地圖設備指紋上報端點 204 靜默拋棄，防止 SDK 重試風暴"))
    cases.append(TestCase("Privacy: Amap H5 Log Drop", "https://awaken.amap.com/ws/h5_log?ent=2&csid=031B84E0-D5B5-4C82-B828-3BB9FD7F6E80", RES_DROP_204, "V45.46 高德地圖 H5 Web 日誌端點 204 靜默拋棄"))
    cases.append(TestCase("Privacy: Amap V1 Log Drop", "https://m5.amap.com/ws/shield/nest/updatable/v1/log?ent=2&csid=26AE456B-BD00-4994-9C1A-725F8BA54116", RES_DROP_204, "V45.46 高德地圖 /v1/log 遙測端點 204 靜默拋棄；CRITICAL_PATH_GENERIC /v1/logs 原有規則差一個 s 而漏網"))
    cases.append(TestCase("AdBlock: Amap Alimama Splash Ad Block", "https://m5.amap.com/ws/valueadded/alimama/splash_screen?ent=2&csid=6C2C520C-E6E9-4805-95C2-C57F33A8931B", RES_BLOCK_403, "V45.46 阿里媽媽開屏廣告請求 403 封鎖；alimama.com 僅在 BLOCK_DOMAINS 做域名比對，路徑中的 /alimama/ 原無規則覆蓋"))
    cases.append(TestCase("Privacy: Amap Boot Event Drop", "https://m5.amap.com/ws/feature/preheat/bootevent?ent=2", RES_DROP_204, "V45.46 高德地圖啟動事件上報 204 靜默拋棄"))
    cases.append(TestCase("Privacy: Amap Device Reporting Drop", "https://m5-zb.amap.com/ws/security/account/device_reporting?ent=2&csid=55FFE722-0038-49A4-A3B4-136DDEB2EC64", RES_DROP_204, "V45.46 高德地圖設備指紋/ID 上報 204 靜默拋棄；PATH_BLOCK /reporting/ 需前後斜線，_reporting 底線前綴原本漏網"))
    cases.append(TestCase("Privacy: Amap Stream Upload Drop", "https://m5-x.amap.com/ws/shield/amapstream/upload?ent=2&is_bin=1&csid=82F9F301-0B5C-41D7-8CAC-A05BF9603E75", RES_DROP_204, "V45.46 高德地圖加密二進位串流上傳 204 靜默拋棄（is_bin=1）"))
    cases.append(TestCase("Privacy: Amap ADIU Fingerprint Core Drop", "https://adiu.amap.com/ws/device/adiu?ent=2&csid=AA01", RES_DROP_204, "補齊 ADIU 設備硬體指紋核心通道，避免跨應用輪廓追蹤"))
    cases.append(TestCase("Privacy: Amap Logs Batch Drop", "https://logs.amap.com/ws/log/upload?batch=1", RES_DROP_204, "補齊 logs.amap.com 大批次遙測上報通道"))
    cases.append(TestCase("Privacy: Amap Dualstack Logs Drop", "https://dualstack-logs.amap.com/ws/log/upload?ipv6=1", RES_DROP_204, "補齊 dualstack-logs.amap.com IPv6/雙棧備援遙測通道"))
    cases.append(TestCase("AdBlock: Amap AOS Nogw Alimama Block", "https://amap-aos-info-nogw.amap.com/ws/aos/alimama/splash_screen?ent=2", RES_BLOCK_403, "封鎖阿里媽媽 nogw 備援開屏廣告路徑"))
    cases.append(TestCase("Privacy: Amap WB Channel Attribution Drop", "https://wb.amap.com/channel.php?source=app&deep_link=1", RES_DROP_204, "封鎖安裝歸因與導流追蹤入口 /channel.php"))
    cases.append(TestCase("Privacy: AMDC Mobile Dispatch Drop", "https://amdc.m.taobao.com/amdc/mobileDispatch", RES_DROP_204, "封鎖 AMDC HTTPDNS 前置調度與網路特徵回傳通道"))
    cases.append(TestCase("Privacy: AMDC Direct IP Mobile Dispatch Drop", "http://139.95.0.151/amdc/mobileDispatch?appkey=34400722&v=6.5&appVersion=6.9.1&cv=1", RES_DROP_204, "V45.94 IP 直連 AMDC mobileDispatch 204 DROP；避免以明文 IP 繞過 amdc.m.taobao.com 域名規則"))

    # --- V45.47 WOWPASS 韓國旅遊預付卡 App 遙測封鎖 ---
    cases.append(TestCase("Privacy: WOWPASS Log Endpoint Drop", "https://log.wowpass.io/api/v1/log", RES_DROP_204, "V45.47 WOWPASS App 私有遙測端點 DROP；/api/v1/log 尾無 s 漏網 CRITICAL_PATH_GENERIC，/v1/log 通用規則有誤殺 /v1/login 風險，改以 log.wowpass.io 域名層全域 DROP"))

    # --- V45.48 Airbridge (AB180) 韓國主流 MMP 歸因追蹤 SDK 封鎖 ---
    cases.append(TestCase("Privacy: Airbridge Attribution API Drop", "https://api.airbridge.io/events/v1/apps/wowpass/mobile-app/open", RES_DROP_204, "V45.48 Airbridge 歸因與 S2S 事件 API 204 靜默拋棄，防止 SDK 重試風暴"))
    cases.append(TestCase("Privacy: Airbridge Core Bridge API Drop", "https://core.airbridge.io/index/wowpass/default", RES_DROP_204, "V45.48 Airbridge Bridge page API 204 靜默拋棄"))
    cases.append(TestCase("AdBlock: Airbridge Web SDK Block", "https://static.airbridge.io/sdk/latest/airbridge.min.js", RES_BLOCK_403, "V45.48 Airbridge Web SDK JS 403 封鎖；airbridge.io wildcards 覆蓋所有靜態 CDN 子域名"))
    cases.append(TestCase("AdBlock: Airbridge Per-App Subdomain Block", "https://wowpass.airbridge.io/open", RES_BLOCK_403, "V45.48 Airbridge per-app Universal Link / deep link 子域名 403 封鎖"))
    cases.append(TestCase("AdBlock: Airbridge Tracking Link Block", "https://abr.ge/@wowpass/instagram", RES_BLOCK_403, "V45.48 Airbridge 追蹤短連結域名 abr.ge 403 封鎖，切斷點擊歸因"))

    # --- V45.49 高德地圖搜尋廣告 POI 端點封鎖 ---
    cases.append(TestCase("AdBlock: Amap Search POI Ad Block", "https://m5.amap.com/ws/shield/search_poi/tips_adv?ent=2&in=MqNRFU7dpqjuU2%2BJudnw&csid=96ACEAF2-4C21-42B7-8C19-96DFE64D49CB", RES_BLOCK_403, "V45.49 高德地圖搜尋結果廣告 POI 注入端點 403 封鎖；tips_adv = advertisement tips，in= 夾帶加密廣告投放資料"))
    # --- V45.50 多平台遙測與廣告端點補強 ---
    cases.append(TestCase("Privacy: Amap AMC Conv Operate Drop", "https://m5.amap.com/ws/amc/server/conv/operate?ent=2&csid=670A8E55-846A-4CB1-87AB-DBC9A4D71F28", RES_DROP_204, "V45.50 高德 AMC (Amap Marketing Cloud) 轉化追蹤 conv/operate 端點 204 DROP，切斷轉化事件回傳"))
    cases.append(TestCase("Privacy: Amap Center AMC Conv Drop", "https://center.amap.com/ws/amc/server/conv/raise_list?ent=2&csid=5B965901-0334-485E-98C1-065530502478", RES_DROP_204, "V45.50 center.amap.com AMC raise_list 廣告轉化清單拉取端點 204 DROP"))
    cases.append(TestCase("AdBlock: Coupang cmapi ad-info Block", "https://cmapi.tw.coupang.com/modular/v1/pages/53/ad-info?responseType=FLATTENED", RES_BLOCK_403, "V45.50 Coupang cmapi modular 廣告 POI 注入端點 403 封鎖（廣告資訊回傳接口）"))
    cases.append(TestCase("Privacy: Alibaba APlus Analytics CDN Block", "https://g.alicdn.com/alilog/s/8.15.25/plugin/aplus_client.js", RES_BLOCK_403, "V45.50 阿里巴巴 APlus 分析 SDK CDN 腳本 g.alicdn.com /alilog/ 路徑 403 封鎖"))
    cases.append(TestCase("Privacy: PostHog Registry Drop", "https://prodregistryv2.org/v1/rgstr?k=client-jGsou7hG3B4NmNew53QhE2fmdMo5Z2nIXNYMIPJl1FI&st=javascript-client-react&sv=3.25.3", RES_DROP_204, "V45.50 PostHog 分析 SDK 登記端點 /v1/rgstr 204 DROP（javascript-client-react SDK 事件上報）"))
    cases.append(TestCase("Privacy: ChatGPT CES v1 m Drop", "https://chatgpt.com/ces/v1/m", RES_DROP_204, "V45.50 ChatGPT Client Event Service /ces/v1/m 遙測端點 204 DROP"))
    cases.append(TestCase("Privacy: ChatGPT CES v1 t Drop", "https://chatgpt.com/ces/v1/t", RES_DROP_204, "V45.50 ChatGPT Client Event Service /ces/v1/t 追蹤端點 204 DROP"))
    cases.append(TestCase("BugFix: ChatGPT Codex Cloud Settings Entry Pass", "https://chatgpt.com/codex/cloud/sett", RES_ALLOW, "V45.93 ChatGPT Codex Cloud 設定入口 PATH_EXEMPTIONS 精準放行；不影響 CES 遙測端點封鎖"))
    cases.append(TestCase("AdBlock: Naver Papago Promotions Block", "https://apis.naver.com/papago/papago_app/promotions?appVer=1.11.9&locale=zh-TW&os=ios", RES_BLOCK_403, "V45.50 Naver Papago 翻譯 App 推廣/廣告內容 API 403 封鎖"))
    cases.append(TestCase("Safe: Coupang OAuth2 Authorize (full)", "https://member.tw.coupang.com/stepup/authorize?redirect_uri=coupang%3A%2Foauth2redirect&scope=offline%20openid%20core&audience=https%3A%2F%2Fwww.tw.coupang.com&log_info=%7B%22uuid%22%3A%2233B2CBE1%22%7D&client_id=441c99ae-26f9-4e4e-903f-dc5886fe0a9a&code_challenge=JeR-MPNo9Q&state=abc", RES_ALLOW, "V45.51 BugFix: audience/uuid 等 PATH_BLOCK 關鍵字出現在 OAuth 查詢參數中誤殺；member.tw.coupang.com 加入 OAUTH_SAFE_HARBOR_DOMAINS 完全豁免"))
    # --- V45.52 ByteDance Rangers SDK 精準豁免 / V45.94 指定子域封鎖 ---
    cases.append(TestCase("Privacy: ByteDance Rangers SDK CDN Block", "https://lf3-data.volccdn.com/obj/data-static/log-sdk/collect/5.0/collect-rangers-v5.1.12.js", RES_BLOCK_403, "V45.94 lf3-data.volccdn.com 指定子域封鎖；覆蓋 volccdn.com /data-static/log-sdk/ PATH_EXEMPTIONS"))
    cases.append(TestCase("Privacy: snssdk Rangers Data Block", "https://mon.snssdk.com/monitor/collect?app_id=123", RES_BLOCK_403, "V45.52 snssdk.com wildcard 封鎖 Rangers SDK mon. 資料回傳主通道（SDK 載入後無法上傳行為資料）"))
    cases.append(TestCase("Privacy: snssdk Log Upload Block", "https://log.snssdk.com/v2/api/ranger/log?aid=123", RES_BLOCK_403, "V45.52 snssdk.com wildcard 封鎖 Rangers SDK log. 日誌上傳端點"))
    # --- V45.53 高德 gbfs 遙測 + DeepSeek IP 地理查詢 ---
    cases.append(TestCase("Privacy: Amap gbfs BatchCalc Location Drop", "https://m5.amap.com/ws/feature/gbfs/batchCalcByFeatureCode/aloc?ent=2&in=ZrE7Y0A0&csid=F1A1612C-1274-41AA-A0A2-76617C0D15DC", RES_DROP_204, "V45.53 高德地圖 gbfs batchCalcByFeatureCode/aloc 地理遙測上報端點 204 DROP（csid 設備指紋 + 加密 in= 資料包）"))
    cases.append(TestCase("Privacy: DeepSeek IP Country Drop", "https://chat.deepseek.com/api/v0/ip_to_country_code", RES_DROP_204, "V45.53 DeepSeek IP→國家碼地理位置查詢端點 204 DROP；chat.deepseek.com 首次加入 CRITICAL_PATH_MAP"))
    # --- V45.54 高德 AOS 語音 IP 查詢 ---
    cases.append(TestCase("Privacy: Amap AOS Voice IP Info Drop", "https://m5.amap.com//ws/aos/voice/ip_info/?ent=2&in=634Y3JrLy0t6W2vK&csid=78220BCE-D0FF-4108-86B4-F502274CD048", RES_DROP_204, "V45.54 高德 AOS 語音 IP 資訊端點 204 DROP；雙斜線 //ws/ 為請求 bug，substring match 仍命中 /ws/aos/voice/ip_info/"))
    # --- V45.55 Tiara stat 補漏 + zztfly.com ---
    cases.append(TestCase("Privacy: Kakao Tiara Stat Block", "https://stat.tiara.daum.net/stat?A=D&brs=SAFARI&os=IOS", RES_BLOCK_403, "V45.55 Kakao Tiara 分析 SDK stat 統計端點封鎖；track. 已封鎖，stat. 補漏"))
    cases.append(TestCase("AdBlock: Kakao SSP Bimp Block", "https://tr.ds.kakao.com/ssp/bimp?enc=test&signature=test", RES_BLOCK_403, "V45.94 Kakao SSP bimp 廣告曝光/競價追蹤端點封鎖"))
    cases.append(TestCase("Privacy: Daum Tessera Pixel Block", "https://t1.daumcdn.net/tessera/s.gif", RES_BLOCK_403, "V45.94 Daum/Kakao tessera 追蹤像素精準路徑封鎖，不整域封鎖 daumcdn CDN"))
    cases.append(TestCase("Privacy: zztfly Device Client Block", "https://devc.zztfly.com/api/v1/device/register", RES_BLOCK_403, "V45.55 zztfly.com 中國行動 SDK 設備識別端點封鎖"))
    cases.append(TestCase("Privacy: zztfly Config Client Block", "https://cfgc.zztfly.com/config/fetch?appid=123", RES_BLOCK_403, "V45.55 zztfly.com SDK 設定拉取端點封鎖"))
    # --- V45.56 Google growth-pa 成長分析端點 ---
    cases.append(TestCase("Privacy: Google growth-pa Block", "https://growth-pa.googleapis.com/v1/growthlogs", RES_BLOCK_403, "V45.56 Google growth-pa.googleapis.com 成長分析端點封鎖；與 crashlyticsreports-pa / firebaselogging-pa 同屬 PRIORITY_BLOCK_DOMAINS -pa 系列"))
    cases.append(TestCase("Privacy: Google ogads-pa Block", "https://ogads-pa.googleapis.com/$rpc/google.internal.onegoogle.asyncdata.v1.AsyncDataService/GetAsyncData", RES_BLOCK_403, "V46.43 ogads-pa.googleapis.com 納入 PRIORITY_BLOCK_DOMAINS；Google -pa 系列中偏廣告/個人化 async data 端點應於 host-level 直接 403 封鎖"))
    # --- V46.44 Uber Payments 功能 API 誤封修正 ---
    cases.append(TestCase("BugFix: Uber Payments Get Transactions Pass", "https://payments.uber.com/api/getTransactions?key=production_ocjkzdicu3exsfea&device=iphone&clientVersion=6.327.10001&clientName=eats&deviceOS=18.7.1&deviceID=31B7766B-6A4F-4246-ADCD-CB88CB1E989C&clientID=com.ubercab.UberEats&deviceIds=advertiserId%3A00000000-0000-0000-0000-000000000000%2CadvertiserTrackingEnabled%3A0%2CuberId%3A31B7766B-6A4F-4246-ADCD-CB88CB1E989C%2CvendorId%3A3B671F50-3BE3-44A7-8DBB-8EEC62171C14%2CiCloudToken%3A%7Blength%20%3D%2020%2C%20bytes%20%3D%200xca2e2b598d84f7194704763f40a8dcdbd96678ce%7D&deviceLanguage=zh_TW&localeCode=zh-TW", RES_ALLOW, "V46.44 payments.uber.com /api/getTransactions 加入 PATH_EXEMPTIONS；修正 query 內 advertiserId / advertiserTrackingEnabled 被 PATH_BLOCK 裸字串誤封"))
    cases.append(TestCase("BugFix: Uber Payments Wallet Cycling Config Pass", "https://payments.uber.com/api/walletCyclingConfigGet?key=production_ocjkzdicu3exsfea&device=iphone&clientVersion=6.327.10001&clientName=eats&deviceOS=18.7.1&deviceID=31B7766B-6A4F-4246-ADCD-CB88CB1E989C&clientID=com.ubercab.UberEats&deviceIds=advertiserId%3A00000000-0000-0000-0000-000000000000%2CadvertiserTrackingEnabled%3A0%2CuberId%3A31B7766B-6A4F-4246-ADCD-CB88CB1E989C%2CvendorId%3A3B671F50-3BE3-44A7-8DBB-8EEC62171C14%2CiCloudToken%3A%7Blength%20%3D%2020%2C%20bytes%20%3D%200xca2e2b598d84f7194704763f40a8dcdbd96678ce%7D&deviceLanguage=zh_TW&localeCode=zh-TW", RES_ALLOW, "V46.44 payments.uber.com /api/walletCyclingConfigGet 加入 PATH_EXEMPTIONS；修正 query 內 advertiserId / advertiserTrackingEnabled 被 PATH_BLOCK 裸字串誤封"))
    # --- V46.45 / V46.46 Uber Payments 事件端點誤封修正 ---
    cases.append(TestCase("BugFix: Uber Payments _events Pass", "https://payments.uber.com/_events", RES_ALLOW, "V46.45 payments.uber.com /_events 加入 PATH_EXEMPTIONS；修正被泛用 /_events L1 規則誤封"))
    cases.append(TestCase("BugFix: Uber Payments events Pass", "https://payments.uber.com/events?key=production_qaq1kwevjhkwbpec", RES_ALLOW, "V46.46 payments.uber.com /events 加入 PATH_EXEMPTIONS；修正被泛用 /events L1 規則誤封"))
    # --- V45.57 高德 adashx.ut + qchannel01.cn ---
    cases.append(TestCase("Privacy: Amap adashx UT Ad Analytics Drop", "https://adashx.ut.amap.com/api/track/event", RES_DROP_204, "V45.57 高德地圖 UT 廣告看板遙測 DROP；adashx = ad dashboard X；ut.amap.com 為 UserTracker 子域，同系列 adiu/logs/cgicol 全域 DROP"))
    cases.append(TestCase("Privacy: qchannel01 Tracking Block", "https://i.qchannel01.cn/track?channel=abc&uid=123", RES_BLOCK_403, "V45.57 qchannel01.cn 中國渠道追蹤域名封鎖；BLOCK_DOMAINS_WILDCARDS 覆蓋 i./www. 等所有子域名"))
    # --- V45.95 qchannel03.cn ---
    cases.append(TestCase("Privacy: qchannel03 Tracking Block", "https://i.qchannel03.cn/combine?akey=gdios-16.16.6&u=enc", RES_BLOCK_403, "V45.95 qchannel03.cn 中國渠道歸因追蹤封鎖；akey=gdios 為 iOS 平台標識，u= 加密用戶 ID；BLOCK_DOMAINS_WILDCARDS 同 qchannel01.cn"))
    cases.append(TestCase("Privacy: Amap CGI Collector Drop", "https://cgicol.amap.com/collect?module=legacy", RES_DROP_204, "封鎖舊世代 CGI 行為採集通道"))
    # --- V45.58 Amap optimus-ads + AutoNavi store.is ---
    cases.append(TestCase("Privacy: Amap Optimus Ads Drop", "https://optimus-ads.amap.com/api/ads/recommend", RES_DROP_204, "V45.58 高德地圖廣告最佳化系統 DROP；optimus = 最佳化，ads 明示廣告用途，CRITICAL_PATH_MAP 全域 DROP"))
    cases.append(TestCase("Privacy: AutoNavi Store IS Drop", "https://store.is.autonavi.com/api/store/track?sid=abc", RES_DROP_204, "V45.58 AutoNavi 門店追蹤 API DROP；V45.96 MAP 縮窄為 DROP:/api/，精準封鎖追蹤端點"))
    # --- V45.96 store.is.autonavi.com /showpic/ BugFix ---
    cases.append(TestCase("BugFix: AutoNavi Store Showpic Pass", "https://store.is.autonavi.com/showpic/5649bb5f17601c540000001027178322?type=pic&operate=resize&w=470", RES_ALLOW, "V45.96 門店照片 CDN 誤封修正；MAP 從 DROP:/ 縮窄為 DROP:/api/，/showpic/ 不再命中，type=pic&operate=resize 純 CDN 圖片服務自然通過"))
    # --- V45.59 Naver NELO 外部日誌收集器 ---
    cases.append(TestCase("Privacy: Naver NELO External Collector Drop", "https://kr-col-ext.nelo.navercorp.com/v2/log", RES_DROP_204, "V45.59 Naver 企業日誌平台 NELO 外部採集節點 DROP；kr=韓國區、col=collector、ext=external；與 inspector-collector.m.naver.com 同系列"))
    cases.append(TestCase("Privacy: Amap Grid Heatmap Drop", "https://grid.amap.com/grid/heatmap/upload?tile=13", RES_DROP_204, "封鎖網格化地理熱區與行為分析上報"))
    # --- V45.60 Amap BMD 廣告圖磚 ---
    cases.append(TestCase("AdBlock: Amap BMD Ad Tile Drop", "https://render-prod-tile.amap.com/ws/render/bmd/tile?version=1777378798&tileType=6&tileId=3940726194844848&lang=zh-Hans&adiu=PnVF7RFnFbzclTCc6KwUMvKb2sZLsCIIh5fx1qD1ELXiiSM1", RES_DROP_204, "V45.60 高德地圖 BMD 廣告覆蓋圖磚 DROP；Brand/Marketing Display 廣告疊加層；adiu= 廣告設備 ID + tileType=6 確認廣告類型"))
    # --- V45.61 m5-zb 車機效能規則遙測 + BMD 備援 CDN ---
    cases.append(TestCase("Privacy: Amap m5-zb Car Performance Rules Drop", "https://m5-zb.amap.com/ws/car/user/performance/rules?ent=2&csid=C564D4E4-B39B-4A4C-867B-795EB9A8A4AE", RES_DROP_204, "V45.61 高德地圖車機用戶效能規則遙測 DROP；in= 加密遙測包 + csid= 設備指紋，與 device_reporting 同屬 m5-zb 遙測系列"))
    cases.append(TestCase("AdBlock: Amap BMD Backup CDN Tile Drop", "https://render-prod-backup-tile.amap.com/ws/render/bmd/tile?version=1777380396&tileType=1&adiu=PnVF7RFnFbzclTCc6KwUMvKb2sZLsCIIh5fx1qD1ELXiiSM1", RES_DROP_204, "V45.61 高德地圖 BMD 廣告圖磚備援 CDN DROP；render-prod-tile.amap.com 之 backup 節點，相同 adiu= + bmd 路徑"))
    # --- V45.62 m5-zb BOSS 系統 + render.amap.com TMC ---
    cases.append(TestCase("Privacy: Amap m5-zb BOSS Diversion Drop", "https://m5-zb.amap.com/ws/boss/transportation/diversion/amap_c_card?ent=2&csid=DC0C477E-EFF1-40D9-93DD-E71E9F12387B", RES_DROP_204, "V45.62 高德地圖 BOSS 系統 transportation/diversion 遙測 DROP；DROP:/ws/boss/ 前綴覆蓋整個 boss 子路徑"))
    cases.append(TestCase("Privacy: Amap render TMC Upload Drop", "https://render.amap.com/ws/render/tmc/?ent=2&is_bin=1&csid=2E6907B1-6CA5-4D62-AB35-2875999FAB31", RES_DROP_204, "V45.62 高德地圖 render.amap.com TMC 交通資料上傳 DROP；is_bin=1 + csid= + 大型 in= 為上傳特徵，非正常圖磚拉取"))
    # --- V45.74 m5-zb ccoupon + vip/jointly-channel ---
    cases.append(TestCase("Privacy: Amap m5-zb CCoupon Preload Drop", "https://m5-zb.amap.com/ws/ccoupon/amap/preload?ent=2&in=bwTMO9VI9x&csid=9CA1F186-09B0-4E42-972C-E2257DA7CF62", RES_DROP_204, "V45.74 高德地圖 m5-zb ccoupon preload 優惠券個人化遙測 DROP；in= 加密包 + csid= 設備指紋，上傳用戶上下文供優惠券投放分析"))
    cases.append(TestCase("Privacy: Amap m5-zb VIP JointlyChannel Drop", "https://m5-zb.amap.com/ws/vip/jointly-channel?ent=2&in=OO5Fa2AWpAQ2&csid=80CD3897-FF33-4A2A-9692-A13DD1C6196C", RES_DROP_204, "V45.74 高德地圖 m5-zb VIP jointly-channel 合作行銷追蹤 DROP；in= 加密包 + csid= 設備指紋，VIP 聯合頻道合作夥伴投放追蹤"))
    # --- V45.75 m5 search/voice/guide_query + acs.m.taobao confirm ---
    cases.append(TestCase("Privacy: Amap m5 Voice Guide Query Drop", "https://m5.amap.com/ws/search/voice/guide_query_v2?ent=2&in=VFFz0&csid=43AB65BB-3308-49D9-A1D4-D78259607D92", RES_DROP_204, "V45.75 高德地圖 m5 語音指引查詢遙測 DROP；in= 大型加密包 + csid= 設備指紋；語音查詢不以 URL 加密包方式傳輸，大型 in= 表明夾帶行為上下文遙測"))
    # --- V45.76 m5-zb galaxy 廣告展示 + m5 promote 推廣卡片 ---
    cases.append(TestCase("AdBlock: Amap m5-zb Galaxy Show Drop", "https://m5-zb.amap.com/ws/galaxy/show?global=%7B%22device_id%22:%22ubejf77i7f555jfdfhci56defa89fd%22,%22resource_type%22:%22popup%22,%22position%22:9020%7D&appChannel=C3320", RES_DROP_204, "V45.76 高德地圖 m5-zb Galaxy 星河廣告平台展示 DROP；明文攜帶 device_id + resource_type:popup + position 廣告頻次上限，屬廣告展示請求"))
    cases.append(TestCase("AdBlock: Amap m5 Promote Refresh Card Drop", "https://m5.amap.com/ws/promote/refresh/card?ent=2&in=30iVtwQGAC&csid=92C6B4C7-D486-4F8C-99C0-E9BF09655631", RES_DROP_204, "V45.76 高德地圖 m5 promote 推廣命名空間卡片重整 DROP；in= 加密包 + csid= 設備指紋，推廣卡片重整夾帶行為遙測上傳"))
    # --- V45.77 m5 render/weatherservice 天氣歷史遙測 ---
    cases.append(TestCase("Privacy: Amap m5 Weather History Drop", "https://m5.amap.com/ws/render/weatherservice/historyweather?ent=2&in=Pf7sHyzphSd5&is_bin=1&csid=826A988E-5FCE-4300-B710-81E22892D8F0", RES_DROP_204, "V45.77 高德地圖 m5 天氣服務歷史天氣遙測 DROP；in= 加密包 + is_bin=1 + csid=，與 render.amap.com TMC 相同二進位上傳特徵"))
    # --- V45.84 Howxm 用戶調研 SDK ---
    cases.append(TestCase("Privacy: Howxm SDK Body Block", "https://static.howxm.com/sdk-body-813afd9d.js", RES_BLOCK_403, "V45.84 好询 Howxm 用戶調研/NPS SDK bundle 封鎖；howxm.com wildcard 覆蓋整域"))
    # --- V45.83 chat2-api.qianwen.com PATH_EXEMPTIONS 精準放行 ---
    cases.append(TestCase("BugFix: Qianwen Chat Session Delete Batch Pass", "https://chat2-api.qianwen.com/api/v1/session/delete/batch?biz_id=ai_qwen&chat_client=h5&device=pc", RES_ALLOW, "V45.83 通義千問 session/delete/batch 誤封修正；PATH_EXEMPTIONS 步驟 6 域名路徑豁免早於 DROP /batch? 關鍵字掃描，精準放行此路徑"))
    # --- V45.91 Naver traffic-dist events geojson PATH_EXEMPTIONS 精準放行 ---
    cases.append(TestCase("BugFix: Naver Traffic Events GeoJSON Pass", "https://traffic-dist.map.naver.com/v3/events/5796007.geojson?lang=zh-CN", RES_ALLOW, "V45.91 Naver 即時交通事件 GeoJSON 誤封修正；traffic-dist.map.naver.com 以 PATH_EXEMPTIONS /v3/events/ 精準放行，不擴大網域白名單範圍"))
    # --- V45.81 Adapty 訂閱變現分析 SDK 封鎖 ---
    cases.append(TestCase("Privacy: Adapty SDK Net-Config Block", "https://fallback.adapty.io/api/v1/sdk/company/public_live_2pe9Z1ae/app/net-config.json", RES_BLOCK_403, "V45.81 Adapty 訂閱變現分析 SDK 初始化配置封鎖；adapty.io wildcard；Paywall A/B 測試/購買漏斗追蹤/設備識別，與 adjust.com/appsflyer.com 同類"))
    # --- V45.80 阿里雲 SAF 裝置安全稽核封鎖 ---
    cases.append(TestCase("Privacy: Aliyun SAF Device Shanghai Block", "https://cn-shanghai.device.saf.aliyuncs.com/", RES_BLOCK_403, "V45.80 阿里雲 SAF 裝置安全稽核框架封鎖；saf.aliyuncs.com wildcard 覆蓋所有地區節點"))
    # --- V46.17 AWS CloudWatch RUM appmonitor precise block ---
    cases.append(TestCase("Privacy: AWS CloudWatch RUM Appmonitor Block", "https://dataplane.rum.us-east-1.amazonaws.com/appmonitors/d62f41fc-afe2-438a-98a2-e30154e389e0", RES_BLOCK_403, "V46.17 dataplane.rum.us-east-1.amazonaws.com 指定 appmonitor 路徑精準封鎖；只攔截單一 CloudWatch RUM 端點"))
    # --- V46.47 remove low-confidence bare analysis keyword from PATH_BLOCK ---
    cases.append(TestCase("BugFix: Soft4Fun Analysis Article Pass", "https://www.soft4fun.net/tech/ai/openai-gpt-5-6-sol-terra-luna-pricing-and-performance-analysis.htm", RES_ALLOW, "V46.47 移除低信心裸字串 analysis；新聞文章 slug `performance-analysis` 不應被 PATH_BLOCK 誤殺"))
    cases.append(TestCase("BugFix: Generic Performance Analysis Slug Pass", "https://example.com/posts/performance-analysis-overview", RES_ALLOW, "V46.47 一般內容 slug 含 analysis 不應再被 PATH_BLOCK 誤判"))
    cases.append(TestCase("Regression: Cohort Analysis Still Block", "https://example.com/cohort-analysis/dashboard", RES_BLOCK_403, "V46.47 僅移除裸字串 analysis；具明確追蹤語義的 cohort-analysis 仍應維持封鎖"))
    # --- V46.33 X/Twitter inline player analytics regex boundary fix ---
    cases.append(TestCase("Safe: X InlinePlayerAnalytics JS Pass", "https://abs.twimg.com/responsive-web/client-web/ondemand.InlinePlayerAnalytics.ab7eb54a.js", RES_ALLOW, "V46.36 abs.twimg.com InlinePlayerAnalytics 改為 PATH_EXEMPTIONS 精準放行；僅允許版本化播放器分析資源，不再提前封鎖"))
    cases.append(TestCase("BugFix: t.co Shortcode Pass", "https://t.co/vmsN4WYqxs", RES_ALLOW, "V46.42 移除低信心 qxs 後，t.co 短碼不再被 PATH_BLOCK 誤判"))
    cases.append(TestCase("BugFix: Generic qxs Slug Pass", "https://example.com/share/vmsn4wyqxs", RES_ALLOW, "V46.42 隨機 slug 含 qxs 子字串不應再被 PATH_BLOCK 裸字串誤殺"))
    cases.append(TestCase("Regression: Neighbor Keyword Queryly Still Block", "https://example.com/path/queryly/file", RES_BLOCK_403, "V46.42 僅移除 qxs；相鄰且具明確語義的 queryly keyword 仍應維持封鎖"))
    # --- V46.50 ChatGPT CDN JavaScript `sp.js` 子字串誤封修正 ---
    cases.append(TestCase("BugFix: ChatGPT CDN Asset JavaScript Pass", "https://chatgpt.com/cdn/assets/b4c3a217-lrtmahqc1etu3nsp.js", RES_ALLOW, "V46.50 chatgpt.com `/cdn/assets/` 功能性 JavaScript 資源加入 PATH_EXEMPTIONS；避免檔名中的 `sp.js` 子字串被 L1 誤封"))
    cases.append(TestCase("Regression: ChatGPT Non-Asset sp.js Still Block", "https://chatgpt.com/cdn/telemetry/b4c3a217-lrtmahqc1etu3nsp.js", RES_BLOCK_403, "V46.50 路徑豁免僅限 `/cdn/assets/`；其他含 `sp.js` 的非資產路徑仍由 L1 攔截"))
    # --- V46.51 Reddit w3-reporting diagnostic telemetry precise drop ---
    cases.append(TestCase("Privacy: Reddit W3 Reporting Drop", "https://w3-reporting.reddit.com/reports", RES_DROP_204, "V46.51 Reddit 診斷回報端點精準 DROP 204；避免遙測外送且不以 403 造成頁面可見錯誤"))
    cases.append(TestCase("Safe: Reddit W3 Reporting Boundary Pass", "https://w3-reporting.reddit.com/reports-extra", RES_ALLOW, "V46.51 `^/reports(?:\\?|$)` 僅命中 /reports 與 query 版本；相鄰路徑不得被連帶攔截"))
    # --- V46.58 Google user avatar opaque ID false-positive fix ---
    cases.append(TestCase("BugFix: Google User Avatar Opaque ID Allow", "https://lh3.googleusercontent.com/a-/ALV-UjWVY3lyMc6NVp-MsO6JLNkeaQ1_2Wo-Q_p6PXg6PdYr10S1WzTPPRZja89VO__1dQuUaJeyOxnamKGQtmmjVeOe5UiyC2rCldiK8sEVYz0FNNzIe0V1rpFHzsT0yD_Vdz_LrPnpxhMR7JdJKdPbJrFOhQ_7Vs3kEy3TnOWsvtK5D6l8WTX-AWYQis8LuxOB6M1-X3edK_lLkh50_aauCAjY4sutb5siyGTYWDKioGwVvB2gqq9qIbPU907_qb6z3NXB2c5d00y85ZuW1HQxWFDEjgh5A_owM3pfn04rLRcdaaSrBSdk-NuQff4OOWgEQbGRxTHKKUBGyIRXunr66-fTVxX6g7kVhI9frGgb_kwmaD2osNaDifblZQGWS-9CMXu29umxCXB59nfSFd9L7rmDgBq8Z9HJjhq0ndFpOg-101zmQPhtu74Gg7Pa5tpce3zQayaqJaBl6Nhv4wV5Hg5LW9_5PzTXXTVynkZRt9DUkPyYoo8Bamm9oHL2AKhHQeB4RQowtsiuf-PVuQ0MZcmzTFonpTXvm8jGX0eAwftxEvDW7T_hMl1Eb08qKaUkF1NijPV63cf0NVNcjoOViZ7v7nhiT5ymXLw3rX7dt49X3e7D2cd3oDWeeWWZ1HHbGaRFWls6-Y8wuco7rFIDoBtvpeV1GFBoYNujHjgtfsyFoq8HsOuL3QwLrkLsHk72CoMzI558t8-kMus8LJyTTJxvsR0mwYeQac3ZykRxhMTkcthXlLGx8GIcP4MoaKdGgaH-IObhwldaMgpyt7o-kfW-I34SM4MZH3Fl_G5m_GAt8jQwpMwYxEZkRhopFgg_BrzKAsnqiY06OEafHUzDkNZS7Fkcns4XGBzIirxQK3GMYaX5pCAq1aK9HPlGmwPUOMpqAkezH5aGvuwDAnc2qTjh93lwS_jJyqVq-b7-qgoWeeXqIwY_Ri6LPO1OO8Lu70GROA5EW3hF9wJ3YDP4KrOpqOnOZCB2XNIkB0m5qYqOAc1EJCwII0_ysU5GuSLXPwJA52D14E0qss68Cn2uphUuzbHqx5RxERANcz7S=s192-p", RES_ALLOW, "V46.58 Google 使用者圖片 `/a-/` 路徑的 opaque ID 含 `dFp`；路徑正規化後撞上全域 PATH_BLOCK `dfp`，由 host-scoped PATH_EXEMPTIONS 精準放行"))
    cases.append(TestCase("Regression: Google User Avatar Exemption Boundary", "https://lh3.googleusercontent.com/dfp/test", RES_BLOCK_403, "V46.58 豁免僅限 `/a-/`；同 host 其他路徑仍應由全域 `dfp` 關鍵字封鎖"))

    # --- V46.68 PostHog /e/ 與 App Center /logs 事件攝取端點補漏 ---
    cases.append(TestCase("Privacy: PostHog Capture /e/ Query Drop", "https://us.i.posthog.com/e/?ip=1&_=1", RES_DROP_204, "V46.68 posthog-js 預設 `analyticsDefaultEndpoint` 為 `/e/`，但 CRITICAL_PATH_MAP 原本只列 `/batch`、`/decide`、`/i/v0/e`、`/capture`；補 host-scoped `DROP_RE:^/e(?:/|\\?|$)` 精準 204 靜默拋棄"))
    cases.append(TestCase("Privacy: PostHog Capture /e/ Bare Drop", "https://us.i.posthog.com/e", RES_DROP_204, "V46.68 精確端點規則不依賴 query；裸 `/e` 同樣 204 DROP"))
    cases.append(TestCase("Privacy: PostHog EU Capture /e/ Query Drop", "https://eu.i.posthog.com/e/?t=1", RES_DROP_204, "V46.68 歐區 host 同步補上同一條 `/e` 規則"))
    cases.append(TestCase("Regression: PostHog /e-extra Boundary Pass", "https://us.i.posthog.com/e-extra", RES_ALLOW, "V46.68 路徑邊界保護；`^/e(?:/|\\?|$)` 不得連帶影響相鄰 `/e-extra`"))
    cases.append(TestCase("Regression: PostHog /events Still Blocked", "https://us.i.posthog.com/events", RES_BLOCK_403, "V46.68 未動全域 `/events` L1 關鍵字；同 host 的 `/events` 維持 403"))
    cases.append(TestCase("Regression: PostHog /decide Still Blocked", "https://us.i.posthog.com/decide/?v=3", RES_BLOCK_403, "V46.68 既有 `/decide` CRITICAL_PATH_MAP 規則維持原行為；未改動 SDK 取設定的必要路徑判定"))
    cases.append(TestCase("Privacy: AppCenter /logs Query Drop", "https://in.appcenter.ms/logs?Api-Version=1.0.0", RES_DROP_204, "V46.68 Microsoft App Center SDK 中央攝取端點（POST-only，帶 App-Secret／Install-ID／裝置資訊）原本全數放行；以 host-scoped `DROP_RE:^/logs(?:/|\\?|$)` 精準 204"))
    cases.append(TestCase("Privacy: AppCenter /logs Bare Drop", "https://in.appcenter.ms/logs", RES_DROP_204, "V46.68 全域 DROP 關鍵字僅有 `/logs/`（帶斜線），裸 `/logs` 先前為 ALLOW；補上精確端點規則"))
    cases.append(TestCase("Regression: AppCenter /logs-extra Boundary Pass", "https://in.appcenter.ms/logs-extra", RES_ALLOW, "V46.68 路徑邊界保護；相鄰 `/logs-extra` 不得被連帶 DROP"))
    cases.append(TestCase("Safe: AppCenter Root Pass", "https://in.appcenter.ms/", RES_ALLOW, "V46.68 規則只鎖 `/logs` 端點；host 根路徑維持原行為"))
    cases.append(TestCase("Regression: Other Host /e/ Pass", "https://example.com/e/", RES_ALLOW, "V46.68 規則限 us./eu.i.posthog.com；其他網域同一路徑維持原行為"))
    cases.append(TestCase("Regression: Other Host /logs Pass", "https://example.com/logs", RES_ALLOW, "V46.68 規則限 in.appcenter.ms；其他網域 `/logs` 維持原行為"))
    # V47.02：燦坤維護頁含 /events_net，會命中 L1 的 /events。
    tk3c_maintenance = "https://events.tk3c.com/events_net/maintain/index.html"
    cases.append(TestCase("TK3C literal maintenance URL", tk3c_maintenance, RES_ALLOW))
    for name, variant in (
        ("empty query", tk3c_maintenance + "?"),
        ("encoded query value", tk3c_maintenance + "?x=%2F"),
        ("tracking query", tk3c_maintenance + "?utm_source=test"),
        ("sibling path", tk3c_maintenance + "-extra"),
        ("child host", tk3c_maintenance.replace("events.tk3c.com", "sub.events.tk3c.com")),
        ("other host", tk3c_maintenance.replace("events.tk3c.com", "example.com")),
    ):
        cases.append(TestCase("TK3C literal boundary: " + name, variant, RES_BLOCK_403))

    # V47.01：用平台實際路徑與相鄰功能驗證年度隱私規則。
    for host, path in [('tr.snapchat.com', '/p'), ('brain.adbot.tw', '/js/bootstrap.min.js')]:
        for authority, suffix in [(host, ''), (host, '?pid=demo'), (host.upper() + ':443', '?utm_source=test')]:
            cases.append(TestCase('年度：精確攔截像素或廣告腳本', f'https://{authority}{path}{suffix}', RES_BLOCK_403))
        for authority, other in [(host, path + '2'), (host, path + '/child'), (host, '/other' + path),
                                 (host, '/read?next=' + path), ('sub.' + host, path), ('example.com', path)]:
            cases.append(TestCase('年度：保留相鄰路徑與其他主機', f'https://{authority}{other}', RES_ALLOW))
    cases.append(TestCase('Snap 像素尾斜線', 'https://tr.snapchat.com/p/?pid=demo', RES_BLOCK_403))
    cases.append(TestCase('AdBot 腳本尾斜線', 'https://brain.adbot.tw/js/bootstrap.min.js/', RES_ALLOW))

    for path in ['/cdn-cgi/rum', '/cdn-cgi/rum/?v=1', '/cdn-cgi/rum?utm_source=test']:
        cases.append(TestCase('Cloudflare 同站效能回報', 'https://example.com' + path, RES_DROP_204))
    for path in ['/cdn-cgi/rumor', '/cdn-cgi/rum/child', '/other/cdn-cgi/rum',
                 '/cdn-cgi/challenge-platform/h/g/flow', '/cdn-cgi/image/width=100/photo.jpg',
                 '/read?next=/cdn-cgi/rum']:
        cases.append(TestCase('Cloudflare 相鄰路徑與驗證服務', 'https://example.com' + path, RES_ALLOW))
    cases.append(TestCase('優先保留付款端點', 'https://api.ecpay.com.tw/cdn-cgi/rum', RES_ALLOW))

    for key in ['gad_campaignid', 'ScCid', '__hsfp', '__hssc', '__hstc']:
        base = 'https://example.com/article'
        cases.append(TestCase('跨站歸因：保留文章參數與錨點',
                              f'{base}?id=7&{key}=a&{key.upper()}=&{key}#part',
                              RES_CLEAN_302, expected_url=base + '?id=7#part'))
        cases.append(TestCase('跨站歸因：相似鍵名保留', f'{base}?{key}2=1', RES_ALLOW))

    pix_blog = 'https://goris.pixnet.net'
    pix_static = 'https://static.1px.tw/blog/public'
    for url in [pix_blog + '/blog/posts/965413177147571966', pix_blog + '/auth/me',
                pix_blog + '/api/stats/post?postId=965413177147571966', pix_blog + '/api/stats/posts',
                pix_static + '/js/pixsdk.min.js', pix_static + '/js/stats.min.js',
                pix_static + '/lib/glightbox/js/glightbox.min.js']:
        cases.append(TestCase('痞客邦文章與功能資源', url, RES_ALLOW))
    for url in [pix_blog + '/api/track/beacon', pix_static + '/lib/tracking.min.js?v=1795253501']:
        cases.append(TestCase('痞客邦瀏覽行為追蹤', url, RES_BLOCK_403))
    # --- V47.00 User-requested literal OPENPOINT URL exemption ---
    cases.append(TestCase("OPENPOINT exact URL", "https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize", RES_ALLOW, "Only the literal URL is exempt"))
    cases.append(TestCase("OPENPOINT query excluded", "https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize?x=1", RES_BLOCK_403, "Query variant remains blocked"))
    cases.append(TestCase("OPENPOINT empty query excluded", "https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize?", RES_BLOCK_403, "Empty query variant remains blocked"))
    cases.append(TestCase("OPENPOINT child host excluded", "https://foo.redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize", RES_BLOCK_403, "Child host remains blocked"))
    cases.append(TestCase("OPENPOINT host case excluded", "https://REDEEM.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize", RES_BLOCK_403, "Host case variant remains blocked"))
    cases.append(TestCase("OPENPOINT port excluded", "https://redeem.openpoint.com.tw:443/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize", RES_BLOCK_403, "Explicit port remains blocked"))
    cases.append(TestCase("OPENPOINT sibling excluded", "https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize-extra", RES_BLOCK_403, "Sibling path remains blocked"))
    cases.append(TestCase("OPENPOINT other host excluded", "https://example.com/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize", RES_BLOCK_403, "Other host remains blocked"))
    # --- V46.69 Cursor Background Composer push registration keyword collision ---
    cases.append(TestCase("BugFix: Cursor Background Composer Push Token Pass", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken", RES_ALLOW, "V46.69 方法名含全域 PATH_BLOCK pushnotification；host-scoped PATH_EXEMPTIONS 只放行 api2 這一個方法"))
    cases.append(TestCase("BugFix: Cursor Background Composer Push Token Query Pass", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken?x=1", RES_ALLOW, "V46.69 RE 比對已移除 query 的 raw pathname；普通 query 仍放行"))
    cases.append(TestCase("BugFix: Cursor Background Composer Push Token Slash Pass", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken/", RES_ALLOW, "V46.69 尾斜線仍屬同一方法"))
    cases.append(TestCase("Regression: Cursor Push Token Sibling Extra Still Blocked", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken-extra", RES_BLOCK_403, "V46.69 相鄰 -extra 不得被豁免"))
    cases.append(TestCase("Regression: Cursor Push Token Subpath Still Blocked", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken/extra", RES_BLOCK_403, "V46.69 下一層路徑不得被豁免"))
    cases.append(TestCase("Regression: Cursor Push Token Other Host Still Blocked", "https://api3.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken", RES_BLOCK_403, "V46.69 豁免限 api2.cursor.sh；api3 同路徑仍由關鍵字封鎖"))
    cases.append(TestCase("Regression: Cursor Push Token Example Host Still Blocked", "https://example.com/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken", RES_BLOCK_403, "V46.69 其他網域同路徑仍由全域 pushnotification 封鎖"))
    cases.append(TestCase("Regression: api2 Bare Pushnotification Still Blocked", "https://api2.cursor.sh/pushnotification", RES_BLOCK_403, "V46.69 同 host 其他 pushnotification 路徑維持封鎖"))
    cases.append(TestCase("Regression: api2 SDK Pushnotification Still Blocked", "https://api2.cursor.sh/sdk/pushnotification/register", RES_BLOCK_403, "V46.69 同 host SDK 風格路徑維持封鎖"))
    cases.append(TestCase("Regression: Cursor Statsig Rgstr Still Drop", "https://api3.cursor.sh/tev1/v1/rgstr", RES_DROP_204, "V46.69 未動 api3 遙測 DROP"))
    cases.append(TestCase("Regression: Cursor List Background Composers Still Pass", "https://api2.cursor.sh/aiserver.v1.BackgroundComposerService/ListBackgroundComposers", RES_ALLOW, "V46.69 同服務其他方法原本就放行，維持原行為"))
    cases.append(TestCase("Regression: api2 Subdomain Same Method Also Exempt", "https://foo.api2.cursor.sh/aiserver.v1.BackgroundComposerService/RegisterPushNotificationToken", RES_ALLOW, "V46.69 PATH_EXEMPTIONS 網域鍵會命中子網域；只放行這一條方法"))
    cases.append(TestCase("Regression: api2 Subdomain Other Push Path Still Blocked", "https://foo.api2.cursor.sh/sdk/pushnotification/register", RES_BLOCK_403, "V46.69 子網域不是整站放行"))
    # --- V46.70 Bazaarvoice telemetry: error beacon and analytics script ---
    cases.append(TestCase("Privacy: Bazaarvoice Error Beacon Query Drop", "https://network-a.bazaarvoice.com/a.gif?cl=Error&loadId=fc26fd24e1e2be775bf&BVBRANDID=bece516b-7a51-446c-95cd-59732d0817bc&tz=-480&client=costcotaiwan&host=www.costco.com.tw&locale=zh_TW&productId=8825400&name=Int:+Format+error&detail2=Format+error+for+key+negativeFeedback+-+SyntaxError:+MISSING_OTHER_CLAUSE&_=jtrfoa", RES_DROP_204, "V46.70 Costco TW 商品頁載入的 Bazaarvoice 1x1 GIF 錯誤回報信標（cl=Error）為前端例外遙測，非功能請求；host-scoped CRITICAL_PATH_MAP DROP_RE 精準 204 靜默拋棄"))
    cases.append(TestCase("Privacy: Bazaarvoice Error Beacon Bare Drop", "https://network-a.bazaarvoice.com/a.gif", RES_DROP_204, "V46.70 精確端點規則不依賴 query；裸路徑同樣 204"))
    cases.append(TestCase("Privacy: Bazaarvoice Analytics Script Drop", "https://apps.bazaarvoice.com/analytics/bv-analytics.js", RES_DROP_204, "V46.70 Bazaarvoice 評論 widget 的第三方用量分析指令碼；以 host-scoped DROP_RE 精準 204，不封鎖整個 apps.bazaarvoice.com"))
    cases.append(TestCase("Regression: Bazaarvoice Analytics Sibling Pass", "https://apps.bazaarvoice.com/analytics-extra/bv-analytics.js", RES_ALLOW, "V46.70 路徑邊界保護；相鄰 /analytics-extra 不得被連帶 DROP"))
    cases.append(TestCase("Regression: Bazaarvoice Beacon Extension Pass", "https://network-a.bazaarvoice.com/a.gif2", RES_ALLOW, "V46.70 路徑邊界保護；相鄰 a.gif2 不得被連帶 DROP"))
    cases.append(TestCase("Regression: Bazaarvoice Beacon Other Path Pass", "https://network-a.bazaarvoice.com/other.gif", RES_ALLOW, "V46.70 規則只鎖 /a.gif 端點；同 host 其他路徑維持原行為"))
    cases.append(TestCase("Regression: Other Host Analytics Path Pass", "https://example.com/analytics/bv-analytics.js", RES_ALLOW, "V46.70 規則限 apps.bazaarvoice.com；其他網域同一路徑維持原行為"))
    cases.append(TestCase("Safe: Bazaarvoice Apps Root Pass", "https://apps.bazaarvoice.com/", RES_ALLOW, "V46.70 規則只鎖 /analytics 端點；host 根路徑維持原行為"))
    cases.append(TestCase("Safe: Bazaarvoice Reviews API Pass", "https://api.bazaarvoice.com/data/reviews.json?passkey=fixture", RES_ALLOW, "V46.70 未動 bazaarvoice.com 其他主機；商品評論內容 API 維持原行為"))
    # --- V46.71 Costco TW storefront log ingestion ---
    cases.append(TestCase("Privacy: Costco Storefront Logs Drop", "https://www.costco.com.tw/storefront-logs", RES_DROP_204, "V46.71 Costco TW 前台日誌上報端點；host-scoped CRITICAL_PATH_MAP DROP_RE 精準 204，不封鎖 costco.com.tw 其他路徑"))
    cases.append(TestCase("Privacy: Costco Storefront Logs Query Drop", "https://www.costco.com.tw/storefront-logs?ts=1", RES_DROP_204, "V46.71 精確端點規則不依賴 query；帶 query 版本同樣 204"))
    cases.append(TestCase("Regression: Costco Storefront Logs Sibling Pass", "https://www.costco.com.tw/storefront-logs-extra", RES_ALLOW, "V46.71 路徑邊界保護；相鄰 /storefront-logs-extra 不得被連帶 DROP"))
    cases.append(TestCase("Regression: Other Host Storefront Logs Path Pass", "https://example.com/storefront-logs", RES_ALLOW, "V46.71 規則限 www.costco.com.tw；其他網域同一路徑維持原行為"))
    cases.append(TestCase("Safe: Costco Root Pass", "https://www.costco.com.tw/", RES_ALLOW, "V46.71 規則只鎖 /storefront-logs 端點；host 根路徑維持原行為"))
    # --- V46.80 MLH events route-family false-positive fix (host-scoped PATH_EXEMPTIONS) ---
    cases.append(TestCase("BugFix: MLH Event Detail Page Pass", "https://events.mlh.com/events/14553-global-hack-week-hacktoberfest", RES_ALLOW, "V46.80 MLH 活動詳細頁被全域 CRITICAL_PATH_GENERIC `/events` L1 子字串誤封；host-scoped PATH_EXEMPTIONS RE:^/events(?:/|$) 精準放行"))
    cases.append(TestCase("BugFix: MLH Event Register Page Pass", "https://events.mlh.com/events/14553-global-hack-week-hacktoberfest/register", RES_ALLOW, "V46.80 活動頁內建報名連結同屬 /events 路由家族，一併精準放行"))
    cases.append(TestCase("BugFix: MLH Event Registration Form Pass", "https://events.mlh.com/events/14553-global-hack-week-hacktoberfest/registration", RES_ALLOW, "V46.80 活動頁報名表單 action 路徑，同屬 /events 路由家族"))
    cases.append(TestCase("BugFix: MLH Event ICS Calendar Pass", "https://events.mlh.com/events/14553-global-hack-week-hacktoberfest.ics", RES_ALLOW, "V46.80 活動頁行事曆下載 .ics 不在靜態副檔名清單，需靠同一條路由豁免放行"))
    cases.append(TestCase("BugFix: MLH Events Listing Pass", "https://events.mlh.com/events", RES_ALLOW, "V46.80 活動列表路由亦被 /events L1 誤封；邊界錨定規則涵蓋列表根路徑"))
    cases.append(TestCase("BugFix: MLH Events Listing Query Pass", "https://events.mlh.com/events?page=2", RES_ALLOW, "V46.80 豁免以 path-only 比對，帶分頁 query 的列表請求同樣放行"))
    cases.append(TestCase("Regression: MLH Events Sibling Still Blocked", "https://events.mlh.com/events-extra", RES_BLOCK_403, "V46.80 `^/events(?:/|$)` 邊界保護；相鄰 /events-extra 仍由全域 /events L1 封鎖"))
    cases.append(TestCase("Regression: MLH Nested Api Events Still Blocked", "https://events.mlh.com/api/events", RES_BLOCK_403, "V46.80 豁免錨定路徑開頭；同 host 的 /api/events 不在豁免範圍，維持原封鎖"))
    cases.append(TestCase("Regression: Other Host MLH Event Path Still Blocked", "https://example.com/events/14553-global-hack-week-hacktoberfest", RES_BLOCK_403, "V46.80 豁免限 events.mlh.com；其他網域相同路徑仍由全域 /events L1 封鎖"))
    cases.append(TestCase("Regression: PostHog Events Still Blocked", "https://us.i.posthog.com/events", RES_BLOCK_403, "V46.80 未動全域 `/events` 關鍵字；遙測 `/events` 端點維持 403"))
    # --- V46.90 DuckDuckGo image proxy exact path exemption ---
    ddg_image_query = "?u=https%3A%2F%2Ftse4.mm.bing.net%2Fth%2Fid%2FOIP.SpYKYwzvQwiO8UbnwngUDQHaEc%3Fr%3D0%26pid%3DApi&f=1&ipo=images"
    for host in ("external-content.duckduckgo.com", "EXTERNAL-CONTENT.DUCKDUCKGO.COM:443", "foo.external-content.duckduckgo.com"):
        cases.append(TestCase("BugFix: DuckDuckGo Image Proxy Allow", f"https://{host}/iu/{ddg_image_query}", RES_ALLOW, "V46.90 精確路徑豁免避免圖片 ID 撞上 spy；沿用子網域繼承"))
    cases.append(TestCase("Regression: DuckDuckGo Image Proxy Tracking Clean", "https://external-content.duckduckgo.com/iu/?utm_source=test", RES_CLEAN_302, "V46.90 豁免後仍清理追蹤參數"))
    for path in ("/iu", "/iu/extra", "/iu-extra", "/prefix/iu/"):
        cases.append(TestCase("Regression: DuckDuckGo Image Proxy Path Boundary", f"https://external-content.duckduckgo.com{path}{ddg_image_query}", RES_BLOCK_403, "V46.90 相鄰路徑維持原本 spy 封鎖"))
    cases.append(TestCase("Regression: Other Host Image Proxy Path", f"https://example.com/iu/{ddg_image_query}", RES_BLOCK_403, "V46.90 其他主機不豁免"))
    cases.append(TestCase("Regression: DuckDuckGo Perf Cohort Block", "https://improving.duckduckgo.com/t/perf?cohort=n", RES_BLOCK_403, "V46.90 不放行效能請求"))
    cases.append(TestCase("Regression: DuckDuckGo Error Beacon Drop", "https://improving.duckduckgo.com/t/im_x?vertical=web&beacon=0&error=Failed%20to%20fetch", RES_DROP_204, "V46.90 不放行錯誤信標"))
    # --- V46.89 user-requested LINE client-log exact path drop ---
    cases.append(TestCase("Privacy: LINE Client Log Original URL Drop", "https://legy.line-apps.com:443/pgw/lg/v1/user/client-log", RES_DROP_204, "V46.89 使用者指定封鎖；MAP 先於白名單，精確路徑回 204"))
    for host in ("legy.line-apps.com", "LEGY.LINE-APPS.COM:443", "sub.legy.line-apps.com"):
        cases.append(TestCase("Privacy: LINE Client Log Host Variant Drop", f"https://{host}/pgw/lg/v1/user/client-log", RES_DROP_204, "V46.89 主機正規化與既有子網域繼承語意"))
    for suffix in ("?page=1", "?utm_source=test", "?next=/other"):
        cases.append(TestCase("Privacy: LINE Client Log Query Drop", f"https://legy.line-apps.com/pgw/lg/v1/user/client-log{suffix}", RES_DROP_204, "V46.89 query 不改變端點封鎖，不落入白名單參數清理"))
    cases.append(TestCase("Privacy: LINE Client Log Uppercase Path Drop", "https://legy.line-apps.com/PGW/LG/V1/USER/CLIENT-LOG", RES_DROP_204, "V46.89 沿用引擎不區分路徑大小寫語意"))
    for path in ("/pgw/lg/v1/user/client-log-extra", "/pgw/lg/v1/user/client-log/", "/pgw/lg/v1/user/client-log/batch", "/prefix/pgw/lg/v1/user/client-log", "/pgw/lg/v1/user/profile", "/", "/other?next=/pgw/lg/v1/user/client-log"):
        cases.append(TestCase("Regression: LINE Client Log Path Boundary Allow", f"https://legy.line-apps.com{path}", RES_ALLOW, "V46.89 不擴大至相鄰路徑、功能 API、根路徑或僅 query 含目標路徑的請求"))
    for host in ("example.com", "line-apps.com", "obs-tw.line-apps.com", "notlegy.line-apps.com", "legy.line-apps.com.example.com"):
        cases.append(TestCase("Regression: LINE Client Log Other Host Allow", f"https://{host}/pgw/lg/v1/user/client-log", RES_ALLOW, "V46.89 規則限 legy 主機家族，不影響母網域、同層或相似主機"))
    cases.append(TestCase("Regression: LINE Client Log Child Other Path Allow", "https://sub.legy.line-apps.com/pgw/lg/v1/user/profile", RES_ALLOW, "V46.89 子網域僅繼承精確路徑規則，不封整個主機"))
    # --- V46.88 user-requested Grok exact events path exemption ---
    for host in ("grok.com", "sub.grok.com", "GROK.COM:443"):
        cases.append(TestCase("BugFix: Grok Exact Events Allow", f"https://{host}/_data/v1/events", RES_ALLOW, "V46.88 使用者指定放行；沿用網域鍵的子網域繼承"))
    cases.append(TestCase("BugFix: Grok Events Query Allow", "https://grok.com/_data/v1/events?page=1", RES_ALLOW, "V46.88 query 不改變精確路徑豁免"))
    cases.append(TestCase("Regression: Grok Events Tracking Param Clean", "https://grok.com/_data/v1/events?utm_source=test", RES_CLEAN_302, "V46.88 路徑豁免仍執行參數清理"))
    for path in ("/_data/v1/events-extra", "/_data/v1/events/", "/_data/v1/events/batch", "/prefix/_data/v1/events"):
        cases.append(TestCase("Regression: Grok Events Path Boundary Block", f"https://grok.com{path}", RES_BLOCK_403, "V46.88 不豁免相鄰或前綴路徑"))
    for host in ("example.com", "notgrok.com", "grok.com.example.com"):
        cases.append(TestCase("Regression: Grok Events Host Boundary Block", f"https://{host}/_data/v1/events", RES_BLOCK_403, "V46.88 不豁免其他或相似網域"))
    cases.append(TestCase("Regression: Grok Subdomain Other Events Block", "https://sub.grok.com/other/v1/events", RES_BLOCK_403, "V46.88 子網域僅繼承精確路徑豁免"))

    # --- V46.87 HubSpot Ads pixel exact-host block ---
    cases.append(TestCase("Privacy: HubSpot Ads Pixel Root Block", "https://js-na2.hsadspixel.net/", RES_BLOCK_403, "V46.87 精確主機封鎖，不依賴路徑關鍵字"))
    cases.append(TestCase("Privacy: HubSpot Ads Pixel Static JS Block", "https://js-na2.hsadspixel.net/12345.js", RES_BLOCK_403, "V46.87 網域閘門先於靜態 JS 豁免"))
    cases.append(TestCase("Privacy: HubSpot Ads Pixel Query Block", "https://js-na2.hsadspixel.net/12345.js?cb=123", RES_BLOCK_403, "V46.87 query 不改變精確主機封鎖"))
    cases.append(TestCase("Privacy: HubSpot Ads Pixel Case Port Block", "https://JS-NA2.HSADSPIXEL.NET:443/12345.js", RES_BLOCK_403, "V46.87 主機大小寫和連接埠正規化後仍命中"))
    for host in ("hsadspixel.net", "js-na1.hsadspixel.net", "sub.js-na2.hsadspixel.net", "not-js-na2.hsadspixel.net", "js-na2.hsadspixel.net.example.com", "js-na2.hsadspixel.net.evil", "js.hs-scripts.com", "app.hubspot.com"):
        cases.append(TestCase("Regression: HubSpot Ads Pixel Exact Host Boundary", f"https://{host}/12345.js", RES_ALLOW, "V46.87 只新增精確主機，不擴大母網域、子網域、同層或相似主機封鎖"))
    # --- V46.86 easervice.edenred.com.tw operate-log drop (boundary-anchored DROP_RE) ---
    cases.append(TestCase("Privacy: Edenred App Operate Log Drop", "https://easervice.edenred.com.tw/api/v2/App/AddAppSystemOperateLog", RES_DROP_204, "V46.86 使用者指定只擋此 URL；POST-only 操作日誌，host-scoped DROP_RE 邊界錨定靜默 204"))
    cases.append(TestCase("Privacy: Edenred App Operate Log Query Drop", "https://easervice.edenred.com.tw/api/v2/App/AddAppSystemOperateLog?ts=1", RES_DROP_204, "V46.86 精確端點不依賴 query；帶 query 同樣 204"))
    cases.append(TestCase("Privacy: Edenred App Operate Log Subdomain Drop", "https://sub.easervice.edenred.com.tw/api/v2/App/AddAppSystemOperateLog", RES_DROP_204, "V46.86 CRITICAL_PATH_MAP 網域鍵以子網域形式繼承"))
    cases.append(TestCase("Regression: Edenred App Operate Log Sibling Pass", "https://easervice.edenred.com.tw/api/v2/App/AddAppSystemOperateLogExtra", RES_ALLOW, "V46.86 邊界錨定不連帶擋同前綴路徑"))
    cases.append(TestCase("Regression: Edenred App Directory Pass", "https://easervice.edenred.com.tw/api/v2/App/", RES_ALLOW, "V46.86 規則只鎖精確端點；同 host 的 /api/v2/App/ 維持放行"))
    cases.append(TestCase("Regression: Other Host Edenred Operate Log Pass", "https://example.com/api/v2/App/AddAppSystemOperateLog", RES_ALLOW, "V46.86 規則限 easervice.edenred.com.tw；其他網域相同路徑維持放行"))
    cases.append(TestCase("Regression: Edenred Lookalike Host Pass", "https://not-easervice.edenred.com.tw/api/v2/App/AddAppSystemOperateLog", RES_ALLOW, "V46.86 子網域繼承要求點號邊界；not-easervice 前綴不得連帶 DROP"))
    cases.append(TestCase("Safe: Edenred Easervice Root Pass", "https://easervice.edenred.com.tw/", RES_ALLOW, "V46.86 未封鎖整個 host；根路徑維持放行"))
    # --- V46.85 grok.com /api/log_metric beacon drop (boundary-anchored DROP_RE) ---
    cases.append(TestCase("Privacy: Grok Log Metric Beacon Drop", "https://grok.com/api/log_metric", RES_DROP_204, "V46.85 grok.com /api/log_metric 每秒一次的高頻遙測信標；host-scoped DROP_RE 邊界錨定靜默 204"))
    cases.append(TestCase("Privacy: Grok Log Metric Query Variant Drop", "https://grok.com/api/log_metric?ts=1712345678", RES_DROP_204, "V46.85 帶 query 的遙測上報同樣 204；錨點允許 ? 或字串結尾"))
    cases.append(TestCase("Privacy: Grok Log Metric Subdomain Drop", "https://sub.grok.com/api/log_metric", RES_DROP_204, "V46.85 CRITICAL_PATH_MAP 網域鍵以子網域形式繼承"))
    cases.append(TestCase("Regression: Grok Log Metrics Batch Pass", "https://grok.com/api/log_metrics_batch", RES_ALLOW, "V46.85 邊界錨定不連帶擋 /api/log_metric 開頭的其他路徑（子字串形式會誤擋，故未採用）"))
    cases.append(TestCase("Regression: Other Host Log Metric Pass", "https://example.com/api/log_metric", RES_ALLOW, "V46.85 規則限 grok.com；其他網域相同路徑維持原放行"))
    cases.append(TestCase("Regression: Grok Api Root Pass", "https://grok.com/api/", RES_ALLOW, "V46.85 未動 grok.com 其他路徑；API 根路徑不受影響"))
    # --- V46.84 grok.com /monitoring telemetry drop (host-scoped CRITICAL_PATH_MAP) ---
    cases.append(TestCase("Privacy: Grok Monitoring Telemetry Drop", "https://grok.com/monitoring?o=4508179396558848&p=4508493378158592&r=us", RES_DROP_204, "V46.84 grok.com /monitoring 遙測端點；與 V45.69 www.meta.ai 先例同型（o/p/r ID query）"))
    cases.append(TestCase("Privacy: Grok Monitoring Bare Path Drop", "https://grok.com/monitoring", RES_DROP_204, "V46.84 結尾無斜線的裸路徑原本被全域 /monitoring/ 關鍵字漏掉，改由 host-scoped MAP 涵蓋"))
    cases.append(TestCase("Privacy: Grok Monitoring Subdomain Drop", "https://ssff.grok.com/monitoring", RES_DROP_204, "V46.84 CRITICAL_PATH_MAP 網域鍵以子網域形式繼承，子域遙測節點一併 204"))
    cases.append(TestCase("Regression: Grok Monitoring Nested Path Drop", "https://grok.com/monitoring/api/log_metric", RES_DROP_204, "V46.84 nested 子路徑改由先執行的 MAP 規則回 204（原本是關鍵字層 403，仍為封鎖）"))
    cases.append(TestCase("Regression: Other Host Monitoring Path Pass", "https://example.com/monitoring", RES_ALLOW, "V46.84 規則限 grok.com；其他網域裸 /monitoring 維持原放行"))
    cases.append(TestCase("Regression: Grok Chat API Unaffected Pass", "https://grok.com/rest/app-chat/conversations/new", RES_ALLOW, "V46.84 未動 grok.com 其他路徑；聊天 API 不受影響"))
    # --- V46.83 revert V46.82 Shopee captcha false positive ---
    cases.append(TestCase("BugFix: Shopee DEO Tracking-HOC Captcha Pass", "https://deo.shopeemobile.com/shopee/modules-federation/live/0/shopee__tracking-hoc/0.0.0-snapshot-20260813090626.js", RES_ALLOW, "V46.83 撤回 V46.82 CRITICAL_PATH_MAP；tracking-hoc 為驗證碼所需腳本，恢復 V46.81 放行"))
    cases.append(TestCase("BugFix: Shopee DEO Tracking-HOC Variant Pass", "https://deo.shopeemobile.com/shopee/modules-federation/live/0/shopee__tracking-hoc/0.0.0-snapshot-20260813090627.js", RES_ALLOW, "V46.83 快照版本變體同樣放行"))
    cases.append(TestCase("BugFix: Shopee DEO Anticrawler Captcha Pass", "https://deo.shopeemobile.com/shopee/shopee-mobilemall-live-sg/anticrawler/mobilemall-anticrawler.8ad5b229c3a06fa30401.js", RES_ALLOW, "V46.83 撤回 V46.82；anticrawler JS 為驗證碼所需，恢復放行"))
    cases.append(TestCase("BugFix: Shopee DEO Anticrawler Variant Pass", "https://deo.shopeemobile.com/shopee/shopee-mobilemall-live-sg/anticrawler/mobilemall-anticrawler.abcdef1234567890.js", RES_ALLOW, "V46.83 anticrawler hash 變體同樣放行"))
    cases.append(TestCase("BugFix: Shopee DEO Tracking-HOC Subdomain Pass", "https://sub.deo.shopeemobile.com/shopee/modules-federation/live/0/shopee__tracking-hoc/test.js", RES_ALLOW, "V46.83 規則已移除，子網域不再被連帶封鎖"))
    # --- V46.81 TrustDecision (apitd.net) device-fingerprint vendor domain block ---
    cases.append(TestCase("Privacy: TrustDecision iOS Fingerprint Ingest Block", "https://sg-fp.apitd.net/ios/v1?version=5.3.0.1&partner=kimi&appKey=fixture", RES_BLOCK_403, "V46.81 TrustDecision／同盾裝置指紋採集節點；apitd.net 納入 BLOCK_DOMAINS_WILDCARDS 整域 403"))
    cases.append(TestCase("Privacy: TrustDecision Fingerprint Bare Path Block", "https://sg-fp.apitd.net/ios/v1", RES_BLOCK_403, "V46.81 整域規則不依賴路徑或 query；裸路徑同樣 403"))
    cases.append(TestCase("Privacy: TrustDecision Other Region Fingerprint Block", "https://cn-fp.apitd.net/android/v1", RES_BLOCK_403, "V46.81 網域鍵涵蓋所有區域子網域；其他區域 SDK 採集節點一併 403"))
    cases.append(TestCase("Privacy: TrustDecision Apex Domain Block", "https://apitd.net/", RES_BLOCK_403, "V46.81 BLOCK_DOMAINS_WILDCARDS 亦命中註冊網域本身"))
    cases.append(TestCase("Regression: Lookalike Apitd Domain Pass", "https://notapitd.net/ios/v1", RES_ALLOW, "V46.81 子網域比對需以 .apitd.net 結尾；相似網域不得被連帶封鎖"))
    cases.append(TestCase("Regression: Other Host Fingerprint Path Pass", "https://example.com/ios/v1", RES_ALLOW, "V46.81 規則限 apitd.net；其他網域相同路徑維持原行為"))
    # --- V46.79 Hightouch Events host-wide silent drop ---
    cases.append(TestCase("Privacy: Hightouch Events Batch Endpoint Drop", "https://us-east-1.hightouch-events.com/v1/b", RES_DROP_204, "V46.79 Hightouch Events 第三方事件收集主機；host-scoped CRITICAL_PATH_MAP 整域 DROP:/ 靜默 204"))
    cases.append(TestCase("Privacy: Hightouch Events Batch Endpoint Query Drop", "https://us-east-1.hightouch-events.com/v1/batch?writeKey=fixture", RES_DROP_204, "V46.79 整域規則不依賴路徑或 query；批次端點帶 query 同樣 204"))
    cases.append(TestCase("Privacy: Hightouch Events Root Drop", "https://hightouch-events.com/", RES_DROP_204, "V46.79 網域根路徑亦在整域規則內，204 靜默拋棄"))
    cases.append(TestCase("Privacy: Hightouch Events Subdomain Drop", "https://eu.hightouch-events.com/v1/batch", RES_DROP_204, "V46.79 CRITICAL_PATH_MAP 網域鍵命中子網域；其他區域主機一併 204"))
    cases.append(TestCase("Regression: Other Host Hightouch Events Path Pass", "https://example.com/v1/b", RES_ALLOW, "V46.79 規則限 hightouch-events.com；其他網域相同路徑維持原行為"))
    cases.append(TestCase("Regression: Lookalike Host Pass", "https://nothightouch-events.com/v1/b", RES_ALLOW, "V46.79 子網域比對需以 .hightouch-events.com 結尾；相似網域不得被連帶拋棄"))
    # --- V46.78 OneTrust mobile CMP banner config precise block ---
    cases.append(TestCase("Privacy: OneTrust Mobile CMP Banner Block", "https://mobile-data.onetrust.io/cfw/cmp/v1/banner", RES_BLOCK_403, "V46.78 OneTrust mobile CMP banner 設定端點；純 `/banner`（無尾斜線）不受既有多層樣式涵蓋，補 host-scoped CRITICAL_PATH_MAP RE: 精準 403"))
    cases.append(TestCase("Privacy: OneTrust Mobile CMP Banner Query Block", "https://mobile-data.onetrust.io/cfw/cmp/v1/banner?query=fixture", RES_BLOCK_403, "V46.78 精確端點規則涵蓋帶 query 版本"))
    cases.append(TestCase("Privacy: OneTrust Mobile CMP Banner Trailing Slash Block", "https://mobile-data.onetrust.io/cfw/cmp/v1/banner/", RES_BLOCK_403, "V46.78 尾斜線版本同屬端點本身"))
    cases.append(TestCase("Regression: OneTrust CMP Banner Sibling Pass", "https://mobile-data.onetrust.io/cfw/cmp/v1/banner-extra", RES_ALLOW, "V46.78 路徑邊界保護；相鄰 /banner-extra 不得被連帶封鎖"))
    cases.append(TestCase("Regression: OneTrust CMP Banner Subpath Still Blocked", "https://mobile-data.onetrust.io/cfw/cmp/v1/banner/extra", RES_BLOCK_403, "V46.78 下一層路徑仍由既有 HIGH_CONFIDENCE `/banner/` 層封鎖；本版未動該層"))
    cases.append(TestCase("Regression: OneTrust CMP Other Path Pass", "https://mobile-data.onetrust.io/cfw/cmp/v1/other", RES_ALLOW, "V46.78 規則只鎖 /cfw/cmp/v1/banner；同 host 其他路徑維持原行為"))
    cases.append(TestCase("Regression: Other Host CMP Banner Path Pass", "https://example.com/cfw/cmp/v1/banner", RES_ALLOW, "V46.78 規則限 mobile-data.onetrust.io；其他網域同一路徑維持原行為"))
    cases.append(TestCase("Regression: OneTrust CMP Subdomain Banner Block", "https://sub.mobile-data.onetrust.io/cfw/cmp/v1/banner", RES_BLOCK_403, "V46.78 CRITICAL_PATH_MAP 網域鍵命中子網域；子網域同端點一併封鎖"))
    # --- V46.67 Cursor Statsig event-registration telemetry precise drop ---
    cases.append(TestCase("Privacy: Cursor Statsig Event Registration Drop", "https://api3.cursor.sh/tev1/v1/rgstr?k=client-fixture&st=javascript-client&sv=3.33.3&t=1789779230985&sid=1e54ae98-38be-4640-bbba-58185a4b4107&ec=4", RES_DROP_204, "V46.67 Cursor Statsig SDK 事件登記端點（POST 202／GET 403 RBAC）確認為遙測性質；host-scoped CRITICAL_PATH_MAP DROP_RE 精準 204，與 statsig.anthropic.com、prodregistryv2.org 的 `/v1/rgstr` 同家族"))
    cases.append(TestCase("Privacy: Cursor Statsig Event Registration Bare Drop", "https://api3.cursor.sh/tev1/v1/rgstr", RES_DROP_204, "V46.67 精確端點規則不依賴 query 參數，裸路徑同樣 204 DROP"))
    cases.append(TestCase("Regression: Cursor Statsig Sibling Pass", "https://api3.cursor.sh/tev1/v1/rgstr-extra", RES_ALLOW, "V46.67 路徑邊界保護；相鄰 `/tev1/v1/rgstr-extra` 不得被連帶拋棄"))
    cases.append(TestCase("Regression: Cursor Telemetry Initialize Pass", "https://api3.cursor.sh/tev1/v1/initialize", RES_ALLOW, "V46.67 僅鎖事件登記端點；同樹 `/tev1/v1/initialize`（SDK 取設定）維持原行為"))
    cases.append(TestCase("Regression: Other Host Rgstr Pass", "https://api2.cursor.sh/tev1/v1/rgstr", RES_ALLOW, "V46.67 規則限 api3.cursor.sh；其他 Cursor host 相同路徑維持原行為"))
    # --- V46.65 pCloud eventslast functional API false-positive fix ---
    cases.append(TestCase("BugFix: pCloud Eventslast API Pass", "https://eapisgp1.pcloud.com/eventslast", RES_ALLOW, "V46.65 pCloud 登入後的 eventslast 功能性 API 被全域 `/events` L1 誤封；host-scoped PATH_EXEMPTIONS 精準放行"))
    cases.append(TestCase("BugFix: pCloud Eventslast Query Pass", "https://eapisgp1.pcloud.com/eventslast?auth=fixture&limit=20", RES_ALLOW, "V46.65 eventslast 帶 query 時仍由 raw pathname 精準豁免，不改動必要參數"))
    cases.append(TestCase("BugFix: pCloud Eventslast Trailing Slash Pass", "https://eapisgp1.pcloud.com/eventslast/?auth=fixture", RES_ALLOW, "V46.65 精準規則涵蓋選擇性尾斜線版本"))
    cases.append(TestCase("Regression: pCloud Eventslast Boundary Still Blocked", "https://eapisgp1.pcloud.com/eventslast-extra", RES_BLOCK_403, "V46.65 `^/eventslast/?$` 邊界保護；相鄰 eventslast-extra 仍由全域 `/events` L1 封鎖"))
    cases.append(TestCase("Regression: Other Host Eventslast Still Blocked", "https://example.com/eventslast", RES_BLOCK_403, "V46.65 豁免限於 eapisgp1.pcloud.com；其他網域相同路徑仍由 `/events` L1 封鎖"))

    # --- V46.64 AskMiso interactions endpoint precise block ---
    cases.append(TestCase("Privacy: AskMiso Interactions Endpoint Block", "https://api.askmiso.com/v1/interactions?api_key=fixture", RES_BLOCK_403, "V46.64 api.askmiso.com `/v1/interactions` 精確端點封鎖；query 版本命中 host-scoped CRITICAL_PATH_MAP，回傳 403"))
    cases.append(TestCase("Privacy: AskMiso Interactions Endpoint Without Query Block", "https://api.askmiso.com/v1/interactions", RES_BLOCK_403, "V46.64 精確端點規則不依賴 query 參數，無 query 版本同樣回傳 403"))
    cases.append(TestCase("Privacy: AskMiso Interactions Trailing Slash Block", "https://api.askmiso.com/v1/interactions/?api_key=fixture", RES_BLOCK_403, "V46.64 精確端點規則涵蓋選擇性尾斜線與 query 版本"))
    cases.append(TestCase("Regression: AskMiso Interactions Boundary Pass", "https://api.askmiso.com/v1/interactions-extra?api_key=fixture", RES_ALLOW, "V46.64 路徑邊界保護；相鄰 `/v1/interactions-extra` 不得被連帶封鎖"))

    # --- V46.63 Shopee traffic verification query fbq false-positive fix ---
    cases.append(TestCase("BugFix: Shopee Traffic Verification fbq Query Pass", "https://shopee.tw/verify/traffic?scene=crawler_item&anti_bot_tracking_id=opaque-fbq-token", RES_ALLOW, "V46.63 shopee.tw 流量驗證 query 的 opaque token 含 `fbq`；host-scoped PATH_EXEMPTIONS 精準放行功能性驗證端點"))
    cases.append(TestCase("BugFix: Shopee Traffic Verification Encoded fbq Pass", "https://shopee.tw/verify/traffic?is_initial=true&anti_bot_tracking_id=opaque-%66%62%71-token", RES_ALLOW, "V46.63 URL-decoded query token 含 `fbq` 時仍由 `/verify/traffic` 邊界豁免放行"))
    cases.append(TestCase("Regression: Shopee Traffic Verification Boundary Still Blocked", "https://shopee.tw/verify/traffic-extra?anti_bot_tracking_id=opaque-fbq-token", RES_BLOCK_403, "V46.63 豁免僅限 `/verify/traffic`；相鄰 `traffic-extra` 路徑仍由 PATH_BLOCK `fbq` 封鎖"))
    cases.append(TestCase("Regression: Other Host Traffic Verification fbq Still Blocked", "https://example.com/verify/traffic?anti_bot_tracking_id=opaque-fbq-token", RES_BLOCK_403, "V46.63 豁免限於 shopee.tw；其他網域相同 query token 仍由 PATH_BLOCK `fbq` 封鎖"))

    # --- V46.62 Shopee Janus app-auth login P0 false-positive fix ---
    cases.append(TestCase("BugFix: Shopee Janus App Auth Login Pass", "https://dem.shopee.com/dem/janus/v1/app-auth/login", RES_ALLOW, "V46.62 dem.shopee.com Janus app-auth login 功能性端點；host-level P0 不應攔截必要登入路徑"))
    cases.append(TestCase("BugFix: Shopee Janus App Auth Login Query Pass", "https://dem.shopee.com/dem/janus/v1/app-auth/login?state=fixture&token=fixture", RES_ALLOW, "V46.62 登入端點帶必要 state/token 參數時仍應放行；P0 路徑豁免後保留功能性參數"))
    cases.append(TestCase("Regression: Shopee Janus Login Boundary Still Blocked", "https://dem.shopee.com/dem/janus/v1/app-auth/login-extra", RES_BLOCK_403, "V46.62 精確 endpoint 邊界；相鄰 login-extra 路徑仍維持 dem.shopee.com P0 封鎖"))
    cases.append(TestCase("Regression: Shopee Janus Login Subdomain Still Blocked", "https://sub.dem.shopee.com/dem/janus/v1/app-auth/login", RES_BLOCK_403, "V46.62 豁免限於 dem.shopee.com 精確主機；子域名仍維持 P0 封鎖"))

    # --- V46.60 BusinessToday article ad text endpoint block ---
    cases.append(TestCase("AdBlock: BusinessToday Article Ad Text", "https://www.businesstoday.com.tw/api/article/ad_text?ver=1", RES_BLOCK_403, "V46.60 BusinessToday 文章內訂閱促銷文案 API 精確 403 封鎖，不封鎖整個站台"))
    cases.append(TestCase("AdBlock: BusinessToday Article Ad Text Without Query", "https://www.businesstoday.com.tw/api/article/ad_text", RES_BLOCK_403, "V46.60 精確端點規則不依賴 ver query 仍應封鎖"))
    cases.append(TestCase("Regression: BusinessToday Article Ad Text Boundary", "https://www.businesstoday.com.tw/api/article/ad_text-extra?ver=1", RES_ALLOW, "V46.60 邊界錨定避免相鄰 ad_text-extra 路徑被連帶封鎖"))

    # --- V46.61 CommandCode assets hash filename sp.js false-positive fix ---
    cases.append(TestCase("BugFix: CommandCode Auth Client Asset Pass", "https://commandcode.ai/assets/auth-client-BmzwGTsP.js", RES_ALLOW, "V46.61 commandcode.ai 認證 client bundle 檔名小寫後含 sp.js 子字串；host-scoped PATH_EXEMPTIONS /assets/ 精準放行，登入功能恢復"))
    cases.append(TestCase("BugFix: CommandCode Asset Hash sp.js Pass", "https://commandcode.ai/assets/app-x7k9sp.js", RES_ALLOW, "V46.61 未來任意 hash 檔名結尾含 sp.js 亦由 /assets/ 目錄豁免放行；chatgpt.com V46.50 同型先例"))
    cases.append(TestCase("Regression: CommandCode Non-Asset sp.js Still Block", "https://commandcode.ai/telemetry/x7k9sp.js", RES_BLOCK_403, "V46.61 豁免僅限 /assets/；同 host 其他含 sp.js 的路徑仍由 L1 攔截"))
    cases.append(TestCase("Regression: CommandCode Asset Boundary Still Block", "https://commandcode.ai/assets-extra/x7k9sp.js", RES_BLOCK_403, "V46.61 目錄前綴不含 /assets-extra/；相鄰路徑不得被連帶放行"))
    cases.append(TestCase("Regression: Other Host sp.js Asset Still Block", "https://example.com/assets/x7k9sp.js", RES_BLOCK_403, "V46.61 豁免限於 commandcode.ai；其他網域相同 sp.js 檔名仍由 L1 封鎖"))

    # --- V46.59 Patreon launcher feed query false-positive fix ---
    cases.append(TestCase("BugFix: Patreon Launcher Feed Collection Query Pass", "https://www.patreon.com/api/launcher_feed/v1?fields%5Bcollection%5D=num_posts,title&include-tree=items%7Bcard_collection%7Bcollection%7D%7D", RES_ALLOW, "V46.59 Patreon 首頁文章串流 API 的 collection query 欄位撞上全域 PATH_BLOCK collect；以 host-scoped PATH_EXEMPTIONS 精準放行"))
    cases.append(TestCase("Regression: Patreon Launcher Feed Version Boundary Still Blocked", "https://www.patreon.com/api/launcher_feed/v1-extra?fields%5Bcollection%5D=num_posts,title", RES_BLOCK_403, "V46.59 `^/api/launcher_feed/v1(?:/|$)` 邊界錨定；相鄰版本路徑不得被連帶放行"))
    cases.append(TestCase("Regression: Other Host Launcher Feed Collection Still Blocked", "https://example.com/api/launcher_feed/v1?fields%5Bcollection%5D=num_posts,title", RES_BLOCK_403, "V46.59 豁免限於 www.patreon.com；其他網域相同 query 仍由 collect 關鍵字封鎖"))
    # --- V46.57 Patreon article feed tracking endpoint false-positive fix ---
    cases.append(TestCase("BugFix: Patreon Article Feed Tracking Pass", "https://www.patreon.com/api/tracking", RES_ALLOW, "V46.57 Patreon 文章串流下拉更新所需的 POST-only `/api/tracking` 端點被全域 CRITICAL_PATH `/api/track` 前綴誤封；以 host-scoped PATH_EXEMPTIONS 精準放行"))
    cases.append(TestCase("BugFix: Patreon Article Feed Tracking Query Pass", "https://www.patreon.com/api/tracking?source=feed", RES_ALLOW, "V46.57 同一路徑帶 query 時仍應由 raw pathname 豁免，避免文章串流更新因 query 版本被誤封"))
    cases.append(TestCase("Regression: Patreon Tracking Boundary Still Blocked", "https://www.patreon.com/api/tracking-extra", RES_BLOCK_403, "V46.57 `^/api/tracking(?:/|$)` 邊界錨定；相鄰 `/api/tracking-extra` 不得被連帶放行"))
    # --- V46.56 momo Shopping Cart API /trackandhistory false-positive fix ---
    cases.append(TestCase("BugFix: Momo Cart API checkWishItem Pass", "https://cart.momoshop.com.tw/api/shoppingcart/trackandhistory/checkWishItem", RES_ALLOW, "V46.56 cart.momoshop.com.tw `/api/shoppingcart/` 加入 PATH_EXEMPTIONS；購物車 API 路徑 `/trackandhistory` 撞上全域 CRITICAL_PATH `/track` 關鍵字誤封，豁免後放行功能性願望清單查詢端點"))
    cases.append(TestCase("Regression: Momo Cart Bare /track Still Block", "https://cart.momoshop.com.tw/track/extra", RES_BLOCK_403, "V46.56 豁免僅限 `/api/shoppingcart/`；裸 `/track/extra` 仍由全域 CRITICAL_PATH `/track` 封鎖"))
    cases.append(TestCase("Regression: Momo Cart Non-Cart trackandhistory Still Block", "https://cart.momoshop.com.tw/other/trackandhistory", RES_BLOCK_403, "V46.56 豁免不涵蓋 `/api/shoppingcart/` 之外的路徑；`/other/trackandhistory` 含 `/track` 仍由 L1 攔截"))
    # --- V46.55 PXMart Nuxt3 hash asset false-positive fix ---
    cases.append(TestCase("BugFix: PXMart Nuxt3 BK JS Pass", "https://pxbox.es.pxmart.com.tw/_nuxt3/BK-gAc5P.js", RES_ALLOW, "V46.55 pxbox.es.pxmart.com.tw `/_nuxt3/` 加入 PATH_EXEMPTIONS；Nuxt 3 hash 檔名 `BK-` 前綴撞上 CRITICAL_PATH `\\/bk` 樣式誤封，豁免後放行功能性建置資源"))
    cases.append(TestCase("BugFix: PXMart Nuxt3 ActivityTag CSS Pass", "https://pxbox.es.pxmart.com.tw/_nuxt3/ActivityTag.BHUini8r.css", RES_ALLOW, "V46.55 同一豁免；元件名 `ActivityTag.` 撞上 CRITICAL_PATH `ytag\\.` 樣式誤封，豁免後放行 scoped 樣式資源"))
    cases.append(TestCase("Regression: PXMart Non-Nuxt /bk Still Block", "https://pxbox.es.pxmart.com.tw/bk", RES_BLOCK_403, "V46.55 豁免僅限 `/_nuxt3/`；裸 `/bk` 路徑仍由 CRITICAL_PATH `\\/bk` 樣式封鎖"))
    cases.append(TestCase("Regression: PXMart Nuxt3-extra Sibling Still Block", "https://pxbox.es.pxmart.com.tw/_nuxt3-extra/bk-gac5p.js", RES_BLOCK_403, "V46.55 `/_nuxt3/` 豁免不含相鄰 `/_nuxt3-extra/` 前綴；該路徑含 `/bk` 仍由 L1 攔截"))
    # --- V46.54 Atlassian Expect-CT report telemetry precise drop ---
    cases.append(TestCase("Privacy: Atlassian Expect-CT Report Drop", "https://web-security-reports.services.atlassian.com/expect-ct-report/global-proxy", RES_DROP_204, "V46.54 Atlassian Expect-CT 安全回報端點精準 DROP 204；避免安全診斷遙測外送且不以 403 造成瀏覽器可見錯誤"))
    cases.append(TestCase("Privacy: Atlassian Expect-CT Report Query Drop", "https://web-security-reports.services.atlassian.com/expect-ct-report/global-proxy?x=1", RES_DROP_204, "V46.54 `DROP_RE:^/expect-ct-report(?:/|\\?|$)` 覆蓋帶 query 的 Expect-CT 回報端點"))
    cases.append(TestCase("Safe: Atlassian Expect-CT Report Boundary Pass", "https://web-security-reports.services.atlassian.com/expect-ct-report-extra", RES_ALLOW, "V46.54 路徑邊界保護；相鄰 `/expect-ct-report-extra` 不得被連帶 DROP"))
    # --- V46.53 Atlassian OAuth login `audience` query false-positive fix ---
    cases.append(TestCase("BugFix: Atlassian Trello OAuth Login Pass", "https://id.atlassian.com/login?continue=https%3A%2F%2Fauth.atlassian.com%2Fauthorize%3Faudience%3Dapi.atlassian.com", RES_ALLOW, "V46.53 id.atlassian.com `/login` 精準 PATH_EXEMPTIONS；避免 OAuth 必要 `audience` 參數被 PATH_BLOCK 誤封，保留 Trello 授權登入流程"))
    cases.append(TestCase("Regression: Atlassian Login Boundary Still Filtered", "https://id.atlassian.com/login-extra?continue=https%3A%2F%2Fauth.atlassian.com%2Fauthorize%3Faudience%3Dapi.atlassian.com", RES_BLOCK_403, "V46.53 豁免以 `^/login(?:/|$)` 錨定；相鄰 `/login-extra` 不得被路徑豁免連帶放行"))
    # --- V46.52 X/Twitter pbs media image random-ID false positive fix ---
    cases.append(TestCase("BugFix: X PBS Media Image fbq Collision Pass", "https://pbs.twimg.com/media/HNR-YjFbQAAbldF?format=jpg&name=900x900", RES_ALLOW, "V46.52 pbs.twimg.com `/media/` 功能性圖片路徑加入 PATH_EXEMPTIONS；避免隨機媒體 ID 中的 `fbq` 子字串被 PATH_BLOCK 誤封"))
    cases.append(TestCase("Regression: X PBS Non-Media fbq Still Filtered", "https://pbs.twimg.com/telemetry/fbq", RES_DROP_204, "V46.52 豁免只限 `/media/`；其他含 `fbq` 的非圖片遙測路徑仍維持 PRIORITY_DROP 靜默丟棄"))
    # --- V46.49 X CSP violation report telemetry variants ---
    cases.append(TestCase("Privacy: X CSP Report Drop", "https://x.com/i/csp_report?a=O5RXE%3D%3D%3D&ro=false", RES_DROP_204, "V46.49 X CSP 單數回報路徑精準 DROP 204"))
    cases.append(TestCase("Privacy: X CSP Reports Drop", "https://x.com/i/csp_reports", RES_DROP_204, "V46.49 X CSP 複數回報路徑精準 DROP 204"))
    cases.append(TestCase("Privacy: X Legacy CSP Reports Drop", "https://x.com/1/csp_reports", RES_DROP_204, "V46.49 X `/1` 命名空間 CSP 複數回報路徑精準 DROP 204"))
    cases.append(TestCase("Privacy: X Ads API Domain Block", "https://ads-api.x.com/1.1/accounts/12345/campaigns", RES_BLOCK_403, "V46.40 ads-api.x.com 加入 PRIORITY_BLOCK_DOMAINS；X Ads API 專用網域應於 host-level 直接 403 封鎖"))
    cases.append(TestCase("Privacy: Twitter Ads API Domain Block", "https://ads-api.twitter.com/1.1/accounts/12345/campaigns", RES_BLOCK_403, "V46.40 ads-api.twitter.com 加入 PRIORITY_BLOCK_DOMAINS；Twitter Ads API 專用網域應於 host-level 直接 403 封鎖"))
    cases.append(TestCase("Privacy: X Promoted Content Log Block", "https://x.com/i/api/1.1/promoted_content/log.json", RES_BLOCK_403, "V46.37 x.com promoted_content/log.json 推廣內容回報端點；以 CRITICAL_PATH_MAP 精準封鎖"))
    cases.append(TestCase("Privacy: X GraphQL Error Log Block", "https://x.com/i/api/1.1/graphql/error_log.json", RES_BLOCK_403, "V46.38 x.com GraphQL error_log.json 錯誤回報端點；以 CRITICAL_PATH_MAP 精準封鎖，避免誤動 graphql/ 一般流量"))
    cases.append(TestCase("Privacy: X Video Ads Prerolls Block", "https://x.com/i/api/1.1/videoads/v2/prerolls.json", RES_BLOCK_403, "V46.39 x.com videoads/v2/prerolls.json 影片廣告預播端點；以 CRITICAL_PATH_MAP 精準封鎖，避免誤傷其他 videoads 路徑"))
    cases.append(TestCase("Safe: X Non-Analytics Ondemand JS Pass", "https://abs.twimg.com/responsive-web/client-web/ondemand.VideoPlayer.1a2b3c4d.js", RES_ALLOW, "V46.33 僅封鎖 InlinePlayerAnalytics 模組；其他 abs.twimg.com 按需播放器 JS 應維持放行"))
    cases.append(TestCase("Safe: X Static Asset Query Contains InlinePlayerAnalytics Pass", "https://abs.twimg.com/favicon.ico?next=/responsive-web/client-web/ondemand.inlineplayeranalytics", RES_ALLOW, "V46.33 規則改為 path 起始錨定；query 夾帶目標字串的其他靜態資產不應被誤封"))
    # --- V46.27 Perplexity phone verification regex block response fix ---
    cases.append(TestCase("Privacy: Perplexity Phone Verification Status Block", "https://www.perplexity.ai/api/auth/phone-verification/status", RES_BLOCK_403, "V46.27 www.perplexity.ai 手機驗證狀態查詢端點維持 regex 邊界精準攔截，但改為 403 BLOCK；功能狀態查詢 API 不應偽裝成成功"))
    cases.append(TestCase("Privacy: Perplexity Phone Verification Status With Query Block", "https://www.perplexity.ai/api/auth/phone-verification/status?source=settings", RES_BLOCK_403, "V46.27 RE:^/api/auth/phone-verification/status(?:\\?|$) 應覆蓋 query 版本且回 403"))
    cases.append(TestCase("Safe: Perplexity Phone Verification Status Check Pass", "https://www.perplexity.ai/api/auth/phone-verification/status-check", RES_ALLOW, "V46.27 維持 regex 邊界修正；status-check 不應被 phone-verification/status 規則連帶封鎖"))
    cases.append(TestCase("Safe: Perplexity Query Contains Target Path Pass", "https://www.perplexity.ai/api/redirect?next=/api/auth/phone-verification/status", RES_ALLOW, "V46.27 僅比對 path 起始邊界；query string 夾帶目標字串的其他路徑不應誤封"))
    cases.append(TestCase("Safe: Perplexity SSE Entry Creation Events Pass", "https://www.perplexity.ai/rest/sse/entry_creation_events", RES_ALLOW, "V46.27 保留 www.perplexity.ai SSE 事件流放行；確認 regex 邊界規則不誤傷 rest/sse 功能"))
    # --- V46.24 Coupang functional path false positive fixes ---
    cases.append(TestCase("BugFix: Coupang Loyalty Withdraw Benefit Pass", "https://loyalty.tw.coupang.com/m/loyalty/withdraw-request/popup/benefit", RES_ALLOW, "V46.24 loyalty.tw.coupang.com 功能性 popup 頁面被 PATH_BLOCK /popup/ 誤傷；以 PATH_EXEMPTIONS 精準放行退出優惠彈窗路徑"))
    cases.append(TestCase("BugFix: Coupang PushOnOff Events Pass", "https://cmapi.tw.coupang.com/v3/events/types/pushonoff/", RES_ALLOW, "V46.24 cmapi.tw.coupang.com 推播開關事件類型 API 被 CRITICAL_PATH_GENERIC /events 誤傷；PATH_EXEMPTIONS 精準放行"))
    cases.append(TestCase("Safe: Coupang Notification Message Count Pass", "https://notification-front-web.tw.coupang.com/api/v1/messages/count?isLogged=true&systemNoti=true&lastViewedAt=1779165851329", RES_ALLOW, "V46.24 notification-front-web.tw.coupang.com 系統通知數量查詢應維持放行；回歸測試鎖定現有正常行為"))
    # --- V46.23 BusinessWeekly ad material host semantics fix ---
    cases.append(TestCase("BugFix: BusinessWeekly Ad Material Host Exact Block", "https://admsmaterial.businessweekly.com.tw/", RES_BLOCK_403, "V46.23 admsmaterial.businessweekly.com.tw 維持單主機精確封鎖；從 PRIORITY_BLOCK_DOMAINS 移至 BLOCK_DOMAINS 後仍應 403"))
    cases.append(TestCase("BugFix: BusinessWeekly Ad Material CDN Subdomain Pass", "https://cdn.admsmaterial.businessweekly.com.tw/", RES_ALLOW, "V46.23 修正 PRIORITY_BLOCK_DOMAINS 萬用比對副作用；cdn.admsmaterial.businessweekly.com.tw 不應被連帶視為 P0 封鎖"))
    # --- V46.21 UMSNS short-link log precise drop ---
    cases.append(TestCase("Privacy: UMSNS Slink Logs Drop", "https://c.umsns.com/slink_logs", RES_DROP_204, "V46.21 c.umsns.com 短連結行為記錄端點 204 靜默拋棄；CRITICAL_PATH_MAP DROP:/slink_logs 精準攔截，不擴大到其他 deeplink 路徑"))
    cases.append(TestCase("Safe: UMSNS Deeplink Init Pass", "https://c.umsns.com/deeplink/init", RES_ALLOW, "V46.21 保留 c.umsns.com /deeplink/init 放行；未命中精準 DROP 規則，避免誤傷深連結初始化功能"))
    # --- V46.20 chatgpt.com /backend-api/o11y/v1/traces 誤封修正 ---
    cases.append(TestCase("BugFix: ChatGPT Codex o11y Traces Pass", "https://chatgpt.com/backend-api/o11y/v1/traces", RES_ALLOW, "V46.20 chatgpt.com Codex 頁面載入必要端點；PRIORITY_DROP /v1/traces 誤殺，前端未處理 204 導致頁面渲染中斷；PATH_EXEMPTIONS /backend-api/o11y/v1/traces 精準放行"))
    # --- V46.35 x.com live_video_stream status raw-path regex PATH_EXEMPTIONS ---
    cases.append(TestCase("BugFix: X Live Video Stream Status Pass", "https://x.com/i/api/1.1/live_video_stream/status/28_2066146387905978368?client=web&use_syndication_guest_id=false&cookie_set_host=x.com", RES_ALLOW, "V46.35 x.com live_video_stream/status/<id> 功能性影片/直播狀態 API；以 raw pathname 比對 RE:^/i/api/1\\.1/live_video_stream/status/[^/?]+$ 精準放行"))
    cases.append(TestCase("BugFix: X Live Video Stream Status Analytics Still Blocked", "https://x.com/i/api/1.1/live_video_stream/status/28_2066146387905978368/analytics/collect?client=web", RES_BLOCK_403, "V46.35 status/<id>/analytics/... 不應被 live_video_stream/status 資源豁免連帶放行"))
    cases.append(TestCase("BugFix: X Live Video Stream Encoded Query Delimiter Still Blocked", "https://x.com/i/api/1.1/live_video_stream/status/28%3F/analytics/collect?client=web", RES_BLOCK_403, "V46.35 status/<id>%3F/analytics/... 透過 decode 後 `?` 提前截斷的旁路應維持封鎖"))
    cases.append(TestCase("BugFix: X Live Video Stream Analytics Still Blocked", "https://x.com/i/api/1.1/live_video_stream/analytics/collect?client=web", RES_BLOCK_403, "V46.35 非 status 資源的 live_video_stream analytics 路徑仍應維持封鎖"))
    # --- V46.30 x.com Strato 推播權限狀態 API regex 錨定豁免 ---
    cases.append(TestCase("BugFix: X Strato Push Permissions State Pass", "https://x.com/i/api/1.1/strato/column/None/293437868,Mac%2FChrome,pushNotifications/clients/permissionsState", RES_ALLOW, "V46.30 x.com Strato 推播權限狀態 API；PATH_EXEMPTIONS 以 regex 同時錨定 Strato 前綴與 permissionsState 結尾精準放行"))
    cases.append(TestCase("BugFix: X Strato Analytics Still Blocked", "https://x.com/i/api/1.1/strato/column/None/293437868,Mac%2FChrome,analytics/collect", RES_BLOCK_403, "V46.30 其他 Strato 遙測路徑不應被連帶豁免；analytics/collect 仍應命中 PATH_BLOCK 關鍵字封鎖"))
    cases.append(TestCase("BugFix: X Non-Strato Push Permissions Still Blocked", "https://x.com/ads/pushnotifications/clients/permissionsstate", RES_BLOCK_403, "V46.30 非 Strato 的 x.com /ads/pushnotifications/clients/permissionsstate 不應被豁免；需維持 /ads/ 高信心封鎖"))
    # --- V46.19 x.com /account/authenticate_web_view 誤封修正 ---
    cases.append(TestCase("BugFix: X Tweet Analytics Auth Pass", "https://x.com/account/authenticate_web_view?redirect_url=https%3A%2F%2Fx.com%2Ffkhb90%2Fstatus%2F2064554007558001045%2Fanalytics", RES_ALLOW, "V46.19 x.com 推文成效數據驗證端點；redirect_url 含 /analytics 命中 PATH_BLOCK；PATH_EXEMPTIONS /account/authenticate_web_view 精準放行"))
    # --- V46.18 Google CSP report endpoint precise drop ---
    cases.append(TestCase("Privacy: Google CSP Report Drop", "https://csp.withgoogle.com/csp/gae4g-csp-collector/app-version", RES_DROP_204, "V46.18 csp.withgoogle.com CSP violation report 回報端點 204 靜默拋棄；不擴大封鎖 withgoogle.com"))
    # --- V46.16 Amazon Exports image asset PATH_EXEMPTIONS ---
    cases.append(TestCase("BugFix: Amazon Exports Homepage Image Pass", "https://m.media-amazon.com/images/G/01/AmazonExports/Events/2025/Bazaar_WIP_ImageRepository/ProdUAT/Homepage/WK43/Waterfall_1_zh-TW._SY1024_TTW_.webp", RES_ALLOW, "V46.16 m.media-amazon.com Amazon Exports 圖片資產路徑含 /Events/ 誤命中 CRITICAL_PATH_GENERIC；PATH_EXEMPTIONS /images/g/01/amazonexports/events/ 精準放行"))
    # --- V46.15 ChatGPT Codex Cloud analytics settings PATH_EXEMPTIONS ---
    cases.append(TestCase("BugFix: ChatGPT Codex Cloud Analytics Settings Pass", "https://chatgpt.com/codex/cloud/settings/analytics", RES_ALLOW, "V46.15 移除 CRITICAL_PATH_MAP /codex/cloud/settings/analytics 封鎖；交由 PATH_EXEMPTIONS /codex/cloud/sett 放行 Codex Cloud 設定頁相關請求"))
    # --- V46.14 Coupang add-to-cart PATH_EXEMPTIONS ---
    cases.append(TestCase("BugFix: Coupang AddToCart API Pass", "https://cmapi.tw.coupang.com/modular/v1/endpoints/2356/sdp/v2/widget/products/263103262441478/add-to-cart?sdp-st=H4sIAAAAAAAA_12RXU_CMBSG_0uvuUBBF3YHAmpi2HTgLs1hPYzG0ta2Y0HCf7f7YJ1crel5-r7Pyc7kme1sqkEpJvIEOWY2Bg0HQ8LzZUBmaC3qT-AFRsoyKWKWfaOukYbYCGZjzTJcyzzn2D0mhSgpCXfADTqseb2GbR-Rlh8ZCe-DYDIajoPJePQQBI9VbSFoHzS1GNLm3iTsF0k4dODiiMJOs9qsdSIIloTkY_EWTefEMUupS9B0rYHiq8eumUvLan_v-gJVyxa0FyhlOx64d90xL013zowPSGU5FXQl3TdpW3ytUY4kq2j1lUZp5bcuZS3wJA-KMxAZengvSxdSjxurGeiuci85rSpYLjbqduyC58jZEfXp9s_Qf_eefy9AWGZPnvwh4V0vKKb0ulq7WGLBFqa3HFX0Zr1a3kcqprIq9fIH60FytXsCAAA&metaData=eyJzIjoiTk9STUFMXzMiLCJrIjoibWpqb3UxZHZiMHhpcjNxZ2dhIiwiZCI6W3sidCI6Wzc2MzcsNzY1Ml19XSwibyI6NiwibCI6eyJwIjoyNjMxMDMyNjI0NDE0NzgsImkiOjI3NzkzMTQzOTkxNTAxMywidiI6Mjc3OTMwNDc5NDM1Nzc2fSwiZSI6eyJzIjoiZTcyOWYwOThiMWRlNDhiNDlkOTk1MTcxMDhjNzhhZDkyNTNlYzQyZiIsInN0IjoiTXlDb3VwYW5nX215X29yZGVyc19saXN0X3Byb2R1Y3RfaW1hZ2UiLCJhdHIiOnRydWUsImUiOmZhbHNlLCJyIjowLCJwdiI6IkIyRDREQ0E4LTYxODctNDMwQy04OURGLTRFRjU2ODRCOURENiIsIm5jIjp0cnVlLCJmcyI6ZmFsc2UsInNmYiI6ZmFsc2UsInNxYiI6ZmFsc2UsInNic25iIjpmYWxzZSwic3BwaSI6ZmFsc2UsImlsIjoiQiIsIm5sYyI6ZmFsc2V9LCJmIjp0cnVlfQ", RES_ALLOW, "V46.14 cmapi.tw.coupang.com /add-to-cart 放行；避免下單流程 API 被關鍵字掃描誤封"))
    # --- V46.13 PATH_EXEMPTIONS anchor hardening ---
    cases.append(TestCase("BugFix: G2A Query Injection Should Still Block", "https://mobile-api.g2a.com/api/v1/track?next=/api/v1/transactions/6a09142d-1e85-4fa6-9f35-2fa7f7425f65", RES_BLOCK_403, "V46.13 PATH_EXEMPTIONS 僅比對 pathname（不含 query），query 夾帶豁免字串不可繞過 L1"))
    # --- V46.12 G2A transactions API PATH_EXEMPTIONS ---
    cases.append(TestCase("BugFix: G2A Transactions API Pass", "https://mobile-api.g2a.com/api/v1/transactions/6a09142d-1e85-4fa6-9f35-2fa7f7425f65", RES_ALLOW, "V46.12 修正 L1 `/api/v1/t` 前綴誤封；PATH_EXEMPTIONS /api/v1/transactions/ 精準放行交易查詢"))
    # --- V46.11 edith.xiaohongshu.com metrics_report DROP_RE version-flexible ---
    cases.append(TestCase("Privacy: Xiaohongshu Note Metrics Report Drop V2", "https://edith.xiaohongshu.com/api/sns/v2/note/metrics_report", RES_DROP_204, "V46.11 使用 DROP_RE:^/api/sns/v\\d+/note/metrics_report(?:[/?#]|$) 覆蓋 vN 版本升級，命中 204 DROP"))
    # --- V46.10 adhacker.online wildcard domain block ---
    cases.append(TestCase("Privacy: AdHacker AU Subdomain Block", "https://au.adhacker.online/track?event=pageview", RES_BLOCK_403, "V46.10 adhacker.online 廣告追蹤基礎設施封鎖；BLOCK_DOMAINS_WILDCARDS 覆蓋 au. 子域"))
    # --- V46.09 x.com HomeTimeline GraphQL API 誤封修正 ---
    cases.append(TestCase("BugFix: X HomeTimeline GraphQL Pass", "https://x.com/i/api/graphql/-M5P8LkjBRfeMF2MRJfbqA/HomeTimeline?variables=%7B%22count%22%3A20%2C%22includePromotedContent%22%3Atrue%7D&features=%7B%22responsive_web_grok_analysis_button_from_backend%22%3Atrue%7D", RES_ALLOW, "V46.09 x.com HomeTimeline GraphQL API 誤封修正；features 解碼後含 analysis 命中 PATH_BLOCK；PATH_EXEMPTIONS /i/api/graphql/ 提前放行"))
    # --- V46.08 cmnews.com.tw userBehaviorLog 誤放行修正 ---
    cases.append(TestCase("Privacy: cmnews User Behavior Log Drop", "https://cmnews.com.tw/api/userBehaviorLog/Log", RES_DROP_204, "V46.08 中廣新聞網使用者行為日誌端點；camelCase userbehaviorlog 繞過 user-behavior（有連字號）及 /log/（需尾部斜線）；DROP 新增 userbehaviorlog 精準覆蓋"))
    # --- V46.07 PATH_EXEMPTIONS Hushed 豁免路徑縮窄 ---
    cases.append(TestCase("BugFix: Hushed VoIP Event Stream Pass", "https://api.production.hushed.com/v1/maelstrom/events", RES_ALLOW, "V46.07 Hushed VoIP 即時事件流；PATH_EXEMPTIONS 精確豁免 /v1/maelstrom/events，消除 /v1/maelstrom/ 前綴過寬風險"))
    # --- V46.05 mail.aol.com /m/log DROP_RE 邊界精準錨定 ---
    cases.append(TestCase("Privacy: AOL Mail Mobile Log Drop", "https://mail.aol.com/m/log?appid=aolappiosmobile&count=18&logmode=2", RES_DROP_204, "V46.05 mail.aol.com /m/log 行動端日誌端點；DROP_RE:^/m/log(\\?|$) 錨定邊界精準 DROP 204"))
    cases.append(TestCase("BugFix: AOL Mail Login Not Dropped", "https://mail.aol.com/m/login?username=test", RES_ALLOW, "V46.05 /m/login 不應被 /m/log 規則誤殺；DROP_RE 邊界錨定確保不命中"))
    # --- V46.03 apis.mail.aol.com 誤封修正 (DROP /batch? 誤殺收件匣 API) ---
    cases.append(TestCase("BugFix: AOL Mail Inbox Batch API Pass", "https://apis.mail.aol.com/ws/v3/batch?appid=aolappiosmobile&ymreqid=78b0f7e4-185c-f0d8-2d6f-68001b010a00&retryCount=0&appVer=7.82.0_18492&name=GetMessages&mobileBatch=GtMssgGtTOMCrds_1&mobileSrc=main", RES_ALLOW, "V46.03 AOL Mail 收件匣 API 誤封修正；DROP keyword /batch? 誤殺 /ws/v3/batch?name=GetMessages；apis.mail.aol.com 升至 HARD_WHITELIST Step 5 直接放行"))
    # --- V45.79 legy.line-apps.com 誤封修正 (96110 子字串誤殺) ---
    cases.append(TestCase("BugFix: LINE Album Photo API Pass", "https://legy.line-apps.com/ext/album/api/v6/albums/5273466119896961102/photos?orderBy=createTimeDesc&filterType=all&include=album", RES_ALLOW, "V45.79 LINE 相簿照片 API 誤封修正；相簿 ID 5273466119896961102 含子字串 96110 觸發 PATH_BLOCK 誤殺；legy.line-apps.com 升至 HARD_WHITELIST 完全豁免路徑掃描"))
    cases.append(TestCase("BugFix: LINE Album Support Promotion Pass", "https://legy.line-apps.com/ext/album/support/v1/promotion?language=zh-Hant_TW&os=iOS&isPremium=false", RES_ALLOW, "V45.79 LINE 相簿支援推廣頁確認通過；promotion 路徑無關鍵字命中，原本即放行；Hard-WL 升級後同樣通過"))
    # --- V45.78 Mistral AI 數據湖事件上報 ---
    cases.append(TestCase("Privacy: Mistral Chat SendEventToDatalake Drop", "https://chat.mistral.ai/api/trpc/event.sendEventToDatalake?batch=1", RES_DROP_204, "V45.78 Mistral AI 聊天介面 tRPC event.sendEventToDatalake 數據湖事件批次上報 DROP；路徑名稱完全自我揭露；DROP:/api/trpc/event. 前綴覆蓋所有 event.* 遙測程序"))
    # --- V45.63 Claude.ai 事件記錄遙測 ---
    cases.append(TestCase("Privacy: Claude.ai Event Logging Drop", "https://claude.ai/api/event_logging/v2/batch?", RES_DROP_204, "V45.63 Claude.ai 事件記錄批次遙測上傳 DROP；CRITICAL_PATH_MAP 第一步執行早於 SOFT_WHITELIST；與 statsig.anthropic.com 同屬 Anthropic 遙測基礎設施"))
    # --- V45.90 Klook 廣告端點封鎖 ---
    cases.append(TestCase("AdBlock: Klook Adsrv Pendant Drop", "https://appapi.klook.com/v1/adsrv/public/window/ad?window=app_pendant_homepage&trigger_type=cold_into_home", RES_DROP_204, "V45.90 Klook adsrv 廣告版位請求 DROP；app_pendant_homepage 廣告"))
    cases.append(TestCase("AdBlock: Klook Usrcsrv Splash Ads Drop", "https://appapi.klook.com/v1/usrcsrv/splash/ads", RES_DROP_204, "V45.90 Klook 開屏廣告拉取 DROP"))
    cases.append(TestCase("Functional: Klook LiveActivity Token Pass", "https://appapi.klook.com/v1/platformbffsrv/liveactivity/service/report_live_activity_token", RES_ALLOW, "V45.90 Klook iOS Live Activity push token 功能性端點放行；訂單即時更新所需"))
    # --- V45.89 help.uber.com /_track 頁面追蹤 ---
    cases.append(TestCase("Privacy: Uber Help Center Track Drop", "https://help.uber.com/_track?nodeId=44c3136d-1dd4-431a-b44a-ceabf5e1e1f3&jobId=d45d86e4-a89f-4ab7-9934-f73969b116d9", RES_DROP_204, "V45.89 Uber 幫助中心頁面追蹤 DROP；/_track + nodeId/jobId UUID = 使用者文章閱讀路徑追蹤"))
    # --- V45.88 Uber IBT 追蹤端點 ---
    cases.append(TestCase("Privacy: Uber IBT Tracking Block", "https://tracking.ibt.uber.com/v1/events", RES_BLOCK_403, "V45.88 Uber In-app Behavioral Telemetry 追蹤封鎖；與 metrics.uber.com / event-tracker.uber.com 同系列"))
    # --- V45.87 Ghostery 匿名數據貢獻端點 ---
    cases.append(TestCase("Privacy: Ghostery Anonymous Communication Block", "https://anonymous-communication.ghostery.net/hw", RES_BLOCK_403, "V45.87 Ghostery Human Web 匿名瀏覽數據回報端點封鎖；核心封鎖功能不依賴此節點"))
    # --- V45.86 ByteDance Volcano APM + Volces gator ---
    cases.append(TestCase("Privacy: ByteDance Volcano APM Block", "https://apm.volccdn.com/applog/v2/list", RES_BLOCK_403, "V45.86 ByteDance Volcano CDN APM 應用效能監控遙測封鎖；apm.volccdn.com 精準子域封鎖"))
    cases.append(TestCase("Privacy: ByteDance Volces Gator Block", "https://gator.volces.com/collect/v2", RES_BLOCK_403, "V45.86 火山引擎 Volces 數據聚合閘道封鎖；gator = data aggregator/collector"))
    # --- V45.85 api.anthropic.com 事件記錄遙測 ---
    cases.append(TestCase("Privacy: Anthropic API Event Logging Drop", "https://api.anthropic.com/api/event_logging/v2/batch", RES_DROP_204, "V45.85 Anthropic API 事件記錄遙測 DROP；與 claude.ai 相同端點；CRITICAL_PATH_MAP 先於 HARD_WHITELIST 執行，精準封鎖遙測，不影響 /v1/messages 開發者 API"))
    # --- V45.64 Amap mps lyrdata + m5 ipx dot_report ---
    cases.append(TestCase("Privacy: Amap MPS Lyrdata Render Drop", "https://mps.amap.com/ws/mps/lyrdata/rendermap?ent=2&csid=2BD6DC51-9E20-4457-9D07-AC98235B563B", RES_DROP_204, "V45.64 高德地圖 mps.amap.com lyrdata 渲染遙測 DROP；無座標參數僅帶 csid= 設備指紋，為渲染事件上報非正常圖層拉取"))
    cases.append(TestCase("Privacy: Amap m5 IPX Dot Report Drop", "https://m5.amap.com/ws/ipx/v2/res/dot_report?ent=2&csid=92F87535-95D9-4FCF-BF92-7DEF29CFC9DC", RES_DROP_204, "V45.64 高德地圖 m5 ipx dot_report 資料點上報 DROP；ipx = in-product experience 遙測命名空間，DROP:/ws/ipx/ 前綴覆蓋"))
    cases.append(TestCase("Privacy: Amap Task Monitor Drop", "https://tm.amap.com/task/report?cpu=high", RES_DROP_204, "封鎖 Task Monitor 非同步任務監控遙測"))
    # --- V45.65 m5 shield/search/data_report ---
    cases.append(TestCase("Privacy: Amap m5 Shield Search Data Report Drop", "https://m5.amap.com/ws/shield/search/data_report?ent=2&csid=B42DA439-CAC7-44F8-9115-D8B9C7D4E172", RES_DROP_204, "V45.65 高德地圖 m5 shield/search/data_report 搜尋行為資料上報 DROP；in= 加密包 + csid=，與既有 shield 封鎖路徑同屬一脈"))
    # --- V45.66 goqual.com IoT + Naver Maps evtp ---
    cases.append(TestCase("Privacy: Goqual IoT Log Block", "https://a1-cube.cube.goqual.com/log.json", RES_BLOCK_403, "V45.66 goqual.com 韓國智慧家居 IoT 平台設備遙測日誌封鎖；BLOCK_DOMAINS_WILDCARDS 覆蓋所有子域"))
    cases.append(TestCase("AdBlock: Naver Maps EVTP Ad Tile Drop", "https://map.pstatic.net/evtp/poi/event/tile/v1/4/14/6.json?version=463500", RES_DROP_204, "V45.66 Naver Maps 이벤트 프로모션 타일 廣告 POI 疊加圖磚 DROP；與 searchad-phinf 同屬 Naver 廣告基礎設施"))
    # --- V45.67 Naver GFP SDK + nvbpc/wmts/adm ---
    cases.append(TestCase("AdBlock: Naver GFP Display SDK Block", "https://ssl.pstatic.net/tveta/libs/glad/prod/3.9.0/gfp-display-sdk.js", RES_BLOCK_403, "V45.67 Naver tveta TV 廣告平台 GFP Display SDK 封鎖；glad = GFP Linked Ad SDK；403 阻止廣告腳本載入"))
    cases.append(TestCase("AdBlock: Naver GFP NAC Synchronizer Block", "https://ssl.pstatic.net/melona/libs/gfp-nac-module/synchronizer.js", RES_BLOCK_403, "V45.67 Naver GFP Native Ad Content 模組同步器封鎖；gfp-nac-module = 原生廣告內容 GFP 模組；403 封鎖"))
    cases.append(TestCase("AdBlock: Naver Maps NVBPC WMTS Ad Tile Drop", "https://map.pstatic.net/nvbpc/wmts/adm/71019042-d2dc-4189-9239-9217a6a67f3f/getTile/55905/25391/16/pbf", RES_DROP_204, "V45.67 Naver Maps Ad Manager WMTS 地理定向廣告向量圖磚 DROP；UUID 廣告素材 ID + pbf 格式，同 evtp 廣告疊加層性質"))
    # --- V45.68 dypnsapi-dualstack + acs.m.taobao ---
    cases.append(TestCase("Privacy: Alibaba DYPNS Dualstack Block", "https://dypnsapi-dualstack.aliyuncs.com/api/v1/check", RES_BLOCK_403, "V45.68 阿里雲 DYPNS 電話號碼服務 API 雙棧端點封鎖；BLOCK_DOMAINS 精確封鎖"))
    cases.append(TestCase("Privacy: Taobao ACS Drop", "https://acs.m.taobao.com/gw/mtop.common.getconf/1.0/?ttid=test", RES_DROP_204, "V45.68 淘寶行動端 ACS 服務全域 DROP；與 amdc.m.taobao.com 同屬行動端基礎設施"))
    cases.append(TestCase("Privacy: Amap Updatable V2 Log Drop", "https://m5.amap.com/ws/shield/nest/updatable/v2/log?ent=2", RES_DROP_204, "補齊 /v2/log 版本化 API 邊界防禦"))
    # --- V45.69 Meta AI /monitoring + /api/analytics ---
    cases.append(TestCase("Privacy: Meta AI Monitoring Drop", "https://www.meta.ai/monitoring?o=4509963614355457&p=4510506330423296&r=us", RES_DROP_204, "V45.69 Meta AI /monitoring 遙測監控 DROP；o/p/r 物件/版位/地區 ID 確認為後台遙測"))
    cases.append(TestCase("Privacy: Meta AI Analytics Drop", "https://www.meta.ai/api/analytics", RES_DROP_204, "V45.69 Meta AI /api/analytics 分析追蹤端點 DROP"))
    cases.append(TestCase("Safe: Meta AI Feedback Animation Allow", "https://www.meta.ai/animations/feedback-positive.json", RES_ALLOW, "V45.69 Meta AI Lottie UI 動畫資源正常放行；/monitoring + /api/analytics 精確封鎖不影響 /animations/"))
    # --- V45.70 alibabachengdun.com 城盾 SDK ---
    cases.append(TestCase("Privacy: Alibaba Chengdun UMDC Block", "https://umdc.alibabachengdun.com/sg/data.json?evt=9002&pn=com.autonavi.amap&pv=16.13.8&pt=1&os=1", RES_BLOCK_403, "V45.70 阿里巴巴城盾 UMDC 用戶行動設備採集節點封鎖；pn=com.autonavi.amap 確認來源，BLOCK_DOMAINS_WILDCARDS 覆蓋所有子域"))
    cases.append(TestCase("Privacy: Alibaba Chengdun MUM RepTg Block", "https://mum.alibabachengdun.com/repTg.json?pn=com.autonavi.amap&pv=16.13.8&pt=1&os=1", RES_BLOCK_403, "V45.70 阿里巴巴城盾 MUM repTg 上報節點封鎖；repTg = report Tag 設備指紋上報"))
    cases.append(TestCase("Privacy: Bilibili SPI Finger Drop", "https://api.bilibili.com/x/frontend/finger/spi", RES_DROP_204, "V46.01 Bilibili SPI 設備指紋採集端點靜默拋棄；finger/spi = Super Privacy Interface，PATH_BLOCK fingerprint 因縮寫形式漏網，CRITICAL_PATH_MAP DROP:/x/frontend/finger/ 精準補封"))
    cases.append(TestCase("Privacy: Resend Dead-Clicks Block", "https://resend.com/relay-qWzP/static/dead-clicks-autocapture.js?v=1.372.9", RES_BLOCK_403, "V46.02 resend.com 郵件收件人點擊行為追蹤腳本封鎖；.js+/static/ 雙重旁路導致 pathScanner SKIP，CRITICAL_PATH_MAP dead-clicks-autocapture Step 5 精準攔截"))
    cases.append(TestCase("Quark Applog Perf Drop", "https://applog-perf.lc.quark.cn/collect?evt=launch", RES_DROP_204, "V45.98 quark applog-perf 遙測主機以 CRITICAL_PATH_MAP DROP:/ 精準拋棄"))
    cases.append(TestCase("Privacy: UCWeb PUDS Drop", "https://puds.ucweb.com/collect?v=1", RES_DROP_204, "V45.98 ucweb puds 遙測主機以 CRITICAL_PATH_MAP DROP:/ 精準拋棄"))
    cases.append(TestCase("Privacy: Taobao Adashx4yt Drop", "https://adashx4yt.m.taobao.com/gw/mtop.et.log/1.0/", RES_DROP_204, "V45.98 taobao adashx4yt 遙測主機以 CRITICAL_PATH_MAP DROP:/ 精準拋棄"))
    # --- V45.71 center.amap.com share/mainpage/lbs/info ---
    cases.append(TestCase("Privacy: Amap Center Share LBS Info Drop", "https://center.amap.com/ws/share/mainpage/lbs/info?ent=2&csid=48D0E906-DC1B-44D9-8157-4BFA4B158C24", RES_DROP_204, "V45.71 高德地圖 center.amap.com 位置分享 LBS 遙測 DROP；in= 加密包 + csid=，share/mainpage 分享主頁遙測"))
    # --- V45.73 center.amap.com user/task/ + m5 faas get-tasks functional ---
    cases.append(TestCase("Privacy: Amap Center User Task Progress Drop", "https://center.amap.com/ws/user/task/update/progress?ent=2&in=a652B3Dk2jB73&csid=DDDF777E-983E-4434-97F3-BF74B2EDBBE4", RES_DROP_204, "V45.73 高德地圖 center.amap.com 用戶任務進度上報 DROP；in= 加密包 + csid=，update/progress 行為進度遙測"))
    cases.append(TestCase("Privacy: Amap m5 FaaS Get Tasks Blocked (V47.10 policy)", "https://m5.amap.com/ws/faas/amap-navigation/task-platform/get-tasks?ent=2&csid=40FDA3EF-194B-49E2-B72E-B066396EFAD5", RES_BLOCK_403, "V47.10 依使用者授權封鎖精確主機＋精確路徑（403 Blocked by Exact Host Path），覆蓋 V45.73 原功能性放行判定"))
    # --- V45.72 m5 frogserver/ 前綴升級 ---
    cases.append(TestCase("Privacy: Amap m5 Frogserver RD Displist Drop", "https://m5.amap.com/ws/shield/frogserver/rd/displist?ent=2&csid=5A42B4DE-376B-4318-BCD1-F885E994DCD3", RES_DROP_204, "V45.72 高德地圖 m5 frogserver rd/displist remote dispatch list DROP；DROP:/ws/shield/frogserver/ 前綴升級覆蓋所有 frogserver 子路徑"))
    cases.append(TestCase("Privacy: Amap Updatable Future V77 Log Drop", "https://m5.amap.com/ws/shield/nest/updatable/v77/log?ent=2", RES_DROP_204, "DROP_RE 覆蓋未來 vN/log 版本升級路徑"))
    cases.append(TestCase("Privacy: Amap Galaxy Data Drop", "https://info.amap.com/ws/shield/galaxy/data?ent=2&csid=615A3F7F-1E14-4AEF-B540-0DFFB75FD376", RES_DROP_204, "封鎖 info.amap.com 盾系 galaxy 遙測資料回傳"))
    cases.append(TestCase("Privacy: Amap Session Report Drop", "https://passport.amap.com/ws/auth/session-report?ent=2&csid=65AA4022-A95A-4103-B319-04431EF195D6", RES_DROP_204, "封鎖 passport.amap.com session-report 工作階段遙測上報"))
    cases.append(TestCase("Privacy: Amap Frogserver Updatable Drop", "https://m5.amap.com/ws/shield/frogserver/aocs/updatable/1?ent=2&csid=5877A52E-74BD-4CF9-94F6-C59DE3823A7C", RES_DROP_204, "封鎖 m5 frogserver aocs updatable 遙測/策略更新通道"))

    # =====================================================================
    #  擴展測試矩陣：邊界、變異、優先級衝突、完整覆蓋
    # =====================================================================

    for d in RULES_DB["OAUTH_SAFE_HARBOR_DOMAINS"]:
        if d == 'accounts.youtube.com':
            cases.append(TestCase("Auto: OAuth (YT Exception)", f"https://{d}/page?utm_source=test", RES_CLEAN_302, "accounts.youtube.com 被排除出 OAuth Safe Harbor，非 OAuth 路徑時應淨化參數"))
        else:
            cases.append(TestCase("Auto: OAuth Safe Harbor", f"https://{d}/oauth2/authorize?utm_source=test&state=abc", RES_ALLOW, "OAuth 安全港全面豁免參數淨化"))
    cases.append(TestCase("Edge: OAuth Path Regex", "https://example.com/login?utm_source=test", RES_ALLOW, "OAuth 路徑正則匹配 /login 豁免參數淨化"))
    cases.append(TestCase("Edge: OAuth Path /authorize", "https://example.com/oauth2/authorize?utm_source=test", RES_ALLOW, "OAuth 路徑正則匹配 /oauth2/authorize 豁免參數淨化"))
    cases.append(TestCase("Edge: OAuth Path /signin", "https://example.com/signin?fbclid=test", RES_ALLOW, "OAuth 路徑正則匹配 /signin 豁免參數淨化"))
    cases.append(TestCase("Edge: OAuth Path /session", "https://example.com/session?gclid=test", RES_ALLOW, "OAuth 路徑正則匹配 /session 豁免參數淨化"))

    for d in RULES_DB["ABSOLUTE_BYPASS_DOMAINS"]["EXACT"]:
        cases.append(TestCase("Auto: Absolute Bypass (Exact)", f"https://{d}/api/pay?utm_source=test&fbclid=abc", RES_ALLOW, "絕對繞過域名立即放行，不做任何處理"))
    for d in RULES_DB["ABSOLUTE_BYPASS_DOMAINS"]["WILDCARDS"][:10]:
        cases.append(TestCase("Auto: Absolute Bypass (WC)", f"https://www.{d}/transfer?gclid=test", RES_ALLOW, "萬用字元絕對繞過，子域名繼承"))
    cases.append(TestCase("Edge: Absolute Bypass + Tracking Path", "https://api.ecpay.com.tw/track/pixel?fbclid=123", RES_ALLOW, "絕對繞過優先級高於路徑關鍵字掃描"))

    param_exempt_all = set(RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["EXACT"])
    for wc in RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["WILDCARDS"]:
        param_exempt_all.add(wc)
    for d in RULES_DB["HARD_WHITELIST"]["EXACT"][:15]:
        is_param_exempt = any(d == e or d.endswith('.' + e) for e in param_exempt_all)
        is_api_prefix = d.startswith('api.') or d.startswith('appapi.')
        if is_param_exempt:
            exp = RES_ALLOW
        elif is_api_prefix:
            exp = RES_REWRITE
        else:
            exp = RES_CLEAN_302
        cases.append(TestCase("Auto: Hard WL (Exact)", f"https://{d}/page?utm_source=test", exp, "硬白名單精確匹配，依子域名決定淨化方式"))

    for d in RULES_DB["SOFT_WHITELIST"]["EXACT"][:10]:
        cases.append(TestCase("Auto: Soft WL (Exact)", f"https://{d}/safe/data", RES_ALLOW, "軟白名單精確匹配，無追蹤參數時直接放行"))
    for d in RULES_DB["SOFT_WHITELIST"]["EXACT"][:5]:
        is_api_prefix = d.startswith('api.') or d.startswith('appapi.')
        exp = RES_REWRITE if is_api_prefix else RES_CLEAN_302
        cases.append(TestCase("Auto: Soft WL + Param", f"https://{d}/page?utm_source=fb", exp, "軟白名單精確匹配，含追蹤參數時依子域名決定淨化方式"))

    # Auto-generated BLOCK_DOMAINS_REGEX coverage — one representative block + one non-match per pattern
    _REGEX_BLOCK_SAMPLES = [
        # (hostname_to_block, hostname_nonmatch, pattern_note)
        ("ads.ettoday.net",                  "www.ettoday.net",          "ads?.ettoday.net"),
        ("ad2.ettoday.net",                  "ettoday.net",              "ads?\\d*.ettoday.net"),
        ("ads.ltn.com.tw",                   "www.ltn.com.tw",           "ads?.ltn.com.tw"),
        ("browser-intake-us3-datadoghq.com", "intake.datadoghq.com",    "browser-intake-*.datadoghq.com"),
        ("browser-intake-eu1-datadoghq.eu",  "datadoghq.eu",            "browser-intake-*.datadoghq.eu"),
        ("adunblock.workers.dev",            "workers.dev",              "adunblock*.workers.dev"),
        ("sub.adunblock99.workers.dev",      "adblock.workers.dev",     "subdomain adunblock*.workers.dev"),
        ("ads-i1.xhscdn.com",                "sns-img-qc.xhscdn.com",   "ads-i<N>.xhscdn.com"),
    ]
    for block_host, allow_host, note in _REGEX_BLOCK_SAMPLES:
        cases.append(TestCase("Auto: Regex Domain Block", f"https://{block_host}/path", RES_BLOCK_403, f"正則封鎖: {note}"))
        cases.append(TestCase("Auto: Regex Domain Non-Match", f"https://{allow_host}/page", RES_ALLOW, f"非匹配放行: {note}"))

    for d in RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["EXACT"]:
        cases.append(TestCase("Auto: Param Exempt (Exact)", f"https://{d}/page?utm_source=test&fbclid=abc", RES_ALLOW, "參數淨化豁免域名，保留所有追蹤參數"))
    for d in RULES_DB["PARAM_CLEANING_EXEMPTED_DOMAINS"]["WILDCARDS"][:8]:
        cases.append(TestCase("Auto: Param Exempt (WC)", f"https://sub.{d}/api?gclid=test&device_id=abc", RES_ALLOW, "萬用字元參數淨化豁免域名"))

    for d in RULES_DB["SILENT_REWRITE_DOMAINS"]["WILDCARDS"]:
        cases.append(TestCase("Auto: Silent Rewrite Domain", f"https://www.{d}/page?utm_source=test", RES_REWRITE, "靜默重寫域名使用 REWRITE 而非 302 重定向"))

    # HEURISTIC regex: blocks ?ad_xxx=, ?ads_xxx=, ?campaign_xxx=, ?tracker_xxx= before param cleaning
    _heuristic_re = re.compile(r'[?&](ad|ads|campaign|tracker)_[a-z]+=', re.IGNORECASE)
    for prefix in RULES_DB["PARAMS_PREFIXES"]:
        sample_param = prefix.rstrip('_') + '_testval'
        test_path = f"/page?{sample_param}=test123"
        # Skip if the HEURISTIC regex or PATH_BLOCK would block before param cleaning runs
        if _heuristic_re.search(test_path): continue
        if is_path_keyword_blocked(test_path): continue
        cases.append(TestCase("Auto: Prefix Param Clean", f"https://example.com{test_path}", RES_CLEAN_302, f"前綴 '{prefix}' 觸發參數淨化"))

    for p in ['fb_ref', 'fb_source', 'from', 'ref', 'share_id']:
        cases.append(TestCase("Auto: Cosmetic Param Clean", f"https://example.com/page?{p}=test", RES_CLEAN_302, f"裝飾參數 '{p}' 應被淨化"))

    for p in ['code', 'id', 'p', 'page', 'product_id', 'q', 'query', 'search', 'session_id', 'state', 'token', 'format', 'lang', 'locale', 'salt', 's']:
        cases.append(TestCase("Auto: Param Whitelist Survive", f"https://example.com/page?{p}=value&utm_source=test", RES_CLEAN_302, f"白名單參數 '{p}' 應存活，utm_source 被移除觸發淨化"))

    static_test_exts = ['.css', '.js', '.jpg', '.png', '.gif', '.svg', '.woff2', '.mp4', '.pdf', '.json']
    for ext in static_test_exts:
        cases.append(TestCase("Edge: Static Ext Bypass", f"https://example.com/lib/affiliate/sponsor{ext}", RES_ALLOW, f"靜態副檔名 {ext} 豁免 PATH_BLOCK 關鍵字封鎖"))

    for prefix in ['/favicon', '/assets/', '/static/', '/images/', '/img/', '/js/', '/css/']:
        cases.append(TestCase("Edge: Exception Prefix Bypass", f"https://example.com{prefix}ad/sponsor.webp", RES_ALLOW, f"路徑前綴 '{prefix}' 豁免 HIGH_CONFIDENCE 掃描"))
    cases.append(TestCase("Edge: cdn-cgi Substring Bypass", "https://example.com/cdn-cgi/trace/ad/test", RES_ALLOW, "cdn-cgi 子串匹配豁免 HIGH_CONFIDENCE 掃描"))
    for seg in ['assets', 'static', 'images', 'img', 'css', 'js']:
        cases.append(TestCase("Edge: Segment Bypass", f"https://example.com/path/{seg}/ad/sponsor.webp", RES_ALLOW, f"路徑段 '/{seg}/' 豁免 HIGH_CONFIDENCE 掃描"))

    for domain, paths in RULES_DB["PATH_EXEMPTIONS"].items():
        for p in paths:
            if p.startswith('RE:'):
                continue
            test_url = f"https://{domain}{p if p.startswith('/') else '/' + p}?test=1"
            cases.append(TestCase("Auto: Path Exemption", test_url, RES_ALLOW, f"路徑豁免 {domain} 的 {p}"))

    cases.append(TestCase("Edge: Single Encoded /ad/", "https://example.com/%61%64/banner.webp", RES_BLOCK_403, "單次 URL 編碼 /ad/ 解碼後命中 HIGH_CONFIDENCE"))
    cases.append(TestCase("Edge: Mixed Case Path", "https://example.com/ADS/Banner/pixel.gif", RES_BLOCK_403, "路徑大小寫不敏感，/ADS/ 應命中 HIGH_CONFIDENCE"))
    cases.append(TestCase("Edge: Encoded Query Param", "https://example.com/page?utm%5Fsource=test", RES_CLEAN_302, "V46.66 解碼參數名稱後清理 utm_source"))
    cases.append(TestCase("Edge: Triple Nested Path", "https://example.com/a/b/c/d/e/f/ads/banner/pixel.gif", RES_BLOCK_403, "深層巢狀路徑中的 /ads/ 仍應被掃描到"))

    cases.append(TestCase("Edge: URL with Port", "https://example.com:8443/tracker/event", RES_BLOCK_403, "含端口號的 URL 正確解析 hostname 後命中關鍵字"))
    cases.append(TestCase("Edge: URL with Fragment", "https://example.com/page?utm_source=test#section", RES_CLEAN_302, "URL fragment 在淨化前被正確剝離"))
    cases.append(TestCase("Edge: Path Only Slash", "https://example.com/", RES_ALLOW, "根路徑無匹配，放行"))
    cases.append(TestCase("Edge: No Path", "https://example.com", RES_ALLOW, "無路徑 URL 正確解析為 / 放行"))
    cases.append(TestCase("Edge: Empty Query String", "https://example.com/page?", RES_ALLOW, "空查詢字串不觸發淨化"))
    cases.append(TestCase("Edge: Query Only Ampersand", "https://example.com/page?&", RES_ALLOW, "僅含 & 的查詢字串不崩潰"))
    cases.append(TestCase("Edge: Multiple Same Params", "https://example.com/page?utm_source=a&utm_source=b", RES_CLEAN_302, "重複參數全部被淨化"))
    cases.append(TestCase("Edge: Value-less Param", "https://example.com/page?utm_source", RES_CLEAN_302, "無值參數 (無等號) 仍應被淨化"))
    cases.append(TestCase("Edge: Very Long Path", f"https://example.com/{'a/' * 100}tracker/event", RES_BLOCK_403, "超長路徑仍能掃描到關鍵字"))

    cases.append(TestCase("Conflict: P0 vs Hard WL", "https://admob.com/page", RES_BLOCK_403, "PRIORITY_BLOCK 優先於任何白名單"))
    cases.append(TestCase("Conflict: Redirector vs Path", "https://adf.ly/safe/page.html", RES_BLOCK_403, "REDIRECTOR 判定優先於路徑安全豁免"))
    cases.append(TestCase("Conflict: Block Domain (No WL)", "https://sentry.io/api/data", RES_BLOCK_403, "sentry.io 在 BLOCK_DOMAINS + BLOCK_DOMAINS_WILDCARDS 中且不在 SOFT_WHITELIST，Step 6 直接封鎖"))
    cases.append(TestCase("Conflict: Hard WL + Keyword", "https://sendgrid.net/path/analytics/deep", RES_ALLOW, "HARD_WHITELIST 豁免 HIGH_CONFIDENCE 關鍵字掃描"))
    cases.append(TestCase("Conflict: Soft WL + Static", "https://cdn.shopify.com/files/campaign/image.jpg", RES_ALLOW, "SOFT_WHITELIST + 靜態副檔名雙重豁免"))
    cases.append(TestCase("Conflict: Critical Map vs Path Exempt", "https://www.youtube.com/ptracking", RES_BLOCK_403, "CRITICAL_PATH_MAP 在 PATH_EXEMPTIONS 之前執行"))
    cases.append(TestCase("BugFix: YouTube redirect Pass", "https://www.youtube.com/redirect?event=video_description&redir_token=QUFFLUhqa2tkUERZUVJ3RmtWeGVHUEI0bFBQX1BSbjlpQXxBQ3Jtc0trQldwOVVkUEdjNFYzY3hfMUw3OU9jQlhoN0txMS0zV0lJWE9Bb0xIV2RiZmlZVWN0dEFSNWJSYTlEZjVfQXBvMGQwRXhwNUZjQTAyT1ZTMVB6Wk9ENXExcjBDUVdQNERKZVRtSE90XzFNbHA2NkZ3OA&q=https%3A%2F%2Fmy.feishu.cn%2Fwiki%2FOCY5wzbGhiLDr8kMulkcLLuSnQd&v=vmjbsobC3NI&html_redirect=1", RES_ALLOW, "V46.00 修正：redir_token base64 位置 79 含 fbq 誤封；PATH_EXEMPTIONS /redirect 放行影片說明欄外部連結跳轉"))
    cases.append(TestCase("Conflict: PRIORITY_DROP vs Static", "https://example.com/otel/v1/logs", RES_DROP_204, "PRIORITY_DROP 路徑匹配優先於靜態豁免"))
    cases.append(TestCase("Conflict: Param Exempt + Block Domain", "https://api.stripe.com/v1/charges?utm_source=test&device_id=abc", RES_ALLOW, "api.stripe.com 在參數淨化豁免域名中，且為 ABSOLUTE_BYPASS"))

    cases.append(TestCase("Mutation: Tracker with Typo", "https://example.com/trackerr/event", RES_BLOCK_403, "'trackerr' 包含 '/track' 子串，由 criticalPathScanner (Step 15) 無條件攔截"))
    cases.append(TestCase("Mutation: Ad with Extra Slash", "https://example.com//ad//banner.gif", RES_BLOCK_403, "雙斜線路徑中 /ad/ 仍命中 HIGH_CONFIDENCE"))
    cases.append(TestCase("Mutation: Analytics Substring", "https://example.com/user-analytics-dashboard", RES_BLOCK_403, "'analytics' 子串命中 PATH_BLOCK"))
    cases.append(TestCase("Mutation: Pixel in Filename", "https://example.com/image/pixel.gif", RES_BLOCK_403, "pixel.gif 命中 CRITICAL_PATH_GENERIC"))
    cases.append(TestCase("Mutation: Beacon as Endpoint", "https://example.com/api/beacon", RES_BLOCK_403, "/beacon 命中 CRITICAL_PATH_GENERIC"))
    cases.append(TestCase("Mutation: Collect with Query", "https://example.com/v1/collect?tid=UA-123", RES_BLOCK_403, "/v1/collect 命中 CRITICAL_PATH_GENERIC"))
    cases.append(TestCase("Mutation: Fingerprint Variant", "https://example.com/cdn/fingerprint/v3", RES_BLOCK_403, "/cdn/fingerprint/ 命中 CRITICAL_PATH_GENERIC"))
    cases.append(TestCase("Mutation: Canvas FP Path", "https://example.com/api/canvas-fingerprint/detect", RES_BLOCK_403, "canvas-fingerprint 命中 PATH_BLOCK"))
    cases.append(TestCase("Mutation: WebGL FP Path", "https://example.com/api/webgl-fp/hash", RES_BLOCK_403, "webgl-fp 命中 PATH_BLOCK"))
    cases.append(TestCase("Mutation: Audio FP Path", "https://example.com/api/audio-fingerprint/calc", RES_BLOCK_403, "audio-fingerprint 命中 PATH_BLOCK"))
    cases.append(TestCase("Mutation: Font Detect FP", "https://example.com/api/font-detect-fp/list", RES_BLOCK_403, "font-detect-fp 命中 PATH_BLOCK"))

    cases.append(TestCase("Regex: /ads/ path pattern", "https://example.com/v2/ads/campaign", RES_BLOCK_403, "HIGH_CONFIDENCE /ads/ (Step 14) 先於正則攔截"))
    cases.append(TestCase("Regex: /ad/ path pattern", "https://example.com/api/ad/load", RES_BLOCK_403, "HIGH_CONFIDENCE /ad/ (Step 14) 先於正則攔截"))
    cases.append(TestCase("Regex: /ads/ path with prefix", "https://example.com/v1/ads/load", RES_BLOCK_403, "HIGH_CONFIDENCE /ads/ (Step 14) 先於正則攔截"))
    cases.append(TestCase("Regex: tracker.gif file", "https://example.com/img/tracker.gif", RES_BLOCK_403, "criticalPathScanner (Step 15) 無條件命中 /track 子串"))
    cases.append(TestCase("Regex: Heuristic ad param", "https://example.com/page?ad_campaign=test", RES_BLOCK_403, "啟發式正則 [?&](ad|ads|campaign|tracker)_[a-z]+= (Step 17) 匹配 ad_campaign"))
    cases.append(TestCase("Regex: Heuristic tracker param", "https://example.com/page?tracker_id=test", RES_BLOCK_403, "啟發式正則 [?&](ad|ads|campaign|tracker)_[a-z]+= (Step 17) 匹配 tracker_id"))

    cases.append(TestCase("Edge: API Path Silent Rewrite", "https://example.com/api/v1/user?utm_source=test", RES_REWRITE, "/api/ 路徑觸發靜默重寫而非 302"))
    cases.append(TestCase("Edge: GraphQL Silent Rewrite", "https://example.com/graphql/query?fbclid=test", RES_REWRITE, "/graphql/ 路徑觸發靜默重寫"))
    cases.append(TestCase("Edge: REST Silent Rewrite", "https://example.com/rest/v2/data?gclid=test", RES_REWRITE, "/rest/ 路徑觸發靜默重寫"))
    cases.append(TestCase("Edge: JSON Suffix Rewrite", "https://example.com/data.json?utm_source=test", RES_REWRITE, ".json 後綴觸發靜默重寫"))
    cases.append(TestCase("Edge: api. Subdomain Rewrite", "https://api.example.com/data?utm_source=test", RES_REWRITE, "api. 開頭子域名觸發靜默重寫"))
    cases.append(TestCase("Edge: appapi. Subdomain Rewrite", "https://appapi.example.com/data?utm_source=test", RES_REWRITE, "appapi. 開頭子域名觸發靜默重寫"))

    for param in ['utm_test', 'utm_custom_field', 'ig_cb', 'ig_mid', 'asa_channel', 'tt_adid', 'li_sugr']:
        cases.append(TestCase("Auto: Regex Param Clean", f"https://example.com/page?{param}=value", RES_CLEAN_302, f"正則匹配參數 '{param}' 觸發淨化"))

    for k in RULES_DB["PRIORITY_DROP"]:
        cases.append(TestCase("Auto: Priority Drop Exact", f"https://unknown-site.com{k}", RES_DROP_204, f"PRIORITY_DROP 精確匹配 '{k}'"))

    cases.append(TestCase("Mutation: Coupang home-banner-ads", "https://cmapi.tw.coupang.com/home-banner-ads/v1", RES_BLOCK_403, "CRITICAL_PATH_MAP Step 4 精確封鎖 /home-banner-ads/"))
    cases.append(TestCase("Mutation: Coupang plp-ads", "https://cmapi.tw.coupang.com/plp-ads/v2/items", RES_BLOCK_403, "CRITICAL_PATH_MAP Step 4 精確封鎖 /plp-ads/"))
    cases.append(TestCase("Mutation: Coupang category-banner-ads", "https://cmapi.tw.coupang.com/category-banner-ads/v1", RES_BLOCK_403, "CRITICAL_PATH_MAP Step 4 精確封鎖 /category-banner-ads/"))
    cases.append(TestCase("Edge: Coupang vendor-items safe", "https://cmapi.tw.coupang.com/vendor-items/12345", RES_ALLOW, "Coupang 商品 API 不含 -ads/ 應放行"))
    cases.append(TestCase("BugFix: Coupang option-list Pass", "https://cmapi.tw.coupang.com/modular/v1/endpoints/2338/sdp/v2/platform/products/270778482262019/option-list?itemId=270776489951234&pageStatus=H4sIAAAAAAAA_12OzQ6CMBCE32XPHDxzRA8eSZB4ru1amixd0gUbJby7_ASr3iYzX2ZmhLPyhvCmQqmCagXyESJD3ocBMxCE_K5IZmmjfLTe5ZRB7V1fBqfxwtYSppbBR5OwS-SVOnLbkVNeb-QCSsPxynGNtzeFCvuDhsnMYeWsr7uvdO89IbkHhuf_uvnxE18MS0XiBAl1j2bzpXKvGT5M0xuPz9MlGQEAAA&metaData=eyJzIjoiTk9STUFMXzMifQ", RES_ALLOW, "V45.97 修正：pageStatus base64 gzip 偶然含 fbq 字串誤封；PATH_EXEMPTIONS /option-list 放行商品選項 API"))

    cases.append(TestCase("Scoped: 104 v2 api device_id", "https://appapi.104.com.tw/v2/api/user?device_id=TEST", RES_ALLOW, "/v2/api/ 正向匹配 device_id 放行"))
    cases.append(TestCase("Scoped: 104 v2 api client_id", "https://appapi.104.com.tw/v2/api/user?client_id=TEST", RES_ALLOW, "/v2/api/ 白名單中無 client_id，但 client_id 不不在 PARAMS_GLOBAL 中，不觸發淨化"))
    cases.append(TestCase("Scoped: 104 api both params", "https://appapi.104.com.tw/api/login?device_id=A&client_id=B", RES_ALLOW, "/api/ 同時允許 device_id 和 client_id"))
    cases.append(TestCase("Scoped: 104 negative + positive overlap", "https://appapi.104.com.tw/2.0/ad/data?device_id=A&fbclid=B", RES_REWRITE, "!/2.0/ad/ 否決 device_id，fbclid 為全局追蹤參數，兩者皆被剝離"))
    cases.append(TestCase("Scoped: Subdomain inheritance", "https://sub.104.com.tw/api/data?device_id=TEST", RES_ALLOW, "子域名繼承 104.com.tw SCOPED 規則，/api/ device_id 放行"))

    cases.append(TestCase("Security: HMAC sig bypass", "https://example.com/webhook?utm_source=test&sig=abcdef123", RES_ALLOW, "signature/sig/hmac 參數存在時停止淨化保護簽章"))
    cases.append(TestCase("Security: HMAC hmac bypass", "https://example.com/callback?fbclid=test&hmac=sha256hash", RES_ALLOW, "hmac 參數存在時停止淨化"))
    cases.append(TestCase("Security: HMAC signature bypass", "https://example.com/verify?gclid=test&signature=rsa2048", RES_ALLOW, "signature 參數存在時停止淨化"))

    cases.append(TestCase("Mix: Clean only tracking", "https://example.com/page?q=search&utm_source=google&page=2", RES_CLEAN_302, "僅移除 utm_source，保留 q 和 page"))
    cases.append(TestCase("Mix: All params whitelisted", "https://example.com/page?q=test&page=1&lang=en", RES_ALLOW, "所有參數均在白名單中，無淨化觸發"))
    cases.append(TestCase("Mix: All params tracked", "https://example.com/page?utm_source=a&fbclid=b&gclid=c", RES_CLEAN_302, "所有參數均為追蹤參數，全部移除"))
    cases.append(TestCase("Mix: Prefix + Global combo", "https://example.com/page?_ga=1.234&utm_medium=cpc&q=test", RES_CLEAN_302, "前綴與全局規則同時命中，白名單參數存活"))

    cases.append(TestCase("Edge: CheckConnection case insensitive", "https://example.com/accounts/checkconnection", RES_DROP_204, "CheckConnection 路徑大小寫不敏感，觸發 204"))
    cases.append(TestCase("Edge: CheckConnection with query", "https://example.com/accounts/CheckConnection?t=123", RES_DROP_204, "CheckConnection 含查詢參數仍觸發 204"))
    cases.append(TestCase("Edge: CheckConnection deep path", "https://random-site.org/v2/accounts/checkconnection/status", RES_DROP_204, "CheckConnection 在任意深度路徑中均觸發 204"))

    cases.append(TestCase("Conflict: Soft WL + Static Keyword", f"https://{dynamic_soft_wl}/lib/affiliate.min.js", RES_ALLOW, "軟白名單 + .js 靜態副檔名雙重豁免 PATH_BLOCK 關鍵字掃描"))
    cases.append(TestCase("Conflict: Soft WL + Non-Static Keyword", f"https://{dynamic_soft_wl}/path/affiliate/event", RES_BLOCK_403, "軟白名單但非靜態路徑，PATH_BLOCK 關鍵字掃描仍生效"))

    cases.append(TestCase("Edge: DROP keyword in static file", "https://example.com/lib/heartbeat.min.css", RES_ALLOW, "靜態副檔名 .css 豁免 DROP 關鍵字 'heartbeat' 掃描"))
    cases.append(TestCase("Edge: DROP keyword in /js/ prefix", "https://example.com/js/live-log.config.json", RES_ALLOW, "/js/ 前綴 + .json 靜態副檔名豁免 DROP 掃描"))

    # Fixture expectations, not a second implementation of the cleaning rules.
    # These existing fixtures contain only removable parameters unless retained below.
    retained = {
        "Privacy: Universal Link Silent Rewrite": "salt=STrc0&s=al",
        "Fix: 104 App internal /ad/ path": "device_type=0",
        "BugFix: 104 App /apis/ Unauthorized Param": "device_id=TEST_ID",
        "Matrix: Scoped Exemption (Cross Mixed)": "device_id=A1B2",
        "Mix: Clean only tracking": "q=search&page=2",
        "Mix: Prefix + Global combo": "q=test",
    }
    for i, case in enumerate(cases):
        if case.expected not in (RES_CLEAN_302, RES_REWRITE) or case.expected_url is not None:
            continue
        source = case.e2e_target_url if case.is_e2e else case.url
        base_query, mark, fragment = source.partition('#')
        base, _, query = base_query.partition('?')
        keep = retained.get(case.category, '')
        if case.category == "Auto: Param Whitelist Survive":
            keep = query.split('&')[0]  # The first pair is the explicit whitelist fixture.
        target = base + ('?' + keep if keep else '') + (mark + fragment)
        if case.category.startswith("Auto: Redirect Extract"):
            target = "https://www.example.com/page"
        cases[i] = replace(case, expected_url=target)

    # V46.66: fixed expectations, including both sides of every query pair.
    query_variants = ['', '?x=/js/', '?x=/css/', '?x=/img/', '?x=/assets/',
                      '?x=/static/', '?x=/images/', '?x=cdn-cgi',
                      '?x=%2Fjs%2F', '?x=%252Fjs%252F']
    for path, expected in [('/promo/ad/view', RES_BLOCK_403),
                           ('/log/heartbeat', RES_DROP_204),
                           ('/v1/telemetry', RES_DROP_204),
                           ('/path/fbq/file', RES_BLOCK_403),
                           ('/pixel.gif', RES_BLOCK_403),
                           ('/ordinary/page', RES_ALLOW)]:
        for query in query_variants:
            cases.append(TestCase('V46.66: Query invariance', 'https://example.com' + path + query, expected))
    for n in [100, 599, 600, 601, 700, 4096]:
        for token in ['interstitial/x', 'pixel.gif', 'fbq']:
            cases.append(TestCase('V46.66: Full-length scan', 'https://example.com/' + 'a' * n + '/' + token, RES_BLOCK_403))
        cases.append(TestCase('V46.66: Long harmless path', 'https://example.com/' + 'a' * n + '/ordinary', RES_ALLOW))
    for host in ['cdn-path.com', 'anymind360.com']:
        for authority, tail in [(host, '/'), (host, '?x=1'), (host, '#x'),
                                (host + '.', '/'), ('user@' + host, '/safe'),
                                (host.upper() + ':443', '/safe')]:
            cases.append(TestCase('V46.66: Host parsing', 'https://' + authority + tail, RES_BLOCK_403))
        cases.append(TestCase('V46.66: Userinfo is not host', 'https://' + host + '@example.com/safe', RES_ALLOW))
    for url, expected in [
        ('https://shop.example.com/v1/telemetry?device=1', RES_DROP_204),
        ('https://shop.example.com/v1/telemetry?device=1&z=/css/', RES_DROP_204),
        ('https://www.google.com/url', RES_ALLOW),
        ('https://www.google.com/url?x=/js/', RES_ALLOW),
        ('https://www.google.com/search?q=ordinary', RES_ALLOW),
        ('https://www.google.com/s2/favicons?domain=example.com', RES_ALLOW),
        ('https://www.google.com/urlmap/pixel.gif', RES_BLOCK_403),
        ('https://www.google.com/searching/pixel.gif', RES_BLOCK_403),
        ('https://x.com/i/api/graphql/hash/HomeTimeline?x=fbq', RES_ALLOW),
        ('https://x.com/other/i/api/graphql/hash/pixel.gif', RES_BLOCK_403),
        ('https://www.threads.com/@name/post/123?x=fbq', RES_ALLOW),
        ('https://threads.com/post/123?x=fbq', RES_ALLOW),
        ('https://threads.com/other/post/123/pixel.gif', RES_BLOCK_403),
        ('https://www.threads.net/@name/post/123?x=fbq', RES_ALLOW),
        ('https://threads.net/other/post/123/pixel.gif', RES_BLOCK_403),
        ('https://example.com/' + 'a' * 700 + '/resource?ad_test=1', RES_BLOCK_403),
        ('https://cmapi.tw.coupang.com/arbitrary-ads/item', RES_BLOCK_403),
        ('https://cmapi.tw.coupang.com/ordinary?x=/arbitrary-ads/', RES_ALLOW),
        ('https://sub.cmapi.tw.coupang.com/arbitrary-ads/item', RES_ALLOW),
        ('https://example.com/login/?utm_source=x', RES_ALLOW),
        ('https://example.com/?utm_source=x&%73ig=valid', RES_ALLOW),
        ('https://example.com/?utm_source=x&sig=valid', RES_ALLOW),
    ]:
        cases.append(TestCase('V46.66: Scoped boundaries', url, expected))
    for source, target, action in [
        ('https://example.com/?utm_source=x', 'https://example.com/', RES_CLEAN_302),
        ('https://example.com/?utm_source=x&next=/login/', 'https://example.com/?next=/login/', RES_CLEAN_302),
        ('https://example.com/?utm_source=x&next=%26sig%3D1', 'https://example.com/?next=%26sig%3D1', RES_CLEAN_302),
        ('https://example.com/?%75tm_source=x', 'https://example.com/', RES_CLEAN_302),
        ('https://example.com/?utm%5Fsource=x', 'https://example.com/', RES_CLEAN_302),
        ('https://example.com/?q=a%26b&utm_source=x#section', 'https://example.com/?q=a%26b#section', RES_CLEAN_302),
        ('https://example.com/?q=first&q=second&utm_source=x', 'https://example.com/?q=first&q=second', RES_CLEAN_302),
        ('https://example.com/?q=%ZZ&utm_source=x', 'https://example.com/?q=%ZZ', RES_CLEAN_302),
        ('https://example.com/?utm_source=x&next=/api/', 'https://example.com/?next=/api/', RES_CLEAN_302),
        ('https://example.com/api/data?%75tm_source=x&q=keep', 'https://example.com/api/data?q=keep', RES_REWRITE),
        ('https://appapi.104.com.tw/ordinary?device_id=x&next=/api/', 'https://appapi.104.com.tw/ordinary?next=/api/', RES_REWRITE),
    ]:
        cases.append(TestCase('V46.66: Exact cleaned URL', source, action, expected_url=target))
    # V46.72: fixed URL boundaries, retained bytes, signature keys and redirect safety.
    for url in ['https://example.com/#?utm_source=x',
                'https://example.com/?utm_source=x&sig',
                'https://example.com/?utm_source=x&%73ig']:
        cases.append(TestCase('V46.72: Fragment/signature allow', url, RES_ALLOW))
    for source, target in [
        ('https://example.com/?q=a;b&utm_source=x', 'https://example.com/?q=a;b'),
        ('https://example.com/?utm_source=x&q=a;b', 'https://example.com/?q=a;b'),
        ('https://example.com/?q=a;utm_source=x;id=2', 'https://example.com/?q=a;id=2'),
        ('https://www.apple.com/?next=/accounts/checkconnection&utm_source=x', 'https://www.apple.com/?next=/accounts/checkconnection'),
        ('https://example.com/?utm_source=x#?fbclid=y', 'https://example.com/#?fbclid=y'),
        ('https://example.com/p?a=1&&utm_source=x', 'https://example.com/p?a=1'),
        ('https://example.com/p?utm_source=x&&a=1', 'https://example.com/p?a=1'),
        ('https://example.com/p?&utm_source=x&a=1#f', 'https://example.com/p?a=1#f'),
        ('https://example.com/p?a=1&&b=2&utm_source=x&', 'https://example.com/p?a=1&b=2'),
    ]:
        cases.append(TestCase('V46.72: Exact query cleaning', source, RES_CLEAN_302, expected_url=target))
    cases.append(TestCase('V46.72: Query is not CheckConnection',
                          'https://example.com/?next=/accounts/checkconnection', RES_BLOCK_403,
                          'Query does not trigger 204; the existing L1 scanner still blocks its keyword'))
    cases.append(TestCase('V46.72: Query respects hard whitelist',
                          'https://www.apple.com/?next=/accounts/checkconnection', RES_ALLOW))
    for host in RULES_DB['REDIRECT_EXTRACT_HOSTS']:
        for tail in ['/#?url=https%3A%2F%2Fexample.com%2F',
                     '/?url=https%3A%2F%2Fexample.com%2F%0D%0AX-Test%3Ayes',
                     '/https%3A%2F%2Fexample.com%2F%0Ainjected',
                     '/?url=https%3A%2F%2F', '/?url=javascript%3Aalert(1)']:
            cases.append(TestCase('V46.72: Unsafe redirect blocked', 'https://' + host + tail, RES_BLOCK_403))
        for tail in ['/?url=https%3A%2F%2Fexample.com%2F%3Fq%3Da%26id%3D2#outer',
                     '/https%3A%2F%2Fexample.com%2F%3Fq%3Da%26id%3D2#outer']:
            cases.append(TestCase('V46.72: Redirect query/fragment boundary', 'https://' + host + tail,
                                  RES_CLEAN_302, expected_url='https://example.com/?q=a&id=2'))

    # --- V46.91 X/Twitter share-suffix query cleaning ---
    x_status = "https://x.com/yaohongan2025/status/2112348685778489753"
    tw_status = "https://twitter.com/yaohongan2025/status/2112348685778489753"
    cases.append(TestCase("Privacy: X Share s Param Clean", x_status + "?s=12", RES_CLEAN_302,
                          "V46.91 x.com 分享後綴 s 應移除", expected_url=x_status))
    cases.append(TestCase("Privacy: X Share a Param Clean", x_status + "?a=1", RES_CLEAN_302,
                          "V46.91 x.com 分享後綴 a 應移除", expected_url=x_status))
    cases.append(TestCase("Privacy: X Share s And a Param Clean", x_status + "?s=12&a=1", RES_CLEAN_302,
                          "V46.91 兩個分享後綴同時存在時都移除", expected_url=x_status))
    cases.append(TestCase("Privacy: Twitter Share s And a Param Clean", tw_status + "?a=9&s=12", RES_CLEAN_302,
                          "V46.91 twitter.com 同樣清理 s 與 a", expected_url=tw_status))
    cases.append(TestCase("Privacy: X Share Keep Other Params", x_status + "?s=12&lang=zh-tw&a=1", RES_CLEAN_302,
                          "V46.91 只移除 s/a，其他參數保留", expected_url=x_status + "?lang=zh-tw"))
    cases.append(TestCase("Privacy: X Share Encoded Keys Clean", x_status + "?%73=12&%61=1", RES_CLEAN_302,
                          "V46.91 參數名解碼後仍命中 s 與 a", expected_url=x_status))
    cases.append(TestCase("Privacy: X Share Param Case Clean", x_status + "?S=12&A=1", RES_CLEAN_302,
                          "V46.91 參數名大小寫不影響清理", expected_url=x_status))
    cases.append(TestCase("Privacy: X Share Bare And Empty Clean", x_status + "?s&a=", RES_CLEAN_302,
                          "V46.91 無值與空值同樣移除", expected_url=x_status))
    cases.append(TestCase("Privacy: X Share Hash Preserved", x_status + "?s=12#frag", RES_CLEAN_302,
                          "V46.91 清理後保留 fragment", expected_url=x_status + "#frag"))
    cases.append(TestCase("Privacy: X Share Mid Query Order", x_status + "?lang=zh&s=12&id=9", RES_CLEAN_302,
                          "V46.91 中間的 s 移除後保留前後參數與分隔符", expected_url=x_status + "?lang=zh&id=9"))
    cases.append(TestCase("Privacy: X Share Semicolon Separator", x_status + "?lang=zh;s=12", RES_CLEAN_302,
                          "V46.91 分號分隔的 s 同樣移除", expected_url=x_status + "?lang=zh"))
    cases.append(TestCase("Privacy: X Subdomain s Clean", "https://mobile.x.com/user/status/1?s=20", RES_CLEAN_302,
                          "V46.91 子網域繼承 x.com", expected_url="https://mobile.x.com/user/status/1"))
    cases.append(TestCase("Privacy: Twitter Subdomain a Clean", "https://www.twitter.com/user/status/1?a=2", RES_CLEAN_302,
                          "V46.91 子網域繼承 twitter.com", expected_url="https://www.twitter.com/user/status/1"))
    cases.append(TestCase("Privacy: X Uppercase Host s Clean", "https://X.com/user/status/1?s=12", RES_CLEAN_302,
                          "V46.91 hostname 正規化後仍清理，輸出保留原字串", expected_url="https://X.com/user/status/1"))
    cases.append(TestCase("Privacy: X Port s Clean", "https://x.com:443/user/status/1?s=12", RES_CLEAN_302,
                          "V46.91 port 不影響 host 比對", expected_url="https://x.com:443/user/status/1"))
    cases.append(TestCase("Regression: X Status Without Share Params", x_status, RES_ALLOW,
                          "V46.91 沒有 s/a 時維持放行"))
    cases.append(TestCase("Regression: X Other Share Params Kept", x_status + "?t=123&src=share", RES_ALLOW,
                          "V46.91 未授權的 t 與 src 不清理"))
    cases.append(TestCase("Regression: Other Host s Kept", "https://example.com/search?s=12", RES_ALLOW,
                          "V46.91 s 仍屬全域白名單，其他主機不清理"))
    cases.append(TestCase("Regression: Other Host a Kept", "https://example.com/page?a=1", RES_ALLOW,
                          "V46.91 a 不是全域清理參數"))
    cases.append(TestCase("Regression: Lookalike Host s Kept", "https://notx.com/status/1?s=12", RES_ALLOW,
                          "V46.91 相似主機不誤中"))
    cases.append(TestCase("Regression: Suffixed Lookalike s And a Kept", "https://x.com.evil.example/status/1?s=12&a=1", RES_ALLOW,
                          "V46.91 後綴相似網域不繼承 x.com"))
    cases.append(TestCase("Regression: Twitter Lookalike a Kept", "https://twitter.com.evil.example/status/1?a=1", RES_ALLOW,
                          "V46.91 後綴相似網域不繼承 twitter.com"))
    cases.append(TestCase("Regression: X API Safe Harbor Keeps s", "https://api.x.com/2/users/me?s=12", RES_ALLOW,
                          "V46.91 api.x.com 是 OAuth safe harbor，不進入參數清理"))
    cases.append(TestCase("Regression: Twitter API Safe Harbor Keeps a", "https://api.twitter.com/2/users/me?a=1", RES_ALLOW,
                          "V46.91 api.twitter.com 是 OAuth safe harbor，不進入參數清理"))

    # --- V46.92 Anthropic SendGrid open-pixel drop; login click stays ---
    open_host = "url8792.mail.anthropic.com"
    cases.append(TestCase("Privacy: Anthropic Open Pixel Drop",
                          f"https://{open_host}/wf/open?upn=test", RES_DROP_204,
                          "V46.92 使用者指定：開信像素 /wf/open 204；live GET 回 1x1 gif"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel No Query",
                          f"https://{open_host}/wf/open", RES_DROP_204,
                          "V46.92 無 query 同樣 204"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Other upn",
                          f"https://{open_host}/wf/open?upn=other-token&utm_source=email", RES_DROP_204,
                          "V46.92 不綁定單一 upn 值，追蹤參數也不改判定"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Empty upn",
                          f"https://{open_host}/wf/open?upn=", RES_DROP_204,
                          "V46.92 空 upn 仍 204"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Host Case",
                          "https://URL8792.mail.anthropic.com/wf/open?upn=test", RES_DROP_204,
                          "V46.92 hostname 大小寫正規化後仍 204"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Port",
                          f"https://{open_host}:443/wf/open?upn=test", RES_DROP_204,
                          "V46.92 port 不影響 host 比對"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Path Case",
                          f"https://{open_host}/WF/OPEN?upn=test", RES_DROP_204,
                          "V46.92 路徑比對不分大小寫"))
    cases.append(TestCase("Privacy: Anthropic Open Pixel Child Host",
                          f"https://pixel.{open_host}/wf/open?upn=test", RES_DROP_204,
                          "V46.92 CRITICAL_PATH_MAP 鍵會讓子網域繼承 204"))
    cases.append(TestCase("Regression: Anthropic Login Click Kept",
                          f"https://{open_host}/ls/click?upn=test", RES_ALLOW,
                          "V46.92 登入點擊 /ls/click 維持放行"))
    cases.append(TestCase("Regression: Anthropic Click Query Does Not Drop",
                          f"https://{open_host}/ls/click?next=/wf/open", RES_ALLOW,
                          "V46.92 query 含 /wf/open 不構成路徑命中"))
    cases.append(TestCase("Regression: Anthropic Open Pixel Suffix Kept",
                          f"https://{open_host}/wf/open-extra", RES_ALLOW,
                          "V46.92 錨定規則不誤中 /wf/open-extra"))
    cases.append(TestCase("Regression: Anthropic Open Pixel Slash Kept",
                          f"https://{open_host}/wf/open/", RES_ALLOW,
                          "V46.92 trailing slash 不在授權範圍"))
    cases.append(TestCase("Regression: Anthropic Open Pixel Child Path Kept",
                          f"https://{open_host}/wf/open/child", RES_ALLOW,
                          "V46.92 子路徑不在授權範圍"))
    cases.append(TestCase("Regression: Anthropic Open Pixel Prefixed Kept",
                          f"https://{open_host}/prefix/wf/open", RES_ALLOW,
                          "V46.92 前綴路徑不命中"))
    cases.append(TestCase("Regression: Anthropic Open Host Root Kept",
                          f"https://{open_host}/", RES_ALLOW,
                          "V46.92 同 host 其他路徑維持放行"))
    cases.append(TestCase("Regression: Anthropic Sibling Open Pixel Kept",
                          "https://url8793.mail.anthropic.com/wf/open?upn=test", RES_ALLOW,
                          "V46.92 兄弟 host url8793 不套用"))
    cases.append(TestCase("Regression: Anthropic Parent Open Pixel Kept",
                          "https://mail.anthropic.com/wf/open?upn=test", RES_ALLOW,
                          "V46.92 父域 mail.anthropic.com 不套用"))
    cases.append(TestCase("Regression: Anthropic Lookalike Open Pixel Kept",
                          "https://url8792.mail.anthropic.com.evil.example/wf/open?upn=test", RES_ALLOW,
                          "V46.92 後綴相似網域不繼承"))
    cases.append(TestCase("Regression: Anthropic Prefixed Host Open Pixel Kept",
                          "https://noturl8792.mail.anthropic.com/wf/open?upn=test", RES_ALLOW,
                          "V46.92 前綴相似 host 不命中"))
    cases.append(TestCase("Regression: SendGrid Open Pixel Still Allowed",
                          "https://email.sendgrid.net/wf/open?upn=test", RES_ALLOW,
                          "V46.92 sendgrid.net 硬白名單維持放行，本次不改"))
    cases.append(TestCase("Regression: Other Host Query Open Path Kept",
                          "https://example.com/page?next=/wf/open", RES_ALLOW,
                          "V46.92 其他 host 的 query 含目標路徑不封鎖"))

    # --- V46.93 YouTube main-app module loader: opaque rs= collides with PATH_BLOCK spy ---
    yt_module = "https://www.youtube.com/s/_/ytmainappweb/_/ss/k=ytmainappweb.base_module_set.7-N5z9POBgg.L.B1.O/am=AAAAAECAAc8AMAE/d=0/br=1/rs=AGKMywHxsPyZzWqZFj7U-DcEqiTDNj3uRw"
    cases.append(TestCase("BugFix: YouTube Main App Module Allow", yt_module, RES_ALLOW,
                          "V46.93 使用者指定放行；rs 簽章含 spy 子字串，host-scoped 錨定路徑豁免"))
    cases.append(TestCase("BugFix: YouTube Main App Module Other Signature Allow",
                          "https://www.youtube.com/s/_/ytmainappweb/_/ss/k=other.module/rs=zzspy99", RES_ALLOW,
                          "V46.93 不綁定單一 rs 值；同家族其他簽章同樣放行"))
    cases.append(TestCase("BugFix: YouTube Main App Module Path Case Allow",
                          "https://www.youtube.com/S/_/YTMAINAPPWEB/_/ss/k=base/rs=agkmywhxspy", RES_ALLOW,
                          "V46.93 RE 不區分大小寫"))
    cases.append(TestCase("BugFix: YouTube Main App Module Host Case Port Allow",
                          "https://WWW.YOUTUBE.COM:443/s/_/ytmainappweb/_/ss/k=base/rs=agkmywhxspy", RES_ALLOW,
                          "V46.93 hostname 大小寫與 port 正規化後仍豁免"))
    cases.append(TestCase("BugFix: YouTube Main App Module Child Host Allow",
                          "https://foo.www.youtube.com/s/_/ytmainappweb/_/ss/k=base/rs=agkmywhxspy", RES_ALLOW,
                          "V46.93 PATH_EXEMPTIONS 網域鍵會讓 *.www.youtube.com 繼承；不擴到 m.youtube.com"))
    cases.append(TestCase("BugFix: YouTube Main App Module Query Spy Allow",
                          "https://www.youtube.com/s/_/ytmainappweb?q=spy", RES_ALLOW,
                          "V46.93 邊界錨定含路徑結尾；query 含 spy 不再進入關鍵字掃描"))
    cases.append(TestCase("Regression: YouTube Main App Module Tracking Clean",
                          "https://www.youtube.com/s/_/ytmainappweb/?utm_source=test", RES_CLEAN_302,
                          "V46.93 路徑豁免後仍清理追蹤參數",
                          expected_url="https://www.youtube.com/s/_/ytmainappweb/"))
    cases.append(TestCase("Regression: YouTube Main App Module Original Tracking Clean",
                          yt_module + "?utm_source=test", RES_CLEAN_302,
                          "V46.93 原 URL 加追蹤參數時清理後放行",
                          expected_url=yt_module))
    for path in ("/s/_/ytmainappweb-extra/_/ss/rs=agkmywhxspy",
                 "/prefix/s/_/ytmainappweb/rs=agkmywhxspy",
                 "/s/_/other/rs=agkmywhxspy",
                 "/spy"):
        cases.append(TestCase("Regression: YouTube Main App Module Path Boundary",
                              f"https://www.youtube.com{path}", RES_BLOCK_403,
                              "V46.93 相鄰、前綴、其他服務與 /spy 維持原本 spy 封鎖"))
    cases.append(TestCase("Regression: YouTube Main App Module Query Does Not Exempt",
                          "https://www.youtube.com/spy?next=/s/_/ytmainappweb/", RES_BLOCK_403,
                          "V46.93 query 含目標路徑不構成豁免"))
    for host in ("m.youtube.com", "youtube.com", "music.youtube.com", "example.com", "www.youtube.com.evil.example"):
        cases.append(TestCase("Regression: YouTube Main App Module Other Host",
                              f"https://{host}/s/_/ytmainappweb/_/ss/rs=agkmywhxspy", RES_BLOCK_403,
                              "V46.93 只豁免 www.youtube.com 家族，不放行行動版、裸網域、music 或其他 host"))
    cases.append(TestCase("Regression: YouTube Stats Qoe Still Blocked",
                          "https://www.youtube.com/api/stats/qoe?event=1", RES_BLOCK_403,
                          "V46.93 CRITICAL_PATH_MAP 先於路徑豁免，統計端點維持封鎖"))
    cases.append(TestCase("Regression: YouTube Ptracking Still Blocked",
                          "https://www.youtube.com/ptracking?html5=1", RES_BLOCK_403,
                          "V46.93 /ptracking 維持 Map 封鎖"))
    cases.append(TestCase("Regression: YouTube Log Event Still Blocked",
                          "https://www.youtube.com/youtubei/v1/log_event", RES_BLOCK_403,
                          "V46.93 log_event 維持 Map 封鎖"))
    cases.append(TestCase("Regression: YouTube Redirect Exemption Kept",
                          "https://www.youtube.com/redirect?q=https%3A%2F%2Fexample.com", RES_ALLOW,
                          "V46.93 既有 /redirect 豁免維持放行"))
    cases.append(TestCase("Regression: YouTube Main App Static JS Kept",
                          "https://www.youtube.com/s/_/ytmainappweb/base.js", RES_ALLOW,
                          "V46.93 原本就因靜態副檔名放行的 js 維持放行"))

    # --- V46.94 cht.tw short-link path exemption, exact host only ---
    cases.append(TestCase("BugFix: CHT Short Link Allow",
                          "https://cht.tw/x/bkjuj", RES_ALLOW,
                          "V46.94 使用者要求精確主機 cht.tw 的 /x/ 短網址不封鎖"))
    cases.append(TestCase("BugFix: CHT Short Link Keyword Collision Allow",
                          "https://CHT.TW:443/x/collect", RES_ALLOW,
                          "V46.94 /x/ 短碼包含 PATH_BLOCK 關鍵字仍放行；host 大小寫與預設 port 正規化"))
    cases.append(TestCase("BugFix: CHT Short Link Path Case Allow",
                          "https://cht.tw/X/COLLECT", RES_ALLOW,
                          "V46.94 路徑豁免 regex 不區分大小寫"))
    for url in ("https://cht.tw./x/bkjuj", "https://cht.tw:8443/x/bkjuj"):
        cases.append(TestCase("BugFix: CHT Short Link Host Normalization Allow",
                              url, RES_ALLOW,
                              "V46.94 host 正規化移除尾點與 port 後仍命中精確主機"))
    cases.append(TestCase("Regression: CHT Short Link Keeps Functional Query",
                          "https://cht.tw/x/bkjuj?page=2", RES_ALLOW,
                          "V46.94 不移除未知的功能 query 參數"))
    cases.append(TestCase("Regression: CHT Short Link Query Cleaning",
                          "https://cht.tw/x/bkjuj?page=2&utm_source=test", RES_CLEAN_302,
                          "V46.94 路徑豁免後仍清理追蹤參數並保留功能 query",
                          expected_url="https://cht.tw/x/bkjuj?page=2"))
    cases.append(TestCase("Regression: CHT Short Link Rejects Ambiguous Authority",
                          r"https://admob.com\@cht.tw/x/collect", RES_BLOCK_403,
                          "V46.94 含反斜線 authority 不套用路徑豁免，避免 host parser 分歧"))
    for host in ("sub.cht.tw", "cht.tw.evil.example", "example.com"):
        cases.append(TestCase("Regression: CHT Short Link Exact Host Boundary",
                              f"https://{host}/x/bkjuj", RES_BLOCK_403,
                              "V46.94 精確 host 豁免不套用子網域、後綴相似 host 或其他 host"))
    for path in ("/x-extra/bkjuj", "/other/bkjuj", "/x/../collect",
                 "/x/%2e%2e/collect", "/x%2Fcollect",
                 "/x/..%2Fcollect", "/x/%2e%2e%2Fcollect",
                 "/x/abc%2Fcollect", "/x/abc%252Fcollect",
                 "/x/%252e%252e%252fcollect"):
        cases.append(TestCase("Regression: CHT Short Link Path Boundary",
                              f"https://cht.tw{path}", RES_BLOCK_403,
                              "V46.94 僅豁免單段未編碼 /x/<短碼>；相鄰、dot-segment 或編碼斜線維持封鎖"))
    # --- V46.95 PerimeterX collector exact-host user policy ---
    for url in ("https://collector-pxljub4etb.perimeterx.net/",
                "https://collector-pxljub4etb.perimeterx.net/static.js",
                "https://collector-pxljub4etb.perimeterx.net/api?event=1",
                "https://COLLECTOR-PXLJUB4ETB.PERIMETERX.NET:443/",
                "https://collector-pxljub4etb.perimeterx.net:8443/"):
        cases.append(TestCase("Privacy: PerimeterX Collector Exact Host Block", url, RES_BLOCK_403,
                              "V46.95 依使用者指定精確主機封鎖"))
    for host in ("perimeterx.net", "collector-other.perimeterx.net",
                 "child.collector-pxljub4etb.perimeterx.net",
                 "xcollector-pxljub4etb.perimeterx.net",
                 "collector-pxljub4etb.perimeterx.net.example.com"):
        cases.append(TestCase("Regression: PerimeterX Collector Host Boundary",
                              f"https://{host}/", RES_ALLOW,
                              "V46.95 精確主機規則不擴及相鄰主機或子網域"))
    # --- V46.97 RedNote（小紅書國際版）rnote.com 上報端點 204 DROP ---
    for url in ("https://edith.rnote.com/api/sns/v1/note/metrics_report",
                "https://edith.rnote.com/api/sns/v3/note/metrics_report?app=red&_t=1763520576000",
                "https://EDITH.RNOTE.COM:443/api/sns/v1/note/metrics_report",
                "https://child.edith.rnote.com/api/sns/v1/note/metrics_report"):
        cases.append(TestCase("Privacy: RedNote Edith Note Metrics Report Drop", url, RES_DROP_204,
                              "V46.97 edith.rnote.com 與 edith.xiaohongshu.com 同家族，共用 metrics_report DROP_RE；CRITICAL_PATH_MAP 主機鍵含子網域"))
    for url in ("https://referee.rnote.com/v1/stateReport",
                "https://referee.rnote.com/v1/stateReport?ts=1763520576000",
                "https://REFEREE.RNOTE.COM:443/v1/stateReport"):
        cases.append(TestCase("Privacy: RedNote Referee State Report Drop", url, RES_DROP_204,
                              "V46.97 referee.rnote.com /v1/stateReport 為 karen-gateway-adsthird 廣告閘道狀態回報；204 靜默 DROP"))
    cases.append(TestCase("Regression: RedNote Edith Sibling Path Allow",
                          "https://edith.rnote.com/api/sns/v1/feed", RES_ALLOW,
                          "V46.97 只錨定 /api/sns/vN/note/metrics_report，同主機其他 sns 路徑不受影響"))
    for url in ("https://referee.rnote.com/v1/health",
                "https://referee.rnote.com/v1/stateReports",
                "https://referee.rnote.com/v1/xstateReport"):
        cases.append(TestCase("Regression: RedNote State Report Path Boundary Allow", url, RES_ALLOW,
                              "V46.97 DROP_RE 以 ^/v1/stateReport(?:[/?#]|$) 錨定；相鄰路徑與前綴字串不命中"))
    cases.append(TestCase("Regression: RedNote Apex Host Not Dropped",
                          "https://rnote.com/v1/stateReport", RES_ALLOW,
                          "V46.97 規則只掛在 edith／referee 主機，apex 不繼承"))
    cases.append(TestCase("Regression: RedNote Lookalike Host Allow",
                          "https://referee.rnote.com.evil.example/v1/stateReport", RES_ALLOW,
                          "V46.97 後綴相似 host 不命中 CRITICAL_PATH_MAP 主機鍵"))
    # --- V46.98 小紅書廣告圖片 CDN shard 整族封鎖 ---
    cases.append(TestCase("Privacy: Xiaohongshu Ads Image Shard Block",
                          "https://ads-i1.xhscdn.com/hera/204f455275ab0f1e095475ce3115d36693908d4c?imageView2/2/w/1080/format/webp",
                          RES_BLOCK_403,
                          "V46.98 BLOCK_DOMAINS_REGEX 覆蓋廣告圖片 shard；同一 hash 只存在於 ads-i* 家族"))
    for host in ("ads-i2.xhscdn.com", "ads-i4.xhscdn.com", "ADS-I1.XHSCDN.COM:443"):
        cases.append(TestCase("Privacy: Xiaohongshu Ads Image Shard Variants",
                              f"https://{host}/hera/204f455275ab0f1e095475ce3115d36693908d4c?imageView2/2/w/200/format/webp",
                              RES_BLOCK_403,
                              "V46.98 shard 編號、大小寫與連接埠均命中正則"))
    for url in ("https://sns-img-qc.xhscdn.com/hera/204f455275ab0f1e095475ce3115d36693908d4c?imageView2/2/w/1080/format/webp",
                "https://xhscdn.com/hera/204f455275ab0f1e095475ce3115d36693908d4c",
                "https://ads-i.xhscdn.com/hera/204f455275ab0f1e095475ce3115d36693908d4c",
                "https://ads-i1.xhscdn.com.evil.example/hera/204f455275ab0f1e095475ce3115d36693908d4c",
                "https://xads-i1.xhscdn.com/hera/204f455275ab0f1e095475ce3115d36693908d4c",
                "https://ads-i1.xhscdn.com.cn/hera/204f455275ab0f1e095475ce3115d36693908d4c"):
        cases.append(TestCase("Regression: Xiaohongshu Ads Shard Boundary Allow", url, RES_ALLOW,
                              "V46.98 正則錨定完整 host：有機圖片 CDN、母網域、無編號、前後綴相似與網域後綴相似皆不命中"))
    # --- V46.99 edith 雙主機 usergrowth/behavior/report 204 DROP ---
    for url in ("https://edith.rnote.com/api/usergrowth/behavior/report",
                "https://edith.rnote.com/api/usergrowth/behavior/report?source=feed&_t=1763520576000",
                "https://EDITH.RNOTE.COM:443/api/usergrowth/behavior/report",
                "https://edith.xiaohongshu.com/api/usergrowth/behavior/report",
                "https://child.edith.xiaohongshu.com/api/usergrowth/behavior/report"):
        cases.append(TestCase("Privacy: Xiaohongshu Usergrowth Behavior Report Drop", url, RES_DROP_204,
                              "V46.99 需登入的使用者成長行為上報端點；edith.rnote.com 與 edith.xiaohongshu.com 對稱主機同規則，未帶登入 POST 回 code:-100"))
    for url in ("https://edith.rnote.com/api/usergrowth/config",
                "https://edith.rnote.com/api/usergrowth/behavior/reportx",
                "https://edith.xiaohongshu.com/api/usergrowth/behavior/ping",
                "https://edith.rnote.com.evil.example/api/usergrowth/behavior/report",
                "https://rnote.com/api/usergrowth/behavior/report"):
        cases.append(TestCase("Regression: Xiaohongshu Usergrowth Boundary Allow", url, RES_ALLOW,
                              "V46.99 DROP_RE 錨定 /api/usergrowth/behavior/report；鄰近路徑、後綴相似 host 與 apex 不命中"))
    # --- V47.03 Datadog logs exact-host user policy ---
    for url in ("https://http-intake.logs.us5.datadoghq.com/",
                "http://http-intake.logs.us5.datadoghq.com/",
                "https://http-intake.logs.us5.datadoghq.com/static.js",
                "https://http-intake.logs.us5.datadoghq.com/api?event=1",
                "https://HTTP-INTAKE.LOGS.US5.DATADOGHQ.COM:443/",
                "https://http-intake.logs.us5.datadoghq.com:8443/"):
        cases.append(TestCase("Privacy: Datadog Logs Exact Host Block", url, RES_BLOCK_403,
                              "V47.03 依使用者指定精確封鎖主機"))
    for host in ("logs.us5.datadoghq.com", "app.datadoghq.com",
                 "child.http-intake.logs.us5.datadoghq.com",
                 "xhttp-intake.logs.us5.datadoghq.com",
                 "http-intake.logs.us5.datadoghq.com.example.com"):
        cases.append(TestCase("Regression: Datadog Logs Host Boundary", f"https://{host}/", RES_ALLOW,
                              "V47.03 不擴及相鄰主機、子網域或相似網域"))
    cases.append(TestCase("Regression: Datadog Apex Existing Block", "https://datadoghq.com/", RES_BLOCK_403,
                          "V47.03 保留既有母網域封鎖"))
    # --- V47.04 cursor.com Next.js immutable chunk hash sp.js collision ---
    cursor_chunk = "https://cursor.com/agents-static/_next/static/immutable/chunks/25a1qb6lt27sp.js"
    cases.append(TestCase("BugFix: Cursor Immutable Chunk sp.js Pass", cursor_chunk, RES_ALLOW,
                          "V47.04 cursor.com Next.js immutable chunk hash 尾端 sp.js 被 L1 誤封鎖；host-scoped PATH_EXEMPTIONS 精準放行 chunks 目錄"))
    cases.append(TestCase("BugFix: Cursor Immutable Chunk Host Case Port Pass",
                          "https://CURSOR.COM:443/agents-static/_next/static/immutable/chunks/25a1qb6lt27sp.js", RES_ALLOW,
                          "V47.04 hostname 大小寫與 port 正規化後仍放行"))
    cases.append(TestCase("BugFix: Cursor Immutable Chunk Path Case Pass",
                          "https://cursor.com/agents-static/_next/static/immutable/chunks/25A1QB6LT27SP.JS", RES_ALLOW,
                          "V47.04 路徑與檔名大小寫不影響豁免"))
    cases.append(TestCase("BugFix: Cursor Immutable Chunk Neutral Query Pass",
                          cursor_chunk + "?v=1", RES_ALLOW,
                          "V47.04 RE 比對已移除 query 的路徑；帶非追蹤 query 仍放行"))
    cases.append(TestCase("BugFix: Cursor Immutable Chunk Tracking Clean",
                          cursor_chunk + "?utm_source=test", RES_CLEAN_302,
                          "V47.04 路徑豁免後仍清理追蹤參數",
                          expected_url=cursor_chunk))
    for name, path in (
        ("sibling dir", "/agents-static/_next/static/immutable/chunks-extra/25a1qb6lt27sp.js"),
        ("prefixed path", "/prefix/agents-static/_next/static/immutable/chunks/25a1qb6lt27sp.js"),
        ("outside chunks", "/telemetry/25a1qb6lt27sp.js"),
        ("nested other", "/agents-static/_next/static/immutable/other/25a1qb6lt27sp.js"),
    ):
        cases.append(TestCase("Regression: Cursor Immutable Chunk Path Boundary " + name,
                              "https://cursor.com" + path, RES_BLOCK_403,
                              "V47.04 錨定 /agents-static/_next/static/immutable/chunks/ 開頭；相鄰或前綴路徑維持 L1 封鎖"))
    cases.append(TestCase("Regression: Cursor Immutable Chunk Other Host Still Block",
                          "https://example.com/agents-static/_next/static/immutable/chunks/25a1qb6lt27sp.js", RES_BLOCK_403,
                          "V47.04 豁免限於 cursor.com 家族；其他網域相同路徑維持 L1 封鎖"))
    cases.append(TestCase("Regression: Cursor Immutable Chunk Query Does Not Exempt",
                          "https://cursor.com/telemetry/25a1qb6lt27sp.js?next=/agents-static/_next/static/immutable/chunks/",
                          RES_BLOCK_403,
                          "V47.04 query 挾帶豁免字串不構成豁免"))
    # --- V47.08 Coupang mycoupang-ssr Next.js chunk hash sp.js collision ---
    cg_chunk = "https://assets.coupangcdn.com/front/mycoupang-ssr/_next/static/chunks/1-ctpzqzobisp.js"
    cases.append(TestCase("BugFix: Coupang MyCoupang Chunk sp.js Pass", cg_chunk, RES_ALLOW,
                          "V47.08 酷澎個人頁 SSR chunk hash 尾端 sp.js 被 L1 誤封；host-scoped PATH_EXEMPTIONS 放行 mycoupang-ssr chunks 目錄"))
    cases.append(TestCase("BugFix: Coupang MyCoupang Chunk Host Case Port Pass",
                          "https://ASSETS.COUPANGCDN.COM:443/front/mycoupang-ssr/_next/static/chunks/1-ctpzqzobisp.js", RES_ALLOW,
                          "V47.08 hostname 大小寫與 port 正規化後仍放行"))
    cases.append(TestCase("BugFix: Coupang MyCoupang Chunk Path Case Pass",
                          "https://assets.coupangcdn.com/front/mycoupang-ssr/_next/static/chunks/1-CTPZQZOBISP.JS", RES_ALLOW,
                          "V47.08 路徑與檔名大小寫不影響豁免"))
    cases.append(TestCase("BugFix: Coupang MyCoupang Chunk Neutral Query Pass", cg_chunk + "?v=1", RES_ALLOW,
                          "V47.08 RE 比對已移除 query 的路徑；帶非追蹤 query 仍放行"))
    cases.append(TestCase("BugFix: Coupang MyCoupang Chunk Tracking Clean", cg_chunk + "?utm_source=test", RES_CLEAN_302,
                          "V47.08 路徑豁免後仍清理追蹤參數", expected_url=cg_chunk))
    for name, path in (
        ("sibling dir", "/front/mycoupang-ssr/_next/static/chunks-extra/1-ctpzqzobisp.js"),
        ("prefixed path", "/prefix/front/mycoupang-ssr/_next/static/chunks/1-ctpzqzobisp.js"),
        ("outside chunks", "/telemetry/1-ctpzqzobisp.js"),
        ("nested other", "/front/mycoupang-ssr/_next/static/other/1-ctpzqzobisp.js"),
    ):
        cases.append(TestCase("Regression: Coupang MyCoupang Chunk Path Boundary " + name,
                              "https://assets.coupangcdn.com" + path, RES_BLOCK_403,
                              "V47.08 錨定 /front/mycoupang-ssr/_next/static/chunks/ 開頭；相鄰或前綴路徑維持 L1 封鎖"))
    cases.append(TestCase("Regression: Coupang MyCoupang Chunk Other Host Still Block",
                          "https://example.com/front/mycoupang-ssr/_next/static/chunks/1-ctpzqzobisp.js", RES_BLOCK_403,
                          "V47.08 豁免限於 assets.coupangcdn.com 家族；其他網域相同路徑維持 L1 封鎖"))
    cases.append(TestCase("Regression: Coupang MyCoupang Chunk Query Does Not Exempt",
                          "https://assets.coupangcdn.com/telemetry/1-ctpzqzobisp.js?next=/front/mycoupang-ssr/_next/static/chunks/",
                          RES_BLOCK_403,
                          "V47.08 query 挾帶豁免字串不構成豁免"))
    return cases

def evaluate_result(actual: Any, expected_type: str, expected_url: Optional[str] = None) -> Tuple[bool, str, str]:
    if isinstance(actual, dict) and "error" in actual:
        return False, "EXEC_ERR", f"{actual.get('error')}: {str(actual.get('details', ''))[:300]}"
    if actual is None:
        return (expected_type == RES_ALLOW), RES_ALLOW, '' if expected_type == RES_ALLOW else f"Expected {expected_type}, got Null"
    if isinstance(actual, dict):
        if isinstance(actual.get('response'), dict):
            resp = actual['response']
            code = resp.get('status')
            status = {403: RES_BLOCK_403, 204: RES_DROP_204, 302: RES_CLEAN_302}.get(code, f'HTTP ({code})')
            if code != 302:
                return expected_type == status, status, str(resp.get('body', ''))[:300]
            headers = resp.get('headers')
            target = headers.get('Location') if isinstance(headers, dict) else None
        elif 'url' in actual:
            status, target = RES_REWRITE, actual['url']
        else:
            return False, 'INVALID', str(actual)[:300]
        if status != expected_type:
            return False, status, f'Expected {expected_type}; target={target!r}'
        if expected_url is None:
            return False, status, 'Missing explicit expected_url for cleaning/redirect case'
        return target == expected_url, status, f'Expected URL={expected_url!r}; actual URL={target!r}'
    return False, 'INVALID', str(actual)[:300]


def update_changelog():
    changelog_path = BASE_DIR / "CHANGELOG.md"
    today = RELEASE_DATE
    new_entry = f"## V{VERSION} - {today}\n{CURRENT_RELEASE_NOTES.strip()}\n\n"

    if changelog_path.exists():
        content = changelog_path.read_text(encoding="utf-8")
        if not re.search(rf"^## V{re.escape(VERSION)}(?:[ \t]+-|[ \t]*$)", content, re.MULTILINE):
            header = "# URL Ultimate Filter - Changelog\n\n"
            if content.startswith(header):
                content = content.replace(header, header + new_entry, 1)
            else:
                content = header + new_entry + content
            changelog_path.write_text(content, encoding="utf-8")
            print(f"📝 CHANGELOG.md 已自動追加記錄 (Added V{VERSION})")
    else:
        header = "# URL Ultimate Filter - Changelog\n\n"
        changelog_path.write_text(header + new_entry, encoding="utf-8")
        print(f"📝 創建了新的 CHANGELOG.md 並寫入 V{VERSION} 記錄")

# ==========================================
#  INCREMENTAL NODE.JS TEST CACHE HELPERS
# ==========================================

CACHE_SCHEMA = 2


def _compute_node_cache_key(runner_code: str, cases: List[TestCase], tm_code: str = '') -> str:
    payload = {'schema': CACHE_SCHEMA, 'version': VERSION,
               'source': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'runner': runner_code, 'tampermonkey': tm_code,
               'cases': [asdict(c) for c in cases]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def _node_cache_path(key: str) -> Path:
    return BASE_DIR / f"_node_cache_{key}.json"


def _validate_results(results: Any, count: int) -> bool:
    if not isinstance(results, list) or len(results) != count:
        return False
    ids = set()
    for item in results:
        if not isinstance(item, dict) or type(item.get('id')) is not int or 'output' not in item:
            return False
        if item['id'] in ids or not 0 <= item['id'] < count:
            return False
        if item['output'] is not None and not isinstance(item['output'], dict):
            return False
        ids.add(item['id'])
    return len(ids) == count


def _results_digest(results: List[dict]) -> str:
    return hashlib.sha256(json.dumps(results, sort_keys=True).encode('utf-8')).hexdigest()


def _load_node_cache(key: str, count: int) -> Optional[List[dict]]:
    try:
        entry = json.loads(_node_cache_path(key).read_text(encoding='utf-8'))
        if (isinstance(entry, dict) and entry.get('schema') == CACHE_SCHEMA
                and entry.get('key') == key and _validate_results(entry.get('results'), count)
                and entry.get('digest') == _results_digest(entry['results'])):
            return entry['results']
    except (OSError, ValueError, TypeError):
        pass
    return None


def _save_node_cache(key: str, results: List[dict]) -> None:
    entry = {'schema': CACHE_SCHEMA, 'key': key, 'results': results, 'digest': _results_digest(results)}
    fd, name = tempfile.mkstemp(prefix='_node_cache_write_', suffix='.tmp', dir=BASE_DIR)
    os.close(fd)
    temp = Path(name)
    try:
        temp.write_text(json.dumps(entry), encoding='utf-8')
        temp.replace(_node_cache_path(key))
    finally:
        temp.unlink(missing_ok=True)


def _execute_node(runner_code: str, cases: List[TestCase]) -> List[dict]:
    with tempfile.TemporaryDirectory(prefix='_ssot_runner_', dir=BASE_DIR) as directory:
        runner_path = Path(directory) / 'runner.js'
        payload_path = Path(directory) / 'cases.json'
        runner_path.write_text(runner_code, encoding='utf-8')
        payload = [{'id': i, 'url': c.url, 'is_e2e': c.is_e2e, 'e2e_target_url': c.e2e_target_url}
                   for i, c in enumerate(cases)]
        payload_path.write_text(json.dumps(payload), encoding='utf-8')
        try:
            process = Popen(['node', str(runner_path), str(payload_path)], stdout=PIPE, stderr=PIPE,
                            text=True, encoding='utf-8')
        except FileNotFoundError as exc:
            raise RuntimeError('Node.js executable not found; install Node.js and ensure node is on PATH.') from exc
        try:
            stdout, stderr = process.communicate(timeout=120)
        except TimeoutExpired as exc:
            process.kill()
            _, stderr = process.communicate()
            raise RuntimeError(f'Node.js timed out after 120s. stderr: {stderr[:1000]}') from exc
        if process.returncode != 0:
            raise RuntimeError(f'Node.js exited {process.returncode}. stderr: {stderr[:1000]}')
        try:
            results = json.loads(stdout)
        except (ValueError, TypeError) as exc:
            raise RuntimeError(f'Invalid Node.js JSON output. stdout: {stdout[:300]!r}; stderr: {stderr[:1000]}') from exc
        if not _validate_results(results, len(cases)):
            raise RuntimeError(f'Incomplete or malformed Node.js results. stdout: {stdout[:300]!r}; stderr: {stderr[:1000]}')
        return results


def _render_report_row(o: TestOutcome) -> str:
    esc = lambda value: html_lib.escape(str(value), quote=True)
    cat, url = esc(o.case.category), esc(o.case.url)
    href = url if re.match(r'^https?://', o.case.url, re.I) else '#'
    cls, txt, color = ('bg-pass', 'PASS', '#10B981') if o.is_pass else ('bg-fail', 'FAIL', '#EF4444')
    return (f"<tr data-category='{cat}' data-status='{txt}'><td><span class='category-tag'>{cat}</span></td>"
            f"<td class='url-cell'><a href='{href}' target='_blank' rel='noopener noreferrer'>{url}</a></td>"
            f"<td><span class='badge {cls}'>{txt}</span></td>"
            f"<td style='font-size:13px; color:var(--text-sub);'>{esc(o.case.expected)}</td>"
            f"<td style='font-size:13px; font-weight:600; color:{color};'>{esc(o.actual)}</td>"
            f"<td style='font-size:12px; color:var(--text-sub);'>{esc(o.details)}</td></tr>")


def _report_json(value: Any) -> str:
    return json.dumps(value).replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')


def run_tests(use_cache: bool = True) -> int:
    print(f"1. [SSOT COMPILER] Compiling Python RULES_DB to Dual-Target JavaScript (V{VERSION} · {RELEASE_DATE})")
    print(f"   📦 Rules Stats: "
          f"domains={RULES_STATS['block_domains']} | "
          f"critical={RULES_STATS['critical_paths']} | "
          f"path_kw={RULES_STATS['path_keywords']} | "
          f"drop_kw={RULES_STATS['drop_keywords']} | "
          f"params={RULES_STATS['param_rules']} | "
          f"whitelist={RULES_STATS['whitelist']} | other={RULES_STATS['other']} | "
          f"TOTAL={TOTAL_RULE_COUNT}")
    js_surge_content = compile_surge()
    js_tampermonkey_content = compile_tampermonkey()
    js_surge_filename = "URL-Ultimate-Filter-Surge.js"
    js_tm_filename = "URL-Ultimate-Filter-Tampermonkey.user.js"

    cases = generate_full_coverage_cases()
    unique_cases = dict.fromkeys(cases)
    final_cases = sorted(list(unique_cases), key=lambda c: c.category)

    runner_code = textwrap.dedent("""
    global.$request = undefined;
    global.$done = function(data) {};
    global.$notification = { post: function() {} };
    const fs = require('fs');
    """) + "\n\n" + js_surge_content + "\n\n" + textwrap.dedent("""
    function runTest(c) {
      if (typeof initializeOnce === 'function') initializeOnce();
      try {
          let res1 = processRequest({ url: c.url });
          if (c.is_e2e) {
              if (res1 !== null) return { error: "E2E Phase 1 Failed", details: "Initial payload fetch was blocked." };
              let targetUrl = c.e2e_target_url;
              let hashIdx = targetUrl.indexOf('#');
              if (hashIdx !== -1) targetUrl = targetUrl.substring(0, hashIdx);
              return processRequest({ url: targetUrl });
          }
          return res1;
      } catch (e) { return { error: "Runtime Error", details: String(e) }; }
    }
    try {
        const payloadPath = process.argv[2];
        const cases = JSON.parse(fs.readFileSync(payloadPath, 'utf8'));
        const results = cases.map(c => ({ id: c.id, output: runTest(c) }));
        console.log(JSON.stringify(results));
    } catch (e) {
        console.log(JSON.stringify([{ error: "Batch Failure", details: String(e) }]));
    }
    """)

    _cache_key = _compute_node_cache_key(runner_code, final_cases, js_tampermonkey_content)
    _cached = _load_node_cache(_cache_key, len(final_cases)) if use_cache else None

    if _cached is not None:
        print(f"2. [BATCH ENGINE] Cache HIT ({_cache_key}) — skipping Node.js ({len(final_cases)} cases loaded from cache).")
        results = _cached
    else:
        print(f"2. [BATCH ENGINE] Testing {len(final_cases)} SSOT Generated Cases via Node.js...")
        try:
            results = _execute_node(runner_code, final_cases)
        except (RuntimeError, OSError) as exc:
            print(f"[FATAL ERROR] {exc}")
            return 1
        try:
            _save_node_cache(_cache_key, results)
        except OSError as exc:
            print(f"[CACHE WARNING] Cannot save optional cache; validating fresh Node.js results: {exc}")

    if not _validate_results(results, len(final_cases)):
        print('[FATAL ERROR] Test result IDs/count/output fields are inconsistent.')
        return 1
    result_map = {r['id']: r for r in results}
    outcomes = []
    for i, c in enumerate(final_cases):
        actual_output = result_map[i]['output']
        is_pass, status, details = evaluate_result(actual_output, c.expected, c.expected_url)
        if c.is_e2e and is_pass:
            details = f"[E2E Passed] {c.expected_feature}"
        outcomes.append(TestOutcome(c, status, details, is_pass))

    passed = sum(1 for o in outcomes if o.is_pass)
    total = len(outcomes)
    failed = total - passed
    rate = round((passed/total)*100, 1) if total else 0

    category_stats = defaultdict(lambda: {"pass": 0, "fail": 0})
    rows_html = ""
    for o in outcomes:
        cat = o.case.category
        if o.is_pass: category_stats[cat]["pass"] += 1
        else: category_stats[cat]["fail"] += 1
        rows_html += _render_report_row(o)

    sorted_cats = sorted(category_stats.keys())
    cat_options_html = "".join([f'<option value="{html_lib.escape(cat, quote=True)}">{html_lib.escape(cat)}</option>' for cat in sorted_cats])
    chart_data = {"passed": passed, "failed": failed, "categories": sorted_cats, "cat_passed": [category_stats[c]["pass"] for c in sorted_cats], "cat_failed": [category_stats[c]["fail"] for c in sorted_cats]}

    initial_status_filter = "FAIL" if failed > 0 else "all"
    overall_status_class = "status-pass" if failed == 0 else "status-fail"
    overall_status_text = "ALL SYSTEMS GO" if failed == 0 else f"{failed} ISSUES FOUND"
    rate_color_class = "text-success" if rate == 100 else ("text-warning" if rate > 90 else "text-danger")

    public_dir = BASE_DIR / "public"
    public_dir.mkdir(exist_ok=True)
    report_name = public_dir / "index.html"

    html = HTML_TEMPLATE.format(
        version_name=f"V{VERSION}", gen_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        rate=rate, total=total, passed=passed, failed=failed, table_rows=rows_html,
        initial_status_filter=initial_status_filter, overall_status_class=overall_status_class,
        overall_status_text=overall_status_text, rate_color_class=rate_color_class,
        category_options=cat_options_html, json_chart_data=_report_json(chart_data)
    )
    with open(report_name, "w", encoding="utf-8") as f: f.write(html)

    print("\n" + "="*55)
    print(f"📊 測試統計 (Test Statistics)")
    print(f"   - 總共測試案例 (Total Cases) : {total} CASES")
    print(f"   - 成功通過 (Passed)          : {passed} CASES")
    print(f"   - 失敗錯誤 (Failed)          : {failed} CASES")
    print("="*55)

    if passed == total:
        # 測試通過後，將實際測試案例數回填至 SCRIPT_BUILD 常數
        js_surge_content = js_surge_content.replace('__SSOT_TEST_COUNT__', str(total))
        js_tampermonkey_content = js_tampermonkey_content.replace('__SSOT_TEST_COUNT__', str(total))
        with open(BASE_DIR / js_surge_filename, "w", encoding="utf-8") as f: f.write(js_surge_content)
        with open(BASE_DIR / js_tm_filename, "w", encoding="utf-8") as f: f.write(js_tampermonkey_content)

        update_changelog()

        print(f"\n✅  SSOT DUAL-TARGET BUILD & TEST PASSED")
        print(f"📄  Surge Edition Saved: {js_surge_filename}")
        print(f"📄  Tampermonkey Edition Saved: {js_tm_filename}")
        print(f"📄  Test Report Saved for Pages: {report_name}")
    else:
        print(f"\n❌  SSOT TEST FAILED")
        print(f"⚠️  JavaScript Generation SKIPPED due to test failures.")
    print("="*55 + "\n")
    return 0 if failed == 0 else 1

def _tampermonkey_test_runner(test_body: str) -> str:
    """Execute the complete generated userscript with isolated browser API doubles."""
    prelude = r"""
const assert = require('node:assert/strict');
const elements = new Map(), documentEvents = new Map();
const fetchCalls = [], beaconCalls = [], observers = [];
class Element extends EventTarget {
    getAttribute(key) { return this.attrs.has(key) ? this.attrs.get(key) : null; }
    setAttribute(key, value) {
        if (this.rejectWrites) throw new TypeError('TrustedScriptURL required');
        this.attrs.set(String(key).toLowerCase(), String(value));
    }
    setAttributeNS(namespace, key, value) {
        if (this.rejectWrites) throw new TypeError('TrustedScriptURL required');
        this.attrs.set(namespace ? namespace + '|' + key : String(key), String(value));
    }
}
class TestElement extends Element {
    constructor(tag = 'div') {
        super(); this.tagName = tag.toUpperCase(); this.nodeType = 1;
        this.style = {}; this.attrs = new Map(); this.children = [];
    }
    set id(value) { this._id = value; elements.set(value, this); }
    get id() { return this._id; }
    set innerHTML(value) {
        this._html = value;
        for (const match of value.matchAll(/id="([^"]+)"/g)) {
            if (!elements.has(match[1])) { const el = new TestElement(); el.id = match[1]; }
        }
    }
    get innerHTML() { return this._html || ''; }
    appendChild(el) { this.children.push(el); return el; }
    contains(el) { return this === el || this.children.some(child => child.contains(el)); }
    querySelectorAll(selector) {
        return this.children.flatMap(child => {
            const found = selector.includes('script[src]') && ['SCRIPT', 'IMG', 'IFRAME'].includes(child.tagName) && child.src;
            return [...(found ? [child] : []), ...child.querySelectorAll(selector)];
        });
    }
    hasAttribute(key) { return this.attrs.has(key); }
    removeAttribute(key) { this.attrs.delete(key); }
    remove() { this.removed = true; }
    closest() { return null; }
}
class HTMLScriptElement extends TestElement {}
class HTMLImageElement extends TestElement {}
class HTMLIFrameElement extends TestElement {}
for (const cls of [HTMLScriptElement, HTMLImageElement, HTMLIFrameElement]) {
    Object.defineProperty(cls.prototype, 'src', {
        get() { return this.attrs.get('src') || ''; },
        set(value) {
            if (this.rejectWrites) throw new TypeError('TrustedScriptURL required');
            this.attrs.set('src', String(value));
        },
        configurable: true, enumerable: true
    });
}
class XMLHttpRequest extends EventTarget {
    open(method, url) { this.nativeUrl = url; this.nativeState = 1; }
    send() { this.nativeSent = true; this.nativeState = 4; this.nativeStatus = 200; }
    abort() { this.nativeState = 0; this.nativeStatus = 0; }
    get readyState() { return this.nativeState || 0; }
    get status() { return this.nativeStatus || 0; }
    get statusText() { return ''; }
    get response() { return ''; }
    get responseText() { return ''; }
    get responseURL() { return this.nativeUrl || ''; }
    getAllResponseHeaders() { return 'native-header: yes'; }
    getResponseHeader() { return 'native'; }
}
const document = {
    baseURI: 'https://example.com/docs/page', readyState: 'loading',
    documentElement: new TestElement('html'), body: null,
    createElement(tag) { return new TestElement(tag); },
    querySelectorAll() { return []; },
    getElementById(id) { return elements.get(id) || null; },
    addEventListener(type, fn) {
        if (!documentEvents.has(type)) documentEvents.set(type, []);
        documentEvents.get(type).push(fn);
    },
    getSelection() { return {isCollapsed: true}; }
};
const location = { origin: 'https://example.com', href: document.baseURI };
const navigator = {
    sendBeacon(url, body) { beaconCalls.push({url, body}); return true; },
    clipboard: { async writeText(text) { return text; } }
};
const window = {
    navigator,
    async fetch(...args) { fetchCalls.push(args); return new Response('native'); }
};
class MutationObserver {
    constructor(callback) { this.callback = callback; observers.push(this); }
    observe() { this.started = true; }
}
function requestAnimationFrame(fn) { setTimeout(fn, 0); }
"""
    prefix, ending = compile_tampermonkey().rsplit('})();', 1)
    checks = ("\n(async () => {\n" + test_body +
              "\n})().then(results => console.log(JSON.stringify(results || [{id: 0, output: null}])))"
              ".catch(error => { console.error(error.stack); process.exitCode = 1; });\n})();" + ending)
    return prelude + prefix + checks


def run_self_tests() -> int:
    """Infrastructure regressions stay in the SSOT; all writes use isolated directories."""
    import contextlib
    import io
    import unittest
    from unittest.mock import patch, Mock

    class CompilerRegressionTests(unittest.TestCase):
        def setUp(self):
            self.directory = tempfile.TemporaryDirectory(prefix='_ssot_selftest_', dir=BASE_DIR)
            self.addCleanup(self.directory.cleanup)
            self.root = Path(self.directory.name)
            self.scope = patch.dict(globals(), {'BASE_DIR': self.root})
            self.scope.start()
            self.addCleanup(self.scope.stop)
            self.cases = [TestCase('Golden', 'https://example.com/', RES_ALLOW)]
            self.results = [{'id': 0, 'output': None}]

        def run_tm(self, body):
            self.assertEqual(_execute_node(_tampermonkey_test_runner(body), self.cases), self.results)

        def run_surge_request(self, url):
            runner = "\n".join([
                f"global.$request = {json.dumps({'url': url})};",
                "global.__doneCapture = { calls: 0, value: null };",
                "global.$done = function(value) {",
                "  global.__doneCapture.calls += 1;",
                "  global.__doneCapture.value = value;",
                "};",
                "global.$notification = { post: function() {} };",
                compile_surge(),
                "console.log(JSON.stringify([{id:0, output:global.__doneCapture}]));",
            ])
            return _execute_node(runner, self.cases)[0]['output']

        def test_surge_http_request_done_contract(self):
            allowed = self.run_surge_request('https://example.com/')
            self.assertEqual(allowed, {'calls': 1, 'value': {}})

            blocked = self.run_surge_request('https://ads.google.com/page')
            self.assertEqual(blocked['calls'], 1)
            self.assertEqual(blocked['value']['response']['status'], 403)

            cleaned = self.run_surge_request('https://example.com/page?utm_source=test')
            self.assertEqual(cleaned['calls'], 1)
            self.assertEqual(cleaned['value']['response']['status'], 302)
            self.assertEqual(
                cleaned['value']['response']['headers']['Location'],
                'https://example.com/page',
            )

        def test_tampermonkey_full_matrix(self):
            with contextlib.redirect_stdout(io.StringIO()):
                cases = sorted(dict.fromkeys(generate_full_coverage_cases()), key=lambda c: c.category)
            body = r"""
const cases = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));
return cases.map(c => {
    let output = applyFilter(c.url);
    if (c.is_e2e) {
        output = output === null ? applyFilter(c.e2e_target_url.split('#')[0]) : {error: 'E2E phase 1 blocked'};
    }
    return {id: c.id, output};
});
"""
            results = _execute_node(_tampermonkey_test_runner(body), cases)
            failures = []
            for case, result in zip(cases, results):
                passed, _, details = evaluate_result(result['output'], case.expected, case.expected_url)
                if not passed:
                    failures.append(f'{case.category}: {case.url}: {details}')
            self.assertEqual(failures, [], '\n'.join(failures[:15]))

        def test_tampermonkey_clipboard_property_and_html_safety(self):
            self.run_tm(r"""
const source = 'https://example.com/page?q=keep&utm_source=x';
assert.equal(cleanTextUrls('See ' + source + '.').text, 'See https://example.com/page?q=keep.');
assert.equal(await navigator.clipboard.writeText(source), 'https://example.com/page?q=keep');
const image = new HTMLImageElement('img');
image.src = 'asset.png?utm_source=x';
assert.equal(image.src, 'https://example.com/docs/asset.png');
assert.equal(Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src').configurable, true);
image.src = 'https://ads.google.com/ad';
assert.equal(image.src, 'https://example.com/docs/asset.png');
initUI();
const hostile = 'https://example.com/<img src=x onerror=alert(1)>&"';
tmStats.recordAllow(hostile);
fab.onclick(); elements.get('ssot-tab-allowed').onclick();
assert.ok(listContainer.innerHTML.includes('&lt;img'));
assert.ok(!listContainer.innerHTML.includes('<img'));
tmStats.recordClean(hostile, hostile);
elements.get('ssot-tab-cleaned').onclick();
assert.ok(!listContainer.innerHTML.includes('<img'));
""")

        def test_tampermonkey_fetch_url_objects_base_and_request_options(self):
            self.run_tm(r"""
await window.fetch(new URL('https://example.com/page?utm_source=x'));
assert.equal(fetchCalls.pop()[0], 'https://example.com/page');
await assert.rejects(window.fetch(new URL('https://ads.google.com/page')));
assert.equal(fetchCalls.length, 0);
await window.fetch('item?utm_source=x', {method: 'POST', body: 'payload'});
let args = fetchCalls.pop();
assert.equal(args[0], 'https://example.com/docs/item');
assert.equal(args[1].body, 'payload');
const controller = new AbortController();
const request = new Request('https://example.com/api/data?utm_source=x', {
    method: 'POST', body: 'kept body', headers: {'X-Test': 'kept'}, credentials: 'include', signal: controller.signal
});
await window.fetch(request);
const forwarded = fetchCalls.pop()[0];
assert.equal(forwarded.url, 'https://example.com/api/data');
assert.equal(forwarded.method, 'POST');
assert.equal(forwarded.headers.get('X-Test'), 'kept');
assert.equal(forwarded.credentials, 'include');
assert.equal(await forwarded.text(), 'kept body');
controller.abort(); assert.equal(forwarded.signal.aborted, true);
""")

        def test_tampermonkey_xhr_reuse_sync_and_stale_events(self):
            self.run_tm(r"""
const xhr = new XMLHttpRequest(), events = [];
for (const event of ['readystatechange', 'load', 'loadend', 'error']) xhr.addEventListener(event, () => events.push(event));
xhr.open('GET', 'https://slackb.com/test', false); xhr.send();
assert.equal(xhr.status, 204);
assert.deepEqual(events, ['readystatechange', 'load', 'loadend']);
xhr.open('GET', 'https://example.com/safe'); xhr.send();
assert.equal(xhr.status, 200); assert.equal(xhr.nativeSent, true);
assert.equal(xhr.getResponseHeader('x'), 'native');
xhr.open('GET', 'https://slackb.com/other', false); xhr.send();
assert.equal(xhr.status, 204);
events.length = 0;
xhr.open('GET', 'https://slackb.com/delayed'); xhr.send();
xhr.open('GET', 'https://example.com/safe');
await new Promise(resolve => setTimeout(resolve, 180));
assert.deepEqual(events, []); assert.equal(xhr.readyState, 1);
xhr.open('GET', 'https://ads.google.com/ad'); xhr.send();
assert.deepEqual(events, []); assert.equal(xhr.readyState, 1);
await new Promise(resolve => setTimeout(resolve, 0));
assert.deepEqual(events, ['readystatechange', 'error', 'loadend']);
assert.equal(xhr.readyState, 4); assert.equal(xhr.status, 0); assert.equal(xhr.responseURL, '');
assert.throws(() => xhr.send(), {name: 'InvalidStateError'});
const syncBlocked = new XMLHttpRequest();
syncBlocked.open('GET', 'https://ads.google.com/ad', false);
assert.throws(() => syncBlocked.send(), {name: 'NetworkError'});
assert.equal(syncBlocked.nativeSent, undefined); assert.equal(syncBlocked.readyState, 4);
assert.throws(() => syncBlocked.send(), {name: 'InvalidStateError'});
""")

        def test_tampermonkey_beacon_iframe_base_and_idempotence(self):
            self.run_tm(r"""
assert.equal(navigator.sendBeacon('item?utm_source=x', 'data'), true);
assert.equal(beaconCalls.pop().url, 'https://example.com/docs/item');
const frameFetchCalls = [], frameBeaconCalls = [];
const frame = {contentWindow: {
    document: {baseURI: 'https://example.com/frames/page'}, location: {href: 'https://example.com/frames/page'}, Request,
    navigator: {sendBeacon(url) {frameBeaconCalls.push(url); return true;}},
    async fetch(...args) {frameFetchCalls.push(args); return new Response('frame');}
}};
patchIframeBeacon(frame);
const patchedFetch = frame.contentWindow.fetch;
patchIframeBeacon(frame); assert.equal(frame.contentWindow.fetch, patchedFetch);
await frame.contentWindow.fetch(new URL('https://example.com/page?utm_source=x'));
assert.equal(frameFetchCalls.pop()[0], 'https://example.com/page');
await frame.contentWindow.fetch('item?utm_source=x');
assert.equal(frameFetchCalls.pop()[0], 'https://example.com/frames/item');
frame.contentWindow.navigator.sendBeacon('item?utm_source=x');
assert.equal(frameBeaconCalls.pop(), 'https://example.com/frames/item');
frame.contentWindow.Request = class FrameRequest extends Request {};
await frame.contentWindow.fetch(new Request('https://example.com/api/data?utm_source=x', {method: 'POST', body: 'parent request body'}));
const crossRealmRequest = frameFetchCalls.pop()[0];
assert.equal(crossRealmRequest.method, 'POST');
assert.equal(await crossRealmRequest.text(), 'parent request body');
await assert.rejects(frame.contentWindow.fetch(new URL('https://ads.google.com/ad')));
assert.equal(frameFetchCalls.length, 0);
const noBeacon = {contentWindow: {document: {baseURI: 'https://example.com/'}, navigator: {}, Request,
    async fetch() {throw new Error('network should be blocked');}}};
patchIframeBeacon(noBeacon);
await assert.rejects(noBeacon.contentWindow.fetch('https://ads.google.com/ad'), /Blocked by SSOT/);
const lockedFrame = {contentWindow: {document: {baseURI: 'https://example.com/'}, Request,
    navigator: {sendBeacon() {return true;}}, async fetch() {throw new Error('network should be blocked');}}};
Object.defineProperty(lockedFrame.contentWindow.navigator, 'sendBeacon', {writable: false});
patchIframeBeacon(lockedFrame);
await assert.rejects(lockedFrame.contentWindow.fetch('https://ads.google.com/ad'), /Blocked by SSOT/);
const watched = new TestElement('iframe'); let listenerCount = 0;
watched.addEventListener = () => listenerCount++;
watchIframe(watched); watchIframe(watched); assert.equal(listenerCount, 1);
""")

        def test_tampermonkey_locked_beacon_proxy(self):
            runner = _tampermonkey_test_runner(r"""
assert.equal(window.navigator.sendBeacon('https://slackb.com/test'), true);
assert.equal(beaconCalls.length, 0);
assert.equal(window.navigator.sendBeacon('https://example.com/page?utm_source=x'), true);
assert.equal(beaconCalls.pop().url, 'https://example.com/page');
""").replace('const window = {',
                "Object.defineProperty(navigator, 'sendBeacon', {writable: false, configurable: false});\nconst window = {", 1)
            self.assertEqual(_execute_node(runner, self.cases), self.results)

        def test_tampermonkey_optional_locked_hooks_do_not_stop_fetch(self):
            runner = _tampermonkey_test_runner(r"""
await assert.rejects(window.fetch('https://ads.google.com/ad'), /Blocked by URL Ultimate Filter/);
assert.equal(fetchCalls.length, 0);
""").replace('const window = {',
                "Object.defineProperty(navigator.clipboard, 'writeText', {writable: false});\n"
                "Object.defineProperty(HTMLImageElement.prototype, 'src', {configurable: false});\nconst window = {", 1)
            self.assertEqual(_execute_node(runner, self.cases), self.results)

        def test_tampermonkey_xhr_abort_and_json_response(self):
            self.run_tm(r"""
const xhr = new XMLHttpRequest(); let loads = 0;
xhr.addEventListener('load', () => loads++);
xhr.open('GET', 'https://slackb.com/test'); xhr.send();
assert.equal(xhr.readyState, 1); assert.equal(xhr.status, 0);
xhr.abort();
await new Promise(resolve => setTimeout(resolve, 180));
assert.equal(loads, 0); assert.equal(xhr.readyState, 0); assert.equal(xhr.status, 0);
xhr.responseType = 'json';
xhr.open('GET', 'https://slackb.com/test', false); xhr.send();
assert.equal(xhr.status, 204); assert.equal(xhr.response, null);
assert.throws(() => xhr.responseText, {name: 'InvalidStateError'});
assert.throws(() => xhr.send(), {name: 'InvalidStateError'});
for (const type of ['arraybuffer', 'blob', 'document']) {
    xhr.open('GET', 'https://slackb.com/test', false); xhr.responseType = type; xhr.send();
    if (type === 'arraybuffer') assert.equal(xhr.response.byteLength, 0);
    else if (type === 'blob') assert.equal(xhr.response.size, 0);
    else assert.equal(xhr.response, null);
    assert.equal(xhr.response, xhr.response);
}
""")

        def test_tampermonkey_abort_keeps_filter_and_signals_events(self):
            self.run_tm(r"""
const reopened = new XMLHttpRequest();
reopened.open('GET', 'https://ads.google.com/ad'); reopened.abort(); reopened.send();
assert.equal(reopened.nativeSent, undefined);
const dropped = new XMLHttpRequest();
dropped.open('GET', 'https://slackb.com/test'); dropped.abort(); dropped.send();
assert.equal(dropped.nativeSent, undefined);
const pending = new XMLHttpRequest(), events = [];
for (const event of ['readystatechange', 'load', 'error', 'abort', 'loadend']) pending.addEventListener(event, () => events.push(event));
const states = [];
pending.addEventListener('abort', () => states.push(pending.readyState));
pending.open('GET', 'https://slackb.com/test'); pending.send(); pending.abort();
assert.deepEqual(events, ['readystatechange', 'abort', 'loadend']);
assert.deepEqual(states, [4]); assert.equal(pending.readyState, 0); assert.equal(pending.status, 0);
await new Promise(resolve => setTimeout(resolve, 180));
assert.deepEqual(events, ['readystatechange', 'abort', 'loadend']);
assert.throws(() => pending.send(), {name: 'InvalidStateError'});
pending.abort(); assert.throws(() => pending.send(), {name: 'InvalidStateError'});
const done = new XMLHttpRequest(), doneEvents = [];
for (const event of ['load', 'error', 'abort', 'loadend']) done.addEventListener(event, () => doneEvents.push(event));
done.open('GET', 'https://slackb.com/test', false); done.send(); done.abort();
assert.equal(done.readyState, 0); assert.equal(done.status, 0);
assert.throws(() => done.send(), {name: 'InvalidStateError'});
assert.deepEqual(doneEvents, ['load', 'loadend']);
done.open('GET', 'https://slackb.com/test', false); done.send(); assert.equal(done.status, 204);
assert.equal(done.nativeSent, undefined);
const idle = new XMLHttpRequest(); let idleEvents = 0;
idle.addEventListener('abort', () => idleEvents++);
idle.open('GET', 'https://example.com/safe'); idle.abort();
assert.equal(idleEvents, 0);
""")

        def test_tampermonkey_fetch_abort_signal_and_blocked_element_events(self):
            self.run_tm(r"""
const early = new AbortController(); early.abort();
await assert.rejects(window.fetch('https://slackb.com/test', {signal: early.signal}), {name: 'AbortError'});
await assert.rejects(window.fetch('https://ads.google.com/ad', {signal: early.signal}), {name: 'AbortError'});
const late = new AbortController();
const lateFetch = window.fetch('https://slackb.com/test', {signal: late.signal});
late.abort();
await assert.rejects(lateFetch, {name: 'AbortError'});
const ok = await window.fetch('https://slackb.com/test', {signal: new AbortController().signal});
assert.equal(ok.status, 204);
assert.equal(fetchCalls.length, 0);
const fired = [];
const watch = (el, name) => { for (const t of ['load', 'error']) el.addEventListener(t, () => fired.push(name + ':' + t)); return el; };
watch(new HTMLScriptElement('script'), 'script403').src = 'https://ads.google.com/ad.js';
watch(new HTMLScriptElement('script'), 'script204').src = 'https://slackb.com/test';
watch(new HTMLImageElement('img'), 'img204').src = 'https://slackb.com/test';
watch(new HTMLIFrameElement('iframe'), 'frame403').src = 'https://ads.google.com/ad';
assert.deepEqual(fired, []);
await new Promise(resolve => setTimeout(resolve, 0));
assert.deepEqual(fired, ['script403:error', 'script204:load', 'img204:error']);
fired.length = 0;
const reused = watch(new HTMLScriptElement('script'), 'reused');
reused.src = 'https://ads.google.com/ad.js'; reused.src = 'https://example.com/app.js';
const retried = watch(new HTMLImageElement('img'), 'retried');
retried.src = 'https://ads.google.com/ad'; retried.src = 'https://slackb.com/test';
await new Promise(resolve => setTimeout(resolve, 0));
assert.equal(reused.src, 'https://example.com/app.js');
assert.deepEqual(fired, ['retried:error']);
fired.length = 0;
const viaAttribute = watch(new HTMLScriptElement('script'), 'viaAttribute');
viaAttribute.src = 'https://ads.google.com/ad.js'; viaAttribute.setAttribute('src', 'https://example.com/fallback.js');
const frozen = watch(new HTMLScriptElement('script'), 'frozen');
Object.preventExtensions(frozen);
frozen.src = 'https://ads.google.com/ad.js';
const sealedSafe = Object.seal(new HTMLImageElement('img'));
sealedSafe.src = 'https://example.com/a.png?utm_source=x';
assert.equal(sealedSafe.src, 'https://example.com/a.png');
const sameValue = watch(new HTMLImageElement('img'), 'sameValue');
sameValue.src = 'https://example.com/a.png';
sameValue.src = 'https://ads.google.com/ad'; sameValue.setAttribute('SRC', 'https://example.com/a.png');
const restored = watch(new HTMLImageElement('img'), 'restored');
restored.src = 'https://example.com/b.png';
restored.src = 'https://ads.google.com/ad'; restored.removeAttribute('src'); restored.setAttribute('src', 'https://example.com/b.png');
const otherAttribute = watch(new HTMLImageElement('img'), 'otherAttribute');
otherAttribute.src = 'https://ads.google.com/ad'; otherAttribute.setAttribute('alt', 'x');
const viaNamespace = watch(new HTMLImageElement('img'), 'viaNamespace');
viaNamespace.src = 'https://example.com/c.png';
viaNamespace.src = 'https://ads.google.com/ad'; viaNamespace.setAttributeNS(null, 'src', 'https://example.com/c.png');
const foreignNamespace = watch(new HTMLImageElement('img'), 'foreignNamespace');
foreignNamespace.src = 'https://ads.google.com/ad';
foreignNamespace.setAttributeNS('http://www.w3.org/1999/xlink', 'src', 'https://example.com/x.png');
const upperNamespace = watch(new HTMLImageElement('img'), 'upperNamespace');
upperNamespace.src = 'https://ads.google.com/ad'; upperNamespace.setAttributeNS(null, 'SRC', 'https://example.com/u.png');
const rejected = watch(new HTMLScriptElement('script'), 'rejected');
rejected.src = 'https://ads.google.com/ad.js';
rejected.rejectWrites = true;
assert.throws(() => { rejected.src = 'https://example.com/raw.js'; }, TypeError);
assert.throws(() => rejected.setAttribute('src', 'https://example.com/raw.js'), TypeError);
await new Promise(resolve => setTimeout(resolve, 0));
assert.deepEqual(fired, ['frozen:error', 'otherAttribute:error', 'foreignNamespace:error', 'upperNamespace:error', 'rejected:error']);
assert.equal(Object.keys(frozen).some(key => key.startsWith('_ssot')), false);
""")

        def test_tampermonkey_ui_failure_does_not_escape(self):
            runner = _tampermonkey_test_runner(r"""
const warn = console.warn; let warned = 0; console.warn = () => warned++;
try { for (const fn of documentEvents.get('DOMContentLoaded')) fn(); } finally { console.warn = warn; }
assert.equal(warned, 1);
await assert.rejects(window.fetch('https://ads.google.com/ad'), /Blocked by URL Ultimate Filter/);
assert.ok(observers[0].target === document);
""").replace("    observe() { this.started = true; }", "    observe(target) { this.started = true; this.target = target; }", 1).replace(
                "    set innerHTML(value) {",
                "    set innerHTML(value) { throw new TypeError('TrustedHTML required'); }\n    set _unusedInnerHTML(value) {", 1)
            self.assertEqual(_execute_node(runner, self.cases), self.results)

        def test_every_critical_map_regex_has_a_matching_case(self):
            with contextlib.redirect_stdout(io.StringIO()):
                cases = generate_full_coverage_cases()
            from urllib.parse import urlsplit
            parsed = [urlsplit(c.url) for c in cases]
            for host, paths in RULES_DB['CRITICAL_PATH_MAP'].items():
                for rule in paths:
                    if not rule.startswith(('RE:', 'DROP_RE:')):
                        continue
                    pattern = re.compile(rule.split(':', 1)[1], re.IGNORECASE)
                    self.assertTrue(any(
                        ((u.hostname or '') == host or (u.hostname or '').endswith('.' + host))
                        and (pattern.search(u.path) or pattern.search(u.path + '?' + u.query))
                        for u in parsed), f'{host} {rule}')

        def test_tampermonkey_dom_attributes_subtrees_and_css_cleaning(self):
            self.run_tm(r"""
assert.equal(observer.started, true);
const anchor = new TestElement('a'); anchor.attrs.set('ping', 'https://example.com');
observer.callback([{type: 'attributes', target: anchor}]);
assert.equal(anchor.hasAttribute('ping'), false);
const script = new TestElement('script'); script.src = 'https://ads.google.com/ad';
const wrapper = new TestElement(); wrapper.appendChild(script);
observer.callback([{type: 'childList', addedNodes: [wrapper]}]);
assert.equal(script.removed, true);
const changed = new TestElement('img'); changed.src = 'https://ads.google.com/ad';
observer.callback([{type: 'attributes', target: changed}]); assert.equal(changed.removed, true);
const attrRoot = new TestElement();
attrRoot.querySelectorAll = () => {throw new Error('Attributes must not scan unrelated descendants');};
observer.callback([{type: 'attributes', target: attrRoot}]);
const styled = new TestElement(); styled.style.backgroundImage = 'url("https://example.com/image.png?utm_source=x")';
observer.callback([{type: 'attributes', target: styled}]);
assert.equal(styled.style.backgroundImage, 'url("https://example.com/image.png")');
styled.style.backgroundImage = 'url("https://ads.google.com/ad.png")';
observer.callback([{type: 'attributes', target: styled}]); assert.equal(styled.style.backgroundImage, 'none');
""")

        def test_js_string_and_prefix_bucket_roundtrip(self):
            values = ["quote'\\", 'line\nreturn\r\t\x00', '\u2028\u2029', '繁體中文']
            runner = ('const values = ' + format_js_array(values) + ';\n' +
                      'const buckets = ' + format_js_prefix_buckets(["'prefix", '\\prefix']) + ';\n' +
                      'console.log(JSON.stringify([{id:0, output:{values, keys:Array.from(buckets.keys())}}]));')
            output = _execute_node(runner, self.cases)[0]['output']
            self.assertEqual(output['values'], values)
            self.assertEqual(output['keys'], ["'", '\\'])

        def test_database_patterns_compile_and_literal_keys_are_unique(self):
            import ast
            tree = ast.parse(Path(__file__).read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Dict):
                    keys = [key.value for key in node.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
                    self.assertEqual(len(keys), len(set(keys)), f'Duplicate dictionary key at line {node.lineno}')
            patterns = []
            for key, value in RULES_DB.items():
                if 'REGEX' in key and isinstance(value, list):
                    patterns.extend(value)
                if isinstance(value, dict):
                    for entries in value.values():
                        if isinstance(entries, list):
                            for entry in entries:
                                if entry.startswith('DROP_RE:'):
                                    patterns.append(entry[8:])
                                elif entry.startswith('RE:'):
                                    patterns.append(entry[3:])
                    if key in ('EARLY_EXACT_PATH_BLOCK_REGEX', 'LATE_EXACT_PATH_BLOCK_REGEX'):
                        patterns.extend(pattern for entries in value.values() for pattern in entries)
            runner = ('for (const pattern of ' + json.dumps(patterns) + ') new RegExp(pattern, "i");\n' +
                      'console.log(JSON.stringify([{id:0, output:null}]));')
            self.assertEqual(_execute_node(runner, self.cases), self.results)

        def test_cache_write_failure_does_not_discard_fresh_results(self):
            with patch.dict(globals(), {
                'generate_full_coverage_cases': lambda: self.cases,
                '_execute_node': lambda *args: self.results,
                '_save_node_cache': Mock(side_effect=PermissionError('locked cache')),
            }), contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(run_tests(use_cache=False), 0)
            self.assertIn('[CACHE WARNING]', output.getvalue())
            self.assertTrue((self.root / 'URL-Ultimate-Filter-Surge.js').exists())

        def test_cache_fingerprints_engine_cases_expectations_and_e2e(self):
            key = _compute_node_cache_key('engine-A', self.cases, 'tm-A')
            variants = [
                ('engine-B', self.cases, 'tm-A'),
                ('engine-A', self.cases, 'tm-B'),
                ('engine-A', [replace(self.cases[0], url='https://example.com/pixel.gif')], 'tm-A'),
                ('engine-A', [replace(self.cases[0], expected=RES_BLOCK_403)], 'tm-A'),
                ('engine-A', [replace(self.cases[0], expected_url='https://example.com/new')], 'tm-A'),
                ('engine-A', [replace(self.cases[0], is_e2e=True, e2e_target_url='https://example.com/new')], 'tm-A'),
                ('engine-A', self.cases * 2, 'tm-A'),
            ]
            for args in variants:
                with self.subTest(args=args):
                    self.assertNotEqual(key, _compute_node_cache_key(*args))
            pair = self.cases + [replace(self.cases[0], url='https://example.com/other')]
            self.assertNotEqual(_compute_node_cache_key('engine', pair),
                                _compute_node_cache_key('engine', list(reversed(pair))))

        def test_cache_rejects_old_truncated_duplicate_missing_and_tampered_results(self):
            key = _compute_node_cache_key('engine', self.cases)
            _save_node_cache(key, self.results)
            self.assertEqual(_load_node_cache(key, 1), self.results)
            self.assertIsNone(_load_node_cache(key, 2))
            for invalid in [[], [{'id': 0}], [{'id': 1, 'output': None}],
                            [{'id': True, 'output': None}], [{'id': 0, 'output': 42}],
                            [{'id': 0, 'output': None}] * 2]:
                with self.subTest(invalid=invalid):
                    self.assertFalse(_validate_results(invalid, 1))
                    _save_node_cache(key, invalid)
                    self.assertIsNone(_load_node_cache(key, 1))
            _save_node_cache(key, self.results)
            entry = json.loads(_node_cache_path(key).read_text(encoding='utf-8'))
            entry['results'][0]['output'] = {'response': {'status': 403}}
            _node_cache_path(key).write_text(json.dumps(entry), encoding='utf-8')
            self.assertIsNone(_load_node_cache(key, 1))
            for text in [json.dumps(self.results), '{broken', '{}', 'null']:
                _node_cache_path(key).write_text(text, encoding='utf-8')
                self.assertIsNone(_load_node_cache(key, 1))

        def test_wrong_redirect_and_unchanged_rewrite_fail(self):
            target = 'https://example.com/'
            for actual, kind in [({'response': {'status': 302, 'headers': {'Location': 'https://wrong.invalid/'}}}, RES_CLEAN_302),
                                 ({'response': {'status': 302}}, RES_CLEAN_302),
                                 ({'url': 'https://example.com/?utm_source=x'}, RES_REWRITE)]:
                self.assertFalse(evaluate_result(actual, kind, target)[0])
            self.assertFalse(evaluate_result({'url': target}, RES_REWRITE)[0])
            self.assertTrue(evaluate_result({'url': target}, RES_REWRITE, target)[0])
            self.assertTrue(evaluate_result({'response': {'status': 302, 'headers': {'Location': target}}}, RES_CLEAN_302, target)[0])

        def test_clean_mismatch_reports_actual_target(self):
            result = evaluate_result({'response': {'status': 302, 'headers': {'Location': 'https://example.com/'}}}, RES_ALLOW)
            self.assertFalse(result[0])
            self.assertIn('Expected ALLOW', result[2])
            self.assertIn('https://example.com/', result[2])

        def test_missing_node_diagnostic(self):
            with patch.dict(globals(), {'Popen': Mock(side_effect=FileNotFoundError())}):
                with self.assertRaisesRegex(RuntimeError, 'Node.js executable not found'):
                    _execute_node('', self.cases)

        def test_invalid_node_output_includes_stderr(self):
            for stdout in ['debug message\n[]', '[{"error":"Batch Failure"}]', '[{"id":0}]']:
                process = Mock(returncode=0)
                process.communicate.return_value = (stdout, 'diagnostic-marker')
                with patch.dict(globals(), {'Popen': Mock(return_value=process)}):
                    with self.assertRaisesRegex(RuntimeError, 'diagnostic-marker'):
                        _execute_node('', self.cases)

        def test_node_failure_and_timeout(self):
            process = Mock(returncode=2)
            process.communicate.return_value = ('', 'failed-marker')
            with patch.dict(globals(), {'Popen': Mock(return_value=process)}):
                with self.assertRaisesRegex(RuntimeError, 'exited 2.*failed-marker'):
                    _execute_node('', self.cases)
            process.communicate.side_effect = [TimeoutExpired('node', 120), ('', 'timeout-marker')]
            with patch.dict(globals(), {'Popen': Mock(return_value=process)}):
                with self.assertRaisesRegex(RuntimeError, 'timed out.*timeout-marker'):
                    _execute_node('', self.cases)
            process.kill.assert_called_once()

        def test_failed_build_returns_nonzero_and_preserves_artifacts(self):
            artifact = self.root / 'URL-Ultimate-Filter-Surge.js'
            artifact.write_text('previous valid build', encoding='utf-8')
            with patch.dict(globals(), {
                'generate_full_coverage_cases': lambda: self.cases,
                '_execute_node': lambda *args: [{'id': 0, 'output': {'response': {'status': 403}}}],
            }), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run_tests(use_cache=False), 1)
            self.assertEqual(artifact.read_text(encoding='utf-8'), 'previous valid build')
            self.assertIn('1 ISSUES FOUND', (self.root / 'public/index.html').read_text(encoding='utf-8'))

        def test_missing_output_cannot_be_an_allow_pass(self):
            with patch.dict(globals(), {
                'generate_full_coverage_cases': lambda: self.cases,
                '_load_node_cache': lambda *args: [{'id': 0}],
            }), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run_tests(), 1)

        def test_output_and_cache_paths_ignore_cwd(self):
            elsewhere = self.root / 'elsewhere'
            elsewhere.mkdir()
            previous = Path.cwd()
            try:
                os.chdir(elsewhere)
                with patch.dict(globals(), {
                    'generate_full_coverage_cases': lambda: self.cases,
                    '_execute_node': lambda *args: self.results,
                }), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(run_tests(use_cache=False), 0)
                self.assertEqual(list(elsewhere.iterdir()), [])
                for name in ['CHANGELOG.md', 'URL-Ultimate-Filter-Surge.js',
                             'URL-Ultimate-Filter-Tampermonkey.user.js', 'public/index.html']:
                    self.assertTrue((self.root / name).exists())
                self.assertEqual(len(list(self.root.glob('_node_cache_*.json'))), 1)
            finally:
                os.chdir(previous)

        def test_changelog_exact_version_release_date_and_idempotence(self):
            path = self.root / 'CHANGELOG.md'
            path.write_text('# URL Ultimate Filter - Changelog\n\n## V46.65 - old\n', encoding='utf-8')
            with patch.dict(globals(), {'VERSION': '46.6', 'RELEASE_DATE': '2001-02-03'}), contextlib.redirect_stdout(io.StringIO()):
                update_changelog()
                update_changelog()
            text = path.read_text(encoding='utf-8')
            self.assertEqual(text.count('## V46.6 - 2001-02-03'), 1)
            self.assertIn('## V46.65 - old', text)

        def test_report_escapes_text_attributes_and_script_data(self):
            hostile = "'\"<script>alert(1)</script>&"
            case = TestCase(hostile, 'https://example.com/?q=' + hostile, RES_ALLOW)
            row = _render_report_row(TestOutcome(case, hostile, hostile, True))
            self.assertNotIn('<script>', row)
            self.assertIn('&#x27;', row)
            self.assertIn('&amp;', row)
            unsafe = replace(case, url='javascript:alert(1)')
            self.assertIn("href='#'", _render_report_row(TestOutcome(unsafe, '', '', True)))
            self.assertNotIn('<', _report_json({'category': hostile}))
            self.assertEqual(json.loads(_report_json({'category': hostile}))['category'], hostile)

        def test_all_clean_cases_have_url_expectations(self):
            with contextlib.redirect_stdout(io.StringIO()):
                cases = generate_full_coverage_cases()
            for case in cases:
                if case.expected in (RES_CLEAN_302, RES_REWRITE):
                    self.assertIsNotNone(case.expected_url, case.category)

        def test_rule_count_and_five_release_summaries(self):
            self.assertEqual(TOTAL_RULE_COUNT, sum(_count_rule_entries(v) for v in RULES_DB.values()))
            self.assertEqual(TOTAL_RULE_COUNT, sum(RULES_STATS.values()))
            self.assertEqual(len(re.findall(r'^- V[0-9]', __doc__, re.MULTILINE)), 5)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CompilerRegressionTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build filters and validate the complete SSOT suite")
    parser.add_argument("--no-cache", action="store_true", help="Always execute Node.js")
    parser.add_argument("--self-test", action="store_true", help="Run compiler infrastructure regressions")
    args = parser.parse_args()
    infrastructure_status = run_self_tests()
    sys.exit(infrastructure_status if infrastructure_status or args.self_test
             else run_tests(use_cache=not args.no_cache))

/**
 * @file    URL-Ultimate-Filter-Surge.js
 * @version 47.13
 * @date    2027-01-02
 * @rules   2242 total (317 domains, 459 critical paths, 401 path keywords, 118 param rules)
 * @build   SSOT Compiler — Dual-Target Compilation
 */

const CONFIG = { DEBUG_MODE: false };
const SCRIPT_VERSION = '47.13';
const SCRIPT_BUILD = 'V47.13 (2027-01-02) | 2242 rules | 4084 tests';
const EMPTY_SET = new Set();

const OAUTH_SAFE_HARBOR = {
    DOMAINS: new Set([
    'accounts.google.com', 'accounts.google.com.tw', 'accounts.youtube.com', 'appleid.apple.com', 'idmsa.apple.com', 'facebook.com',
    'www.facebook.com', 'm.facebook.com', 'login.microsoftonline.com', 'login.live.com', 'github.com', 'api.twitter.com',
    'api.x.com', 'member.tw.coupang.com'
  ]),
    PATHS_REGEX: [new RegExp("/(login|oauth|oauth2|authorize|signin|session)(/|$)", "i")],
};

const PARAM_CLEANING_EXEMPTED_DOMAINS = {
    EXACT: new Set([
    'shopback.com.tw', 'extrabux.com', 'buy.line.me'
  ]),
    WILDCARDS: new Set([
    'feedly.com', 'shopee.tw', 's3.amazonaws.com', 'storage.googleapis.com', 'core.windows.net', 'api.line.me',
    'api.newebpay.com', 'api.tappayapis.com', 'api.stripe.com', 'api.github.com', 'api.twitch.tv', 'cdn.discordapp.com',
    'slack.com', 'cloudfunctions.net'
  ])
};

const SILENT_REWRITE_DOMAINS = {
    EXACT: new Set([]),
    WILDCARDS: new Set([
    '591.com.tw', '104.com.tw'
  ])
};

const ABSOLUTE_BYPASS_DOMAINS = {
    EXACT: new Set([
    'api.ecpay.com.tw', 'payment.ecpay.com.tw', 'api.map.ecpay.com.tw', 'api.jkos.com'
  ]),
    WILDCARDS: new Set([
    'cathaybk.com.tw', 'ctbcbank.com', 'esunbank.com.tw', 'fubon.com', 'taishinbank.com.tw', 'richart.tw',
    'bot.com.tw', 'cathaysec.com.tw', 'chb.com.tw', 'citibank.com.tw', 'dawho.tw', 'dbs.com.tw',
    'firstbank.com.tw', 'hncb.com.tw', 'hsbc.co.uk', 'hsbc.com.tw', 'landbank.com.tw', 'megabank.com.tw',
    'scsb.com.tw', 'sinopac.com', 'sinotrade.com.tw', 'standardchartered.com.tw', 'tcb-bank.com.tw', 'paypal.com',
    'stripe.com', 'taiwanpay.com.tw', 'twca.com.tw', 'twmp.com.tw', 'pay.taipei', 'momopay.com.tw',
    'mymobibank.com.tw', 'post.gov.tw', 'nhi.gov.tw', 'mohw.gov.tw', 'tdcc.com.tw'
  ])
};

const RULES = {
  PRIORITY_BLOCK_DOMAINS: new Set([
    'cdn-path.com', 'doorphone92.com', 'easytomessage.com', 'penphone92.com', 'sir90hl.com', 'uymgg1.com',
    'admob.com', 'ads.google.com', 'adservice.google.com', 'adservice.google.com.tw', 'doubleclick.net', 'googleadservices.com',
    'googlesyndication.com', 'crashlyticsreports-pa.googleapis.com', 'firebaselogging-pa.googleapis.com', 'growth-pa.googleapis.com', 'ogads-pa.googleapis.com', 'imasdk.googleapis.com',
    'measurement.adservices.google.com', 'privacysandbox.googleapis.com', 'business.facebook.com', 'connect.facebook.net', 'graph.facebook.com', '2o7.net',
    'adobedc.net', 'demdex.net', 'everesttech.net', 'omtrdc.net', '3lift.com', 'adnxs.com',
    'advertising.com', 'amazon-adsystem.com', 'bidswitch.net', 'indexexchange.com', 'media.net', 'sharethrough.com',
    'teads.tv', 'crwdcntrl.net', 'exelator.com', 'eyeota.com', 'krxd.net', 'lotame.com',
    'liadm.com', 'rlcdn.com', 'tapad.com', 'contextweb.com', 'mathtag.com', 'rfihub.com',
    'adcolony.com', 'applovin.com', 'chartboost.com', 'ironsrc.com', 'pangle.io', 'popads.net',
    'tapjoy.com', 'unityads.unity3d.com', 'vungle.com', 'outbrain.com', 'taboola.com', 'app-measurement.com',
    'branch.io', 'singular.net', 'ad.etmall.com.tw', 'ad.line.me', 'ad-history.line.me', 'ads.linkedin.com',
    'ads.tiktok.com', 'analytics.tiktok.com', 'ads-api.twitter.com', 'ads-api.x.com', 'cdn.segment.com', 'clarity.ms',
    'fullstory.com', 'inmobi.com', 'inner-active.mobi', 'launchdarkly.com', 'split.io', 'iadsdk.apple.com',
    'metrics.icloud.com', 'ad.impactify.io', 'impactify.media', 'adsv.omgrmn.tw', 'browser.sentry-cdn.com', 'caid.china-caa.org',
    'events.tiktok.com', 'ibytedtos.com', 'log.tiktokv.com', 'log16-normal-c-useast1a.tiktokv.com', 'mon.tiktokv.com', 'mon-va.tiktokv.com',
    'analysis.shein.com', 'dc.shein.com', 'st.shein.com', 'report.temu.com', 'alimama.com', 'hm.baidu.com',
    'mmstat.com', 'pos.baidu.com', 'sm.cn', 'sofire.baidu.com', 'sp0.baidu.com', 'sp1.baidu.com',
    'tanx.com', 'uc.cn', 'ucweb.com', 'uczzd.cn', 'ynuf.alipay.com', 'cms-statistics.quark.cn',
    'stat.quark.cn', 'unpm-upaas.quark.cn', 'browser.360.cn', 's.360.cn', 'shouji.360.cn', 'stat.360.cn',
    'inte.sogou.com', 'lu.sogou.com', 'pb.sogou.com', 'ping.sogou.com', 'analytics.shopee.tw', 'apm.tracking.shopee.tw',
    'dem.shopee.com', 'dmp.shopee.tw', 'live-apm.shopee.tw', 'log-collector.shopee.tw', 'analysis.momoshop.com.tw', 'ecdmp.momoshop.com.tw',
    'event.momoshop.com.tw', 'log.momoshop.com.tw', 'pixel.momoshop.com.tw', 'rtb.momoshop.com.tw', 'sspap.momoshop.com.tw', 'trace.momoshop.com.tw',
    'trk.momoshop.com.tw', 'jslog.coupang.com', 'mercury.coupang.com', 'pixel.dcard.tw', 'giocdn.com', 'ad.gamer.com.tw',
    'ad-geek.net', 'ad-hub.net', 'ad-serv.teepr.com', 'ad-tracking.dcard.tw', 'analysis.tw', 'appier.net',
    'b.bridgewell.com', 'cacafly.com', 'clickforce.com.tw', 'fast-trk.com', 'funp.com', 'guoshipartners.com',
    'imedia.com.tw', 'is-tracking.com', 'itad.linetv.tw', 'likr.tw', 'scupio.com', 'sitetag.us',
    'tagtoo.co', 'tenmax.io', 'trk.tw', 'urad.com.tw', 'vpon.com', 'adnext-a.akamaihd.net',
    'toots-a.akamaihd.net', 'analytics.twitter.com', 'edge-analytics.amazonaws.com', 'edge-tracking.cloudflare.com', 'insight.linkedin.com', 'px.ads.linkedin.com',
    'cdn.amplitude.com', 'cdn.eu.amplitude.com', 'cdn.mxpnl.com', 'decide.mixpanel.com', 'heapanalytics.com', 'heap-api.com',
    'cdn.rudderlabs.com', 'segmentapis.com', 'tr.line.me', 'onevision.com.tw', 'pixanalytics.com', 'pixplug.in'
  ]),
  REDIRECTOR_HOSTS: new Set([
    'adf.ly', 'ay.gy', 'gloyah.net', 'j.gs', 'q.gs', 'zo.ee',
    'direct-link.net', 'file-link.net', 'filemedia.net', 'link-center.net', 'link-hub.net', 'link-target.net',
    'link-to.net', 'linkvertise.com', 'linkvertise.download', 'up-to-down.net', 'links-loot.com', 'linksloot.net',
    'loot-link.com', 'loot-links.com', 'lootdest.com', 'lootdest.info', 'lootdest.org', 'lootlabs.gg',
    'lootlink.org', 'lootlinks.co', 'boost.ink', 'booo.st', 'bst.gg', 'bst.wtf',
    'letsboost.net', 'mboost.me', 'rekonise.com', 'sub2get.com', 'sub2unlock.com', 'sub4unlock.io',
    'subfinal.com', 'filecrypt.cc', 'filecrypt.co', 'keeplinks.org', 'lockr.so', 'adpaylink.com',
    'adshrink.com', 'adyou.me', 'clicksfly.com', 'cutwin.com', 'cuty.io', 'droplink.co',
    'exe.io', 'linkpays.in', 'paster.so', 'pubiza.com', 'safelinku.com', 'shorte.st',
    'shortzon.com', 'shrink.pe', 'shrinkearn.com', 'shrinkme.io', 'shrtfly.com', 'smoner.com',
    'try2link.com', 'uii.io', 'v2links.com', 'work.ink', 'za.gl', '1ink.cc',
    'adfoc.us', 'adsafelink.com', 'adshnk.com', 'adz7short.space', 'aylink.co', 'bc.vc',
    'bcvc.ink', 'birdurls.com', 'ceesty.com', 'clik.pw', 'clk.sh', 'cpmlink.net',
    'cpmlink.pro', 'cutpaid.com', 'dlink3.com', 'dz4link.com', 'earnlink.io', 'exe-links.com',
    'exeo.app', 'fc-lc.com', 'fir3.net', 'gestyy.com', 'gitlink.pro', 'gplinks.co',
    'hotshorturl.com', 'icutlink.com', 'kimochi.info', 'kingofshrink.com', 'linegee.net', 'link1s.com',
    'linkmoni.com', 'linkpoi.me', 'linkshrink.net', 'linksly.co', 'lnk2.cc', 'mangalist.org',
    'megalink.pro', 'met.bz', 'oke.io', 'oko.sh', 'oni.vn', 'onlinefreecourse.net',
    'ouo.io', 'ouo.press', 'pahe.plus', 'payskip.org', 'pingit.im', 'shortlinkto.biz',
    'shortmoz.link', 'shrt10.com', 'similarsites.com', 'smilinglinks.com', 'spacetica.com', 'spaste.com',
    'stfly.me', 'stfly.xyz', 'supercheats.com', 'techgeek.digital', 'techstudify.com', 'techtrendmakers.com',
    'thinfi.com', 'tnshort.net', 'tribuntekno.com', 'turdown.com', 'tutwuri.id', 'urlcash.com',
    'urlcash.org', 'vinaurl.net', 'vzturl.com', 'xpshort.com', 'zegtrends.com'
  ]),
  REDIRECT_EXTRACT_HOSTS: new Set([
    'go.skimresources.com'
  ]),

  HARD_WHITELIST: {
    EXACT: new Set([
    'iappapi.investing.com', 'cdn.oaistatic.com', 'files.oaiusercontent.com', 'claude.ai', 'gemini.google.com', 'perplexity.ai',
    'www.perplexity.ai', 'pplx-next-static-public.perplexity.ai', 'private-us-east-1.monica.im', 'api.felo.ai', 'qianwen.aliyun.com', 'static.stepfun.com',
    'api.openai.com', 'a-api.anthropic.com', 'api.feedly.com', 'sandbox.feedly.com', 'cloud.feedly.com', 'translate.google.com',
    'translate.googleapis.com', 'inbox.google.com', 'reportaproblem.apple.com', 'sso.godaddy.com', 'api.login.yahoo.com', 'firebaseappcheck.googleapis.com',
    'firebaseinstallations.googleapis.com', 'firebaseremoteconfig.googleapis.com', 'accounts.felo.me', 'api.etmall.com.tw', 'tw.fd-api.com', 'tw.mapi.shp.yahoo.com',
    'code.createjs.com', 'raw.githubusercontent.com', 'userscripts.adtidy.org', 'api.github.com', 'api.vercel.com', 'gateway.facebook.com',
    'graph.instagram.com', 'graph.threads.net', 'i.instagram.com', 'api.discord.com', 'api.twitch.tv', 'api.line.me',
    'today.line.me', 'pro.104.com.tw', 'appapi.104.com.tw', 'datadog.pool.ntp.org', 'ewp.uber.com', 'copilot.microsoft.com',
    'firebasedynamiclinks.googleapis.com', 'obs-tw.line-apps.com', 'obs.line-scdn.net', 'legy.line-apps.com', 'apis.mail.aol.com'
  ]),
    WILDCARDS: new Set([
    'sendgrid.net', 'agirls.aotter.net', 'query1.finance.yahoo.com', 'query2.finance.yahoo.com', 'mitake.com.tw', 'money-link.com.tw',
    '591.com.tw', '104.com.tw', 'icloud.com', 'apple.com', 'whatsapp.net', 'update.microsoft.com',
    'windowsupdate.com', 'atlassian.net', 'auth0.com', 'okta.com', 'nextdns.io', 'archive.is',
    'archive.li', 'archive.ph', 'archive.today', 'archive.vn', 'cc.bingj.com', 'perma.cc',
    'timetravel.mementoweb.org', 'web-static.archive.org', 'web.archive.org', 'googlevideo.com', 'app.goo.gl', 'goo.gl',
    'browserleaks.com'
  ])
  },

  SOFT_WHITELIST: {
    EXACT: new Set([
    'gateway.shopback.com.tw', 'api.anthropic.com', 'api.cohere.ai', 'api.digitalocean.com', 'api.fastly.com', 'api.heroku.com',
    'api.hubapi.com', 'api.mailgun.com', 'api.netlify.com', 'api.pagerduty.com', 'api.sendgrid.com', 'api.telegram.org',
    'api.zendesk.com', 'duckduckgo.com', 'secure.gravatar.com', 'api.asana.com', 'api.dropboxapi.com', 'api.figma.com',
    'api.notion.com', 'api.trello.com', 'api.cloudflare.com', 'auth.docker.io', 'database.windows.net', 'login.docker.com',
    'api.irentcar.com.tw', 'usiot.roborock.com', 'prism.ec.yahoo.com', 'graphql.ec.yahoo.com', 'visuals.feedly.com', 'api.revenuecat.com',
    'api-paywalls.revenuecat.com', 'account.uber.com', 'xlb.uber.com', 'cmapi.tw.coupang.com', 'api.ipify.org', 'gcp-data-api.ltn.com.tw',
    's.pinimg.com', 'cdn.shopify.com'
  ]),
    WILDCARDS: new Set([
    'chatgpt.com', 'shopee.com', 'shopeemobile.com', 'shopee.io', 'youtube.com', 'facebook.com',
    'instagram.com', 'twitter.com', 'x.com', 'tiktok.com', 'spotify.com', 'netflix.com',
    'disney.com', 'linkedin.com', 'discord.com', 'googleapis.com', 'book.com.tw', 'citiesocial.com',
    'coupang.com', 'iherb.biz', 'iherb.com', 'm.youtube.com', 'momo.dm', 'momoshop.com.tw',
    'pxmart.com.tw', 'pxpayplus.com', 'shopback.com.tw', 'akamaihd.net', 'amazonaws.com', 'cloudflare.com',
    'cloudfront.net', 'fastly.net', 'fbcdn.net', 'gstatic.com', 'jsdelivr.net', 'cdnjs.cloudflare.com',
    'twimg.com', 'unpkg.com', 'ytimg.com', 'new-reporter.com', 'wp.com', 'flipboard.com',
    'inoreader.com', 'itofoo.com', 'newsblur.com', 'theoldreader.com', 'azurewebsites.net', 'cloudfunctions.net',
    'digitaloceanspaces.com', 'github.io', 'gitlab.io', 'netlify.app', 'oraclecloud.com', 'pages.dev',
    'vercel.app', 'windows.net', 'threads.net', 'threads.com', 'slack.com', 'feedly.com',
    'ak.sv', 'bayimg.com', 'beeimg.com', 'binbox.io', 'casimages.com', 'cocoleech.com',
    'cubeupload.com', 'dlupload.com', 'fastpic.org', 'fotosik.pl', 'gofile.download', 'ibb.co',
    'imagebam.com', 'imageban.ru', 'imageshack.com', 'imagetwist.com', 'imagevenue.com', 'imgbb.com',
    'imgbox.com', 'imgflip.com', 'imx.to', 'indishare.org', 'infidrive.net', 'k2s.cc',
    'katfile.com', 'mirrored.to', 'multiup.io', 'nmac.to', 'noelshack.com', 'pic-upload.de',
    'pixhost.to', 'postimg.cc', 'prnt.sc', 'sfile.mobi', 'thefileslocker.net', 'turboimagehost.com',
    'uploadhaven.com', 'uploadrar.com', 'usersdrive.com', '__sbcdn'
  ])
  },

  BLOCK_DOMAINS: new Set([
    'http-intake.logs.us5.datadoghq.com', 'collector-pxljub4etb.perimeterx.net', 'anymind360.com', 'vt.quark.cn', 'iqr.chinatimes.com', 'ecount.ctee.com.tw',
    'sdk.gamania.dev', 'udc.yahoo.com', 'csc.yahoo.com', 'beap.gemini.yahoo.com', 'opus.analytics.yahoo.com', 'noa.yahoo.com',
    'sspap.pchome.tw', 'rtb.pchome.tw', 'log.pchome.com.tw', 'ad.pchome.com.tw', 'vm5apis.com', 'vlitag.com',
    'intentarget.com', 'innity.net', 'ad-specs.guoshippartners.com', 'cdn.ad.plus', 'cdn.doublemax.net', 'udmserve.net',
    'signal-snacks.gliastudios.com', 'adc.tamedia.com.tw', 'log.zoom.us', 'metrics.uber.com', 'event-tracker.uber.com', 'tracking.ibt.uber.com',
    'cn-geo1.uber.com', 'udp.yahoo.com', 'analytics.yahoo.com', 'effirst.com', 'px.effirst.com', 'simonsignal.com',
    'analytics.etmall.com.tw', 'bam.nr-data.net', 'bam-cell.nr-data.net', 'lrkt-in.com', 'admsmaterial.businessweekly.com.tw', 'cdn.lr-ingest.com',
    'r.lr-ingest.io', 'api-iam.intercom.io', 'openfpcdn.io', 'fingerprintjs.com', 'fundingchoicesmessages.google.com', 'hotjar.com',
    'segment.io', 'mixpanel.com', 'amplitude.com', 'crazyegg.com', 'bugsnag.com', 'sentry.io',
    'newrelic.com', 'logrocket.com', 'fpjs.io', 'adunblock1.static-cloudflare.workers.dev', 'guce.oath.com', 'app-site-association.cdn-apple.com',
    'cdn-edge-tracking.com', 'edge-telemetry.akamai.com', 'edgecompute-analytics.com', 'monitoring.edge-compute.io', 'realtime-edge.fastly.com', 'log.felo.ai',
    'event.sc.gearupportal.com', 'pidetupop.com', 'adform.net', 'adsrvr.org', 'analytics.line.me', 'analytics.slashdotmedia.com',
    'analytics.strava.com', 'api.pendo.io', 'c.clarity.ms', 'c.segment.com', 'chartbeat.com', 'clicktale.net',
    'clicky.com', 'comscore.com', 'customer.io', 'data.investing.com', 'datadoghq.com', 'dynatrace.com',
    'fullstory.com', 'heap.io', 'inspectlet.com', 'iterable.com', 'keen.io', 'kissmetrics.com',
    'loggly.com', 'matomo.cloud', 'mgid.com', 'mouseflow.com', 'mparticle.com', 'mlytics.com',
    'nr-data.net', 'oceanengine.com', 'openx.net', 'optimizely.com', 'piwik.pro', 'posthog.com',
    'quantserve.com', 'revcontent.com', 'rudderstack.com', 'segment.com', 'semasio.net', 'snowplowanalytics.com',
    'statcounter.com', 'statsig.com', 'static.ads-twitter.com', 'sumo.com', 'sumome.com', 'tealium.com',
    'track.hubspot.com', 'js-na2.hsadspixel.net', 'track.tiara.daum.net', 'stat.tiara.daum.net', 'track.tiara.kakao.com', 'vwo.com',
    'yieldlab.net', 'fingerprint.com', 'doubleverify.com', 'iasds.com', 'moat.com', 'moatads.com',
    'sdk.iad-07.braze.com', 'serving-sys.com', 'tw.ad.doubleverify.com', 'agkn.com', 'id5-sync.com', 'liveramp.com',
    'permutive.com', 'tags.tiqcdn.com', 'klaviyo.com', 'marketo.com', 'mktoresp.com', 'pardot.com',
    'instana.io', 'launchdarkly.com', 'raygun.io', 'navify.com', 'cnzz.com', 'umeng.com',
    'talkingdata.com', 'mdap.alipay.com', 'loggw-ex.alipay.com', 'dypnsapi-dualstack.aliyuncs.com', 'pgdt.gtimg.cn', 'afd.baidu.com',
    'als.baidu.com', 'cpro.baidu.com', 'dlswbr.baidu.com', 'duclick.baidu.com', 'feed.baidu.com', 'h2tcbox.baidu.com',
    'hm.baidu.com', 'hmma.baidu.com', 'mobads-logs.baidu.com', 'mobads.baidu.com', 'nadvideo2.baidu.com', 'nsclick.baidu.com',
    'sp1.baidu.com', 'voice.baidu.com', '3gimg.qq.com', 'fusion.qq.com', 'ios.bugly.qq.com', 'lives.l.qq.com',
    'monitor.uu.qq.com', 'pingma.qq.com', 'sdk.e.qq.com', 'wup.imtt.qq.com', 'appcloud.zhihu.com', 'appcloud2.in.zhihu.com',
    'crash2.zhihu.com', 'mqtt.zhihu.com', 'sugar.zhihu.com', 'agn.aty.sohu.com', 'apm.gotokeep.com', 'apm.volccdn.com',
    'gator.volces.com', 'tr.ds.kakao.com', 'lf3-data.volccdn.com', 'anonymous-communication.ghostery.net', 'cn-huabei-1-lg.xf-yun.com', 'log.b612kaji.com',
    'pc-mon.snssdk.com', 'sensorsdata.cn', 'stat.m.jd.com', 'trackapp.guahao.cn', 'traffic.mogujie.com', 'wmlog.meituan.com',
    'zgsdk.zhugeio.com', 'admaster.com.cn', 'adview.cn', 'alimama.com', 'gridsum.com', 'growingio.com',
    'kuaishou.com', 'miaozhen.com', 'mmstat.com', 'pangolin-sdk-toutiao.com', 'talkingdata.cn', 'tanx.com',
    'umeng.cn', 'umeng.co', 'umengcloud.com', 'youmi.net', 'zhugeio.com', 'appnext.hs.llnwd.net',
    'fusioncdn.com', 'abema-adx.ameba.jp', 'ad.12306.cn', 'ad.360in.com', 'adroll.com', 'ads.yahoo.com',
    'adserver.yahoo.com', 'appnexus.com', 'bluekai.com', 'casalemedia.com', 'doubleclick.net', 'googleadservices.com',
    'googlesyndication.com', 'outbrain.com', 'taboola.com', 'rubiconproject.com', 'pubmatic.com', 'openx.com',
    'smartadserver.com', 'spotx.tv', 'yandex.ru', 'addthis.com', 'onesignal.com', 'sharethis.com',
    'bat.bing.com', 'clarity.ms', 'elads.kocpc.com.tw', 'eservice.emarsys.net', 'at-display-as.deliveryhero.io', 'stun.services.mozilla1.com',
    'analysis.chatglm.cn', 'ader.naver.com', 'wcs.naver.net', 'analytics.naver.com', 'searchad-phinf.pstatic.net'
  ]),
  BLOCK_DOMAINS_WILDCARDS: new Set([
    'sentry.io', 'pidetupop.com', 'cdn-net.com', 'lr-ingest.io', 'aotter.net', 'ssp.yahoo.com',
    'pbs.yahoo.com', 'ay.delivery', 'cootlogix.com', 'ottadvisors.com', 'newaddiscover.com', 'app-ads-services.com',
    'app-measurement.com', 'adjust.com', 'adjust.net', 'appsflyer.com', 'onelink.me', 'branch.io',
    'app.link', 'kochava.com', 'scorecardresearch.com', 'rayjump.com', 'airbridge.io', 'abr.ge',
    'deeplink.page', 'mintegral.net', 'tiktokv.com', 'byteoversea.com', 'snssdk.com', 'criteo.com',
    'criteo.net', 'zztfly.com', 'qchannel01.cn', 'qchannel03.cn', 'adservices.google.com', 'ad2n.com',
    'vpon.com', 'tenmax.io', 'clickforce.com.tw', 'onead.com.tw', 'bridgewell.com', 'tagtoo.co',
    'scupio.com', 'adbottw.net', 'useinsider.com', 'insiderone.com', 'treasuredata.com', 'treasure-data.com',
    'tagtoo.com.tw', 'scupio.net', 'clickforce.net', 'log.aliyuncs.com', 'sls.aliyuncs.com', 'jpush.cn',
    'jpush.io', 'jiguang.cn', 'igexin.com', 'getui.com', 'getui.net', 'gepush.com',
    'veta.naver.com', 'goqual.com', 'alibabachengdun.com', 'saf.aliyuncs.com', 'adapty.io', 'howxm.com',
    'adhacker.online', 'apitd.net'
  ]),

  BLOCK_DOMAINS_REGEX: [
    /^ads?\d*\.(?:ettoday\.net|ltn\.com\.tw)$/i, /^browser-intake-[\w.-]*datadoghq\.(?:com|eu|us)$/i, /(?:^|\.)adunblock\d*.*\.workers\.dev$/i, /^ads-i\d+\.xhscdn\.com$/i
  ],

  CRITICAL_PATH: {
    MAP: new Map([
    ['legy.line-apps.com', new Set([
        'DROP_RE:^/pgw/lg/v1/user/client-log(?:[?]|$)'
      ])],
    ['hightouch-events.com', new Set([
        'DROP:/'
      ])],
    ['mobile-data.onetrust.io', new Set([
        'RE:^/cfw/cmp/v1/banner/?(?:[?]|$)'
      ])],
    ['statsig.anthropic.com', new Set([
        'DROP:/v1/rgstr'
      ])],
    ['claude.ai', new Set([
        'DROP:/api/event_logging/'
      ])],
    ['api.anthropic.com', new Set([
        'DROP:/api/event_logging/'
      ])],
    ['url8792.mail.anthropic.com', new Set([
        'DROP_RE:^/wf/open(?:[?]|$)'
      ])],
    ['www.meta.ai', new Set([
        'DROP:/monitoring', 'DROP:/api/analytics'
      ])],
    ['grok.com', new Set([
        'DROP:/monitoring', 'DROP_RE:^/api/log_metric(?:\\?|$)'
      ])],
    ['easervice.edenred.com.tw', new Set([
        'DROP_RE:^/api/v2/app/addappsystemoperatelog(?:\\?|$)'
      ])],
    ['chat.mistral.ai', new Set([
        'DROP:/api/trpc/event.'
      ])],
    ['logx.optimizely.com', new Set([
        'DROP:/v1/events'
      ])],
    ['cpdl-deferrer.91app.com', new Set([
        'DROP:deferrer-log'
      ])],
    ['siftscience.com', new Set([
        'DROP:/v3/accounts/', 'DROP:/mobile_events'
      ])],
    ['o.alicdn.com', new Set([
        '/tongyi-fe/lib/cnzz/c.js', '/tongyi-fe/lib/cnzz/z.js'
      ])],
    ['qwen-api.zaodian.com', new Set([
        '/api/app/template/v1/feed'
      ])],
    ['file.chinatimes.com', new Set([
        '/ad-param.json'
      ])],
    ['health.tvbs.com.tw', new Set([
        '/health-frontend-js/ad-read-page.js'
      ])],
    ['static.ctee.com.tw', new Set([
        '/js/ad2019.min.js', '/js/third-party-sticky-ad-callback.min.js'
      ])],
    ['www.businesstoday.com.tw', new Set([
        'RE:^/api/article/ad_text(?:[?]|$)'
      ])],
    ['api.askmiso.com', new Set([
        'RE:^/v1/interactions/?(?:[?]|$)'
      ])],
    ['x.com', new Set([
        'DROP_RE:^/(?:i|1)/csp_reports?(?:\\?|$)', 'RE:^/i/api/1\\.1/promoted_content/log\\.json(?:\\?|$)', 'RE:^/i/api/1\\.1/graphql/error_log\\.json(?:\\?|$)', 'RE:^/i/api/1\\.1/videoads/v2/prerolls\\.json(?:\\?|$)'
      ])],
    ['w3-reporting.reddit.com', new Set([
        'DROP_RE:^/reports(?:\\?|$)'
      ])],
    ['web-security-reports.services.atlassian.com', new Set([
        'DROP_RE:^/expect-ct-report(?:/|\\?|$)'
      ])],
    ['www.youtube.com', new Set([
        '/ptracking', '/api/stats/atr', '/api/stats/qoe', '/api/stats/playback',
        '/youtubei/v1/log_event', '/youtubei/v1/log_interaction'
      ])],
    ['m.youtube.com', new Set([
        '/ptracking', '/api/stats/atr', '/api/stats/qoe', '/api/stats/playback',
        '/youtubei/v1/log_event', '/youtubei/v1/log_interaction'
      ])],
    ['youtubei.googleapis.com', new Set([
        '/youtubei/v1/log_event', '/youtubei/v1/log_interaction', '/api/stats/', '/youtubei/v1/notification/record_interactions'
      ])],
    ['www.perplexity.ai', new Set([
        'RE:^/api/auth/phone-verification/status(?:\\?|$)'
      ])],
    ['googlevideo.com', new Set([
        '/ptracking', '/videoplayback?ptracking='
      ])],
    ['csp.withgoogle.com', new Set([
        'DROP:/csp/'
      ])],
    ['api.uber.com', new Set([
        '/ramen/v1/events', '/v3/mobile-event', '/advertising/v1/', '/eats/advertising/',
        '/rt/users/v1/device-info'
      ])],
    ['help.uber.com', new Set([
        'DROP:/_track'
      ])],
    ['appapi.klook.com', new Set([
        'DROP:/v1/adsrv/', 'DROP:/v1/usrcsrv/splash/ads'
      ])],
    ['api.ubereats.com', new Set([
        '/v1/eats/advertising', '/ramen/v1/events'
      ])],
    ['cn-geo1.uber.com', new Set([
        '/ramen/v1/events', '/v3/mobile-event', '/monitor/v2/logs'
      ])],
    ['tw.mapi.shp.yahoo.com', new Set([
        '/w/analytics', '/v1/instrumentation', '/ws/search/tracking', '/dw/tracker'
      ])],
    ['tw.buy.yahoo.com', new Set([
        '/b/ss/', '/ws/search/tracking', '/activity/record'
      ])],
    ['unwire.hk', new Set([
        '/mkgqaa1mfbon.js'
      ])],
    ['asset2.coupangcdn.com', new Set([
        '/jslog.min.js'
      ])],
    ['firebasedynamiclinks.googleapis.com', new Set([
        '/v1/installattribution'
      ])],
    ['api.rc-backup.com', new Set([
        '/adservices_attribution'
      ])],
    ['api.revenuecat.com', new Set([
        '/adservices_attribution'
      ])],
    ['api-d.dropbox.com', new Set([
        '/send_mobile_log'
      ])],
    ['www.google.com', new Set([
        '/log', '/pagead/1p-user-list/'
      ])],
    ['play.google.com', new Set([
        '/log'
      ])],
    ['js.stripe.com', new Set([
        '/fingerprinted/'
      ])],
    ['chatgpt.com', new Set([
        '/ces/statsc/flush', '/v1/rgstr', 'DROP:/ces/v1/m', 'DROP:/ces/v1/t'
      ])],
    ['c.umsns.com', new Set([
        'DROP:/slink_logs'
      ])],
    ['edith.xiaohongshu.com', new Set([
        'DROP_RE:^/api/sns/v\\d+/note/metrics_report(?:[/?#]|$)', 'DROP_RE:^/api/usergrowth/behavior/report(?:[/?#]|$)'
      ])],
    ['edith.rnote.com', new Set([
        'DROP_RE:^/api/sns/v\\d+/note/metrics_report(?:[/?#]|$)', 'DROP_RE:^/api/usergrowth/behavior/report(?:[/?#]|$)'
      ])],
    ['referee.rnote.com', new Set([
        'DROP_RE:^/v1/stateReport(?:[/?#]|$)'
      ])],
    ['tw.fd-api.com', new Set([
        'DROP:/api/v5/action-log'
      ])],
    ['chatbot.shopee.tw', new Set([
        '/report/v1/log'
      ])],
    ['data-rep.livetech.shopee.tw', new Set([
        '/dataapi/dataweb/event/'
      ])],
    ['shopee.tw', new Set([
        '/dataapi/dataweb/event/', '/abtest/traffic/'
      ])],
    ['api.tongyi.com', new Set([
        '/qianwen/event/track'
      ])],
    ['gw.alipayobjects.com', new Set([
        '/config/loggw/'
      ])],
    ['dataplane.rum.us-east-1.amazonaws.com', new Set([
        '/appmonitors/d62f41fc-afe2-438a-98a2-e30154e389e0'
      ])],
    ['slack.com', new Set([
        '/api/profiling.logging.enablement', '/api/telemetry', 'DROP:/clog/track/', 'DROP:/api/eventlog.history'
      ])],
    ['slackb.com', new Set([
        'DROP:/'
      ])],
    ['discord.com', new Set([
        'DROP:/api/v10/science', 'DROP:/api/v9/science'
      ])],
    ['browser.events.data.microsoft.com', new Set([
        'DROP:/'
      ])],
    ['mobile.events.data.microsoft.com', new Set([
        'DROP:/'
      ])],
    ['self.events.data.microsoft.com', new Set([
        'DROP:/'
      ])],
    ['watson.telemetry.microsoft.com', new Set([
        'DROP:/'
      ])],
    ['jpush.cn', new Set([
        'DROP:/'
      ])],
    ['jpush.io', new Set([
        'DROP:/'
      ])],
    ['jiguang.cn', new Set([
        'DROP:/'
      ])],
    ['igexin.com', new Set([
        'DROP:/'
      ])],
    ['getui.com', new Set([
        'DROP:/'
      ])],
    ['getui.net', new Set([
        'DROP:/'
      ])],
    ['gepush.com', new Set([
        'DROP:/'
      ])],
    ['analysis.chatglm.cn', new Set([
        'DROP:/'
      ])],
    ['mp.weixin.qq.com', new Set([
        'DROP:/mp/appmsgreport', 'DROP:/mp/jsmonitor', 'DROP:/mp/wapcommrepor'
      ])],
    ['graphql.ec.yahoo.com', new Set([
        '/app/sas/v1/fullsitepromotions'
      ])],
    ['prism.ec.yahoo.com', new Set([
        '/api/prism/v2/streamwithads'
      ])],
    ['analytics.google.com', new Set([
        '/g/collect', '/j/collect'
      ])],
    ['region1.analytics.google.com', new Set([
        '/g/collect'
      ])],
    ['stats.g.doubleclick.net', new Set([
        '/g/collect', '/j/collect'
      ])],
    ['www.google-analytics.com', new Set([
        '/debug/mp/collect', '/g/collect', '/j/collect', '/mp/collect'
      ])],
    ['google.com', new Set([
        '/ads', '/pagead'
      ])],
    ['facebook.com', new Set([
        '/tr', '/tr/'
      ])],
    ['ads.tiktok.com', new Set([
        '/i18n/pixel'
      ])],
    ['business-api.tiktok.com', new Set([
        '/open_api', '/open_api/v1.2/pixel/track', '/open_api/v1.3/event/track', '/open_api/v1.3/pixel/track'
      ])],
    ['analytics.linkedin.com', new Set([
        '/collect'
      ])],
    ['px.ads.linkedin.com', new Set([
        '/collect'
      ])],
    ['ads.bing.com', new Set([
        '/msclkid'
      ])],
    ['ads.linkedin.com', new Set([
        '/li/track'
      ])],
    ['ads.yahoo.com', new Set([
        '/pixel'
      ])],
    ['amazon-adsystem.com', new Set([
        '/e/ec'
      ])],
    ['api.amplitude.com', new Set([
        '/2/httpapi'
      ])],
    ['api2.amplitude.com', new Set([
        '/2/httpapi', '/batch'
      ])],
    ['api.eu.amplitude.com', new Set([
        '/2/httpapi'
      ])],
    ['api.hubspot.com', new Set([
        '/events'
      ])],
    ['api-js.mixpanel.com', new Set([
        '/track'
      ])],
    ['api.mixpanel.com', new Set([
        '/track'
      ])],
    ['api.segment.io', new Set([
        '/v1/page', '/v1/track'
      ])],
    ['c.segment.com', new Set([
        '/v1/track', '/v1/page', '/v1/identify'
      ])],
    ['heap.io', new Set([
        '/api/track'
      ])],
    ['in.hotjar.com', new Set([
        '/api/v2/client'
      ])],
    ['scorecardresearch.com', new Set([
        '/beacon.js'
      ])],
    ['segment.io', new Set([
        '/v1/track'
      ])],
    ['tr.snap.com', new Set([
        '/v2/conversion'
      ])],
    ['ads-api.tiktok.com', new Set([
        '/api/v2/pixel'
      ])],
    ['ads.pinterest.com', new Set([
        '/v3/conversions/events'
      ])],
    ['analytics.snapchat.com', new Set([
        '/v1/batch'
      ])],
    ['cnzz.com', new Set([
        '/stat.php'
      ])],
    ['gdt.qq.com', new Set([
        '/gdt_mview.fcg'
      ])],
    ['hm.baidu.com', new Set([
        '/hm.js'
      ])],
    ['cloudflareinsights.com', new Set([
        '/cdn-cgi/rum'
      ])],
    ['static.cloudflareinsights.com', new Set([
        '/beacon.min.js'
      ])],
    ['bat.bing.com', new Set([
        '/action'
      ])],
    ['metrics.vitals.vercel-insights.com', new Set([
        '/v1/metrics'
      ])],
    ['monorail-edge.shopifysvc.com', new Set([
        '/v1/produce'
      ])],
    ['vitals.vercel-insights.com', new Set([
        '/v1/vitals'
      ])],
    ['va.vercel-scripts.com', new Set([
        '/v1/script.js', '/v1/script.debug.js', '/v1/speed-insights/script.js', '/v1/speed-insights/script.debug.js'
      ])],
    ['cdn.vercel-insights.com', new Set([
        '/v1/script.js', '/v1/script.debug.js'
      ])],
    ['vitals.vercel-analytics.com', new Set([
        '/v1/vitals'
      ])],
    ['us.i.posthog.com', new Set([
        '/batch', '/decide', '/i/v0/e', '/capture',
        'DROP_RE:^/e(?:/|\\?|$)'
      ])],
    ['eu.i.posthog.com', new Set([
        '/batch', '/decide', '/i/v0/e', '/capture',
        'DROP_RE:^/e(?:/|\\?|$)'
      ])],
    ['us-assets.i.posthog.com', new Set([
        '/static/array.js'
      ])],
    ['eu-assets.i.posthog.com', new Set([
        '/static/array.js'
      ])],
    ['in.appcenter.ms', new Set([
        'DROP_RE:^/logs(?:/|\\?|$)'
      ])],
    ['scripts.simpleanalyticscdn.com', new Set([
        '/latest.js', '/proxy.js', '/auto-events.js'
      ])],
    ['queue.simpleanalyticscdn.com', new Set([
        '/noscript.gif', '/events'
      ])],
    ['simpleanalyticsexternal.com', new Set([
        '/proxy.js'
      ])],
    ['cdn.usefathom.com', new Set([
        '/script.js'
      ])],
    ['api.pirsch.io', new Set([
        '/pa.js', '/api/v1/hit'
      ])],
    ['assets.dcard.tw', new Set([
        '/scripts/web-ad-tracking-sdk/'
      ])],
    ['assets.giocdn.com', new Set([
        '/2.1/gio.js', '/cdp/1.0/gio.js'
      ])],
    ['d.line-scdn.net', new Set([
        '/n/line_tag/'
      ])],
    ['cdn.treasuredata.com', new Set([
        '/sdk/'
      ])],
    ['in.treasuredata.com', new Set([
        '/js/v3/event/'
      ])],
    ['s.pixanalytics.com', new Set([
        '/c.js'
      ])],
    ['pbd.yahoo.com', new Set([
        '/data/logs'
      ])],
    ['plausible.io', new Set([
        '/api/event'
      ])],
    ['analytics.tiktok.com', new Set([
        '/i18n/pixel/events.js'
      ])],
    ['a.clarity.ms', new Set([
        '/collect'
      ])],
    ['d.clarity.ms', new Set([
        '/collect'
      ])],
    ['l.clarity.ms', new Set([
        '/collect'
      ])],
    ['ct.pinterest.com', new Set([
        '/v3'
      ])],
    ['events.redditmedia.com', new Set([
        '/v1'
      ])],
    ['s.pinimg.com', new Set([
        '/ct/core.js'
      ])],
    ['www.redditstatic.com', new Set([
        '/ads/pixel.js'
      ])],
    ['vk.com', new Set([
        '/rtrg'
      ])],
    ['instagram.com', new Set([
        '/logging_client_events'
      ])],
    ['mall.shopee.tw', new Set([
        '/userstats_record/batchrecord'
      ])],
    ['patronus.idata.shopeemobile.com', new Set([
        '/log-receiver/api/v1/0/tw/event/batch', '/event-receiver/api/v4/tw'
      ])],
    ['dp.tracking.shopee.tw', new Set([
        '/v4/event_batch'
      ])],
    ['live-apm.shopee.tw', new Set([
        '/apmapi/v1/event'
      ])],
    ['cmapi.tw.coupang.com', new Set([
        '/featureflag/batchtracking', '/sdp-atf-ads/', '/sdp-btf-ads/', '/home-banner-ads/',
        '/category-banner-ads/', '/plp-ads/', '/ad-info'
      ])],
    ['disqus.com', new Set([
        '/api/3.0/users/events', '/j/', '/tracking_pixel/'
      ])],
    ['yahooapis.jp', new Set([
        '/v2/acookie/lookup', '/acookie/'
      ])],
    ['nlog.naver.com', new Set([
        'DROP:/'
      ])],
    ['ncpt.naver.com', new Set([
        'DROP:/client-logger/'
      ])],
    ['wcs.naver.com', new Set([
        'DROP:/m', 'DROP:/b'
      ])],
    ['lcs.naver.com', new Set([
        'DROP:/m'
      ])],
    ['cologger.shopping.naver.com', new Set([
        'DROP:/'
      ])],
    ['inspector-collector.m.naver.com', new Set([
        'DROP:/'
      ])],
    ['kr-col-ext.nelo.navercorp.com', new Set([
        'DROP:/'
      ])],
    ['cr.shopping.naver.com', new Set([
        'DROP:/'
      ])],
    ['api-biz-catcher.naver.com', new Set([
        'DROP:/'
      ])],
    ['ssl.pstatic.net', new Set([
        '/adimg3.search/adpost/', '/tveta/libs/glad/', '/melona/libs/gfp-nac-module/'
      ])],
    ['ntm.pstatic.net', new Set([
        'DROP:/'
      ])],
    ['map.pstatic.net', new Set([
        'DROP:/evtp/', 'DROP:/nvbpc/wmts/adm/'
      ])],
    ['fp.amap.com', new Set([
        'DROP:/ws/shield/location/fp/report'
      ])],
    ['awaken.amap.com', new Set([
        'DROP:/ws/h5_log'
      ])],
    ['m5.amap.com', new Set([
        'DROP:/ws/shield/nest/updatable/v1/log', 'DROP_RE:^/ws/shield/nest/updatable/v\\d+/log(?:[/?#]|$)', 'DROP:/ws/feature/preheat/bootevent', 'DROP:/ws/shield/frogserver/',
        'DROP:/ws/shield/search/data_report', '/ws/valueadded/alimama/splash_screen', '/ws/shield/search_poi/tips_adv', 'DROP:/ws/amc/',
        'DROP:/ws/feature/gbfs/batchcalcbyfeaturecode/', 'DROP:/ws/aos/voice/ip_info/', 'DROP:/ws/ipx/', 'DROP:/ws/search/voice/guide_query',
        'DROP:/ws/promote/', 'DROP:/ws/render/weatherservice/'
      ])],
    ['m5-zb.amap.com', new Set([
        'DROP:/ws/security/account/device_reporting', 'DROP:/ws/car/user/performance/rules', 'DROP:/ws/boss/', 'DROP:/ws/ccoupon/',
        'DROP:/ws/vip/jointly-channel', 'DROP:/ws/galaxy/'
      ])],
    ['m5-x.amap.com', new Set([
        'DROP:/ws/shield/amapstream/upload'
      ])],
    ['info.amap.com', new Set([
        'DROP:/ws/shield/galaxy/data'
      ])],
    ['passport.amap.com', new Set([
        'DROP:/ws/auth/session-report'
      ])],
    ['adiu.amap.com', new Set([
        'DROP:/'
      ])],
    ['logs.amap.com', new Set([
        'DROP:/'
      ])],
    ['dualstack-logs.amap.com', new Set([
        'DROP:/'
      ])],
    ['amap-aos-info-nogw.amap.com', new Set([
        '/ws/aos/alimama/', '/ws/aos/alimama/splash_screen'
      ])],
    ['wb.amap.com', new Set([
        'DROP:/channel.php'
      ])],
    ['mps.amap.com', new Set([
        'DROP:/ws/mps/lyrdata/'
      ])],
    ['api.bilibili.com', new Set([
        'DROP:/x/frontend/finger/'
      ])],
    ['resend.com', new Set([
        'dead-clicks-autocapture'
      ])],
    ['applog-perf.lc.quark.cn', new Set([
        'DROP:/'
      ])],
    ['puds.ucweb.com', new Set([
        'DROP:/'
      ])],
    ['adashx4yt.m.taobao.com', new Set([
        'DROP:/'
      ])],
    ['amdc.m.taobao.com', new Set([
        'DROP:/'
      ])],
    ['acs.m.taobao.com', new Set([
        'DROP:/'
      ])],
    ['cgicol.amap.com', new Set([
        'DROP:/'
      ])],
    ['grid.amap.com', new Set([
        'DROP:/'
      ])],
    ['tm.amap.com', new Set([
        'DROP:/'
      ])],
    ['adashx.ut.amap.com', new Set([
        'DROP:/'
      ])],
    ['optimus-ads.amap.com', new Set([
        'DROP:/'
      ])],
    ['store.is.autonavi.com', new Set([
        'DROP:/api/'
      ])],
    ['render-prod-tile.amap.com', new Set([
        'DROP:/ws/render/bmd/'
      ])],
    ['render-prod-backup-tile.amap.com', new Set([
        'DROP:/ws/render/bmd/'
      ])],
    ['render.amap.com', new Set([
        'DROP:/ws/render/tmc/'
      ])],
    ['log.wowpass.io', new Set([
        'DROP:/'
      ])],
    ['api.airbridge.io', new Set([
        'DROP:/'
      ])],
    ['core.airbridge.io', new Set([
        'DROP:/'
      ])],
    ['center.amap.com', new Set([
        'DROP:/ws/amc/', 'DROP:/ws/share/mainpage/lbs/info', 'DROP:/ws/user/task/'
      ])],
    ['g.alicdn.com', new Set([
        '/alilog/'
      ])],
    ['prodregistryv2.org', new Set([
        'DROP:/v1/rgstr'
      ])],
    ['apis.naver.com', new Set([
        '/papago/papago_app/promotions'
      ])],
    ['chat.deepseek.com', new Set([
        'DROP:/api/v0/ip_to_country_code'
      ])],
    ['t1.daumcdn.net', new Set([
        '/tessera/s.gif'
      ])],
    ['139.95.0.151', new Set([
        'DROP:/amdc/mobiledispatch'
      ])],
    ['mail.aol.com', new Set([
        'DROP_RE:^/m/log(\\?|$)'
      ])],
    ['network-a.bazaarvoice.com', new Set([
        'DROP_RE:^/a[.]gif(?:/|[?]|$)'
      ])],
    ['apps.bazaarvoice.com', new Set([
        'DROP_RE:^/analytics(?:/|[?]|$)'
      ])],
    ['www.costco.com.tw', new Set([
        'DROP_RE:^/storefront-logs(?:[/?]|$)'
      ])],
    ['api3.cursor.sh', new Set([
        'DROP_RE:^/tev1/v1/rgstr(?:\\?|$)'
      ])]
  ])
  },

  KEYWORDS: {
    HIGH_CONFIDENCE: [
    '/ad/', '/ads/', '/adv/', '/advert/', '/banner/', '/pixel/',
    '/tracker/', '/interstitial/', '/midroll/', '/popads/', '/preroll/', '/postroll/'
  ],
    PATH_BLOCK: [
    'china-caa', '/advertising/', '/affiliate/', '/videoads/', '/popup/', '/promoted/',
    '/sponsor/', '/vclick/', '/ads-self-serve/', '/httpdns/', '/d?dn=', '/resolve?host=',
    '/query?host=', '__httpdns__', 'dns-query', '112wan', '2mdn', '51y5',
    '51yes', '789htbet', '96110', 'acs86', 'ad-choices', 'ad-logics',
    'adash', 'adashx', 'adcash', 'adcome', 'addsticky', 'addthis',
    'adform', 'adhacker', 'adinfuse', 'adjust', 'admarvel', 'admaster',
    'admation', 'admdfs', 'admicro', 'admob', 'adnewnc', 'adpush',
    'adpushup', 'adroll', 'adsage', 'adsame', 'adsense', 'adsensor',
    'adserver', 'adservice', 'adsh', 'adskeeper', 'adsmind', 'adsmogo',
    'adsnew', 'adsrvmedia', 'adsrvr', 'adsserving', 'adsterra', 'adsupply',
    'adsupport', 'adswizz', 'adsystem', 'adtilt', 'adtima', 'adtrack',
    'advert', 'advertise', 'advertisement', 'advertiser', 'adview', 'ad-video',
    'advideo', 'adware', 'adwhirl', 'adwords', 'adzcore', 'affiliate',
    'alexametrics', 'allyes', 'amplitude', 'analysys', 'analytics', 'aottertrek',
    'appadhoc', 'appads', 'appboy', 'appier', 'applovin', 'appsflyer',
    'apptimize', 'apsalar', 'baichuan', 'bango', 'bangobango', 'bidvertiser',
    'bingads', 'bkrtx', 'bluekai', 'breaktime', 'bugsense', 'burstly',
    'cedexis', 'chartboost', 'circulate', 'click-fraud', 'clkservice', 'cnzz',
    'cognitivlabs', 'collect', 'crazyegg', 'crittercism', 'cross-device', 'dealerfire',
    'dfp', 'dienst', 'djns', 'dlads', 'dnserror', 'domob',
    'doubleclick', 'doublemax', 'dsp', 'duapps', 'duomeng', 'dwtrack',
    'egoid', 'emarbox', 'en25', 'eyeota', 'fenxi', 'fingerprinting',
    'flurry', 'fwmrm', 'getadvltem', 'getexceptional', 'googleads', 'googlesyndication',
    'greenplasticdua', 'growingio', 'guanggao', 'guomob', 'guoshipartners', 'heapanalytics',
    'hotjar', 'hsappstatic', 'hubspot', 'igstatic', 'inmobi', 'innity',
    'instabug', 'intercom', 'izooto', 'jpush', 'juicer', 'jumptap',
    'kissmetrics', 'lianmeng', 'litix', 'localytics', 'logly', 'mailmunch',
    'malvertising', 'matomo', 'medialytics', 'meetrics', 'mgid', 'mifengv',
    'mixpanel', 'mobaders', 'mobclix', 'mobileapptracking', '/monitoring/', 'mvfglobal',
    'networkbench', 'newrelic', 'omgmta', 'omniture', 'onead', 'openinstall',
    'openx', 'optimizely', 'outstream', 'partnerad', 'pingfore', 'piwik',
    'pixanalytics', 'playtomic', 'polyad', 'popin', 'popin2mdn', 'programmatic',
    'pushnotification', 'quantserve', 'quantumgraph', 'queryly', 'rayjump', 'retargeting',
    'ronghub', 'scorecardresearch', 'scupio', 'securepubads', 'sensor', 'sentry',
    'shence', 'shenyun', 'shoplytics', 'shujupie', 'smartadserver', 'smartbanner',
    'snowplow', 'socdm', 'sponsors', 'spy', 'spyware', 'statcounter',
    'stathat', 'sticky-ad', 'storageug', 'straas', 'studybreakmedia', 'stunninglover',
    'supersonicads', 'syndication', 'taboola', 'tagtoo', 'talkingdata', 'tanx',
    'tapjoy', 'tapjoyads', 'tenmax', 'tapfiliate', 'tingyun', 'tiqcdn',
    'tlcafftrax', 'toateeli', 'tongji', '/trace/', 'tracker', 'trackersimulator',
    'trafficjunky', 'trafficmanager', 'tubemogul', 'uedas', 'umeng', 'umtrack',
    'unidesk', 'usermaven', 'usertesting', 'vast', 'venraas', 'vilynx',
    'vpaid', 'vpon', 'vungle', 'whalecloud', 'wistia', 'wlmonitor',
    'woopra', 'xxshuyuan', 'yandex', 'zaoo', 'zarget', 'zgdfz6h7po',
    'zgty365', 'zhengjian', 'zhengwunet', 'zhuichaguoji', 'zjtoolbar', 'zzhyyj',
    '/ad-choices', '/ad-click', '/ad-code', 'ad-conversion', '/ad-engagement', 'ad-engagement',
    '/ad-event', '/ad-events', '/ad-exchange', 'ad-impression', '/ad-impression', '/ad-inventory',
    '/ad-loader', '/ad-logic', '/ad-manager', '/ad-metrics', '/ad-network', '/ad-placement',
    '/ad-platform', '/ad-request', '/ad-response', '/ad-script', '/ad-server', '/ad-slot',
    '/ad-specs', '/ad-system', '/ad-tag', '/ad-tech', 'ad-telemetry', '/ad-telemetry',
    '/ad-unit', 'ad-verification', '/ad-verification', '/ad-view', 'ad-viewability', '/ad-viewability',
    '/ad-wrapper', '/adframe/', '/adrequest/', '/adretrieve/', '/adserve/', '/adserving/',
    '/fetch_ads/', '/getad/', '/getads/', 'ad-break', 'ad_event', 'ad_logic',
    'ad_pixel', 'ad-call', 'adsbygoogle', 'amp-ad', 'amp-analytics', 'amp-auto-ads',
    'amp-sticky-ad', 'amp4ads', 'apstag', 'google_ad', 'pagead', 'pwt.js',
    '/analytic/', '/analytics/', '/api/v2/rum', '/audit/', '/beacon/', '/collect?',
    '/collector/', 'g/collect', '/insight/', '/intelligence/', '/measurement', 'mp/collect',
    '/report/', '/reporting/', '/reports/', '/unstable/produce_batch', '/v1/produce', '/bugsnag/',
    '/crash/', 'debug/mp/collect', '/error/', '/envelope', '/exception/', '/stacktrace/',
    'performance-tracking', 'real-user-monitoring', 'web-vitals', 'audience', 'attribution', 'behavioral-targeting',
    'cohort', 'cohort-analysis', 'data-collection', 'data-sync', 'fingerprint', 'session-replay',
    'third-party-cookie', 'user-analytics', 'user-behavior', 'user-cohort', 'user-segment', 'comscore',
    'fbevents', 'fbq', 'google-analytics', 'osano', 'sailthru', 'utag.js',
    '/apmapi/', 'canvas-fingerprint', 'canvas-fp', '/canvas-fp/', 'webgl-fingerprint', 'webgl-fp',
    '/webgl-fp/', 'audio-fingerprint', 'audio-fp', 'font-fingerprint', 'font-detect-fp'
  ],
    PRIORITY_DROP: new Set([
    '/otel/v1/logs', '/otel/v1/traces', '/otel/v1/metrics', '/agent/v1/logs', '/v1/telemetry', '/v1/metrics',
    '/v1/traces', '/telemetry/'
  ]),
    DROP: new Set([
    '?diag=', '?log=', '-log.', '/diag/', '/log/', '/logging/',
    '/logs/', 'adlog', 'ads-beacon', 'airbrake', 'amp-analytics', '/batch/',
    '/batch?', 'beacon', 'client-event', 'collector', 'crashlytics', 'csp-report',
    'data-pipeline', 'error-monitoring', 'error-report', 'heartbeat', 'ingest', 'intake',
    'live-log', 'log-event', 'logevents', 'loggly', 'log-hl', 'realtime-log',
    '/rum/', 'server-event', 'uploadmobiledata', 'web-beacon', 'web-vitals', 'crash-report',
    'diagnostic.log', 'profiler', 'stacktrace', 'trace.json', '/error_204', 'a=logerror',
    '/client/events', 'userbehaviorlog'
  ])
  },

  EXACT_DROP_PATHS: new Set([
    '/cdn-cgi/rum', '/cdn-cgi/rum/'
  ]),
  EARLY_EXACT_PATH_BLOCK_REGEX: new Map([
    ['ai.amap.com', new Set([
        '^/v1/ai_rec/home_qs$'
      ])],
    ['m5.amap.com', new Set([
        '^/ws/faas/amap-navigation/main-page-aiqs$', '^/ws/faas/amap-navigation/main-page-assets$', '^/ws/faas/amap-navigation/task-platform/get-tasks$', '^/ws/valueadded/weather/v2$'
      ])],
    ['center.amap.com', new Set([
        '^/ws/message/notice/list$'
      ])],
    ['lang.alicdn.com', new Set([
        '^/versioninfo/mcms/amap_sharetrip_luban/amap_sharetrip_luban[.]json$'
      ])],
    ['cgi.connect.qq.com', new Set([
        '^/v5/open/get_sdk_config$'
      ])],
    ['xpis-xcdn.youku.com', new Set([
        '^/xcdn/xpis/login$'
      ])]
  ]),
  LATE_EXACT_PATH_BLOCK_REGEX: new Map([
    ['cmapi.tw.coupang.com', new Set([
        '/.*-ads/'
      ])],
    ['tr.snapchat.com', new Set([
        '^/p/?$'
      ])],
    ['brain.adbot.tw', new Set([
        '^/js/bootstrap[.]min[.]js$'
      ])]
  ]),
  PARAMS: {
    SIGNATURE_NAMES: new Set([
    'signature', 'sig', 'hmac'
  ]),
    GLOBAL: new Set([
    'dev_id', 'device_id', 'gclid', 'fbclid', 'ttclid', 'utm_source',
    'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'yclid', 'mc_cid',
    'mc_eid', 'srsltid', 'dclid', 'gclsrc', 'twclid', 'lid',
    '_branch_match_id', '_ga', '_gl', '_gid', '_openstat', 'admitad_uid',
    'aiad_clid', 'awc', 'btag', 'cjevent', 'cmpid', 'cuid',
    'external_click_id', 'gad_source', 'gbraid', 'gps_adid', 'iclid', 'igshid',
    'irclickid', 'is_retargeting', 'ko_click_id', 'li_fat_id', 'mibextid', 'msclkid',
    'oprtrack', 'rb_clickid', 'sscid', 'trk', 'usqp', 'vero_conv',
    'vero_id', 'wbraid', 'wt_mc', 'xtor', 'ysclid', 'zanpid',
    'yt_src', 'yt_ad', 's_kwcid', 'sc_cid', 'log_level', 'gad_campaignid',
    'sccid', '__hsfp', '__hssc', '__hstc'
  ]),
    GLOBAL_REGEX: [new RegExp("^utm_\\w+", "i"), new RegExp("^ig_[\\w_]+", "i"), new RegExp("^asa_\\w+", "i"), new RegExp("^tt_[\\w_]+", "i"), new RegExp("^li_[\\w_]+", "i")],
    PREFIX_BUCKETS: new Map([
    ['_', [
        '__cf_', '_bta', '_ga_', '_gat_', '_gid_', '_hs',
        '_oly_'
      ]],
    ['a', [
        'action_', 'ad_', 'adjust_', 'aff_', 'af_', 'alg_',
        'at_'
      ]],
    ['b', [
        'bd_', 'bsft_'
      ]],
    ['c', [
        'campaign_', 'cj', 'cm_', 'content_', 'creative_'
      ]],
    ['f', [
        'fb_', 'from_'
      ]],
    ['g', [
        'gcl_', 'guce_'
      ]],
    ['h', [
        'hmsr_', 'hsa_'
      ]],
    ['i', [
        'ir_', 'itm_'
      ]],
    ['l', [
        'li_', 'li_fat_', 'linkedin_'
      ]],
    ['m', [
        'matomo_', 'medium_', 'mkt_', 'ms_', 'mt_', 'mtm'
      ]],
    ['p', [
        'pk_', 'piwik_', 'placement_'
      ]],
    ['r', [
        'ref_'
      ]],
    ['s', [
        'share_', 'source_', 'space_'
      ]],
    ['t', [
        'term_', 'trk_', 'tt_', 'ttc_'
      ]],
    ['v', [
        'vsm_'
      ]]
  ]),
    PREFIXES_REGEX: [new RegExp("_ga_", "i"), new RegExp("^tt_[\\w_]+", "i"), new RegExp("^li_[\\w_]+", "i")],
    COSMETIC: new Set([
    'fb_ref', 'fb_source', 'from', 'ref', 'share_id'
  ]),
    WHITELIST: new Set([
    'code', 'id', 'p', 'page', 'product_id', 'q',
    'query', 'search', 'session_id', 'state', 'token', 'format',
    'lang', 'locale', 'salt', 's'
  ]),
    EXEMPTIONS: new Map(),
    SCOPED_EXEMPTIONS: new Map([
    ['104.com.tw', new Map([
        ['/api/', new Set([
            'device_id', 'client_id'
          ])],
        ['/apis/', new Set([
            'device_id'
          ])],
        ['/v2/api/', new Set([
            'device_id'
          ])],
        ['/2.0/', new Set([
            'device_id'
          ])],
        ['!/2.0/ad/', new Set([
            'device_id'
          ])]
        ])]
  ]),
    HOST_SCOPED: new Map([
    ['x.com', new Set([
        's', 'a'
      ])],
    ['twitter.com', new Set([
        's', 'a'
      ])]
  ])
  },

  REGEX: {
    PATH_BLOCK: [new RegExp("^/(\\w+/)?ads?/", "i"), new RegExp("/(ad|banner|tracker)\\.(js|gif|png)(\\?|$)", "i")],
    HEURISTIC: [new RegExp("[?&](ad|ads|campaign|tracker)_[a-z]+=", "i")],
    API_SIGNATURE_BYPASS: [new RegExp("/(api|graphql|trpc|rest)/", "i"), new RegExp("\\.(json|xml)$", "i")],
  },

  EXCEPTIONS: {
    EXACT_URLS: new Set([
    'https://opencode.ai/console/assets/track-BVkSEMDE.js', 'https://redeem.openpoint.com.tw/SETOPAPI/api/service/banner/1.405/FrontendAPP/GetHomePageOptimize', 'https://events.tk3c.com/events_net/maintain/index.html'
  ]),
    SUFFIXES: new Set([
    '.css', '.js', '.jpg', '.jpeg', '.gif', '.png',
    '.ico', '.svg', '.webp', '.woff', '.woff2', '.ttf',
    '.eot', '.mp4', '.mp3', '.mov', '.m4a', '.json',
    '.xml', '.yaml', '.yml', '.toml', '.ini', '.pdf',
    '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
    '.zip', '.rar'
  ]),
    PREFIXES: new Set([
    '/favicon', '/assets/', '/static/', '/images/', '/img/', '/js/',
    '/css/'
  ]),
    SUBSTRINGS: new Set([
    'cdn-cgi'
  ]),
    SEGMENTS: new Set([
    'assets', 'static', 'images', 'img', 'css', 'js'
  ]),
    PATH_EXEMPTIONS: new Map([
    ['EXACT:cht.tw', new Set([
        'RE:^/x/(?![.]+/?$)[A-Za-z0-9._~-]+/?$'
      ])],
    ['external-content.duckduckgo.com', new Set([
        'RE:^/iu/$'
      ])],
    ['grok.com', new Set([
        'RE:^/_data/v1/events$'
      ])],
    ['api2.cursor.sh', new Set([
        'RE:^/aiserver\\.v1\\.backgroundcomposerservice/registerpushnotificationtoken/?$'
      ])],
    ['eapisgp1.pcloud.com', new Set([
        'RE:^/eventslast/?$'
      ])],
    ['id.atlassian.com', new Set([
        'RE:^/login(?:/|$)'
      ])],
    ['www.patreon.com', new Set([
        'RE:^/api/launcher_feed/v1(?:/|$)', 'RE:^/api/tracking(?:/|$)'
      ])],
    ['storm.mg', new Set([
        '/_nuxt/track'
      ])],
    ['pxbox.es.pxmart.com.tw', new Set([
        '/_nuxt3/'
      ])],
    ['cart.momoshop.com.tw', new Set([
        '/api/shoppingcart/'
      ])],
    ['shopee.tw', new Set([
        '/api/v4/search/search_items', '/api/v4/pdp/get', 'RE:^/verify/traffic/?$'
      ])],
    ['uber.com', new Set([
        '/go/_events'
      ])],
    ['payments.uber.com', new Set([
        '/api/gettransactions', '/api/walletcyclingconfigget', '/_events', '/events'
      ])],
    ['cmapi.tw.coupang.com', new Set([
        '/vendor-items/', '/option-list', '/add-to-cart', '/v3/events/types/pushonoff/'
      ])],
    ['assets.coupangcdn.com', new Set([
        'RE:^/front/mycoupang-ssr/_next/static/chunks/'
      ])],
    ['coupangcdn.com', new Set([
        '/image/ccm/banner/', '/image/cmg/oms/banner/'
      ])],
    ['loyalty.tw.coupang.com', new Set([
        '/m/loyalty/withdraw-request/popup/benefit'
      ])],
    ['www.tw.coupang.com', new Set([
        'RE:^/qjlugqmc4vvat45mda/cb1ns0e5yu9r/c1pqdwe/t3g/lbxfbq2acag$'
      ])],
    ['m.media-amazon.com', new Set([
        '/images/g/01/amazonexports/events/'
      ])],
    ['www.google.com', new Set([
        'RE:^/url/?$', 'RE:^/search/?$', 'RE:^/s2/favicons(?:/|$)'
      ])],
    ['lh3.googleusercontent.com', new Set([
        '/a-/'
      ])],
    ['play.googleapis.com', new Set([
        '/log/batch'
      ])],
    ['threads.com', new Set([
        'RE:^/(?:@[^/]+/)?post/[^/]+(?:/|$)'
      ])],
    ['threads.net', new Set([
        'RE:^/(?:@[^/]+/)?post/[^/]+(?:/|$)'
      ])],
    ['citiesocial.com', new Set([
        '/collection/'
      ])],
    ['ghostery.com', new Set([
        '/adblocker/'
      ])],
    ['volccdn.com', new Set([
        '/data-static/log-sdk/'
      ])],
    ['chat2-api.qianwen.com', new Set([
        '/api/v1/session/delete/batch'
      ])],
    ['traffic-dist.map.naver.com', new Set([
        '/v3/events/'
      ])],
    ['events.mlh.com', new Set([
        'RE:^/events(?:/|$)'
      ])],
    ['mobile-api.g2a.com', new Set([
        '/api/v1/transactions/'
      ])],
    ['abs.twimg.com', new Set([
        'RE:^/responsive-web/client-web/ondemand\\.inlineplayeranalytics(?:[./?]|$)'
      ])],
    ['pbs.twimg.com', new Set([
        '/media/'
      ])],
    ['chatgpt.com', new Set([
        '/cdn/assets/', '/codex/cloud/sett', '/backend-api/o11y/v1/traces'
      ])],
    ['commandcode.ai', new Set([
        '/assets/'
      ])],
    ['www.youtube.com', new Set([
        '/redirect', 'RE:^/s/_/ytmainappweb(?:/|$)'
      ])],
    ['api.production.hushed.com', new Set([
        '/v1/maelstrom/events'
      ])],
    ['x.com', new Set([
        'RE:^/i/api/graphql/', '/account/authenticate_web_view', 'RE:^/i/api/1\\.1/strato/.*pushnotifications/clients/permissionsstate$', 'RE:^/i/api/1\\.1/live_video_stream/status/[^/?]+$'
      ])],
    ['cursor.com', new Set([
        'RE:^/agents-static/_next/static/immutable/chunks/'
      ])],
    ['EXACT:pal-central.app.iherb.com', new Set([
        'RE:^/api/[^/]+/orders/[^/]+/tracking$'
      ])],
    ['EXACT:catalog.app.iherb.com', new Set([
        'RE:^/api/events$'
      ])],
    ['EXACT:mozilla.cloudflare-dns.com', new Set([
        'RE:^/dns-query$'
      ])]
  ]),
    PRIORITY_PATH_EXEMPTIONS: new Map([
    ['dem.shopee.com', new Set([
        'RE:^/dem/janus/v1/app-auth/login/?$'
      ])]
  ])
  }
};

const PRECOMPILED_SCANNERS = {
  HIGH_CONFIDENCE: /(\/ad\/|\/ads\/|\/adv\/|\/advert\/|\/banner\/|\/pixel\/|\/tracker\/|\/interstitial\/|\/midroll\/|\/popads\/|\/preroll\/|\/postroll\/)/i,
  PATH_BLOCK: /(china-caa|\/advertising\/|\/affiliate\/|\/videoads\/|\/popup\/|\/promoted\/|\/sponsor\/|\/vclick\/|\/ads-self-serve\/|\/httpdns\/|\/d\?dn=|\/resolve\?host=|\/query\?host=|__httpdns__|dns-query|112wan|2mdn|51y5|51yes|789htbet|96110|acs86|ad-choices|ad-logics|adash|adashx|adcash|adcome|addsticky|addthis|adform|adhacker|adinfuse|adjust|admarvel|admaster|admation|admdfs|admicro|admob|adnewnc|adpush|adpushup|adroll|adsage|adsame|adsense|adsensor|adserver|adservice|adsh|adskeeper|adsmind|adsmogo|adsnew|adsrvmedia|adsrvr|adsserving|adsterra|adsupply|adsupport|adswizz|adsystem|adtilt|adtima|adtrack|advert|advertise|advertisement|advertiser|adview|ad-video|advideo|adware|adwhirl|adwords|adzcore|affiliate|alexametrics|allyes|amplitude|analysys|analytics|aottertrek|appadhoc|appads|appboy|appier|applovin|appsflyer|apptimize|apsalar|baichuan|bango|bangobango|bidvertiser|bingads|bkrtx|bluekai|breaktime|bugsense|burstly|cedexis|chartboost|circulate|click-fraud|clkservice|cnzz|cognitivlabs|collect|crazyegg|crittercism|cross-device|dealerfire|dfp|dienst|djns|dlads|dnserror|domob|doubleclick|doublemax|dsp|duapps|duomeng|dwtrack|egoid|emarbox|en25|eyeota|fenxi|fingerprinting|flurry|fwmrm|getadvltem|getexceptional|googleads|googlesyndication|greenplasticdua|growingio|guanggao|guomob|guoshipartners|heapanalytics|hotjar|hsappstatic|hubspot|igstatic|inmobi|innity|instabug|intercom|izooto|jpush|juicer|jumptap|kissmetrics|lianmeng|litix|localytics|logly|mailmunch|malvertising|matomo|medialytics|meetrics|mgid|mifengv|mixpanel|mobaders|mobclix|mobileapptracking|\/monitoring\/|mvfglobal|networkbench|newrelic|omgmta|omniture|onead|openinstall|openx|optimizely|outstream|partnerad|pingfore|piwik|pixanalytics|playtomic|polyad|popin|popin2mdn|programmatic|pushnotification|quantserve|quantumgraph|queryly|rayjump|retargeting|ronghub|scorecardresearch|scupio|securepubads|sensor|sentry|shence|shenyun|shoplytics|shujupie|smartadserver|smartbanner|snowplow|socdm|sponsors|spy|spyware|statcounter|stathat|sticky-ad|storageug|straas|studybreakmedia|stunninglover|supersonicads|syndication|taboola|tagtoo|talkingdata|tanx|tapjoy|tapjoyads|tenmax|tapfiliate|tingyun|tiqcdn|tlcafftrax|toateeli|tongji|\/trace\/|tracker|trackersimulator|trafficjunky|trafficmanager|tubemogul|uedas|umeng|umtrack|unidesk|usermaven|usertesting|vast|venraas|vilynx|vpaid|vpon|vungle|whalecloud|wistia|wlmonitor|woopra|xxshuyuan|yandex|zaoo|zarget|zgdfz6h7po|zgty365|zhengjian|zhengwunet|zhuichaguoji|zjtoolbar|zzhyyj|\/ad-choices|\/ad-click|\/ad-code|ad-conversion|\/ad-engagement|ad-engagement|\/ad-event|\/ad-events|\/ad-exchange|ad-impression|\/ad-impression|\/ad-inventory|\/ad-loader|\/ad-logic|\/ad-manager|\/ad-metrics|\/ad-network|\/ad-placement|\/ad-platform|\/ad-request|\/ad-response|\/ad-script|\/ad-server|\/ad-slot|\/ad-specs|\/ad-system|\/ad-tag|\/ad-tech|ad-telemetry|\/ad-telemetry|\/ad-unit|ad-verification|\/ad-verification|\/ad-view|ad-viewability|\/ad-viewability|\/ad-wrapper|\/adframe\/|\/adrequest\/|\/adretrieve\/|\/adserve\/|\/adserving\/|\/fetch_ads\/|\/getad\/|\/getads\/|ad-break|ad_event|ad_logic|ad_pixel|ad-call|adsbygoogle|amp-ad|amp-analytics|amp-auto-ads|amp-sticky-ad|amp4ads|apstag|google_ad|pagead|pwt\.js|\/analytic\/|\/analytics\/|\/api\/v2\/rum|\/audit\/|\/beacon\/|\/collect\?|\/collector\/|g\/collect|\/insight\/|\/intelligence\/|\/measurement|mp\/collect|\/report\/|\/reporting\/|\/reports\/|\/unstable\/produce_batch|\/v1\/produce|\/bugsnag\/|\/crash\/|debug\/mp\/collect|\/error\/|\/envelope|\/exception\/|\/stacktrace\/|performance-tracking|real-user-monitoring|web-vitals|audience|attribution|behavioral-targeting|cohort|cohort-analysis|data-collection|data-sync|fingerprint|session-replay|third-party-cookie|user-analytics|user-behavior|user-cohort|user-segment|comscore|fbevents|fbq|google-analytics|osano|sailthru|utag\.js|\/apmapi\/|canvas-fingerprint|canvas-fp|\/canvas-fp\/|webgl-fingerprint|webgl-fp|\/webgl-fp\/|audio-fingerprint|audio-fp|font-fingerprint|font-detect-fp)/i,
  CRITICAL_PATH: /(\/accounts\/CheckConnection|\/0\.gif|\/1\.gif|\/pixel\.gif|\/beacon\.gif|\/ping\.gif|\/track\.gif|\/dot\.gif|\/clear\.gif|\/empty\.gif|\/shim\.gif|\/spacer\.gif|\/imp\.gif|\/impression\.gif|\/view\.gif|\/sync\.gif|\/sync\.php|\/match\.gif|\/match\.php|\/utm\.gif|\/event\.gif|\/bk|\/bk\.gif|\/collect|\/events|\/track|\/beacon|\/pixel|\/v1\/collect|\/v1\/events|\/v1\/track|\/v1\/report|\/v1\/logs|\/api\/v1\/logs|\/appbase_report_log|\/stat_log|\/trackcode\/|\/v2\/collect|\/v2\/events|\/v2\/track|\/tp2|\/api\/v1\/collect|\/api\/v1\/events|\/api\/v1\/track|\/api\/v1\/telemetry|\/v1\/event|\/api\/stats\/ads|\/api\/stats\/atr|\/api\/stats\/qoe|\/api\/stats\/playback|\/pagead\/gen_204|\/pagead\/paralleladview|\/tiktok\/pixel\/events|\/linkedin\/insight\/track|\/api\/fingerprint|\/v1\/fingerprint|\/cdn\/fp\/|\/api\/collect|\/api\/track|\/tr\/|\/api\/v1\/event|\/rest\/n\/log|\/action-log|\/ramen\/v1\/events|\/_events|\/report\/v1\/log|\/app\/mobilelog|\/api\/web\/ad\/|\/cdn\/fingerprint\/|\/api\/device-id|\/api\/visitor-id|\/ads\/ga-audiences|\/doubleclick\/|\/google-analytics\/|\/googleadservices\/|\/googlesyndication\/|\/googletagmanager\/|\/tiktok\/track\/|\/__utm\.gif|\/j\/collect|\/r\/collect|\/api\/batch|\/api\/events|\/api\/v2\/event|\/api\/v2\/events|\/collect\?|\/data\/collect|\/events\/track|\/ingest\/|\/ingest\/otel|\/intake|\/p\.gif|\/rec\/bundle|\/t\.gif|\/track\/|\/v1\/pixel|\/v3\/track|\/2\/client\/addlog_batch|\/plugins\/easy-social-share-buttons\/|\/event_report|\/log\/aplus|\/v\.gif|\/ad-sw\.js|\/ads-sw\.js|\/ad-call|\/adx\/|\/adsales\/|\/adserver\/|\/adsync\/|\/adtech\/|\/abtesting\/|\/b\/ss|\/feature-flag\/|\/i\/adsct|\/track\/m|\/track\/pc|\/user-profile\/|cacafly\/track|\/api\/v1\/t|\/sa\.gif|\/api\/v2\/rum|\/batch_resolve|\/acookie\/|\/cookie-sync\/|\/pixel\.webp|\/beacon\.webp|\/track\.webp|\/0\.webp|\/1\.webp|\/pixel\.svg|\/beacon\.svg|\/track\.svg|\/pixel\.avif|\/beacon\.avif|\/pixel\.ico|\/beacon\.ico|\/prebid|\/sentry\.|sentry-|\/analytics\.|ga-init\.|gtag\.|gtm\.|ytag\.|connect\.js|\/fbevents\.|\/fbq\.|\/pixel\.|tiktok-pixel\.|ttclid\.|insight\.min\.|\/amplitude\.|\/braze\.|\/chartbeat\.|\/clarity\.|\/comscore\.|\/crazyegg\.|\/customerio\.|\/fullstory\.|\/heap\.|\/hotjar\.|\/inspectlet\.|\/iterable\.|\/logrocket\.|\/matomo\.|\/mixpanel\.|\/mouseflow\.|\/optimizely\.|\/piwik\.|\/posthog\.|\/quant\.|\/quantcast\.|\/segment\.|\/statsig\.|\/vwo\.|\/ad-manager\.|\/ad-player\.|\/ad-sdk\.|\/adloader\.|\/adroll\.|\/adsense\.|\/advideo\.|\/apstag\.|\/criteo-loader\.|\/criteo\.|\/doubleclick\.|\/mgid\.|\/outbrain\.|\/pubmatic\.|\/revcontent\.|\/taboola\.|ad-full-page\.|api_event_tracking|itriweblog\.|adobedtm\.|dax\.js|utag\.|visitorapi\.|newrelic\.|nr-loader\.|perf\.js|essb-core\.|\/intercom\.|\/pangle\.|\/tagtoo\.|tiktok-analytics\.|aplus\.|aplus_wap\.|\/ec\.js|\/gdt\.|\/hm\.js|\/u\.js|\/um\.js|\/bat\.js|beacon\.min\.|plausible\.outbound|abtasty\.|ad-core\.|ad-lib\.|adroll_pro\.|ads-beacon\.|autotrack\.|beacon\.|capture\.|\/cf\.js|cmp\.js|collect\.js|link-click-tracker\.|main-ad\.|scevent\.min\.|showcoverad\.|sp\.js|tracker\.js|tracking-api\.|tracking\.js|user-id\.|user-timing\.|wcslog\.|jslog\.min\.|device-uuid\.|\/plugins\/advanced-ads|\/plugins\/adrotate|gad_script\.|\/atrk\.|\/ai\.0\.|\/_vercel\/insights\/|\/_vercel\/speed-insights\/|\/wp-content\/plugins\/[^\/]+\/.*(?:ads|ad-inserter|advanced-ads|ipa|quads)\.js(?:\?|$)|\/pagead\/js\/adsbygoogle\.js(?:\?|$)|\/ads\.js(?:\?|$)|\/adrotate\.js(?:\?|$))/i
};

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

if (typeof $request !== 'undefined') {
  $done(processRequest($request) || {});
} else {
  if (typeof $done !== 'undefined') {
    if (shouldRunBenchmark()) $done(runBenchmarkSuite());
    else $done({ title: 'URL Ultimate Filter', content: `V${SCRIPT_VERSION} Active\n${stats.toString()}` });
  }
}

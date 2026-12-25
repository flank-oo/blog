#!/usr/bin/env python3
"""
submit-indexnow.py - 把博客 URL 主动推送到 IndexNow 参与的所有搜索引擎。

IndexNow 是开放协议：一次提交会被所有参与引擎（Bing、Yandex、Seznam、
Naver、Yep 等）共享。Google 与百度不参与，分别靠 sitemap 和站长平台 API。

用法：
  python scripts/submit-indexnow.py                     # 全量：从 public/sitemap.xml 取所有 URL
  python scripts/submit-indexnow.py --url <URL>         # 单条：新文章发布后推送
  python scripts/submit-indexnow.py --urls list.txt     # 批量：从文本文件逐行读取
  python scripts/submit-indexnow.py --check-key         # 只检查 key 文件是否线上可访问
  python scripts/submit-indexnow.py --all-endpoints     # 额外推送到各引擎独立端点
  python scripts/submit-indexnow.py --dry-run           # 只打印，不真正提交
  python scripts/submit-indexnow.py --no-proxy          # 不走代理

默认走 http://127.0.0.1:10808 代理（国内直连海外 API 不稳定）。
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# IndexNow key 是公开值：协议靠"你能在自己域名上放出它"证明所有权，不是机密。
KEY = "a8ee09c812bf3e897a6075a534d35c20"
HOST = "flank-oo.github.io"
KEY_LOCATION = f"https://flank-oo.github.io/blog/{KEY}.txt"
SITEMAP = "https://flank-oo.github.io/blog/sitemap.xml"
PROXY = "http://127.0.0.1:10808"
LOCAL_SITEMAP = os.path.join("public", "sitemap.xml")

# 全球端点：一次提交会被所有参与引擎共享，这是默认且最有效的方式。
GLOBAL_ENDPOINT = "https://api.indexnow.org/indexnow"
# 各引擎独立端点：协议要求共享，但直连可确保覆盖并便于各自后台核对。
ENGINE_ENDPOINTS = [
    "https://www.bing.com/indexnow",
    "https://yandex.com/indexnow",
    "https://search.seznam.cz/indexnow",
    "https://searchadvisor.naver.com/indexnow",
    "https://indexnow.yep.com/indexnow",
    "https://web-static.archive.org/indexnow",
    "https://indexnow.amazonbot.amazon/indexnow",
]


def make_opener(use_proxy=True):
    if use_proxy:
        handler = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    else:
        handler = urllib.request.ProxyHandler({})
    return urllib.request.build_opener(handler)


def check_key(opener):
    """确认 key 文件线上可访问，返回 (ok, 内容)。"""
    try:
        resp = opener.open(KEY_LOCATION, timeout=30)
        body = resp.read().decode("utf-8", "replace").strip()
        ok = resp.status == 200 and KEY in body
        return ok, body
    except Exception as e:
        return False, str(e)


def urls_from_sitemap(opener, path=LOCAL_SITEMAP):
    """从 sitemap 提取 URL：本地优先，不存在则读线上（适配 GitHub Actions）。"""
    try:
        if os.path.isfile(path):
            text = open(path, encoding="utf-8").read()
        else:
            resp = opener.open(SITEMAP, timeout=60)
            text = resp.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"[错误] 无法读取 sitemap: {e}", file=sys.stderr)
        sys.exit(1)
    urls = re.findall(r"<loc>([^<]+)</loc>", text)
    return [u.strip() for u in urls if u.strip()]


def urls_from_file(path):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def submit(endpoint, urls, opener):
    """向单个端点 POST 一批 URL，返回 HTTP 状态码。"""
    payload = {
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        resp = opener.open(req, timeout=60)
        return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return -1, str(e)


def main():
    ap = argparse.ArgumentParser(description="向 IndexNow 提交博客 URL")
    ap.add_argument("--url", action="append", default=[], help="单条 URL，可重复指定")
    ap.add_argument("--urls", help="URL 列表文件，每行一条")
    ap.add_argument("--check-key", action="store_true", help="只检查 key 文件")
    ap.add_argument("--all-endpoints", action="store_true", help="同时推送到各引擎独立端点")
    ap.add_argument("--dry-run", action="store_true", help="只打印不提交")
    ap.add_argument("--no-proxy", action="store_true", help="不走代理")
    ap.add_argument("--wait-key", type=int, default=0, help="key 未生效时等待秒数，0 表示不等待")
    args = ap.parse_args()

    opener = make_opener(not args.no_proxy)

    # key 校验：线上不可访问会导致 403，必须先确认。部署后可能有延迟，支持等待重试。
    ok, detail = check_key(opener)
    if not ok and args.wait_key > 0:
        waited = 0
        while waited < args.wait_key:
            time.sleep(10)
            waited += 10
            ok, detail = check_key(opener)
            if ok:
                break
    print(f"[key] {KEY_LOCATION} -> {'可访问' if ok else '不可访问'} ({detail[:60]})")
    if not ok:
        print("[错误] key 文件不可访问或内容不匹配，请先部署并等待 Pages 生效。", file=sys.stderr)
        sys.exit(1)
    if args.check_key:
        return

    # 收集 URL
    if args.url:
        urls = args.url
    elif args.urls:
        urls = urls_from_file(args.urls)
    else:
        urls = urls_from_sitemap(opener)

    # 只保留本站 host 下的 URL，避免 422
    urls = [u for u in urls if HOST in urllib.parse.urlparse(u).netloc]
    urls = list(dict.fromkeys(urls))  # 去重且保序
    print(f"[urls] 共 {len(urls)} 条待提交")
    if len(urls) > 10000:
        print("[错误] 单次最多 10000 条，请拆分。", file=sys.stderr)
        sys.exit(1)

    if args.dry_run:
        for u in urls:
            print("  ", u)
        return

    endpoints = [GLOBAL_ENDPOINT]
    if args.all_endpoints:
        endpoints += ENGINE_ENDPOINTS

    total_ok = 0
    for ep in endpoints:
        code, body = submit(ep, urls, opener)
        good = code in (200, 202)
        total_ok += 1 if good else 0
        print(f"[提交] {ep} -> HTTP {code} {'' if good else body[:120]}")
        if ep != endpoints[-1]:
            time.sleep(1)  # 轻微限速，避免 429

    print(f"[完成] {total_ok}/{len(endpoints)} 个端点接受成功（200/202，仅代表已收到，不代表已收录）。")
    if total_ok == 0:
        sys.exit(2)


if __name__ == "__main__":
    main()

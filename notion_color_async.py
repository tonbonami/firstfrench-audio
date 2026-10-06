#!/usr/bin/env python3
"""
notion_color_async.py — 비동기 동시 처리로 더 빠르게.
ThreadPoolExecutor로 5개 동시 PATCH (rate limit 안전).
"""
import os, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

env_path = Path(__file__).parent / ".env"
for line in env_path.read_text().splitlines():
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'").strip('"'))

NOTION_KEY = os.environ["NOTION_API_KEY"]
HEADERS = {
    "Authorization": f"Bearer {NOTION_KEY}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}
NOTION_BASE = "https://api.notion.com/v1"

RT_TYPES = {"paragraph", "heading_1", "heading_2", "heading_3",
            "bulleted_list_item", "numbered_list_item", "to_do",
            "toggle", "callout", "quote"}


def get_children(block_id):
    blocks, cursor = [], None
    while True:
        params = {"page_size": 100}
        if cursor:
            params["start_cursor"] = cursor
        r = requests.get(f"{NOTION_BASE}/blocks/{block_id}/children",
                         headers=HEADERS, params=params)
        r.raise_for_status()
        data = r.json()
        blocks.extend(data["results"])
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return blocks


def collect_targets(block_id, targets, depth=0):
    """재귀로 모든 block 수집 (color 변경이 필요한 것만)"""
    children = get_children(block_id)
    for b in children:
        bid = b["id"]
        btype = b.get("type", "")
        if btype in RT_TYPES:
            rt = b.get(btype, {}).get("rich_text", [])
            need = False
            for el in rt:
                ann = el.get("annotations") or {}
                if ann.get("bold") and ann.get("color") != "blue":
                    need = True
                    break
            if need:
                # 변경된 rich_text 만들기
                new_rt = []
                for el in rt:
                    ann = el.get("annotations") or {}
                    if ann.get("bold") and ann.get("color") != "blue":
                        el = {**el, "annotations": {**ann, "color": "blue"}}
                    new_rt.append(el)
                targets.append((bid, btype, new_rt))
        if b.get("has_children"):
            collect_targets(bid, targets, depth + 1)


def patch_one(target):
    bid, btype, rt = target
    body = {btype: {"rich_text": rt}}
    try:
        r = requests.patch(f"{NOTION_BASE}/blocks/{bid}",
                           headers=HEADERS, json=body, timeout=10)
        return r.status_code == 200, bid
    except Exception as e:
        return False, bid


def process(page_or_block_id, label=""):
    page_or_block_id = page_or_block_id.replace("-", "")
    print(f"\n📄 {label or page_or_block_id[:8]}…")
    targets = []
    collect_targets(page_or_block_id, targets)
    print(f"   {len(targets)}개 block 변경 필요")

    if not targets:
        return 0, 0

    ok = 0
    with ThreadPoolExecutor(max_workers=5) as ex:
        for done, _ in ex.map(patch_one, targets):
            if done:
                ok += 1
    print(f"   ✅ {ok}/{len(targets)} 업데이트")
    return ok, len(targets)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python notion_color_async.py BLOCK_ID [BLOCK_ID...]")
        sys.exit(1)
    total_ok = total_n = 0
    for bid in sys.argv[1:]:
        ok, n = process(bid)
        total_ok += ok
        total_n += n
    print(f"\n✨ 완료 — {total_ok}/{total_n} blocks")

#!/usr/bin/env python3
"""
notion_color_bold_blue.py

Notion 페이지(들)에서 bold(굵은체)로 표시된 모든 텍스트의 색상을 'blue'로 변경.
Notion 마크다운으로는 inline 색상이 표현 안 되므로,
rich_text annotation을 직접 PATCH로 변경.

Usage:
    python notion_color_bold_blue.py PAGE_ID [PAGE_ID...]
    python notion_color_bold_blue.py 353b1658e7ec8193ad49fb743408560b
"""

import os, sys, time
from pathlib import Path
import requests

# .env 직접 파싱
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

# rich_text를 가진 block type
RT_TYPES = [
    "paragraph", "heading_1", "heading_2", "heading_3",
    "bulleted_list_item", "numbered_list_item", "to_do",
    "toggle", "callout", "quote",
]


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


def update_block(block_id, btype, rich_text):
    body = {btype: {"rich_text": rich_text}}
    r = requests.patch(f"{NOTION_BASE}/blocks/{block_id}",
                       headers=HEADERS, json=body)
    if r.status_code != 200:
        print(f"   ⚠ {r.status_code}: {block_id[:8]}", file=sys.stderr)
        return False
    return True


def colorize_bold_blue(rich_text):
    """bold=true인 요소를 color='blue'로. 변경된 게 있으면 True"""
    changed = False
    for rt in rich_text:
        ann = rt.get("annotations") or {}
        if ann.get("bold") and ann.get("color") != "blue":
            # 새 dict로 명시 (mutation 방지)
            rt["annotations"] = {**ann, "color": "blue"}
            changed = True
    return changed


def process_block(block, depth=0):
    bid = block["id"]
    btype = block.get("type", "")
    stats = {"checked": 0, "updated": 0}

    if btype in RT_TYPES:
        block_data = block.get(btype, {}) or {}
        rt = block_data.get("rich_text", [])
        if rt:
            stats["checked"] = 1
            if colorize_bold_blue(rt):
                if update_block(bid, btype, rt):
                    stats["updated"] = 1

    if block.get("has_children"):
        for child in get_children(bid):
            cs = process_block(child, depth + 1)
            stats["checked"] += cs["checked"]
            stats["updated"] += cs["updated"]
            time.sleep(0.02)  # rate limit

    return stats


def process_page(page_id):
    page_id = page_id.replace("-", "")
    print(f"\n📄 페이지: {page_id[:8]}…")
    top = get_children(page_id)
    total = {"checked": 0, "updated": 0}
    for b in top:
        s = process_block(b)
        total["checked"] += s["checked"]
        total["updated"] += s["updated"]
        time.sleep(0.02)
    print(f"   확인 {total['checked']} blocks / 업데이트 {total['updated']} blocks")
    return total


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python notion_color_bold_blue.py PAGE_ID [PAGE_ID...]")
        sys.exit(1)
    grand = {"checked": 0, "updated": 0}
    for pid in sys.argv[1:]:
        s = process_page(pid)
        grand["checked"] += s["checked"]
        grand["updated"] += s["updated"]
    print(f"\n✨ 전체 완료 — {grand['updated']}/{grand['checked']} blocks 파란색 적용")

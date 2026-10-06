#!/usr/bin/env python3
"""
embed_and_clean.py — 페이지 단위로 audio 임베드 + 'Audio à venir' 플레이스홀더 삭제

Usage:
    python embed_and_clean.py PREFIX1 PREFIX2 ...
    예: python embed_and_clean.py lisons_ch02_1 lisons_ch02_2 lisons_ch03

prefix로 시작하는 모든 stem을 page_map.json에서 찾아 처리.
페이지마다: blocks 한 번 fetch → 모든 audio 삽입 → 재fetch → placeholder 삭제.
"""

import os, sys, json, subprocess, requests
from pathlib import Path

# .env 로드
env_path = Path(__file__).parent / ".env"
for line in env_path.read_text().splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    if "=" in line:
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip("'").strip('"'))

NOTION_KEY = os.environ["NOTION_API_KEY"]
GITHUB_REPO = os.environ.get("GITHUB_REPO", "tonbonami/firstfrench-audio")

GIT_HASH = subprocess.run(["git", "rev-parse", "HEAD"],
                          cwd=Path(__file__).parent,
                          capture_output=True, text=True).stdout.strip()[:7]
CDN_BASE = f"https://cdn.jsdelivr.net/gh/{GITHUB_REPO}@{GIT_HASH}/audio"

HEADERS = {
    "Authorization": f"Bearer {NOTION_KEY}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

PLACEHOLDER = "Audio à venir"


def get_all_blocks(page_id):
    blocks, cursor = [], None
    while True:
        params = {"page_size": 100}
        if cursor:
            params["start_cursor"] = cursor
        r = requests.get(f"https://api.notion.com/v1/blocks/{page_id}/children",
                         headers=HEADERS, params=params)
        r.raise_for_status()
        data = r.json()
        blocks.extend(data["results"])
        if not data.get("has_more"):
            break
        cursor = data.get("next_cursor")
    return blocks


def insert_audio_after(page_id, anchor_id, url):
    body = {
        "children": [{"type": "audio", "audio": {"type": "external", "external": {"url": url}}}],
        "after": anchor_id,
    }
    r = requests.patch(f"https://api.notion.com/v1/blocks/{page_id}/children",
                       headers=HEADERS, json=body)
    r.raise_for_status()


def delete_block(block_id):
    r = requests.delete(f"https://api.notion.com/v1/blocks/{block_id}", headers=HEADERS)
    if r.status_code != 200:
        print(f"   ⚠ delete fail {r.status_code}: {block_id[:8]}")


def find_anchor_idx(blocks, anchor_text):
    """heading 블록 중 anchor 포함하는 첫 블록의 (id, idx)"""
    al = anchor_text.lower()
    for i, b in enumerate(blocks):
        btype = b.get("type", "")
        if btype not in ("heading_1", "heading_2", "heading_3"):
            continue
        rich = b.get(btype, {}).get("rich_text", [])
        text = "".join(rt.get("plain_text", "") for rt in rich).lower()
        if al in text:
            return b["id"], i
    return None, None


def process_page(page_id, stems_anchors):
    blocks = get_all_blocks(page_id)
    embed = skip = fail = 0

    # 씬 번호 순으로 정렬
    stems_anchors.sort(key=lambda x: int(x[0].rsplit("_sc", 1)[-1]))

    for stem, anchor in stems_anchors:
        anchor_id, idx = find_anchor_idx(blocks, anchor)
        if not anchor_id:
            print(f"   ⚠ anchor 못 찾음: {stem} ({anchor})")
            fail += 1
            continue

        url = f"{CDN_BASE}/{stem}.mp3"

        # 이미 같은 URL의 audio가 다음 블록이면 skip
        if idx + 1 < len(blocks):
            nxt = blocks[idx + 1]
            if nxt.get("type") == "audio":
                ext = nxt.get("audio", {}).get("external", {})
                if ext.get("url") == url:
                    skip += 1
                    continue
                # 다른 commit hash의 audio면 삭제
                delete_block(nxt["id"])

        insert_audio_after(page_id, anchor_id, url)
        embed += 1

    # placeholder 삭제 (재fetch)
    blocks = get_all_blocks(page_id)
    delete = 0
    for b in blocks:
        btype = b.get("type", "")
        rich = b.get(btype, {}).get("rich_text", [])
        text = "".join(rt.get("plain_text", "") for rt in rich)
        if PLACEHOLDER in text:
            delete_block(b["id"])
            delete += 1

    return embed, skip, fail, delete


def main():
    if len(sys.argv) < 2:
        print("Usage: python embed_and_clean.py PREFIX1 [PREFIX2 ...]")
        sys.exit(1)

    prefixes = sys.argv[1:]
    pm = json.loads((Path(__file__).parent / "page_map.json").read_text(encoding="utf-8"))

    matched = {}
    for stem, info in pm.items():
        for prefix in prefixes:
            if stem.startswith(prefix + "_sc") or stem == prefix:
                matched[stem] = info
                break

    if not matched:
        print(f"⚠ 매칭 stem 없음: {prefixes}")
        sys.exit(1)

    by_page = {}
    for stem, info in matched.items():
        by_page.setdefault(info["page_id"], []).append((stem, info["anchor"]))

    print(f"🔖 Commit: {GIT_HASH}")
    print(f"📚 Total: {len(matched)} stems / {len(by_page)} pages")
    print()

    tot = {"e": 0, "s": 0, "f": 0, "d": 0}
    for page_id, sa in by_page.items():
        e, s, f, d = process_page(page_id, sa)
        print(f"📄 {page_id[:8]}: 임베드 {e}, 스킵 {s}, 실패 {f}, 삭제 {d}")
        tot["e"] += e; tot["s"] += s; tot["f"] += f; tot["d"] += d

    print()
    print(f"✨ 완료 — 임베드 {tot['e']}, 스킵 {tot['s']}, 실패 {tot['f']}, placeholder 삭제 {tot['d']}")


if __name__ == "__main__":
    main()

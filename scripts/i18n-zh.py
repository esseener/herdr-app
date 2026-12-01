#!/usr/bin/env python3
"""viiv 界面汉化：把 defaults/mods 里的英文字面量换成中文。

直接改仓库里的 defaults/mods（构建时 embed 进二进制），所以汉化是永久的，
不会被官方更新冲掉 —— 这正是 fork 的目的。

用法:
    python scripts/i18n-zh.py            # 应用汉化
    python scripts/i18n-zh.py --check    # 只统计不写
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODS = ROOT / "defaults" / "mods"
DICT = pathlib.Path(__file__).resolve().parent / "zh.json"

# 模板字符串 / 复数拼接，字典的"整串替换"够不着，逐条钉（整段替换，别拆表达式）
SPECIALS = [
    ("workspace-status", "main.js", "`${key}  commands`", "`${key}  命令`"),
    ("workspace-status", "main.js", '"commands"', '"命令"'),
    ("workspace-status", "main.js",
     '`${list.length} ${list.length === 1 ? "agent" : "agents"}`',
     '`${list.length} 个 agent`'),
    ("workspace-status", "main.js",
     '`· ${needs} ${needs === 1 ? "needs" : "need"} you`',
     '`· ${needs} 个需要你`'),
    ("new-menu", "main.js", '"Open worktree\\u2026"', '"打开工作树…"'),
    ("worktree", "main.js",
     '"\\u2191\\u2193 choose \\u00b7 \\u21b5 open \\u00b7 esc close"',
     '"↑↓ 选择 · ↵ 打开 · esc 关闭"'),
]


def patch_text(txt, pairs):
    hits = []
    for en, zh in pairs:
        for q in ('"', "'"):
            old = f"{q}{en}{q}"
            new = f"{q}{zh}{q}"
            if old in txt:
                hits.append(en)
                txt = txt.replace(old, new)
    return txt, hits


def main():
    check_only = "--check" in sys.argv
    pairs = sorted(json.loads(DICT.read_text(encoding="utf-8")).items(), key=lambda kv: -len(kv[0]))
    total_hits, total_files = 0, 0
    per_mod = {}

    for d in sorted(MODS.iterdir()):
        if not d.is_dir():
            continue
        mod = d.name
        for f in sorted(d.rglob("*.js")):
            if f.name.endswith(".d.ts"):
                continue
            src = f.read_text(encoding="utf-8")
            out, hits = patch_text(src, pairs)
            for smod, sfile, sold, snew in SPECIALS:
                if smod == mod and f.name == sfile and sold in out:
                    out = out.replace(sold, snew)
                    hits.append(sold)
            if hits and out != src:
                if not check_only:
                    f.write_text(out, encoding="utf-8")
                total_hits += len(hits)
                total_files += 1
                per_mod[mod] = per_mod.get(mod, 0) + len(hits)

        # mod.json 的 title（面板/弹层标题）
        mj = d / "mod.json"
        if mj.is_file():
            data = json.loads(mj.read_text(encoding="utf-8"))
            zh_map = dict(pairs)
            if data.get("title") in zh_map:
                if not check_only:
                    data["title"] = zh_map[data["title"]]
                    mj.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                per_mod[mod] = per_mod.get(mod, 0) + 1
                total_hits += 1

    verb = "可替换" if check_only else "已替换"
    print(f"{verb} {total_hits} 处，涉及 {total_files} 个 js 文件")
    for k, v in sorted(per_mod.items(), key=lambda kv: -kv[1]):
        print(f"  {k:20s} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

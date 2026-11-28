#!/usr/bin/env python3
"""Salin events.json dan posts.json dari gowithdme.com ke data/ (cadangan jika situs induk tidak terjangkau)."""
import urllib.request, json, pathlib
BASE = "https://gowithdme.com/data/"
out = pathlib.Path(__file__).resolve().parent.parent / "data"
for name, url in (("events.json", BASE + "events.json"), ("posts.json", BASE + "posts.json"), ("blog-index.json", "https://blog.gowithdme.com/index.json")):
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    (out / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(name, len(data))

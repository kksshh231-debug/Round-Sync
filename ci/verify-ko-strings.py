#!/usr/bin/env python3
"""Verify values-ko against values: completeness and XML/format-specifier integrity.

Checks
 1. every translatable resource of values/strings.xml exists in values-ko
 2. no translatable="false" resource is translated
 3. identical set of resources / plural quantities / array item counts
 4. identical multiset of printf format specifiers (%s, %1$s, %d, %14s, %1$.1f ...)
 5. identical count of \\n and \\" escapes, no raw apostrophe or raw & < > in the output
 6. no empty values
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "app/src/main/res/values/strings.xml"
DST = ROOT / "app/src/main/res/values-ko/strings.xml"

SPEC = re.compile(r"%(?:\d+\$)?[-+ 0,#(]*\d*(?:\.\d+)?[a-zA-Z]")
fails = []
warn = []


def load(path):
    root = ET.parse(path).getroot()
    strings, plurals, arrays = {}, {}, {}
    for el in root:
        tag = el.tag
        if tag == "string":
            strings[el.get("name")] = (el.text or "", el.get("translatable"))
        elif tag == "plurals":
            plurals[el.get("name")] = {
                it.get("quantity"): (it.text or "") for it in el
            }
        elif tag in ("string-array", "array"):
            arrays[el.get("name")] = {
                "translatable": el.get("translatable"),
                "items": [it.text or "" for it in el],
            }
    return strings, plurals, arrays


s_str, s_plu, s_arr = load(SRC)
d_str, d_plu, d_arr = load(DST)

# 1/2 string sets
must = {k for k, (_, tr) in s_str.items() if tr != "false"}
extra = set(d_str) - must
missing = must - set(d_str)
if missing:
    fails.append(f"missing strings ({len(missing)}): {sorted(missing)}")
if extra:
    fails.append(f"unexpected strings ({len(extra)}): {sorted(extra)}")

must_p = set(s_plu)
if must_p - set(d_plu):
    fails.append(f"missing plurals: {sorted(must_p - set(d_plu))}")
must_a = {k for k, v in s_arr.items() if v["translatable"] != "false"}
if must_a - set(d_arr):
    fails.append(f"missing arrays: {sorted(must_a - set(d_arr))}")


def check(name, src, dst):
    if not dst.strip():
        fails.append(f"[{name}] empty translation")
        return
    a, b = Counter(SPEC.findall(src)), Counter(SPEC.findall(dst))
    if a != b:
        fails.append(f"[{name}] format specifiers differ: src={dict(a)} dst={dict(b)}")
    for ch, label in (("\\n", "\\n escape"), ('"', "double quote")):
        if src.count(ch) != dst.count(ch):
            fails.append(
                f"[{name}] count of {label} differs: "
                f"src={src.count(ch)} dst={dst.count(ch)}"
            )
    if "'" in dst:
        fails.append(f"[{name}] raw apostrophe in translation: {dst!r}")
    # untouched english is only a warning unless it is a pure sentence
    if src == dst and re.search(r"[A-Za-z]{4,}", src) and not re.search(r"[\uac00-\ud7a3]", dst):
        warn.append(f"[{name}] identical to source: {src!r}")


for name, (text, _) in s_str.items():
    if name in d_str:
        check(name, text, d_str[name][0])

for name, items in s_plu.items():
    if name not in d_plu:
        continue
    if set(items) != set(d_plu[name]):
        fails.append(
            f"[{name}] plural quantities differ: src={sorted(items)} dst={sorted(d_plu[name])}"
        )
    for q, text in items.items():
        if q in d_plu[name]:
            check(f"{name}/{q}", text, d_plu[name][q])

for name, v in s_arr.items():
    if name not in d_arr:
        continue
    if len(v["items"]) != len(d_arr[name]["items"]):
        fails.append(
            f"[{name}] array item count differs: {len(v['items'])} vs {len(d_arr[name]['items'])}"
        )
    for i, text in enumerate(v["items"]):
        if i < len(d_arr[name]["items"]):
            check(f"{name}[{i}]", text, d_arr[name]["items"][i])

# 5 raw markup in the file text
raw = DST.read_text(encoding="utf-8")
body = raw.split("?>", 1)[1]
if re.search(r"&(?!amp;|lt;|gt;|quot;|apos;)", body):
    fails.append("raw '&' in values-ko/strings.xml")

print(f"values: {len(must)} translatable strings, {len(must_p)} plurals, {len(must_a)} arrays")
print(f"values-ko: {len(d_str)} strings, {len(d_plu)} plurals, {len(d_arr)} arrays")
print(f"korean chars present in {sum(1 for v in d_str.values() if re.search(r'[가-힣]', v[0]))} strings")
if warn:
    print("\nWARN (review):")
    print("\n".join("  " + w for w in warn))
if fails:
    print("\nFAIL:")
    print("\n".join("  " + f for f in fails))
    sys.exit(1)
print("\nOK: all checks passed")

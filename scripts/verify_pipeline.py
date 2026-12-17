# -*- coding: utf-8 -*-
"""Pipeline verification script."""
import sys, subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

errors = []

def check(name, ok, detail=""):
    tag = "OK" if ok else "FAIL"
    print(f"  [{tag}] {name}" + (f" - {detail}" if detail and not ok else ""))
    if not ok:
        errors.append(name)

# 1. Imports
print("1. Imports")
modules = [
    "rag_system.generation.generator", "rag_system.generation.auditor",
    "rag_system.generation.douyin_filter", "rag_system.generation.glossary",
    "rag_system.generation.language_quality", "rag_system.generation.prompts",
    "rag_system.topics.daily_topics", "rag_system.topics.weekly_topics",
    "rag_system.topics.weekly_scripts", "rag_system.topics.selector",
]
ok = True
for m in modules:
    try:
        __import__(m)
    except Exception as e:
        check(f"import {m}", False, str(e)[:80])
        ok = False
if ok:
    check("all imports", True)

# 2. Tests
print("\n2. Tests")
r = subprocess.run([sys.executable, str(PROJECT / "tests" / "test_auditor.py")],
                   capture_output=True, text=True, cwd=str(PROJECT))
test_ok = "All test_auditor tests passed" in r.stdout
check("test_auditor.py", test_ok, r.stdout.strip().split("\n")[-1] if r.stdout else r.stderr[:100])

# 3. Script quality
print("\n3. Script quality")
from rag_system.generation.generator import Generator
gen = Generator()
script = gen.generate(
    product_name="test keyboard", category="keyboard",
    key_points="0.8mm deadzone, 0.5mm actuation, rapid trigger",
    persona="折腾到吐", duration_minutes=0.58, script_format="review",
)

no_huazi = chr(65288) + chr(33457) + chr(23383) not in script
bad_words = ["你品","你细品","懂的都懂","闭眼入","有一说一","不吹不黑"]
ecom_words = ["全新升级","震撼上市","采用了","配备了","搭载了"]
abs_words = ["完美","无敌","封神","最强","独一无二","前所未有"]
reserve_words = ["及格线","够用","中规中矩","不算","还行","差点意思","短板","吐槽","遗憾","不足"]
opinion_words = ["我觉得","说实话","我实测","上手","用下来","一上手","对比下来"]

check("no huazi in VO", no_huazi)
check("no AI filler", not any(w in script for w in bad_words))
check("no ecommerce smell", not any(w in script for w in ecom_words))
check("no absolute claims", not any(w in script for w in abs_words))
check("has reservation", any(w in script for w in reserve_words))
check("has opinion", any(w in script for w in opinion_words))

# 4. Topic pipeline
print("\n4. Topic pipeline")
from rag_system.topics.daily_topics import run_daily_pipeline
try:
    result = run_daily_pipeline()
    check("daily-topics", result["count"] > 0, f"{result['count']} topics")
except Exception as e:
    check("daily-topics", False, str(e)[:80])

# Summary
print(f"\n{'='*50}")
if errors:
    print(f"FAILED: {len(errors)} errors")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
else:
    print("ALL CHECKS PASSED")
    sys.exit(0)

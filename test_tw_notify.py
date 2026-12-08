#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار آلي لعميل إشعارات TechWave Notify (tw_notify.py) — بلا واجهة.
يجري فحوصات حية ضد السيرفر الحقيقي + فحوصات منطق (منع التكرار/الظهور الفوري/الصمت)."""
import json
import os
import sys
import time
import tempfile

# v2.9.2: مسار محمول — يعمل من أي مجلد توجد فيه tw_notify.py (مجلد الحزمة)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (HERE if os.path.exists(os.path.join(HERE, "tw_notify.py"))
       else "/home/z/my-project/work/pubg/PUBG_Tool_Source_v2.9.0")
sys.path.insert(0, SRC)

import tw_notify  # noqa: E402
from tw_notify import NotifyCore  # noqa: E402

ENDPOINT = ("https://script.google.com/macros/s/"
            "AKfycbxBpLmvsBBT9bMnLDAhW1lA6ulTuu6TibHldsKmy2gk0Lee9fMWC8OQHir_uWrU9PYggg/exec")
APP_ID, APP_KEY = "pubg-tool", "153f74581e04457ba29b7df6"

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("✅ PASS  " if ok else "❌ FAIL  ") + name + ("  — " + str(detail) if detail else ""))


def new_core(state=None):
    d = tempfile.mkdtemp(prefix="twtest_")
    c = NotifyCore(ENDPOINT, APP_ID, APP_KEY, os.path.join(d, "state.json"))
    if state:
        c.state.update(state)
        c._save_state()
    return c


print("=" * 64)
print("اختبار tw_notify — عميل إشعارات TechWave Notify (حي ضد السيرفر)")
print("=" * 64)

# ---------- فحص الصياغة ----------
import py_compile
for f in ("tw_notify.py", "pubg_tool.py"):
    try:
        py_compile.compile(os.path.join(SRC, f), doraise=True)
        check("صياغة " + f, True)
    except Exception as e:
        check("صياغة " + f, False, e)

# ---------- 1) فحص أول بحالة نظيفة: يجب أن يعيد الإشعارات ----------
c1 = new_core()
t0 = time.time()
res = c1.check()
dt = time.time() - t0
check("فحص أول: استجابة سليمة من السيرفر", bool(res and res.get("latest_id")),
      f"{dt:.1f}s")
if res:
    check("فحص أول: توجد عناصر جديدة", len(res["fresh"]) > 0, f"عدد الطازج={len(res['fresh'])}")
    check("فحص أول: التوقيع يصل من الخادم", "TechWavehard" in (res.get("signature") or ""),
          res.get("signature", "")[:60])
    o = res.get("owner") or {}
    check("فحص أول: حقل owner كامل (اشتراك/واتساب/مدونة)",
          all(o.get(k) for k in ("subscribe_url", "whatsapp_url", "blog_url")),
          str({k: v for k, v in o.items() if k.endswith("_url")})[:120])
    ids = [x["id"] for x in res["fresh"]]
    check("فحص أول: أول عنصر = latest_id (الأحدث أولًا حسب ترتيب الخادم)",
          ids and ids[0] == res["latest_id"], f"أول={ids[0] if ids else '—'} latest={res['latest_id']}")

# ---------- 2) عدم التكرار: فحص فوري ثانٍ بلا جديد ----------
if res:
    c1.mark_seen([x["id"] for x in res["fresh"]], res["latest_id"])
    res2 = c1.check()
    fresh2 = (res2 or {}).get("fresh", [])
    check("عدم التكرار: الفحص الفوري الثاني لا يعيد أي إشعار معروض",
          len(fresh2) == 0, f"طازج={len(fresh2)}")

# ---------- 3) الظهور الفوري: إشعار جديد = أول غير معروض فورًا ----------
# نحاكي «رفع جديد على السيرفر»: المعرّف الأخير في الحالة قديم، والسيرفر يعيد
# عنصرًا أحدث — يجب أن يظهر في الطازج من أول فحص تالٍ مباشرة.
c3 = new_core({"seen": ["ANN-20261207-002"], "last_id": "ANN-20261207-002"})
res3 = c3.check()
fresh3 = [x["id"] for x in (res3 or {}).get("fresh", [])]
check("الظهور الفوري: عنصر أقدم غير معروض يظهر من أول فحص",
      len(fresh3) > 0, str(fresh3[:3]))

# محاكاة دقيقة: السيرفر نشر عنصرًا جديدًا الآن (بعد علم العميل بـ latest_id)
c3b = new_core({"seen": ["ANN-20261207-002"], "last_id": "ANN-20261207-002"})
orig_fetch = c3b.fetch
NEW = {"ok": True, "app": "pubg-tool", "has_new": True,
       "latest_id": "ANN-TEST-NEW-999", "server_time": "now",
       "items": [{"id": "ANN-TEST-NEW-999", "type": "popup", "title": "إشعار تجريبي جديد",
                  "body": "ظهر فورًا", "images": [], "links": [{"label": "افتح", "url": "https://example.com"}],
                  "video_url": "", "priority": 9}],
       "signature": "sig", "owner": {"subscribe_url": "https://sub"}}
c3b.fetch = lambda: NEW
r3b = c3b.check()
ok3b = bool(r3b and r3b["fresh"] and r3b["fresh"][0]["id"] == "ANN-TEST-NEW-999")
check("الظهور الفوري: محاكاة رفع جديد → يظهر من أول فحص تالٍ", ok3b)
# لا كاش 6 ساعات: فحصان متتاليان يضربان الشبكة مرتين — كائن نظيف (بلا stub)
calls = []
orig_get = tw_notify._net_get


def _spy(url, timeout, **k):
    calls.append(1)
    return orig_get(url, timeout)


tw_notify._net_get = _spy
try:
    c3c = new_core()
    c3c.check(); c3c.check()
finally:
    tw_notify._net_get = orig_get
check("بلا كاش زمني: كل فحص يصل للشبكة فعلاً (لا 6 ساعات)", len(calls) == 2, f"استدعاءات الشبكة={len(calls)}")

# ---------- 4) الصمت عند الفشل: نقطة نهاية خاطئة ومفتاح خاطئ ----------
c4 = new_core()
c4.endpoint = "https://nonexistent-tw-host-12345.example/exec"
t0 = time.time()
r4 = c4.check()
check("الصمت عند الفشل: host غير موجود → None بلا استثناء (مهلة سريعة)",
      r4 is None and time.time() - t0 < 8, f"{time.time()-t0:.1f}s")

c4b = new_core()
c4b.app_key = "wrongkey0000000000000000"
r4b = c4b.check()
check("الصمت عند الفشل: مفتاح خاطئ → بلا عناصر ولا استثناء",
      r4b is None or len((r4b or {}).get("fresh", [])) == 0)

# ---------- 5) استمرارية الحالة على القرص ----------
c5 = new_core()
c5.mark_seen(["ANN-X-1"], "ANN-X-1")
c5b = NotifyCore(ENDPOINT, APP_ID, APP_KEY, c5.state_file)
check("الحالة محفوظة على القرص وتُعاد قراءتها", c5b.is_seen("ANN-X-1")
      and c5b.state["last_id"] == "ANN-X-1")

# ---------- 6) تتبع: impression/click صامت ----------
c6 = new_core()
try:
    c6.track("impression", "ANN-X-1")   # قد يفشل السيرفر على معرّف غير موجود — يجب الصمت
    check("track صامت بلا استثناء", True)
except Exception as e:
    check("track صامت بلا استثناء", False, e)

# ---------- 7) عدم إرسال last_id فارغ وتنظيف العناصر ----------
bad = NotifyCore.normalize({"ok": True, "items": [{"id": "", "title": "بلا معرف"},
                                                  {"id": "A", "title": 123,
                                                   "links": [{"url": "https://x", "label": None}]}]})
ok7 = bool(bad and len(bad["fresh"]) == 1 and bad["fresh"][0]["title"] == "123"
           and bad["fresh"][0]["links"][0]["label"] == "")
check("تنظيف البيانات: تجاهل بلا معرف + تحويل الأرقام لنصوص", ok7)

print("=" * 64)
fails = [r for r in results if not r[1]]
print(f"النتيجة: {len(results) - len(fails)}/{len(results)} ناجح، {len(fails)} فاشل")
sys.exit(1 if fails else 0)

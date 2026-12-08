#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار واجهة (offscreen) لطبقة العرض في tw_notify.NotifyUI — v2.9.2.
يحاكي الخيوط الحقيقية: فحص في خيط شبكة فعلي + جسر طابور إلى خيط الواجهة،
ويكشف أي تحذير Qt مثل «Cannot set parent, new parent is in a different thread»."""
import os
import queue
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# مسار محمول — يعمل من مجلد الحزمة أو من مجلد التطوير
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (HERE if os.path.exists(os.path.join(HERE, "tw_notify.py"))
       else "/home/z/my-project/work/pubg/PUBG_Tool_Source_v2.9.0")
sys.path.insert(0, SRC)

from PySide6.QtWidgets import QApplication  # noqa: E402
from PySide6.QtCore import QTimer  # noqa: E402
from tw_notify import NotifyCore, NotifyUI  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("✅ PASS  " if ok else "❌ FAIL  ") + name + ("  — " + str(detail) if detail else ""))


class FdCapture:
    """التقاط المخرجات الأصلية (C++/Qt) من fd 2 — تحذيرات Qt لا تمر عبر sys.stderr."""

    def __enter__(self):
        sys.stderr.flush()
        self.saved = os.dup(2)
        self.r, self.w = os.pipe()
        os.dup2(self.w, 2)
        return self

    def __exit__(self, *a):
        sys.stderr.flush()
        os.dup2(self.saved, 2)
        os.close(self.saved)
        os.close(self.w)
        data = b""
        while True:
            chunk = os.read(self.r, 65536)
            if not chunk:
                break
            data += chunk
        os.close(self.r)
        self.text = data.decode("utf-8", "replace")


class FakeApp:
    """محاكاة واجهة pubg_tool.App — الجسر هنا طابور يُصفّى في خيط الواجهة
    تماماً كما تعمل إشارة _Bridge في البرنامج الحقيقي."""

    APP_NAME = "PUBG Tool"
    OWNER_SUBSCRIBE = "https://www.youtube.com/@TechWavehard?sub_confirmation=1"
    OWNER_BLOG = "https://abdohidan.blogspot.com"
    OWNER_WHATSAPP = "https://wa.me/967774871675"
    SIGNATURE = "من إنتاج قناة ابداع تكنولوجي — TechWavehard"

    def __init__(self):
        from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout
        self.root = QMainWindow()
        central = QWidget(self.root)
        self.root.setCentralWidget(central)
        self.root.main_layout = QVBoxLayout(central)   # كما في MainWindow الحقيقي
        self._q = queue.Queue()
        self.opened = []
        self.tracked = []

    def bi(self, ar, en):
        return ar

    def after(self, ms, fn):
        if ms and ms > 0:
            QTimer.singleShot(ms, fn)
        else:
            self._q.put(fn)   # بديل الجسر — يُنفَّذ عند drain() في خيط الواجهة

    def drain(self):
        while True:
            try:
                fn = self._q.get_nowait()
            except queue.Empty:
                return
            fn()

    def open_link(self, url):
        self.opened.append(url)

    def log(self, m):
        pass


ITEM = {"id": "ANN-TEST-1", "type": "banner", "title": "تحديث جديد",
        "body": "نص تجريبي للإشعار", "images": [], "links": [{"label": "افتح", "url": "https://example.com"}],
        "video_url": ""}
POPUP = {"id": "ANN-TEST-2", "type": "popup", "title": "فيديو جديد",
         "body": "شاهد أحدث فيديو", "images": [],
         "links": [{"label": "انقر للمشاهدة", "url": "https://example.com/v"}],
         "video_url": "https://www.youtube.com/watch?v=x"}
OWNER = {"subscribe_url": "https://sub-from-server", "blog_url": "https://blog-from-server",
         "whatsapp_url": "https://wa-from-server", "signature": "التوقيع من الخادم"}


def ok_res(items, lid):
    return {"ok": True, "items": items, "latest_id": lid, "signature": "s", "owner": OWNER}


def mk():
    app = QApplication.instance() or QApplication([])
    fa = FakeApp()
    import tempfile
    core = NotifyCore("https://endpoint.invalid", "pubg-tool", "k",
                      os.path.join(tempfile.mkdtemp(prefix="twui_"), "state.json"))
    ui = NotifyUI(fa, core,
                  fallbacks={"subscribe": fa.OWNER_SUBSCRIBE, "blog": fa.OWNER_BLOG,
                             "whatsapp": fa.OWNER_WHATSAPP, "signature": fa.SIGNATURE},
                  bi_fn=fa.bi, app_name=fa.APP_NAME)
    ui.core.track_async = lambda ev, aid: fa.tracked.append((ev, aid))  # تجسّس
    return app, fa, core, ui


def run_check(payload):
    """المسار الإنتاجي الحقيقي: خيط شبكة فعلي → جسر → خيط الواجهة."""
    app, fa, core, ui = mk()
    core.fetch = lambda: payload
    with FdCapture() as cap:
        ui._check_once()
        t0 = time.time()
        while fa._q.empty() and time.time() - t0 < 3.0:
            time.sleep(0.02)
        fa.drain()
        app.processEvents()
    return fa, ui, cap.text


# ---------- 1) بانر عبر المسار الحقيقي (خيط شبكة + جسر) ----------
fa, ui, native = run_check(ok_res([ITEM], "ANN-TEST-1"))
check("بانر: أُدرج في تخطيط الواجهة (بلا عيب خيوط)", ui.banner is not None
      and fa.root.main_layout.indexOf(ui.banner) >= 0)
check("بانر: الظهور يُسجّل impression", ("impression", "ANN-TEST-1") in fa.tracked)
check("بانر: المعرّف حُفظ في الحالة بعد العرض الناجح", ui.core.is_seen("ANN-TEST-1"))
ui._hide_banner()
check("بانر: الإغلاق يزيله من التخطيط", ui.banner is None)

# ---------- 2) فحص تحذير الخيوط الأصلي من Qt ----------
all_native = native
check("لا تحذير «different thread» من Qt في مسار البانر",
      "different thread" not in native, native.strip()[:80])

# ---------- 3) بانر فيديو ----------
VID = dict(ITEM, id="ANN-VID", type="video", video_url="https://youtu.be/x", links=[])
fa2, ui2, native2 = run_check(ok_res([VID], "ANN-VID"))
check("بانر فيديو: يُبنى عبر الخيوط الحقيقية بلا أخطاء", ui2.banner is not None
      and "different thread" not in native2)
all_native += native2

# ---------- 4) منبثقة popup ----------
fa3, ui3, native3 = run_check(ok_res([POPUP], "ANN-TEST-2"))
check("popup: الظهور يُسجّل impression", ("impression", "ANN-TEST-2") in fa3.tracked)
check("popup: المعرّف حُفظ (لاحقاً لا تعاود الظهور)", ui3.core.is_seen("ANN-TEST-2"))
all_native += native3

# ---------- 5) لا جديد → لا عرض ولا تعليم ----------
fa4, ui4, native4 = run_check(ok_res([], "ANN-TEST-1"))
check("لا جديد: لا بانر ولا عرض", ui4.banner is None)
all_native += native4

# ---------- 6) فشل الشبكة → صمت ----------
fa5, ui5, native5 = run_check(None)
check("فشل السيرفر (None): صمت كامل بلا استثناء ولا عرض", ui5.banner is None)
all_native += native5

# ---------- 7) فشل العرض → لا يُعلَّم مقروءاً (إعادة محاولة لاحقة) ----------
app6, fa6, core6, ui6 = mk()
core6.fetch = lambda: ok_res([ITEM], "ANN-TEST-1")
ui6._show_banner = lambda item: False   # محاكاة فشل العرض
ui6._check_once()
t0 = time.time()
while fa6._q.empty() and time.time() - t0 < 3.0:
    time.sleep(0.02)
fa6.drain()
app6.processEvents()
check("فشل العرض: المعرّف لا يُعلَّم مقروءاً (يعاد المحاولة)", not core6.is_seen("ANN-TEST-1"))
check("فشل العرض: لا impression يُرسل", fa6.tracked == [])

# ---------- 8) إجمالي تحذيرات Qt عبر كل الحالات ----------
check("لا تحذير «different thread» في أي حالة إطلاقاً",
      "different thread" not in all_native)

print("=" * 56)
fails = [r for r in results if not r[1]]
print(f"النتيجة: {len(results)-len(fails)}/{len(results)} ناجح")
sys.exit(1 if fails else 0)

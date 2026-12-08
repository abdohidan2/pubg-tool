#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================
  tw_notify.py — عميل إشعارات TechWave Notify  v1.0 (بإصدار 2.9.1)
  ربط البرنامج بسيرفر TechWave Notify (Google Apps Script)
================================================================
  من إنتاج قناة ابداع تكنولوجي — TechWavehard
  © 2026 عبد الرقيب حيدان — جميع الحقوق محفوظة.
================================================================

القواعد المطبَّقة (من دليل الدمج الرسمي) مع تعديل واحد بإرادة المالك:

  * فحص عند الإقلاع في الخلفية (بعد جاهزية الواجهة، غير متزامن،
    مهلة قصوى 5 ثوانٍ).
  * ❌ لا كاش 6 ساعات: أُلغيت قاعدة «كاش محلي 6 ساعات» بإرادة المالك —
    الفحص يعاد كل 5 دقائق ما دامت الواجهة مفتوحة، وعند كل إقلاع.
    النتيجة: أي رفع جديد على السيرفر يظهر في البرنامج مباشرة
    (كاش الخادم نفسه 120 ثانية فقط ويُبطل فوراً عند أي نشر إداري).
  * عدم التكرار: معرّفات الإشعارات المعروضة تُحفظ محلياً في
    tw_notify_state.json بجانب البرنامج؛ الإشعار المعروض لا يظهر ثانية.
  * العرض حسب النوع: banner/update/video → شريط أعلى البرنامج،
    popup → نافذة منبثقة، و«التفاصيل» تعرض العرض الكامل.
  * الهوية في كل عرض: التوقيع الثابت أسفل كل عرض، وأزرار الاشتراك
    والتواصل تأخذ قيمها من حقل owner القادم من الخادم (القيم الثابتة
    في الكود احتياط فقط عند فشل الاتصال).
  * الصمت عند الفشل: انقطاع الشبكة أو مهلة أو خطأ خادم أو JSON تالف
    → تجاهل كامل بلا أي رسالة، والفحص التالي في دوره القادم.
    البرنامج يعمل 100٪ دون هذا النظام.
  * فتح الروابط: فقط عند ضغط المستخدم (http/https فقط)، ثم يُرسل
    حدث click للسيرفر.
  * لا مكتبات خارجية: HTTP وJSON فقط بما تتيحه بايثون أصلاً (urllib).

الوحدة مقسومة طبقتين:
  * NotifyCore — المنطق الخالص (جلب/فرز/منع تكرار/تتبع/حالة) —
    قابل للاختبار بلا واجهة ولا Qt.
  * NotifyUI   — طبقة PySide6 (بانر/منبثقة/تفاصيل) تُنشأ فقط عند
    الاتصال بواجهة البرنامج.
"""

import json
import threading
import urllib.parse
import urllib.request

__version__ = "1.0"

# ----------------------------------------------------------------
# الثوابت
# ----------------------------------------------------------------
CHECK_TIMEOUT = 5          # مهلة فحص الإشعارات — ثوانٍ
TRACK_TIMEOUT = 3          # مهلة إرسال حدث التتبع — ثوانٍ
IMAGE_TIMEOUT = 6          # مهلة جلب صورة — ثوانٍ
SEEN_LIMIT = 200           # أقصى عدد معرّفات محفوظة محلياً

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) PUBGTool/")


def _net_get(url, timeout):
    """GET يعيد (بايتات) أو يرفع — يتبع التحويلات تلقائياً (302 في /exec)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _net_post_json(url, payload, timeout):
    """POST بجسم JSON مع Content-Type نصي — لتجاوز قيود CORS في Apps Script."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, method="POST",
        headers={"User-Agent": UA, "Content-Type": "text/plain;charset=utf-8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ----------------------------------------------------------------
# الطبقة الخالصة — بلا Qt ولا واجهة
# ----------------------------------------------------------------
class NotifyCore:
    """منطق الفحص: جلب من السيرفر، فرز الجديد عبر معرّفات محفوظة،
    حفظ الحالة، وإرسال أحداث التتبع. كل الدوال صامتة عند الفشل."""

    def __init__(self, endpoint, app_id, app_key, state_file,
                 log_fn=None):
        self.endpoint = str(endpoint or "").strip()
        self.app_id = str(app_id or "").strip()
        self.app_key = str(app_key or "").strip()
        self.state_file = state_file
        self._log = log_fn  # اختياري — سجل البرنامج (للتشخيص فقط)
        self.state = self._load_state()

    # ---------- الحالة المحلية ----------
    def _load_state(self):
        """حالة محلية: المعرّفات المعروضة + آخر معرّف — تُحمَّل من الملف."""
        st = {"seen": [], "last_id": ""}
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict):
                if isinstance(d.get("seen"), list):
                    st["seen"] = [str(x) for x in d["seen"]][-SEEN_LIMIT:]
                if d.get("last_id"):
                    st["last_id"] = str(d["last_id"])
        except Exception:
            pass
        return st

    def _save_state(self):
        try:
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=1)
        except Exception:
            pass

    def is_seen(self, ann_id):
        return str(ann_id or "") in self.state["seen"]

    def mark_seen(self, ids, latest_id=None):
        """حفظ المعرّفات المعروضة — الإشعار المعروض لا يظهر ثانية أبداً."""
        changed = False
        for i in ids or []:
            i = str(i or "")
            if i and i not in self.state["seen"]:
                self.state["seen"].append(i)
                changed = True
        if latest_id and latest_id != self.state.get("last_id"):
            self.state["last_id"] = str(latest_id)
            changed = True
        if changed:
            self.state["seen"] = self.state["seen"][-SEEN_LIMIT:]
            self._save_state()

    # ---------- الاتصال بالسيرفر ----------
    def fetch(self):
        """GET /exec?action=check — يعيد قاموس الاستجابة أو None عند أي فشل."""
        if not (self.endpoint and self.app_id and self.app_key):
            return None
        try:
            q = urllib.parse.urlencode({
                "action": "check",
                "app_id": self.app_id,
                "key": self.app_key,
                "last_id": self.state.get("last_id", ""),
            })
            raw = _net_get(self.endpoint + "?" + q, CHECK_TIMEOUT)
            d = json.loads(raw.decode("utf-8", "replace"))
            if not isinstance(d, dict):
                return None
            return d
        except Exception as e:
            self._diag("fetch: " + str(e))
            return None

    @staticmethod
    def normalize(data):
        """تنظيف استجابة السيرفر: عناصر قائمة، نصوص str، حقول آمنة.
        يعيد (قائمة العناصر الطازجة غير المعروضة، latest_id، owner، signature)
        أو None إن لم يوجد جديد."""
        if not isinstance(data, dict) or data.get("ok") is not True:
            return None
        items = data.get("items")
        if not isinstance(items, list):
            items = []
        fresh = []
        for it in items:
            if not isinstance(it, dict):
                continue
            ann_id = str(it.get("id") or "").strip()
            if not ann_id:
                continue
            links = []
            for l in (it.get("links") or []):
                if isinstance(l, dict) and str(l.get("url") or "").strip():
                    links.append({"label": str(l.get("label") or "").strip(),
                                  "url": str(l.get("url")).strip()})
            images = [str(x) for x in (it.get("images") or [])
                      if str(x or "").strip()]
            fresh.append({
                "id": ann_id,
                "type": str(it.get("type") or "banner").strip().lower(),
                "title": str(it.get("title") or "").strip(),
                "body": str(it.get("body") or "").strip(),
                "images": images,
                "links": links,
                "video_url": str(it.get("video_url") or "").strip(),
            })
        owner = data.get("owner") if isinstance(data.get("owner"), dict) else {}
        signature = str(data.get("signature") or owner.get("signature") or "")
        latest_id = str(data.get("latest_id") or "").strip()
        return {"fresh": fresh, "latest_id": latest_id,
                "owner": owner, "signature": signature}

    def check(self):
        """فحص كامل: جلب + فرز الجديد. يعيد نتيجة normalize أو None.
        لا يعرض ولا يحفظ — القرار للطبقة العرضية."""
        data = self.fetch()
        if data is None:
            return None
        res = self.normalize(data)
        if res is None:
            return None
        res["fresh"] = [x for x in res["fresh"] if not self.is_seen(x["id"])]
        return res

    def check_async(self, on_done):
        """فحص في خيط خلفي — on_done(result) تُستدعى مرة (حتى عند None)."""
        def _job():
            try:
                r = self.check()
            except Exception:
                r = None
            try:
                on_done(r)
            except Exception:
                pass
        threading.Thread(target=_job, daemon=True).start()

    # ---------- التتبع ----------
    def track(self, event, ann_id):
        """POST action=track — impression عند الظهور، click عند الضغط. صامت."""
        if not (self.endpoint and ann_id and event):
            return
        try:
            _net_post_json(self.endpoint, {
                "action": "track",
                "app_id": self.app_id,
                "key": self.app_key,
                "announcement_id": ann_id,
                "event": str(event),
            }, TRACK_TIMEOUT)
        except Exception:
            pass

    def track_async(self, event, ann_id):
        threading.Thread(target=self.track, args=(event, ann_id),
                         daemon=True).start()

    # ---------- الصور ----------
    def fetch_image_bytes(self, url):
        """جلب بايتات صورة من السيرفر/Drive — None عند الفشل."""
        if not str(url or "").strip().lower().startswith(("http://", "https://")):
            return None
        try:
            return _net_get(str(url).strip(), IMAGE_TIMEOUT)
        except Exception:
            return None

    def _diag(self, msg):
        """تشخيص اختياري في سجل البرنامج فقط — لا يظهر للمستخدم أبداً."""
        try:
            if self._log:
                self._log("🔔 " + str(msg))
        except Exception:
            pass


# ----------------------------------------------------------------
# طبقة العرض PySide6 — تُستورد Qt داخلها فقط عند الاستخدام
# ----------------------------------------------------------------
class NotifyUI:
    """العرض فوق واجهة البرنامج: بانر أعلى النافذة + منبثقة popup +
    نافذة تفاصيل كاملة + إعادة فحص دورية بلا كاش زمني."""

    # ألوان هوية البرنامج نفسها
    BG = "#1e1e2f"
    BG2 = "#26263a"
    ACCENT = "#7a5ee0"
    ACCENT2 = "#9a86ff"
    FG = "#ffffff"
    OK = "#6ee7a8"
    WARN = "#ffb84d"

    INTERVAL_MS = 5 * 60 * 1000   # إعادة فحص كل 5 دقائق — بلا كاش 6 ساعات

    def __init__(self, app, core, fallbacks=None, bi_fn=None, app_name=""):
        # استيراد Qt داخل الطبقة العرضية فقط — ليظل NotifyCore قابل للاختبار بلا واجهة
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QPixmap
        from PySide6.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel,
                                       QPushButton, QScrollArea, QVBoxLayout,
                                       QWidget)
        self._Qt = Qt
        self._QPixmap = QPixmap
        self._q = (QDialog, QFrame, QHBoxLayout, QLabel, QPushButton,
                   QScrollArea, QVBoxLayout, QWidget)
        self.app = app          # كائن App في pubg_tool
        self.core = core        # NotifyCore
        # هوية احتياطية من ثوابت البرنامج — عند غياب owner من الخادم فقط
        self.fallbacks = dict(fallbacks or {})
        self._bi_fn = bi_fn     # دالة ثنائية اللغة من البرنامج
        self._app_name = str(app_name or "")
        self.owner = {}         # هوية المالك من السيرفر — احتياط ثوابت البرنامج
        self.signature = ""
        self.banner = None
        self.current = None     # العنصر المعروض حالياً
        self._timer = None

    # ---------- ثنائية اللغة ومساعدة ----------
    def _bi(self, ar, en):
        try:
            return self._bi_fn(ar, en)
        except Exception:
            return ar

    def _post(self, fn):
        """تنفيذ في خيط الواجهة من أي خيط."""
        try:
            self.app.after(0, fn)
        except Exception:
            pass

    def _open(self, url, ann_id):
        """فتح رابط عند ضغط المستخدم فقط + حدث click — http/https فقط."""
        u = str(url or "").strip()
        if not u.lower().startswith(("http://", "https://")):
            return
        self.core.track_async("click", ann_id or self._cid(u))
        try:
            self.app.open_link(u)
        except Exception:
            pass

    @staticmethod
    def _cid(url):
        """معرّف احتياطي للتتبع عند غياب الإشعار الحالي."""
        return "url:" + str(url)[:120]

    def _elide(self, s, n):
        s = str(s or "").strip()
        return s if len(s) <= n else s[:n - 1].rstrip() + "…"

    def _owner_val(self, key, fallback):
        """قيمة هوية من السيرفر — وإلا القيمة الثابتة في البرنامج (احتياط)."""
        v = str(self.owner.get(key) or "").strip()
        return v or fallback

    # ---------- التشغيل ----------
    def start(self):
        """أول فحص بعد جاهزية الواجهة + مؤقّت إعادة فحص كل 5 دقائق."""
        self._check_once()
        try:
            from PySide6.QtCore import QTimer
            self._timer = QTimer(self.app.root)
            self._timer.setInterval(self.INTERVAL_MS)
            self._timer.timeout.connect(self._check_once)
            self._timer.start()
        except Exception:
            pass

    def _check_once(self):
        # v2.9.2 إصلاح حرج: النتيجة تعود من خيط الشبكة، وإنشاء عناصر Qt
        # من خيط عامِل ممنوع (QObject::setParent: Cannot set parent, new
        # parent is in a different thread) — لذا تُمرَّر النتيجة إلى خيط
        # الواجهة عبر جسر البرنامج قبل إنشاء أي عنصر عرض.
        self.core.check_async(lambda res: self._post(lambda: self._on_result(res)))

    def _on_result(self, res):
        """نتيجة الفحص — تُنفَّذ في خيط الواجهة (بعد تمريرها عبر الجسر).
        عرض أول عنصر طازج فقط، والبقية عبر «التفاصيل». لا جديد → لا شيء."""
        if not res:
            return
        try:
            if res.get("owner"):
                self.owner = res["owner"]
            if res.get("signature"):
                self.signature = res["signature"]
            fresh = res.get("fresh") or []
            if not fresh:
                # لا جديد — احفظ آخر معرّف فقط لتقليل الردود لاحقاً
                if res.get("latest_id"):
                    self.core.mark_seen([], res["latest_id"])
                return
            top = fresh[0]
            all_ids = [x["id"] for x in fresh]
            # v2.9.2 تحصين: العرض أولاً — لا يُعلَّم الإشعار «مقروءاً» إلا بعد
            # نجاح العرض فعلاً؛ إن تعذّر العرض يعاد الفحص التالي (بعد 5 دقائق)
            # فيحاول عرضه من جديد بلا أي فقدان.
            if top["type"] == "popup":
                shown = self._show_popup(top, fresh[1:])
            else:
                shown = self._show_banner(top)
            if shown:
                self.core.mark_seen(all_ids, res.get("latest_id"))
                self.core.track_async("impression", top["id"])
        except Exception:
            pass

    # ---------- البانر (banner / update / video) ----------
    def _show_banner(self, item):
        _, QFrame, QHBoxLayout, QLabel, QPushButton, _, QVBoxLayout, QWidget = self._q
        Qt = self._Qt
        try:
            self._hide_banner()
            b = QWidget()
            b.setStyleSheet(
                "background:" + self.BG2 + ";"
                "border-top:1px solid " + self.ACCENT + ";"
                "border-bottom:1px solid " + self.ACCENT + ";")
            bl = QHBoxLayout(b)
            bl.setContentsMargins(10, 4, 6, 4)
            bl.setSpacing(8)
            title = QLabel("🔔 " + self._elide(item["title"] or
                            self._bi("إشعار جديد", "New notice"), 48))
            title.setStyleSheet("color:" + self.ACCENT2 + ";font-weight:bold;"
                                "font-size:11pt;background:transparent;border:none;")
            body = QLabel(self._elide(item["body"], 70))
            body.setStyleSheet("color:" + self.FG + ";font-size:10pt;"
                               "background:transparent;border:none;")
            bl.addWidget(title)
            bl.addWidget(body, 1)
            # زر أول رابط أو «شاهد الآن» للفيديو
            if item["type"] == "video" and (item["video_url"] or item["links"]):
                url = item["video_url"] or item["links"][0]["url"]
                btn = QPushButton("▶ " + self._bi("شاهد الآن", "Watch now"))
                btn.setStyleSheet(self._btn_css(self.OK))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=url, i=item["id"]:
                                    self._open(u, i))
                bl.addWidget(btn)
            elif item["links"]:
                l0 = item["links"][0]
                btn = QPushButton(self._elide(l0["label"] or
                                  self._bi("فتح", "Open"), 22))
                btn.setStyleSheet(self._btn_css(self.ACCENT))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=l0["url"], i=item["id"]:
                                    self._open(u, i))
                bl.addWidget(btn)
            # «التفاصيل» — العرض الكامل
            det = QPushButton(self._bi("التفاصيل", "Details"))
            det.setStyleSheet(self._btn_css(self.ACCENT))
            det.setCursor(Qt.CursorShape.PointingHandCursor)
            det.clicked.connect(lambda _=False, it=item: self._show_details(it))
            bl.addWidget(det)
            # إغلاق
            x = QPushButton("✕")
            x.setFixedWidth(34)
            x.setStyleSheet(self._btn_css("#555570"))
            x.setCursor(Qt.CursorShape.PointingHandCursor)
            x.clicked.connect(self._hide_banner)
            bl.addWidget(x)
            self.banner = b
            self.current = item
            try:
                lay = self.app.root.main_layout
                # أسفل شريط الهوية مباشرة — وإن كان التخطيط أقصر نُلحق بالآخر
                lay.insertWidget(min(1, lay.count()), b)
            except Exception:
                return False
            return True
        except Exception:
            return False

    def _hide_banner(self):
        try:
            if self.banner is not None:
                self.banner.setParent(None)
                self.banner.deleteLater()
        except Exception:
            pass
        self.banner = None

    # ---------- المنبثقة popup ----------
    def _show_popup(self, item, more):
        QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget = self._q
        Qt = self._Qt
        try:
            d = QDialog(self.app.root)
            d.setWindowTitle(self._bi("إشعار", "Notice") +
                             (" — " + self._app_name if self._app_name else ""))
            d.setModal(False)
            d.setFixedWidth(430)
            v = QVBoxLayout(d)
            v.setContentsMargins(14, 12, 14, 10)
            v.setSpacing(8)
            # العنوان
            t = QLabel("🔔 " + (item["title"] or self._bi("إشعار جديد", "New notice")))
            t.setStyleSheet("color:" + self.ACCENT2 + ";font-size:13pt;"
                            "font-weight:bold;background:transparent;")
            t.setWordWrap(True)
            v.addWidget(t)
            # الصورة البطلة (تُجلب في الخلفية وتُضاف عند وصولها)
            self._add_images_async(v, item, d, width=380)
            # النص
            if item["body"]:
                body = QLabel(item["body"])
                body.setStyleSheet("color:" + self.FG + ";font-size:11pt;"
                                   "background:transparent;")
                body.setWordWrap(True)
                v.addWidget(body)
            # أزرار الروابط (حتى 3)
            for l in item["links"][:3]:
                btn = QPushButton("🔗 " + (l["label"] or self._bi("فتح الرابط", "Open link")))
                btn.setStyleSheet(self._btn_css(self.ACCENT))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=l["url"], i=item["id"]:
                                    self._open(u, i))
                v.addWidget(btn)
            # زر الفيديو
            if item["video_url"]:
                btn = QPushButton("▶ " + self._bi("شاهد الآن", "Watch now"))
                btn.setStyleSheet(self._btn_css(self.OK))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=item["video_url"], i=item["id"]:
                                    self._open(u, i))
                v.addWidget(btn)
            v.addWidget(self._owner_bar(d))
            v.addWidget(self._sig_label())
            row = QHBoxLayout()
            row.addStretch(1)
            det = QPushButton(self._bi("التفاصيل", "Details"))
            det.setStyleSheet(self._btn_css(self.ACCENT))
            det.clicked.connect(lambda _=False, it=item: self._show_details(it))
            later = QPushButton(self._bi("لاحقاً", "Later"))
            later.setStyleSheet(self._btn_css("#555570"))
            later.clicked.connect(d.close)   # «لاحقاً» لا تعاود الظهور — مُعلَّم seen
            row.addWidget(det)
            row.addWidget(later)
            v.addLayout(row)
            self.current = item
            d.show()
            return True
        except Exception:
            return False

    # ---------- نافذة التفاصيل ----------
    def _show_details(self, item):
        QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget = self._q
        Qt = self._Qt
        try:
            d = QDialog(self.app.root)
            d.setWindowTitle(self._bi("تفاصيل الإشعار", "Notice details"))
            d.setModal(False)
            d.resize(460, 520)
            outer = QVBoxLayout(d)
            outer.setContentsMargins(0, 0, 0, 0)
            sc = QScrollArea()
            sc.setWidgetResizable(True)
            sc.setFrameShape(QFrame.NoFrame)
            inner = QWidget()
            inner.setStyleSheet("background:" + self.BG + ";")
            v = QVBoxLayout(inner)
            v.setContentsMargins(14, 12, 14, 10)
            v.setSpacing(8)
            t = QLabel("🔔 " + (item["title"] or self._bi("إشعار", "Notice")))
            t.setStyleSheet("color:" + self.ACCENT2 + ";font-size:13pt;"
                            "font-weight:bold;background:transparent;")
            t.setWordWrap(True)
            v.addWidget(t)
            if item["body"]:
                body = QLabel(item["body"])
                body.setStyleSheet("color:" + self.FG + ";font-size:11pt;"
                                   "background:transparent;")
                body.setWordWrap(True)
                v.addWidget(body)
            self._add_images_async(v, item, d, width=420)
            for l in item["links"]:
                btn = QPushButton("🔗 " + (l["label"] or self._bi("فتح الرابط", "Open link")))
                btn.setStyleSheet(self._btn_css(self.ACCENT))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=l["url"], i=item["id"]:
                                    self._open(u, i))
                v.addWidget(btn)
            if item["video_url"]:
                btn = QPushButton("▶ " + self._bi("شاهد الفيديو", "Watch video"))
                btn.setStyleSheet(self._btn_css(self.OK))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _=False, u=item["video_url"], i=item["id"]:
                                    self._open(u, i))
                v.addWidget(btn)
            v.addWidget(self._owner_bar(d))
            v.addWidget(self._sig_label())
            v.addStretch(1)
            sc.setWidget(inner)
            outer.addWidget(sc)
            d.show()
        except Exception:
            pass

    # ---------- عناصر مشتركة ----------
    def _owner_bar(self, parent):
        """بلوك اشتراك دائم — قيمه من حقل owner القادم من الخادم."""
        _, QFrame, QHBoxLayout, QLabel, QPushButton, _, QVBoxLayout, QWidget = self._q
        Qt = self._Qt
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 4, 0, 0)
        v.setSpacing(5)
        row = QHBoxLayout()
        row.setSpacing(6)
        for label, key, fb, css in (
            (self._bi("❤ اشترك", "❤ Subscribe"), "subscribe_url",
             self._fallback("subscribe"), self._btn_css("#e05555")),
            (self._bi("📘 دروس وشروحات", "📘 Tutorials"), "blog_url",
             self._fallback("blog"), self._btn_css(self.ACCENT)),
            (self._bi("💬 تواصل ودعم", "💬 Support"), "whatsapp_url",
             self._fallback("whatsapp"), self._btn_css("#2aa56b")),
        ):
            btn = QPushButton(label)
            btn.setStyleSheet(css)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, u=self._owner_val(key, fb):
                                self._open(u, None))
            row.addWidget(btn)
        v.addLayout(row)
        return w

    def _fallback(self, key):
        """احتياط الثوابت عند غياب owner من الخادم — تُمرَّر من pubg_tool."""
        return str(self.fallbacks.get(key, "") or "")

    def _sig_label(self):
        QLabel = self._q[3]
        sig = self._owner_val("signature",
                              self.signature or self._fallback("signature"))
        if not sig:
            w = self._q[7]()   # QWidget فارغ — لا توقيع من الخادم ولا احتياط
            return w
        lbl = QLabel("—" + sig + "—")
        lbl.setStyleSheet("color:#8f8fb0;font-size:9pt;background:transparent;")
        lbl.setWordWrap(True)
        return lbl

    def _add_images_async(self, layout, item, dialog, width=380):
        """جلب صور الإشعار في الخلفية وإدراجها عند الوصول — صامت عند الفشل."""
        QPixmap = self._QPixmap
        QLabel = self._q[3]   # QLabel

        def _worker():
            for url in item["images"][:3]:
                raw = self.core.fetch_image_bytes(url)
                if not raw:
                    continue

                def _apply(data=raw):
                    try:
                        pm = QPixmap()
                        if not pm.loadFromData(data):
                            return
                        if dialog.isVisible():
                            lbl = QLabel()
                            lbl.setPixmap(pm.scaledToWidth(
                                width, self._Qt.TransformationMode.SmoothTransformation))
                            lbl.setAlignment(self._Qt.AlignmentFlag.AlignHCenter)
                            try:
                                layout.addWidget(lbl)
                                dialog.adjustSize()
                            except Exception:
                                pass
                    except Exception:
                        pass
                self._post(_apply)
        threading.Thread(target=_worker, daemon=True).start()

    def _btn_css(self, color):
        return ("QPushButton{background:" + color + ";color:white;border:none;"
                "border-radius:5px;padding:4px 10px;font-size:10pt;}"
                "QPushButton:hover{background:" + color + "cc;}")

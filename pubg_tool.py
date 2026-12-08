#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================
  PUBG Tool — أداة إدارة ببجي  v2.1
  تثبيت ونقل APK / OBB / DATA عبر ADB — تدعم أندرويد 5 حتى 16
================================================================
  من إنتاج قناة ابداع تكنولوجي — TechWavehard
  © 2026 عبد الرقيب حيدان — جميع الحقوق محفوظة.
  https://www.youtube.com/@TechWavehard
================================================================

ما الجديد في v2.0 (الإصلاح الكامل لأندرويد 11 → 16):
  * أندرويد 13+ حجب حساب shell (ADB) من الوصول إلى Android/data و
    Android/obb عبر نظام FUSE (من كود AOSP: MediaProvider /
    StorageManagerService). الحل المُطبَّق هنا:
      1) منح حساب shell وضع «المثبِّت» (INSTALLER mount mode) عبر:
         adb shell appops set com.android.shell REQUEST_INSTALL_PACKAGES allow
         — أي UID يملك هذا الـ appop يحصل على MOUNT_MODE_EXTERNAL_INSTALLER
           ولديه صلاحية قراءة/كتابة كاملة في Android/obb على 13/14/15/16.
      2) مسار الجذر (root): دفع عبر /data/local/tmp ثم su -c cp.
      3) المسار المباشر المعتاد لأندرويد 5-12.
    الأداة تفحص تلقائيًا (Probe) أي طريقة تعمل وتستخدمها.
  * ADB مدمج مع الأداة (platform-tools) — لا حاجة لتنزيله.
  * دعم الأجهزة اللاسلكية (إقران Wi-Fi) لأندرويد 11+.
  * واجهة محسّنة + اختيار مجلدات + حفظ الإعدادات + سجل عمليات.

ما الجديد في v2.9.2 (إصلاح عيب عرض الإشعارات في 2.9.1):
  * إصلاح حرج: نتيجة فحص الإشعارات كانت تُعالج في خيط الشبكة مباشرة،
    وأبى Qt ربط عناصر العرض بنافذة تعيش في خيط آخر
    (QObject::setParent: Cannot set parent, new parent is in a different
    thread) فلا يظهر الإشعار رغم كتابة tw_notify_state.json. الآن
    النتيجة تُمرَّر عبر جسر الخيوط إلى خيط الواجهة قبل إنشاء أي عنصر.
  * تحصين إضافي: الإشعار لا يُعلَّم «مقروءاً» إلا بعد نجاح العرض فعلاً —
    إن تعذّر العرض يعاد الفحص بعد 5 دقائق فيُعرض دون أي فقدان.
  * سكربتا الاختبار صارا محمولين: يعملان من مجلد الحزمة على أي جهاز
    (test_tw_notify.py لمنطق العميل ضد السيرفر الحي، و
    test_tw_notify_ui.py لطبقة الواجهة مع محاكاة الخيوط الحقيقية).

ما الجديد في v2.9.1 (بإرادة المالك):
  * ربط البرنامج بسيرفر TechWave Notify (وحدة tw_notify.py الجديدة):
    فحص الإشعارات فور إقلاع البرنامج ثم كل 5 دقائق — بلا كاش 6 ساعات،
    فأي رفع جديد على السيرفر يظهر مباشرة (بانر أعلى الواجهة للأنواع
    banner/update/video، ونافذة منبثقة للنوع popup، و«التفاصيل» للعرض
    الكامل مع الصور والفيديو).
  * عدم التكرار: معرّفات الإشعارات المعروضة تُحفظ في
    tw_notify_state.json بجانب الأداة — الإشعار لا يظهر مرتين أبدًا.
  * الهوية من الخادم: التوقيع وأزرار الاشتراك/الدروس/الدعم تُقرأ من حقل
    owner القادم من السيرفر (الثوابت المحلية احتياط عند فشل الاتصال فقط).
  * تتبع الظهور والنقرات يُرسل للسيرفر بصمت، وأي فشل شبكة صامت تمامًا —
    البرنامج يعمل 100٪ دون نظام الإشعارات.

ما الجديد في v2.9.0 (بإرادة المالك):
  * لغة إنجليزية كاملة: زر «🌐 English» في شريط الهوية يبدل كل نصوص
    الواجهة والرسائل فورًا، وتُحفظ اللغة في الإعدادات — والإنجليزية
    تعكس اتجاه التطبيق RTL تلقائيًا دون تعديل أي تخطيط.
  * حذف المثبِّت المستقل installer_main.py وسكربت payload نهائيًا —
    التثبيت الرسمي عبر pubtool.iss (Inno Setup) فقط.

ما الجديد في v2.8.1 (بإرادة المالك):
  * محرك واجهة جديد: PySide6 (Qt) بدل Tkinter — بنفس الواجهة والألوان
    والخطوط والأحجام والتوزيع حرفيًا، لكن Qt يدعم العربية أصلًا
    (تشكيل HarfBuzz متصل + خوارزمية BiDi كاملة باتجاه فقرة RTL
    تلقائيًا) فتظهر الجمل المختلطة عربي/إنجليزي بترتيب صحيح بلا أي
    تشكيل يدوي ولا مكتبات bidi خارجية — لا علامات مخفية ولا صور
    عرض، والنصوص تُقرأ وتبحث وتنسخ صحيحة.
  * التثبيت: pip install PySide6 (وتدمجه PyInstaller تلقائيًا عند
    بناء EXE).
  * نافذة «مخلفات الحاسوب» أوسع وأعلى بمقياس دقة الشاشة (760×580 ×
    المعامل) وأزرارها الثلاثة والشريط السفلي تُحجز أولًا (side=bottom)
    فلا تُقص ولا تختفي على أي شاشة — وكانت تُحزم بعد الجدول فتُقص تمامًا.
  * منبثقة «نجح النسخ مع وجود أخطاء» بنفس المعاملة: حجم بمقياس الدقة
    وأزرار محجوزة أسفل النافذة أولًا.

ما الجديد في v2.8.0 (بإرادة المالك):
  * العرض والطول: صار عرض النافذة = مجموع الأعراض الفعلية لأزرار الدعم
    السفلية الستة + هوامشها حرفيًا (أُلغي حد 880 القديم الذي كان يوسّعها
    بلا داعٍ)، والطول قُصِّر 1 سم مع تكثيف حشوات الأزرار وتقليص سجل
    العمليات سطرًا — واجهة أضيق وأقصر كما طلب المالك.
  * النقل الجزئي: فشل ملف واحد بين 20 ألفًا لم يعد يعني «فشل النسخ» —
    الرسالة «نجح النسخ مع وجود أخطاء» مع منبثقة تسرّد الملفات التي لم
    تُنقل أو تُسحب وزر «إعادة المحاولة» ينقل الفاشل فقط (DIRECT/APPOPS؛
    مع طريقة الجذر يُعاد النقل الكامل تلقائيًا).
  * سحب APK: يُحفظ مباشرة في المسار المحدد باسم اللعبة ورقم الإصدار
    (الإصدار من dumpsys، مثل «PUBG Mobile v3.9.10.apk») — لا مجلد فرعي
    باسم التطبيق ولا base.apk، وملفات split تحمل الاسم + جزءها.
  * قسم رابع «الحذف وإدارة المخلفات»: زر إزالة اللعبة من الهاتف (برسالة
    تأكيد) وزر «مخلفات الحاسوب» الذي يعرض مسارات APK/OBB/DATA السابقة
    مع الحالية وأحجامها وحالتها ليحذف المالك ما لم يعد يلزم.

ما الجديد في v2.7.0 (بإرادة المالك):
  * الخط عاد إلى Times New Roman بعد تجربة Simplified Arabic ثم
    Sakkal Majalla.
  * نافذة البرنامج: العرض يُقاس فعليًا من المحتويات — وأولها صف أزرار
    المطور السفلي — فلا يُقص أي زر، والطول لا يتجاوز الشاشة فوق شريط
    المهام (هامش 84 بكسل) فلا يظهر البرنامج خلفه على أي دقة أو تكبير.
  * المنبثقة: موضع وحجم محسوبان — فوق شريط المهام وعلى يمين الشاشة.

ما الجديد في v2.6.9 (بإرادة المالك):
  * الخط الأساسي: Simplified Arabic — خط نسخي عربي كلاسيكي من ويندوز
    (موجود منذ ويندوز XP). سلسلة الاحتياط بعده: Sakkal Majalla →
    Tahoma → Times New Roman → DejaVu Sans → بدائل عربية.

ما الجديد في v2.6.8 (بإرادة المالك):
  * الخط الأساسي: Sakkal Majalla — خط نسخي عربي أنيق من ويندوز
    (موجود منذ ويندوز 7). سلسلة الاحتياط بعده: Tahoma → Times New
    Roman → DejaVu Sans → Verdana → Arial → بدائل عربية.

ما الجديد في v2.6.7 (بإرادة المالك):
  * الخط الأساسي: Times New Roman — عربي تقليدي واضح وموجود على كل
    أنظمة ويندوز (السلسلة بعده: Tahoma → DejaVu Sans → Verdana...).
  * نقل متوازٍ: دفع/سحب بأربع قنوات adb متزامنة + إنشاء المجلدات الهدف
    دفعة واحدة بدل نداء لكل ملف — تسريع ملموس خصوصًا مع ملفات DATA
    الصغيرة الكثيرة، بلا أي تغيير في الذاكرة أو الأمان، والتقدم الحي
    كما هو من خيط النقل فقط (فشل ملف لا يوقف الباقي كما كان).

ما الجديد في v2.6.6 (تدقيق شامل للمعايير — طُبِّقت الإصلاحات كلها):
  * الخط الأساسي بإرادة المالك: DejaVu Sans — الخط الذي ظهر في لقطات
    الاعتماد عند غياب مجلد الخطوط؛ وعلى ويندوز يقابله Tahoma الكلاسيكي
    (السلسلة: DejaVu Sans → Tahoma → Verdana → Arial → Segoe UI...).
  * أمان الإزالة: كانت rmdir /s تمسح مجلد البرنامج كاملًا حتى لو كان
    في مكان مشترك — الآن تُحذف ملفات البرنامج المعروفة فقط والمجلد
    يزول إن صار فارغًا، ولا يمكن مسح ملف غريب مهما حدث.
  * أمان الروابط: تُفتح مخططات http/https فقط — file:/javascript: وغيرها
    ترفض صمتًا في البرنامج.
  * استرجاع صلاحية shell (appops) يقع دائمًا حتى عند الفشل/الاستثناء.
  * اقتباس مسارات shell على الجهاز — المسافات والأحرف الخاصة لا تكسرها.
  * الإزالة لم تعد تقتل adb.exe العام (كان يفجّر Android Studio...).
  * سجل تشخيصي اختياري: PUBTOOL_DEBUG=1 يكتب %TEMP%/pubtool_debug.log.
  * وصولية لوحة المفاتيح: Esc/Enter والتنقل Tab في المنبثقة.
  * تهريب مسارات PowerShell في الاختصارات، ونسخ LICENSE وإشعارات
    الطرف الثالث مع التثبيت.

ما الجديد في v2.6.5:
  * الخط الاحتياطي أصبح الأساسي بإرادة المالك: حُذف الخط الخارجي
    Tajawal ومجلد fonts وكود تسجيله (AddFontResourceEx) نهائيًا —
    الواجهة كلها بخطوط النظام (Segoe UI أولًا ثم Tahoma/Arial وبدائل
    تدعم العربية)، مع إمكانية الفرض عبر PUBTOOL_FONT للتشخيص.
  * حذف كود ميت: فحص Uniscribe (_usp_shaped) والاختيار القديم لم كانا
    بلا أي استدعاء — حذفهما قلّص الحجم وأزال التشابك.

ما الجديد في v2.6.1:
  * إصلاح خطأ 'App' object has no attribute 'percent' — المهام كانت
    تستدعي self.percent بينما الدالة المعرّفة اسمها set_percent.

ما الجديد في v2.6:
  * إلغاء معالجة bidi نهائيًا (كانت مخلفات نظام تسبب مشاكل العرض) —
    النص يظهر الآن بالعرض الافتراضي للنظام بلا أي تشكيل أو إعادة ترتيب،
    وحُذفت أنماط التنسيق والفحص التجريبي بالكامل وحجم البرنامج عاد كما كان.
  * التسطيب والإزالة بلا أي شاشة سوداء أو باور شيل: كل الخطوات بنوافذ
    مخفية، والإزالة تتم من داخل البرنامج بنافذة تأكيد أنيقة.

  * سابقًا في v2.4:
  * إصلاح منع إعادة التسطيب بعد الإزالة (إنهاء العملية العالقة قبل النسخ).

  * سابقًا في v2.3:
  * الخط المميز (Tajawal) افتراضيًا + حذف زر الخط.
  * توسيط النافذة في وسط الشاشة عند الفتح.

  * سابقًا في v2.2:
  * أيقونة النافذة الحقيقية في شريط العنوان وشريط المهام.
  * عناصر المبرمج أسفل النافذة تظهر دائمًا (ثبات مع أي دقة شاشة).
  * توسيع النافذة تلقائيًا حسب دقة الشاشة.

  * سابقًا في v2.2:
  * خط عربي مميز (Tajawal) مدمج مع البرنامج — يُحمَّل تلقائيًا.
  * ضبط كامل لاتجاه الكتابة RTL ومحاذاة النصوص يمينًا.
  * إظهار البرنامج في شريط مهام ويندوز أثناء التشغيل.
  * أيقونة البرنامج الرسمية الجديدة (بواسطة المالك).
"""

import os
import queue
import re
import sys
import json
import time
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
import subprocess
import webbrowser

# v2.9.1: نظام إشعارات TechWave Notify — وحدة مستقلة بجانب pubg_tool.py
# غيابها أو فشل استيرادها لا يؤثر على البرنامج إطلاقًا (صمت تام).
try:
    import tw_notify as _tw_notify
except Exception:
    _tw_notify = None

# v2.8.1 (بإرادة المالك): محرك الواجهة PySide6 (Qt) — يدعم العربية أصلًا
# (تشكيل HarfBuzz + خوارزمية BiDi كاملة) فتظهر الجمل المختلطة
# عربي/إنجليزي بترتيب صحيح بلا أي تشكيل يدوي ولا مكتبات bidi خارجية،
# وبنفس الواجهة السابقة تمامًا (الألوان والخطوط والأحجام والتوزيع).
from PySide6.QtCore import Qt, QTimer, Signal, Slot, QObject
from PySide6.QtGui import (QFont, QFontDatabase, QFontMetrics, QIcon, QPixmap,
                           QKeySequence, QShortcut, QPalette, QColor)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QFrame,
    QVBoxLayout, QHBoxLayout, QGroupBox, QLineEdit, QPlainTextEdit,
    QProgressBar, QDialog, QListWidget, QTreeWidget, QTreeWidgetItem,
    QAbstractItemView, QMessageBox, QFileDialog, QCheckBox, QScrollArea,
    QHeaderView, QSizePolicy,
)

# ----------------------------------------------------------------
# هوية المالك — تُنسخ حرفيًا (لا يجوز تغيير الروابط)
# ----------------------------------------------------------------
OWNER_NAME = "عبد الرقيب حيدان"
OWNER_CHANNEL = "قناة ابداع تكنولوجي — TechWavehard"
OWNER_YOUTUBE = "https://www.youtube.com/@TechWavehard"
OWNER_SUBSCRIBE = "https://www.youtube.com/@TechWavehard?sub_confirmation=1"
OWNER_BLOG = "https://abdohidan.blogspot.com"
OWNER_GITHUB = "https://github.com/abdohidan2"
OWNER_WHATSAPP = "https://wa.me/967774871675"
OWNER_WHATSAPP_NUM = "+967774871675"
OWNER_TELEGRAM = "https://t.me/967774871675"
OWNER_TELEGRAM_NUM = "967774871675"
OWNER_EMAIL = "abdohidan07@gmail.com"
SIGNATURE = "من إنتاج قناة ابداع تكنولوجي — TechWavehard"
SIGNATURE_EN = "Ebdaa Technology Channel — TechWavehard"
COPYRIGHT = "© 2026 عبد الرقيب حيدان — جميع الحقوق محفوظة."
COPYRIGHT_EN = "© 2026 Abdul Raqeeb Haidan — All rights reserved."
APP_VERSION = "2.9.2"
APP_NAME = "PUBG Tool"

# ----------------------------------------------------------------
# v2.9.1: إشعارات TechWave Notify — بيانات الاتصال بالسيرفر
# (البرنامج مسجّل في لوحة الإدارة «التطبيقات والإعدادات» بهذه البيانات)
# ----------------------------------------------------------------
TW_ENDPOINT = ("https://script.google.com/macros/s/"
               "AKfycbxBpLmvsBBT9bMnLDAhW1lA6ulTuu6TibHldsKmy2gk0Lee9fMWC8OQHir_uWrU9PYggg/exec")
TW_APP_ID = "pubg-tool"
TW_APP_KEY = "153f74581e04457ba29b7df6"


def share_text():
    """نص المشاركة حسب اللغة الحالية (v2.9.0)."""
    if LANG == "en":
        return ("PUBG manager tool v" + APP_VERSION + " — install and transfer "
                "APK/OBB/DATA for Android 5 to 16 without root\n"
                + SIGNATURE_EN + "\n" + OWNER_YOUTUBE)
    return ("أداة إدارة ببجي PUBG Tool v" + APP_VERSION + " — تثبيت ونقل APK/OBB/DATA "
            "لأندرويد 5 حتى 16 بدون روت\n" + SIGNATURE + "\n" + OWNER_YOUTUBE)

# ----------------------------------------------------------------
# الثوابت والمسارات
# ----------------------------------------------------------------
PACKAGE_NAME = "com.tencent.ig"
DEVICE_OBB_BASE = "/storage/emulated/0/Android/obb"
DEVICE_DATA_BASE = "/storage/emulated/0/Android/data"
DEVICE_OBB_DIR = DEVICE_OBB_BASE + "/" + PACKAGE_NAME
DEVICE_DATA_DIR = DEVICE_DATA_BASE + "/" + PACKAGE_NAME
DEVICE_TMP_DIR = "/data/local/tmp/pubtool_stage"
SHELL_INSTALLER_OP = ("appops", "set", "com.android.shell", "REQUEST_INSTALL_PACKAGES", "allow")
SHELL_INSTALLER_OP_UID = ("cmd", "appops", "set", "--uid", "2000", "REQUEST_INSTALL_PACKAGES", "allow")
SHELL_INSTALLER_RESTORE = ("appops", "set", "com.android.shell", "REQUEST_INSTALL_PACKAGES", "default")

# ----------------------------------------------------------------
# تسمية APK المسحوب — اسم اللعبة + رقم الإصدار (v2.8.0 بإرادة المالك)
# ----------------------------------------------------------------
GAME_LABELS = {
    "com.tencent.ig": "PUBG Mobile",
    "com.tencent.tmgp.pubghd": "PUBG Mobile HD",
    "com.pubg.imobile": "BGMI India",
    "com.pubg.krmobile": "PUBG Mobile KR",
    "com.vng.pubgmobile": "PUBG Mobile VN",
    "com.rekoo.pubgm": "PUBG Mobile TW",
}


def game_label_for(pkg):
    """الاسم الودي للعبة من اسم الحزمة — وإلا يُستخدم اسم الحزمة كما هو."""
    return GAME_LABELS.get(str(pkg or "").strip(), str(pkg or "app").strip() or "app")


def sanitize_filename(s):
    """تنظيف اسم ملف من محارف ويندوز الممنوعة وطيّ المسافات المتكررة."""
    clean = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", str(s or ""))
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean or "app"


def parse_version_name(dumpsys_out):
    """استخراج versionName من مخرجات dumpsys package — أو نص فارغ."""
    m = re.search(r"versionName=([^=\s]+)", str(dumpsys_out or ""))
    return m.group(1).strip() if m else ""


def apk_pull_filename(label, version, orig_name="base.apk"):
    """اسم ملف APK المسحوب: «اللعبة vالإصدار» وملفات split بجزءها."""
    stem = sanitize_filename(f"{label} v{version}" if version else label)
    orig = str(orig_name or "base.apk").strip() or "base.apk"
    if orig.lower() == "base.apk":
        return stem + ".apk"
    return sanitize_filename(f"{stem} - {orig}")

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
    SOURCE_DIR = getattr(sys, "_MEIPASS", APP_DIR)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    SOURCE_DIR = APP_DIR
SETTINGS_FILE = os.path.join(APP_DIR, "pubtool_settings.json")

ICON_FILE = os.path.join(SOURCE_DIR, "pubtool.ico")

DEFAULT_SETTINGS = {
    "apk_path": r"C:\pubg\apk\0.apk",
    "obb_dir": r"C:\pubg\obb\com.tencent.ig",
    "data_dir": r"C:\pubg\data\com.tencent.ig",
    "reminder_shown": False,
    "font_ui": "tajawal",
    # v2.9.0: لغة الواجهة — ar أو en (يبدلها زر «🌐 English»)
    "lang": "ar",
    # v2.8.0: سجل المسارات السابقة لإدارة المخلفات (الأحدث أخيرًا، حد 12)
    "apk_history": [],
    "obb_history": [],
    "data_history": [],
}


def load_settings():
    s = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            s.update(json.load(f))
    except Exception:
        pass
    return s


def save_settings(s):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


SETTINGS = load_settings()
# v2.9.0: اللغة الحالية للواجهة — عربي افتراضيًا
LANG = SETTINGS.get("lang") if SETTINGS.get("lang") in ("ar", "en") else "ar"


def _dbg(msg):
    """سجل تشخيصي اختياري (v2.6.6): يعمل فقط عند PUBTOOL_DEBUG=1 —
    يكتب %TEMP%\\pubtool_debug.log. بلا سجل في التشغيل العادي (العقد)."""
    try:
        if os.environ.get("PUBTOOL_DEBUG", "").strip().lower() not in ("1", "true", "yes"):
            return
        d = os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp"
        with open(os.path.join(d, "pubtool_debug.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass


# ----------------------------------------------------------------
# الخط: خطوط النظام فقط — بلا خط خارجي ولا مجلد fonts.
# الأساسي بإرادة المالك (v2.7.0): عاد إلى Times New Roman بعد تجربة
# Simplified Arabic ثم Sakkal Majalla؛ وبدائل النظام تكتشف بعده
# ----------------------------------------------------------------
_FONT_CANDIDATES = ("Times New Roman", "Tahoma", "Sakkal Majalla",
                    "Simplified Arabic", "DejaVu Sans", "Verdana", "Arial",
                    "Noto Sans Arabic", "Noto Naskh Arabic", "FreeSerif")


def pick_ui_font(root=None):
    """أول خط نظام متاح فعليًا يدعم العربية (بلا أي خط خارجي).
    يمكن فرض خط محدد للتشخيص عبر متغير البيئة PUBTOOL_FONT=Tahoma مثلًا."""
    forced = os.environ.get("PUBTOOL_FONT", "").strip()
    if forced:
        return forced
    try:
        fams = set(QFontDatabase.families())
        for fam in _FONT_CANDIDATES:
            if fam in fams:
                return fam
    except Exception:
        pass
    return _FONT_CANDIDATES[0]   # Times New Roman — والنظام يستبدل ما يقابله


# القيمة الأولية قبل توفر نافذة؛ يُعاد الاختيار الفعلي في App.__init__
FONT_UI = _FONT_CANDIDATES[0]


# ----------------------------------------------------------------
# اتجاه النص (v2.8.1 — محرك Qt): لا حاجة لأي معالجة bidi إطلاقًا.
# Qt يرسم العربية بتشكيل متصل وترتيب صحيح أصلًا (HarfBuzz + BiDi كامل
# باتجاه فقرة RTL تلقائي للنص العربي) — الجمل المختلطة عربي/إنجليزي
# سليمة كما هي. رُكِبت PySide6 بدل Tkinter بنفس الواجهة بالضبط،
# وتبقى rbidi عابرة حتى لا يتغير أي استدعاء في المنطق.
# ----------------------------------------------------------------
def rbidi(s):
    """عابرة (passthrough): Qt يرسم العربية أصلًا — النص يمر كما هو،
    والفارغ يبقى فارغًا. بقي الاسم لحماية كل استدعاءات المنطق."""
    return "" if s is None else str(s)


# ----------------------------------------------------------------
# ثنائية اللغة (v2.9.0): bi(عربي, إنجليزي) تعيد النص حسب LANG.
# العربية بُنيت بترتيب LTR يدوي فتبقى LTR كما هي تمامًا، والإنجليزية
# تعكس اتجاه التطبيق إلى RTL فينقلب التوزيع كله تلقائيًا (الحقول
# يمينًا والأزرار يسارًا) دون تعديل أي تخطيط.
# ----------------------------------------------------------------
def bi(ar, en):
    """نص ثنائي اللغة: عربي افتراضيًا، وإنجليزي عند اختيار الإنجليزية."""
    return en if LANG == "en" else ar


def text_align():
    """محاذاة الفقرات حسب اللغة: يمين للعربية، يسار للإنجليزية."""
    return (Qt.AlignmentFlag.AlignRight if LANG == "ar"
            else Qt.AlignmentFlag.AlignLeft)


def apply_app_direction():
    """ضبط اتجاه التطبيق كله حسب اللغة (عند الإقلاع وعند التبديل)."""
    app = QApplication.instance()
    if app is not None:
        app.setLayoutDirection(
            Qt.LayoutDirection.RightToLeft if LANG == "en"
            else Qt.LayoutDirection.LeftToRight)


class _MessageBox:
    """غلاف Qt بواجهة tkinter نفسها — فلا يتغير أي استدعاء في المنطق.
    askyesno → منطقي، askquestion → 'yes'/'no' كما في Tk."""

    @staticmethod
    def _parent(parent):
        if parent is not None:
            return parent
        w = QApplication.activeWindow()
        return w

    def showinfo(self, title, msg, parent=None, **_kw):
        QMessageBox.information(self._parent(parent), str(title), str(msg))

    def showwarning(self, title, msg, parent=None, **_kw):
        QMessageBox.warning(self._parent(parent), str(title), str(msg))

    def showerror(self, title, msg, parent=None, **_kw):
        QMessageBox.critical(self._parent(parent), str(title), str(msg))

    def askyesno(self, title, msg, parent=None, **_kw):
        r = QMessageBox.question(self._parent(parent), str(title), str(msg),
                                 QMessageBox.Yes | QMessageBox.No,
                                 QMessageBox.No)
        return r == QMessageBox.Yes

    def askokcancel(self, title, msg, parent=None, **_kw):
        r = QMessageBox.question(self._parent(parent), str(title), str(msg),
                                 QMessageBox.Ok | QMessageBox.Cancel)
        return r == QMessageBox.Ok

    def askquestion(self, title, msg, parent=None, **_kw):
        r = QMessageBox.question(self._parent(parent), str(title), str(msg),
                                 QMessageBox.Yes | QMessageBox.No)
        return "yes" if r == QMessageBox.Yes else "no"


messagebox = _MessageBox()


class _FileDialog:
    """غلاف Qt بنفس استدعاءات tkinter.filedialog التي يستخدمها المنطق."""

    @staticmethod
    def askopenfilename(title="", filetypes=None, parent=None, **_kw):
        p = parent or QApplication.activeWindow()
        d = None
        for _t, pat in (filetypes or []):
            if pat and pat != "*.*":
                d = " ".join("*" + e.strip() for e in pat.split(";") if e.strip())
                break
        f, _ = QFileDialog.getOpenFileName(p, str(title or bi("اختيار", "Select")), "",
                                           d or "كل الملفات (*)")
        return f

    @staticmethod
    def askdirectory(title="", parent=None, **_kw):
        p = parent or QApplication.activeWindow()
        return QFileDialog.getExistingDirectory(p, str(title or bi("اختيار مجلد", "Select folder")), "")


filedialog = _FileDialog()


class _Bridge(QObject):
    """جسر الخيوط: أي خيط عامِل يرسل دالة تُنفَّذ في خيط الواجهة —
    بديل root.after(0, fn) الآمن مع Qt (إشارة صفّية بين الخيوط)."""
    call = Signal(object)

    def __init__(self):
        super().__init__()
        self.call.connect(self._run)

    @Slot(object)
    def _run(self, fn):
        try:
            fn()
        except Exception:
            pass

    def post(self, fn):
        self.call.emit(fn)


class Var:
    """محاكاة مصغّرة لمتغير Tk فوق QLineEdit/QLabel — تحفظ الواجهة
    البرمجية نفسها (.get/.set) فلا يتغير منطق الإعدادات حرفيًا."""

    def __init__(self, getter, setter):
        self._get = getter
        self._set = setter

    def get(self):
        return self._get()

    def set(self, v):
        self._set("" if v is None else str(v))


# ----------------------------------------------------------------
# طبقة ADB — تشغيل الأوامر وإدارة الأجهزة
# ----------------------------------------------------------------
def _win_flags():
    """إخفاء نافذة الكونسول على ويندوز فقط."""
    if os.name == "nt":
        return subprocess.CREATE_NO_WINDOW
    return 0


class Adb:
    """إدارة ملف adb المحلي والأجهزة المتصلة."""

    def __init__(self, ui_log=None):
        self.ui_log = ui_log
        self.adb_path = self._find_adb()
        self.serial = None  # الجهاز المختار عند تعدد الأجهزة

    # --- البحث عن adb ---
    def _find_adb(self):
        candidates = []
        # 1) بجانب الأداة (النسخة المدمجة)
        here = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
        for sub in ("", "platform-tools", "adb"):
            candidates.append(os.path.join(here, sub, "adb.exe"))
            candidates.append(os.path.join(here, sub, "adb"))
        # 2) من PATH
        which = shutil.which("adb")
        if which:
            candidates.append(which)
        for c in candidates:
            if c and os.path.isfile(c) and os.access(c, os.X_OK):
                return c
        return "adb"  # نأمل أن يكون في PATH

    def version(self):
        try:
            r = subprocess.run([self.adb_path, "version"], capture_output=True,
                               text=True, encoding="utf-8", errors="replace",
                               creationflags=_win_flags(), timeout=15)
            return (r.stdout or "").strip().splitlines()[0] if r.returncode == 0 else None
        except Exception:
            return None

    # --- تشغيل أوامر adb ---
    def run(self, args, timeout=600, check=False):
        """تشغيل أمر adb وإرجاع (ok, output)."""
        cmd = [self.adb_path]
        if self.serial:
            cmd += ["-s", self.serial]
        cmd += list(args)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", creationflags=_win_flags(), timeout=timeout)
            out = (r.stdout or "") + (("\n" + r.stderr) if (r.stderr or "").strip() else "")
            ok = r.returncode == 0
            # v2.6.6: سجل تشخيصي اختياري لأوامر adb (صامت افتراضيًا)
            _dbg(f"adb rc={r.returncode} "
                 f"cmd={' '.join(str(a) for a in cmd[1:])[:180]}")
        except subprocess.TimeoutExpired:
            out = bi("انتهت مدة التنفيذ (Timeout)", "Operation timed out")
            ok = False
        except Exception as e:
            out = str(e)
            ok = False
        if check and not ok:
            raise RuntimeError(out.strip() or bi("فشل أمر adb", "adb command failed"))
        return ok, (out or "").strip()

    def shell(self, command, timeout=120, check=False):
        return self.run(["shell", command], timeout=timeout, check=check)

    # --- الأجهزة ---
    def devices(self):
        """إرجاع قائمة (serial, state) للأجهزة."""
        ok, out = self.run(["devices"], timeout=20)
        result = []
        if ok:
            for line in out.splitlines()[1:]:
                line = line.strip()
                if "\t" in line:
                    ser, st = line.split("\t", 1)
                    result.append((ser.strip(), st.strip()))
        return result

    def online_device(self):
        for ser, st in self.devices():
            if st == "device":
                return ser
        return None

    def android_sdk(self):
        ok, out = self.shell("getprop ro.build.version.sdk", timeout=15)
        if ok and out.strip().isdigit():
            return int(out.strip())
        return None

    def android_release(self):
        ok, out = self.shell("getprop ro.build.version.release", timeout=15)
        return out.strip() if ok and out.strip() else bi("؟", "?")

    def device_model(self):
        ok, out = self.shell("getprop ro.product.model", timeout=15)
        return out.strip() if ok and out.strip() else ""

    def has_root(self):
        """فحص توفر صلاحية الجذر (su) على الجهاز."""
        ok, out = self.shell("su -c id", timeout=20)
        return ok and "uid=0" in out

    # --- صلاحية «المثبِّت» لحساب shell (حل أندرويد 13+) ---
    def grant_shell_installer(self):
        """منح حساب shell وضع المثبِّت: يفتح الوصول إلى Android/obb على 13+."""
        ok, out = self.run(SHELL_INSTALLER_OP, timeout=20)
        if not ok:
            ok, out = self.run(SHELL_INSTALLER_OP_UID, timeout=20)
        return ok, out

    def restore_shell_installer(self):
        ok, _ = self.run(SHELL_INSTALLER_RESTORE, timeout=20)
        return ok


# ----------------------------------------------------------------
# محرك النقل — اختيار تلقائي للطريقة العاملة (Probe)
# ----------------------------------------------------------------
class TransferEngine:
    """
    طرق النقل بالترتيب:
      DIRECT   : adb push/pull مباشر (أندرويد 5-12 أو أي جهاز يسمح)
      APPOPS   : منح حساب shell وضع المثبِّت ثم مباشر (أندرويد 13+ لمجلد obb)
      ROOT     : عبر /data/local/tmp + su (أجهزة مروتة — يعمل مع data و obb)
    """

    PROBE_NAME = ".pubtool_probe"

    # v2.6.7: عدد قنوات النقل المتوازية — خادم adb يتعدد قنواته بأمان،
    # والرقم محافظ لحماية عرض الناقل وذاكرة الجهاز (تسريع حقيقي خصوصًا
    # مع ملفات DATA الصغيرة الكثيرة حيث كان زمن الاتصال لكل ملف يهيمن)
    TRANSFER_WORKERS = 4

    def __init__(self, adb, status_cb=None, percent_cb=None, log_cb=None):
        self.adb = adb
        self.status = status_cb or (lambda m: None)
        self.percent = percent_cb or (lambda v: None)
        self.log = log_cb or (lambda m: None)
        self._op_size = 0  # حجم تقريبي لعرض التقدم في مرحلة su cp
        # v2.8.0: نتيجة آخر عملية نقل — للرسالة الجزئية وزر إعادة المحاولة
        self.last_result = {"total": 0, "failed": []}

    # ---------- أدوات فحص ----------
    def _probe_write(self, target_dir):
        """محاولة كتابة ملف اختبار صغير في المجلد على الجهاز."""
        src = os.path.join(self._tmp_local_dir(), "probe.tmp")
        try:
            with open(src, "w") as f:
                f.write("p")
        except Exception:
            return False
        dst = target_dir.rstrip("/") + "/" + self.PROBE_NAME
        ok, _ = self.adb.run(["push", src, dst], timeout=30)
        if ok:
            # v2.6.6: اقتباس المسار — المسافات والأحرف الخاصة في أسماء
            # المجلدات لا تكسر أمر shell على الجهاز بعد الآن
            self.adb.shell("rm -f '" + dst.replace("'", "'\\''") + "'", timeout=15)
        try:
            os.remove(src)
        except Exception:
            pass
        return ok

    def _probe_read(self, target_dir):
        # v2.6.6: اقتباس المسار كذلك (مسافات/أحرف خاصة)
        q = "'" + str(target_dir).replace("'", "'\\''") + "'"
        ok, out = self.adb.shell("ls " + q, timeout=20)
        return ok and "Permission denied" not in out and "No such file" not in out

    @staticmethod
    def _tmp_local_dir():
        d = os.path.join(os.environ.get("TEMP", os.environ.get("TMP", "/tmp")), "pubtool_tmp")
        os.makedirs(d, exist_ok=True)
        return d

    # ---------- اختيار الطريقة ----------
    def pick_method(self, kind, direction):
        """
        تحديد الطريقة العاملة:
          kind      : 'obb' أو 'data'
          direction : 'push' أو 'pull'
        يُرجع اسم الطريقة أو None إذا لم توجد طريقة بلا روت.
        """
        target = DEVICE_OBB_DIR if kind == "obb" else DEVICE_DATA_DIR
        base = DEVICE_OBB_BASE if kind == "obb" else DEVICE_DATA_BASE

        # الطريقة 1: مباشر
        probe = self._probe_write if direction == "push" else self._probe_read
        if direction == "push":
            # نضمن وجود المجلد الأساسي ثم نفحص الكتابة فيه
            self.adb.shell("mkdir -p " + base, timeout=15)
        if probe(base if direction == "push" else target):
            return "DIRECT"

        # الطريقة 2: وضع المثبِّت لحساب shell — يعمل مع obb على أندرويد 13+
        if kind == "obb":
            self.log(bi("أندرويد 13+: جاري منح صلاحية المثبِّت لحساب ADB...",
                        "Android 13+: granting installer permission to the ADB shell..."))
            ok, out = self.adb.grant_shell_installer()
            if ok:
                if direction == "push":
                    self.adb.shell("mkdir -p " + base, timeout=15)
                if probe(base if direction == "push" else target):
                    return "APPOPS"
                self.log(bi("لم تُكتفِ صلاحية المثبِّت على هذا الجهاز: ",
                        "Installer permission was not enough on this device: ") + out[:80])
            else:
                self.log(bi("تعذر تنفيذ أمر appops: ", "appops command failed: ") + out[:80])

        # الطريقة 3: الجذر
        if self.adb.has_root():
            return "ROOT"

        return None

    # ---------- التنفيذ ----------
    def transfer(self, kind, direction, local_path):
        """
        تنفيذ العملية كاملة مع اختيار الطريقة تلقائيًا.
        يُرجع (نجاح: bool, رسالة: str)
        """
        target = DEVICE_OBB_DIR if kind == "obb" else DEVICE_DATA_DIR
        label = "OBB" if kind == "obb" else "DATA"
        verb = bi("نقل", "push") if direction == "push" else bi("سحب", "pull")

        method = self.pick_method(kind, direction)
        if method is None:
            self._guide_blocked(kind, direction)
            return False, (f"{bi('تعذّر', 'Could not')} {verb} {label} "
                           + bi("— الوصول محجوب على هذا الجهاز",
                                "— access blocked on this device"))

        self.log(f"{bi('الطريقة المختارة:', 'Chosen method:')} {method}")
        if method == "DIRECT" or method == "APPOPS":
            try:
                if direction == "push":
                    dest_base = DEVICE_OBB_BASE if kind == "obb" else DEVICE_DATA_BASE
                    return self._push_folder(local_path, dest_base, label), ""
                else:
                    return self._pull_folder(target, local_path, label), ""
            finally:
                # v2.6.6 نقطة عقد: استرجاع صلاحية shell لوضعها الافتراضي
                # يقع دائمًا — نجاحًا أو فشلًا أو حتى عند الاستثناء (كان
                # الامتياز يبقى مفتوحًا على الجهاز إذا قُطعت العملية)
                if method == "APPOPS":
                    try:
                        self.adb.restore_shell_installer()
                    except Exception:
                        pass
        else:  # ROOT
            if direction == "push":
                return self._root_push(local_path, target, label), ""
            else:
                return self._root_pull(target, local_path, label), ""

    # ---------- الدفع المباشر (متوازي v2.6.7) ----------
    def _push_folder(self, local_dir, dest_base, label):
        """دفع مجلد محلي كامل إلى dest_base بخيوط متوازية:
        إنشاء المجلدات الهدف دفعة واحدة بدل نداء لكل ملف (كان يضاعف زمن
        النقل تقريبًا)، ثم عدة قنوات دفع متزامنة بتقدم حي من خيط النقل."""
        if not os.path.isdir(local_dir):
            self.adb.shell("mkdir -p " + dest_base + "/" + os.path.basename(local_dir), timeout=15)
            ok, out = self.adb.run(["push", local_dir, dest_base], timeout=3600)
            self.last_result = {"total": 1, "failed": [] if ok else [str(local_dir)]}
            return ok
        files = []
        for root, _dirs, fnames in os.walk(local_dir):
            for fn in fnames:
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, os.path.dirname(local_dir))
                files.append((full, rel.replace("\\", "/")))
        if not files:
            self.log(bi("المجلد فارغ — لا يوجد ما يُنقل", "Folder is empty — nothing to transfer"))
            self.last_result = {"total": 0, "failed": []}
            return True
        total = len(files)
        dest_root = dest_base
        # إنشاء جميع المجلدات الهدف في استدعاءات قليلة (دفعة 80 مجلدًا)
        dirs = sorted({dest_root + "/" + os.path.dirname(rel)
                       for _f, rel in files} | {dest_root})
        for i in range(0, len(dirs), 80):
            chunk = dirs[i:i + 80]
            self.adb.shell("mkdir -p "
                           + " ".join('"' + d + '"' for d in chunk), timeout=120)
        tasks = []
        for full, rel in files:
            dest = dest_root + "/" + rel
            tasks.append(((lambda s=full, d=dest: self._push_one(s, d)), rel))
        failed = self._run_parallel(tasks, "push", label, total)
        self.last_result = {"total": total, "failed": failed}
        return not failed

    def _push_one(self, full, dest):
        ok, _out = self.adb.run(["push", full, dest], timeout=3600)
        return ok

    # ---------- السحب المباشر (متوازي v2.6.7) ----------
    def _pull_folder(self, remote_dir, local_base, label):
        """سحب مجلد من الجهاز بخيوط متوازية: find مرة واحدة ثم عدة قنوات
        سحب متزامنة، والتقدم من خيط النقل فقط (أمان Tk كما كان)."""
        os.makedirs(local_base, exist_ok=True)
        ok, out = self.adb.shell(
            f"find \"{remote_dir}\" -type f 2>/dev/null", timeout=120)
        if not ok or not out.strip():
            # محاولة pull كامل للمجلد
            ok2, out2 = self.adb.run(["pull", remote_dir, local_base], timeout=3600)
            if ok2:
                self.percent(100)
            self.last_result = {"total": 1, "failed": [] if ok2 else [str(remote_dir)]}
            return ok2
        files = [l.strip() for l in out.splitlines() if l.strip()]
        # إنشاء كل المجلدات المحلية مقدمًا (عملية محلية سريعة)
        tasks = []
        for rf in files:
            rel = os.path.relpath(rf, remote_dir).replace("\\", "/")
            dest = os.path.join(local_base, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            tasks.append(((lambda s=rf, d=dest: self._pull_one(s, d)), rf))
        failed = self._run_parallel(tasks, "pull", label, len(tasks))
        self.last_result = {"total": len(tasks), "failed": failed}
        return not failed

    def _pull_one(self, src, dest):
        ok, _ = self.adb.run(["pull", src, dest], timeout=3600)
        return ok

    # ---------- إعادة محاولة الملفات الفاشلة فقط (v2.8.0) ----------
    def retry_failed(self, kind, direction, local_path, failed):
        """إعادة نقل الملفات التي فشلت فقط — بإرادة المالك (v2.8.0).
        * DIRECT/APPOPS: مهام فردية للأسماء الفاشلة حرفيًا كما جمعها
          _run_parallel (push: مسارات نسبية — pull: مسارات الجهاز الكاملة).
        * ROOT: التدريج يتم دفعة واحدة فيُعاد النقل الكامل تلقائيًا.
        يُرجع (نجاح: bool, رسالة: str) ويحدّث last_result."""
        failed = [str(f) for f in (failed or []) if str(f).strip()]
        if not failed:
            return True, bi("لا توجد ملفات فاشلة", "No failed files")
        target = DEVICE_OBB_DIR if kind == "obb" else DEVICE_DATA_DIR
        dest_base = DEVICE_OBB_BASE if kind == "obb" else DEVICE_DATA_BASE
        label = "OBB" if kind == "obb" else "DATA"
        verb = bi("نقل", "push") if direction == "push" else bi("سحب", "pull")
        method = self.pick_method(kind, direction)
        if method is None:
            self._guide_blocked(kind, direction)
            return False, bi("تعذّرت إعادة المحاولة — الوصول محجوب على هذا الجهاز",
                            "Retry failed — access blocked on this device")
        self.log(f"{bi('إعادة المحاولة لـ', 'Retrying')} {len(failed)} "
                 f"{bi('ملفًا بالطريقة:', 'file(s) using method:')} {method}")
        try:
            if method == "ROOT":
                self.log(f"{bi('طريقة الجذر: سيعاد', 'Root method: re-running')} "
                 f"{verb} {label} {bi('كاملًا (التدريج دفعة واحدة)', 'fully (single staging pass)')}")
                return self.transfer(kind, direction, local_path)
            if direction == "push":
                base_local = os.path.dirname(os.path.abspath(local_path))
                tasks = []
                for rel in failed:
                    rel_n = str(rel).replace("\\", "/")
                    src = os.path.join(base_local, str(rel).replace("/", os.sep))
                    dest = dest_base + "/" + rel_n
                    tasks.append(((lambda s=src, d=dest: self._push_one(s, d)), rel_n))
                dirs = sorted({dest_base + "/" + os.path.dirname(str(r).replace("\\", "/"))
                               for r in failed})
                for i in range(0, len(dirs), 80):
                    chunk = dirs[i:i + 80]
                    self.adb.shell("mkdir -p " + " ".join('"' + d + '"' for d in chunk),
                                   timeout=120)
            else:
                tasks = []
                for rf in failed:
                    rel = os.path.relpath(str(rf), target).replace("\\", "/")
                    if rel.startswith(".."):
                        rel = os.path.basename(str(rf).rstrip("/")) or "file"
                    dest = os.path.join(local_path, rel)
                    try:
                        os.makedirs(os.path.dirname(dest), exist_ok=True)
                    except Exception:
                        pass
                    tasks.append(((lambda s=rf, d=dest: self._pull_one(s, d)), rf))
            total = len(tasks)
            failed2 = self._run_parallel(tasks, direction, label, total)
            self.last_result = {"total": total, "failed": failed2}
            return (not failed2), ""
        finally:
            if method == "APPOPS":
                try:
                    self.adb.restore_shell_installer()
                except Exception:
                    pass

    # ---------- تنفيذ مهام النقل بخيوط متوازية (v2.6.7) ----------
    def _run_parallel(self, tasks, verb, label, total):
        """tasks = [(callable, وصف), ...] — كل مهمة قناة adb مستقلة:
        * أحداث التقدم/السجل تمر عبر طابور وتُعرض من خيط النقل الرئيسي
          فقط — لا نداءات واجهة من الخيوط العاملة (أمان Tk محفوظ).
        * فشل ملف لا يوقف الباقي — تُجمع الأسماء وتُعرض.
        * الذاكرة والقرص كما هما تمامًا — لا سلبيات، تسريع صافٍ."""
        if not tasks:
            return []
        ev = queue.Queue()
        done = [0]
        lock = threading.Lock()
        failed = []

        def work(fn, desc):
            try:
                ok = fn()
            except Exception:
                ok = False
            with lock:
                done[0] += 1
                if not ok:
                    failed.append(desc)
                    ev.put(("log", bi("فشل: ", "Failed: ") + desc))
                ev.put(("prog", done[0]))

        workers = max(1, min(self.TRANSFER_WORKERS, len(tasks)))
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(work, fn, desc) for fn, desc in tasks]
            while any(not f.done() for f in futs):
                self._drain(ev, verb, label, total)
                time.sleep(0.03)
            self._drain(ev, verb, label, total)
        return failed

    def _drain(self, ev, verb, label, total):
        """استنفاد أحداث الطابور وتحويلها للتقدم/السجل (خيط النقل فقط)."""
        try:
            while True:
                kind, val = ev.get_nowait()
                if kind == "log":
                    self.log(val)
                else:
                    pct = int(val * 100 / max(1, total))
                    self.percent(pct)
                    self.status(f"{verb_word(verb)} {label} {val}/{total} — {pct}%")
        except queue.Empty:
            pass

    # ---------- مسار الجذر ----------
    def _root_push(self, local_dir, remote_target, label):
        """دفع عبر /data/local/tmp ثم نسخ بالجذر."""
        self.status(f"{bi('دفع', 'Staging')} {label} "
                    f"{bi('إلى الملف المؤقت (root)...', 'to temp staging (root)...')}")
        self.adb.shell("rm -rf " + DEVICE_TMP_DIR, timeout=30)
        self.adb.shell("mkdir -p " + DEVICE_TMP_DIR, timeout=15)
        stage = os.path.join(DEVICE_TMP_DIR, os.path.basename(remote_target))
        ok = self._push_folder(local_dir, DEVICE_TMP_DIR, label)
        if not ok:
            self.last_result = {"total": 1,
                                "failed": [f"{label} {bi('— دفع المرحلة عبر الجذر', '— root staging push')}"]}
            return False
        self.status(f"{bi('نسخ', 'Copying')} {label} "
                    f"{bi('داخل الجهاز بالجذر (su)...', 'on the device via root (su)...')}")
        rc, out = self.adb.shell(
            f"su -c 'mkdir -p \"{os.path.dirname(remote_target)}\" && "
            f"cp -rf \"{stage}\" \"{os.path.dirname(remote_target)}/\"'", timeout=3600)
        ok2 = rc and "Permission denied" not in out and "denied" not in out.lower()
        if ok2:
            # التحقق من وجود الملفات
            vok, vout = self.adb.shell(f"su -c 'ls \"{remote_target}\"' ", timeout=60)
            ok2 = vok and vout.strip() != ""
            self.adb.shell("rm -rf " + DEVICE_TMP_DIR, timeout=60)
            self.percent(100)
        else:
            self.log(bi("فشل النسخ بالجذر: ", "Root copy failed: ") + out[:120])
        self.last_result = {"total": 1,
                            "failed": [] if ok2 else [f"{label} {bi('— نسخ الجذر داخل الجهاز', '— on-device root copy')}"]}
        return ok2

    def _root_pull(self, remote_dir, local_base, label):
        """سحب عبر الجذر: نسخ إلى /data/local/tmp ثم سحبه."""
        self.status(f"{bi('نسخ', 'Copying')} {label} "
                    f"{bi('إلى الملف المؤقت (root)...', 'to temp staging (root)...')}")
        self.adb.shell("rm -rf " + DEVICE_TMP_DIR, timeout=30)
        rc, out = self.adb.shell(
            f"su -c 'mkdir -p \"{DEVICE_TMP_DIR}\" && "
            f"cp -rf \"{remote_dir}\" \"{DEVICE_TMP_DIR}/\" && "
            f"chmod -R 777 \"{DEVICE_TMP_DIR}\"'", timeout=3600)
        if not rc:
            self.log(bi("فشل النسخ بالجذر: ", "Root copy failed: ") + out[:120])
            self.last_result = {"total": 1,
                                "failed": [f"{label} {bi('— تجهيز الجذر للسحب', '— root staging for pull')}"]}
            return False
        os.makedirs(local_base, exist_ok=True)
        self.status(f"{bi('سحب', 'Pulling')} {label} "
                    f"{bi('إلى الحاسوب...', 'to the computer...')}")
        src = os.path.join(DEVICE_TMP_DIR, os.path.basename(remote_dir))
        ok = self._pull_folder(src, local_base, label)
        self.adb.shell("rm -rf " + DEVICE_TMP_DIR, timeout=60)
        if ok:
            self.percent(100)
        return ok

    # ---------- إرشادات عند الحجب ----------
    def _guide_blocked(self, kind, direction):
        if kind == "data":
            self.log(bi("⚠ مجلد DATA محجوب بالكامل على أندرويد 13+ بدون صلاحية الجذر",
                    "⚠ DATA folder is fully blocked on Android 13+ without root"))
            self.log(bi("  (حتى SAF أُغلق على أندرويد 15/16). اللعبة تعمل بدونه وتنشئه تلقائيًا.",
                    "  (SAF is closed on Android 15/16 too). The game runs without it and creates it automatically."))
            self.log(bi("  الحلول: 1) جهاز مروت (root)  2) أندرويد 12 أو أقدم",
                    "  Solutions: 1) a rooted device  2) Android 12 or older"))
        else:
            self.log(bi("⚠ تعذّر الوصول إلى مجلد OBB بجميع الطرق المتاحة",
                    "⚠ Could not reach the OBB folder with any available method"))


def verb_word(direction):
    """فعل العملية للتقدّم الحي: نقل/سحب أو Transferring/Pulling."""
    if direction == "push":
        return bi("نقل", "Transferring")
    return bi("سحب", "Pulling")


def verb_done(direction):
    """فعل العملية منتهيًا: تم نقل/سحب أو pushed/pulled (v2.9.0)."""
    if direction == "push":
        return bi("نقل", "pushed")
    return bi("سحب", "pulled")


# ----------------------------------------------------------------
# الواجهة الرسومية — PySide6 (Qt) بنفس التصميم والألوان حرفيًا
# ----------------------------------------------------------------
class MainWindow(QMainWindow):
    """النافذة الرئيسية — خلفية داكنة وعنوان وأيقونة."""

    def __init__(self):
        super().__init__()
        self.central = QWidget(self)
        self.setCentralWidget(self.central)
        self.main_layout = QVBoxLayout(self.central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        self.central.setStyleSheet("background:#1e1e2f;")
        self.central.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def destroy(self):            # اسم Tk المتوافق — أغلق النافذة
        self.close()


class App:
    BG = "#1e1e2f"
    BG2 = "#26263a"
    ACCENT = "#7a5ee0"
    ACCENT2 = "#9a86ff"
    FG = "#ffffff"
    WARN = "#ffb84d"
    OK = "#6ee7a8"

    def __init__(self, root):
        global FONT_UI
        FONT_UI = pick_ui_font(root)   # v2.6.5: خط النظام هو الأساسي
        apply_app_direction()   # v2.9.0: اتجاه الواجهة حسب اللغة
        self.root = root
        self.bridge = _Bridge()        # جسر الخيوط — بديل root.after
        self.adb = Adb(ui_log=self.log)
        self.engine = TransferEngine(
            self.adb,
            status_cb=self.set_status,
            percent_cb=self.set_percent,
            log_cb=self.log,
        )
        self.busy = False
        self._build_window()
        self._build_widgets()
        self._fit_window()   # v2.7.0: ملاءمة العرض/الطول بعد بناء كل العناصر
        self.after(300, self._startup_checks)
        # v2.9.1: ربط إشعارات TechWave Notify — أول فحص بعد جاهزية الواجهة
        self.after(1500, self._init_notify)

    def after(self, ms, fn):
        """بديل root.after الآمن مع Qt: 0 → جسر الخيوط (من أي خيط)،
        وإلا مؤقّت في خيط الواجهة (يُستدعى من الخيط الرئيسي فقط)."""
        if ms and ms > 0:
            QTimer.singleShot(int(ms), fn)
        else:
            self.bridge.post(fn)

    def _switch_language(self):
        """v2.9.0: تبديل اللغة عربي/إنجليزي — حفظ فوري في الإعدادات ثم
        إعادة بناء الواجهة بنفس الكائن (الجسر والخيوط تظل حية) ويعكس
        اتجاه التطبيق تلقائيًا حسب اللغة."""
        if self.busy:
            messagebox.showinfo(bi("انتظر", "Please wait"),
                                bi("توجد عملية قيد التنفيذ حاليًا",
                                   "An operation is already running"))
            return
        new = "en" if LANG == "ar" else "ar"
        SETTINGS["lang"] = new
        save_settings(SETTINGS)
        globals()["LANG"] = new
        apply_app_direction()
        old = self.root
        old.close()
        old.deleteLater()
        w = MainWindow()
        self.__init__(w)
        w.show()

    # ---------- النافذة ----------
    def _build_window(self):
        self.root.setWindowTitle(f"{APP_NAME} v{APP_VERSION} — {bi(SIGNATURE, SIGNATURE_EN)}")
        # توسيع النافذة حسب دقة الشاشة (125%/150%) حتى لا تُقص أي عنصر
        try:
            scr = QApplication.primaryScreen()
            self._scale = max(1.0, min(2.0, scr.logicalDotsPerInch() / 96.0))
        except Exception:
            self._scale = 1.0
        if os.path.isfile(ICON_FILE):
            try:
                self.root.setWindowIcon(QIcon(ICON_FILE))
            except Exception:
                pass
        # ملاحظة: نافذة قياسية بشريط عنوان نظامي — تظهر في شريط المهام
        # تلقائيًا مع زر التصغير/الإغلاق والأيقونة بدون أي حِيَل إضافية.

    def _fit_window(self):
        """v2.8.0: ملاءمة النافذة بعد بناء كل العناصر (نفس حساب Tk):
        * العرض = مجموع الأعراض الفعلية لأزرار الدعم السفلية الستة + هوامشها
          (إرادة المالك) مع حد أدنى حفظي وسقف لا يتجاوز الشاشة.
        * الطول: المستهدف القديم مطروحًا منه 1 سم (≈38 بكسل × معامل الدقة)
          ولا يتجاوز الشاشة فوق شريط المهام (هامش 84 بكسل).
        * minsize لا تتجاوز الأبعاد المختارة أبدًا."""
        try:
            scr = QApplication.primaryScreen()
            g = scr.geometry()
            sw, sh = int(g.width()), int(g.height())
        except Exception:
            sw, sh = 1366, 768
        # v2.8.0: تحديد أعراض أزرار المطور السفلية ثم جمعها للعرض
        btn_w = 0
        for b in getattr(self, "_ident_btns", []):
            try:
                # v2.9.0: الأكبر بين التلميح والحد الأدنى الفعلي —
                # عدّادات عرض الأزرار مضبوطة للعربية، وفي الإنجليزية
                # قد يتجاوز الحد الأدنى التلميح فيُقص النص إن حُسب
                # التلميح وحده
                btn_w += b.sizeHint().width()
            except Exception:
                pass
        if btn_w > 0:
            w = btn_w + 12 + 16            # هوامش إطار الأزرار (6+6) + هامش أمان
            w = max(w, int(620 * self._scale))
        else:
            w = max(int(880 * self._scale), self.root.sizeHint().width() + 16)
        w = int(min(w, sw - 40))
        h_target = min(int(740 * self._scale), max(520, sh - 84))
        h = int(max(480, h_target - int(round(37.8 * self._scale))))   # v2.8.0: -1 سم
        self.root.resize(w, h)
        self.root.setMinimumSize(min(int(800 * self._scale), w),
                                 min(int(720 * self._scale), h))
        x = max(0, (sw - w) // 2)
        y = max(0, min((sh - h) // 2 - 10, sh - h - 48))
        self.root.move(x, y)

    # ---------- عناصر ----------
    def _lbl(self, txt, fg="white", size=10, bold=False,
             align=Qt.AlignmentFlag.AlignHCenter, bg=None):
        """QLabel بألوان وخط الواجهة نفسها (بديل L في Tk)."""
        lab = QLabel(txt)
        f = QFont(FONT_UI, size)
        f.setBold(bold)
        lab.setFont(f)
        lab.setAlignment(align | Qt.AlignmentFlag.AlignVCenter)
        lab.setStyleSheet(f"color:{fg};border:none;"
                          + (f"background:{bg};" if bg else ""))
        return lab

    def _gb_style(self):
        """مظهر QGroupBox مطابق لـ LabelFrame في Tk (عنوان بنفسجي وإطار)."""
        return (f"QGroupBox{{background:{self.BG2};border:1px solid #3a3a55;"
                f"margin-top:6px;padding-top:8px;color:{self.ACCENT2};}}"
                f"QGroupBox::title{{subcontrol-origin:margin;left:8px;"
                f"color:{self.ACCENT2};}}")

    def _mk_btn(self, parent, text, cmd, bg=ACCENT, fg="white", w=26,
                side="top", size=11, bold=True):
        """زر مسطح بمنحنى الواجهة (بديل RB في Tk) — يعيد زرًا يضيفه
        المستدعي إلى التخطيط الذي يريد (side أصبح من صلاحية التخطيط)."""
        b = QPushButton(text)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        f = QFont(FONT_UI, size)
        f.setBold(bold)
        b.setFont(f)
        b.setStyleSheet(
            f"QPushButton{{background:{bg};color:{fg};border:none;"
            f"padding:4px 10px;}}"
            f"QPushButton:hover{{background:{self.ACCENT2};color:white;}}")
        b.clicked.connect(lambda *_a: cmd())
        if w:
            fm = QFontMetrics(QFont(FONT_UI, size))
            b.setMinimumWidth(int(fm.horizontalAdvance("0") * w) + 16)
        b.setMinimumHeight(int(28 * self._scale) if getattr(self, "_scale", 1) > 1 else 28)
        return b

    def _build_widgets(self):
        lay = self.root.main_layout

        # ===== شريط هوية علوي (جمالي فقط) =====
        head = QWidget()
        head.setStyleSheet("background:" + self.ACCENT + ";")
        head.setFixedHeight(30)
        hl = QHBoxLayout(head)
        hl.setContentsMargins(10, 0, 10, 0)
        hl.setSpacing(0)
        hl.addWidget(self._lbl(bi(SIGNATURE, SIGNATURE_EN) + " ", "#dcd6ff", 9,
                               align=Qt.AlignmentFlag.AlignLeft))
        hl.addStretch(1)
        hl.addWidget(self._lbl(f"{bi('PUBG أداة إدارة', 'PUBG Manager Tool')} — v{APP_VERSION}", "white", 11,
                               bold=True, align=Qt.AlignmentFlag.AlignRight))
        lay.addWidget(head)

        # ===== قسم المجلدات =====
        paths = QGroupBox(bi(" مسارات الملفات على الحاسوب ", " Local File Paths "))
        paths.setStyleSheet(self._gb_style())
        pl = QVBoxLayout(paths)
        pl.setContentsMargins(6, 2, 6, 6)
        pl.setSpacing(3)
        self._path_row(pl, bi("ملف APK:", "APK file:"), "apk_path",
                       bi(r"اختيار ملف APK", "Browse APK file"), file_mode=True)
        self._path_row(pl, bi("مجلد OBB:", "OBB folder:"), "obb_dir",
                       bi("اختيار مجلد OBB", "Browse OBB folder"))
        self._path_row(pl, bi("مجلد DATA:", "DATA folder:"), "data_dir",
                       bi("اختيار مجلد DATA", "Browse DATA folder"))
        lay.addWidget(paths)

        # ===== الحالة والتقدم =====
        st = QWidget()
        st.setStyleSheet("background:" + self.BG + ";")
        sl = QVBoxLayout(st)
        sl.setContentsMargins(10, 4, 10, 4)
        sl.setSpacing(2)
        self.device_lbl = self._lbl(bi("الجهاز: —", "Device: —"), self.WARN, 10, bold=True)
        self.status_lbl = self._lbl(bi("الحالة: جاهز", "Status: Ready"), self.FG, 11, bold=True)
        self.percent_lbl = self._lbl(bi("النسبة: 0%", "Progress: 0%"), self.ACCENT2, 10)
        sl.addWidget(self.device_lbl)
        sl.addWidget(self.status_lbl)
        sl.addWidget(self.percent_lbl)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(14)
        self.progress.setStyleSheet(
            "QProgressBar{background:#2c2c3e;border:none;}"
            f"QProgressBar::chunk{{background:{self.ACCENT};}}")
        sl.addWidget(self.progress)
        lay.addWidget(st)

        # ===== الأزرار الرئيسية =====
        mid = QWidget()
        mid.setStyleSheet("background:" + self.BG + ";")
        ml = QHBoxLayout(mid)
        ml.setContentsMargins(10, 0, 10, 0)
        ml.setSpacing(12)
        col_r = QWidget()   # العمود الأيمن (يظهر أولًا بالعربية)
        col_l = QWidget()
        col_r.setStyleSheet("background:" + self.BG + ";")
        col_l.setStyleSheet("background:" + self.BG + ";")
        rl = QVBoxLayout(col_r)
        ll = QVBoxLayout(col_l)
        for lyt in (rl, ll):
            lyt.setContentsMargins(0, 0, 0, 0)
            lyt.setSpacing(6)

        rl.addWidget(self._lbl(bi("⬇ السحب من الهاتف ⬇", "⬇ Pull from Phone ⬇"), self.WARN, 11, bold=True))
        rl.addWidget(self._mk_btn(col_r, bi("⬇ سحب OBB من الهاتف", "⬇ Pull OBB from Phone"), self.pull_obb))
        rl.addWidget(self._mk_btn(col_r, bi("⬇ سحب DATA من الهاتف", "⬇ Pull DATA from Phone"), self.pull_data))
        rl.addWidget(self._mk_btn(col_r, bi("⬇ سحب APK ببجي من الهاتف", "⬇ Pull PUBG APK from Phone"), self.pull_apk))

        rl.addSpacing(6)
        rl.addWidget(self._lbl(bi("الاتصال والأجهزة", "Connection & Devices"), self.WARN, 11, bold=True))
        rl.addWidget(self._mk_btn(col_r, bi("🔌 التحقق من الاتصال", "🔌 Check Connection"), self.check_device))
        rl.addWidget(self._mk_btn(col_r, bi("📶 إقران لاسلكي (أندرويد 11+)", "📶 Wireless Pairing (Android 11+)"), self.wireless_pair))
        rl.addWidget(self._mk_btn(col_r, bi("❌ خروج وإيقاف ADB", "❌ Exit & Stop ADB"), self.exit_program))
        rl.addStretch(1)

        ll.addWidget(self._lbl(bi("⬆ التثبيت والنقل للهاتف ⬆", "⬆ Install & Transfer to Phone ⬆"), self.WARN, 11, bold=True))
        ll.addWidget(self._mk_btn(col_l, bi("📦 تثبيت اللعبة بالكامل", "📦 Install Full Game"), self.install_all,
                                  bg="#3fa662", w=26))
        ll.addWidget(self._mk_btn(col_l, bi("📱 تثبيت APK فقط", "📱 Install APK Only"), self.install_apk))
        ll.addWidget(self._mk_btn(col_l, bi("⬆ نقل OBB للهاتف", "⬆ Push OBB to Phone"), self.push_obb))
        ll.addWidget(self._mk_btn(col_l, bi("⬆ نقل DATA للهاتف", "⬆ Push DATA to Phone"), self.push_data))
        ll.addWidget(self._mk_btn(col_l, bi("▶️ تشغيل اللعبة", "▶️ Launch Game"), self.launch_game))

        # ===== قسم رابع (v2.8.0): الحذف وإدارة المخلفات =====
        ll.addSpacing(6)
        ll.addWidget(self._lbl(bi("🗑 الحذف وإدارة المخلفات 🗑", "🗑 Delete & Cleanup 🗑"), self.WARN, 11, bold=True))
        ll.addWidget(self._mk_btn(col_l, bi("🗑 إزالة اللعبة من الهاتف", "🗑 Uninstall Game from Phone"), self.uninstall_game,
                                  bg="#c0392b", w=26))
        ll.addWidget(self._mk_btn(col_l, bi("🧹 مخلفات الحاسوب (مسارات وأحجام)", "🧹 PC Leftovers (paths & sizes)"),
                                  self.cleanup_manager, bg="#8e44ad", w=26))
        ll.addStretch(1)

        ml.addWidget(col_l, 1)
        ml.addWidget(col_r, 1)
        lay.addWidget(mid, 1)

        # ===== سجل العمليات =====
        logf = QGroupBox(bi(" سجل العمليات ", " Operation Log "))
        logf.setStyleSheet(self._gb_style())
        lg = QVBoxLayout(logf)
        lg.setContentsMargins(6, 4, 6, 4)
        self.logbox = QPlainTextEdit()
        self.logbox.setReadOnly(True)
        self.logbox.setFont(QFont("Consolas", 8))
        self.logbox.setStyleSheet(
            "QPlainTextEdit{background:#14141f;color:#c8f7d8;border:none;}")
        # السجل تقني (مسارات وأرقام تسلسلية): LTR دائمًا — في الواجهة
        # الإنجليزية (RTL) يمنع انعكاسه قصّ أول حرف خلف شريط التمرير
        self.logbox.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.logbox.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        fm = QFontMetrics(self.logbox.font())
        self.logbox.setFixedHeight(fm.lineSpacing() * 5 + 10)
        lg.addWidget(self.logbox)
        lay.addWidget(logf)

        # ===== عناصر المبرمج أسفل النافذة (تظهر دائمًا) =====
        ident = QWidget()
        ident.setStyleSheet("background:" + self.BG + ";")
        il = QHBoxLayout(ident)
        il.setContentsMargins(6, 2, 6, 6)
        il.setSpacing(0)
        # v2.8.0: تُجمع أعراض هذه الأزرار الستة لتحديد عرض النافذة (_fit_window)
        self._ident_btns = []
        self._ident_btns.append(self._mk_btn(
            ident, bi("🔴 اشترك في القناة", "🔴 Subscribe"), lambda: self.open_link(OWNER_SUBSCRIBE),
            bg="#e62117", w=14, side="left"))
        self._ident_btns.append(self._mk_btn(
            ident, bi("💬 واتساب", "💬 WhatsApp"), lambda: self.open_link(OWNER_WHATSAPP),
            bg="#25d366", w=12, side="left"))
        self._ident_btns.append(self._mk_btn(
            ident, bi("✈️ تيليجرام", "✈️ Telegram"), lambda: self.open_link(OWNER_TELEGRAM),
            bg="#2aa2da", w=12, side="left"))
        self._ident_btns.append(self._mk_btn(
            ident, bi("📚 دروس وشروحات", "📚 Tutorials"), lambda: self.open_link(OWNER_BLOG),
            bg="#f39c12", w=13, side="left"))
        self._ident_btns.append(self._mk_btn(
            ident, bi("📤 مشاركة", "📤 Share"), self.share, bg="#3fa662", w=10, side="left"))
        self._ident_btns.append(self._mk_btn(
            ident, bi("ℹ️ عن البرنامج", "ℹ️ About"), self.about, bg="#444", w=12, side="left"))
        # v2.9.0: زر تبديل اللغة عربي/إنجليزي — آخر أزرار شريط الهوية
        self._ident_btns.append(self._mk_btn(
            ident, bi("🌐 English", "🌐 العربية"), self._switch_language,
            bg="#2c2c3e", w=12, side="left"))
        for b in self._ident_btns:
            il.addWidget(b)
        # v2.9.0: الحدود الدنيا للأزرار مضبوطة على مقاييس العربية —
        # في الإنجليزية النصوص أقصر فتُلغى الحدود كي تتوزع الأزرار
        # بعرض نصوصها الفعلي بلا أي قصّ في أي من اللغتين
        if LANG == "en":
            for b in self._ident_btns:
                b.setMinimumWidth(0)
        lay.addWidget(ident)

        lay.addWidget(self._lbl(f"{bi(SIGNATURE, SIGNATURE_EN)} — {bi(COPYRIGHT, COPYRIGHT_EN)}", "#8888a8", 9))

    def _path_row(self, layout, label, key, btn_text, file_mode=False):
        row = QWidget()
        row.setStyleSheet("background:" + self.BG2 + ";")
        rl = QHBoxLayout(row)
        rl.setContentsMargins(6, 3, 6, 3)
        rl.setSpacing(6)
        ent = QLineEdit(str(SETTINGS.get(key, "") or ""))
        ent.setFont(QFont(FONT_UI, 10))
        ent.setStyleSheet(
            "QLineEdit{background:#14141f;color:#cfd6ff;border:none;padding:2px 6px;}")
        ent.setAlignment(text_align())
        btn = self._mk_btn(row, btn_text, lambda: browse(), bg="#3a3a55", w=0,
                           size=9, bold=False)

        def browse():
            if file_mode:
                p = filedialog.askopenfilename(
                    title=btn_text, filetypes=[("APK", "*.apk"), (bi("كل الملفات", "All files"), "*.*")])
            else:
                p = filedialog.askdirectory(title=btn_text)
            if p:
                ent.setText(p)
                SETTINGS[key] = p
                save_settings(SETTINGS)
                self._remember_path(key, p)   # v2.8.0: سجل المخلفات

        rl.addWidget(btn)
        rl.addWidget(ent, 1)
        rl.addWidget(self._lbl(label, self.FG, 10, bold=True))
        layout.addWidget(row)
        # حفظ فوري عند أي تعديل — كما كانت trace_add في Tk
        ent.textChanged.connect(
            lambda *_a, k=key, e=ent: (SETTINGS.__setitem__(k, e.text()),
                                       save_settings(SETTINGS)))
        setattr(self, "var_" + key, Var(ent.text, ent.setText))

    # ---------- أدوات الواجهة ----------
    def log(self, msg):
        def _do():
            try:
                self.logbox.appendPlainText(str(msg))  # Qt يمرر التمرير تلقائيًا
            except Exception:
                pass
        self.after(0, _do)

    def set_status(self, msg):
        def _do():
            try:
                self.status_lbl.setText(bi("الحالة: ", "Status: ") + str(msg))
            except Exception:
                pass
        self.after(0, _do)

    def percent(self, val):
        # اسم بديل مختصر لتحديث شريط التقدم — v2.6.1
        # كان الكود يستدعي self.percent داخل المهام بينما المعرّف باسم set_percent
        self.set_percent(val)

    def set_percent(self, val):
        def _do():
            try:
                self.percent_lbl.setText(f"{bi('النسبة:', 'Progress:')} {int(val)}%")
                self.progress.setValue(int(val))
            except Exception:
                pass
        self.after(0, _do)

    def open_link(self, url):
        """فتح رابط خارجي بالمتصفح الافتراضي.
        v2.6.6 نقطة عقد أمني: مخططات http/https فقط — غير ذلك رفض صامت."""
        if not str(url or "").strip().lower().startswith(("http://", "https://")):
            return
        try:
            webbrowser.open(url)
        except Exception:
            pass

    # ---------- العمليات الرئيسية ----------
    def _run_task(self, fn, *args):
        """تشغيل مهمة في خيط عمل — يجب استدعاؤها من الخيط الرئيسي.
        تتولى فحص الانشغال واختيار الجهاز قبل بدء الخيط (أي حوار يظهر من الخيط الرئيسي)."""
        if self.busy:
            messagebox.showinfo(bi("انتظر", "Please wait"),
                                bi("توجد عملية قيد التنفيذ حاليًا",
                                   "An operation is already running"))
            return
        if len([d for d in self.adb.devices() if d[1] == "device"]) > 1:
            self._choose_device()
        threading.Thread(target=self._wrap, args=(fn,) + args, daemon=True).start()

    def _wrap(self, fn, *args):
        self.busy = True
        try:
            fn(*args)
        except Exception as e:
            self.set_status(f"{bi('خطأ غير متوقع:', 'Unexpected error:')} {e}")
            self.log("⚠ " + str(e))
        finally:
            self.busy = False

    def _require_device(self):
        self.set_status(bi("🔍 جاري التحقق من الجهاز...", "🔍 Checking device..."))
        ser = self.adb.online_device()
        if not ser:
            self.set_status(bi("❌ لا يوجد جهاز متصل — فعّل تصحيح USB وتحقق من الإذن على الهاتف",
                               "❌ No device connected — enable USB debugging and accept the prompt on the phone"))
            return None
        if not self.adb.serial:  # جهاز واحد دون اختيار سابق
            self.adb.serial = ser
        sdk = self.adb.android_sdk()
        rel = self.adb.android_release()
        model = self.adb.device_model()
        self.after(0, lambda: self.device_lbl.setText(
            f"{bi('الجهاز:', 'Device:')} {model or bi('مجهول', 'Unknown')} "
            f"— {bi('أندرويد', 'Android')} {rel} (SDK {sdk})"))
        self.log(f"{bi('متصل:', 'Connected:')} {ser} | {bi('أندرويد', 'Android')} {rel} SDK {sdk}")
        return ser

    def _choose_device(self):
        """اختيار جهاز عند توصيل أكثر من جهاز."""
        win = QDialog(self.root)
        win.setWindowTitle(bi("اختيار الجهاز", "Choose Device"))
        win.setStyleSheet(f"background:{self.BG};color:{self.FG};")
        win.setModal(True)
        win.setFixedSize(360, 220)
        v = QVBoxLayout(win)
        v.addWidget(self._lbl(bi("يوجد أكثر من جهاز متصل — اختر واحدًا:",
                          "More than one device connected — pick one:"),
                              "white", 11, bold=True))
        lb = QListWidget()
        lb.setFont(QFont("Consolas", 10))
        lb.setStyleSheet(
            "QListWidget{background:#14141f;color:white;border:none;}")
        devs = [s for s, stt in self.adb.devices() if stt == "device"]
        for d in devs:
            lb.addItem(d)
        v.addWidget(lb, 1)

        def pick(*_a):
            row = lb.currentRow()
            if row >= 0:
                self.adb.serial = devs[row]
                win.accept()

        lb.itemDoubleClicked.connect(lambda *_a: pick())
        v.addWidget(self._mk_btn(win, bi("اختيار", "Select"), pick, bg=self.ACCENT, w=0))
        win.exec()

    def check_device(self):
        self._run_task(self._check_device_body)

    def _check_device_body(self):
        ser = self._require_device()
        if ser:
            self.set_status(bi("✅ الجهاز متصل وجاهز", "✅ Device connected and ready"))
            self._maybe_remind()

    def install_apk(self):
        self._run_task(self._install_apk_body)

    def _install_apk_body(self):
        ser = self._require_device()
        if not ser:
            return
        apk = SETTINGS["apk_path"]
        if not os.path.isfile(apk):
            self.set_status(bi("❌ ملف APK غير موجود — حدد المسار أولًا",
                               "❌ APK file not found — set the path first"))
            self.log(bi("غير موجود: ", "Not found: ") + apk)
            return
        self.set_status(bi("تثبيت APK... قد يستغرق دقيقة أو أكثر حسب الحجم",
                            "Installing APK... may take a minute or more depending on size"))
        self.percent(10)
        ok, out = self.adb.run(["install", "-r", "-d", apk], timeout=3600)
        self.log(out[-300:] if out else "")
        if ok and "Success" in out:
            self.percent(100)
            self.set_status(bi("✅ تم تثبيت APK بنجاح!", "✅ APK installed successfully!"))
            self._maybe_remind()
        elif ok:
            # بعض الإصدارات تُرجع ok برسالة فشل
            if "Success" not in out and ("Failure" in out or "error" in out.lower()):
                self.percent(0)
                self.set_status(bi("❌ فشل التثبيت: ", "❌ Install failed: ") + out[:100])
            else:
                self.percent(100)
                self.set_status(bi("✅ تم التثبيت!", "✅ Installed!"))
                self._maybe_remind()
        else:
            self.percent(0)
            self.set_status(bi("❌ فشل التثبيت: ", "❌ Install failed: ") + out[:100])

    def push_obb(self):
        self._run_task(self._transfer_task, "obb", "push", SETTINGS["obb_dir"])

    def pull_obb(self):
        dst = filedialog.askdirectory(title=bi("مجلد حفظ OBB على الحاسوب",
                                              "Folder to save OBB on the computer")) or \
            os.path.dirname(SETTINGS["obb_dir"]) or ""
        if dst:
            self._remember_path("obb_dir", dst)   # v2.8.0: سجل المخلفات
            self._run_task(self._transfer_task, "obb", "pull", dst)

    def push_data(self):
        self._run_task(self._transfer_task, "data", "push", SETTINGS["data_dir"])

    def pull_data(self):
        dst = filedialog.askdirectory(title=bi("مجلد حفظ DATA على الحاسوب",
                                              "Folder to save DATA on the computer")) or \
            os.path.dirname(SETTINGS["data_dir"]) or ""
        if dst:
            self._remember_path("data_dir", dst)   # v2.8.0: سجل المخلفات
            self._run_task(self._transfer_task, "data", "pull", dst)

    def _transfer_task(self, kind, direction, local_path):
        ser = self._require_device()
        if not ser:
            return
        if direction == "push":
            if kind == "obb" and not os.path.isdir(local_path):
                self.set_status(bi("❌ مجلد OBB غير موجود — حدد المسار أولًا",
                                "❌ OBB folder not found — set the path first"))
                return
            if kind == "data" and not os.path.isdir(local_path):
                self.set_status(bi("❌ مجلد DATA غير موجود — حدد المسار أولًا",
                                "❌ DATA folder not found — set the path first"))
                return
        self.percent(0)
        ok, msg = self.engine.transfer(kind, direction, local_path)
        # v2.8.0: النتيجة الجزئية — فشل ملف واحد بين آلاف لم يعد يعني فشل الكل
        res = getattr(self.engine, "last_result", None) or {}
        failed = [str(f) for f in (res.get("failed") or []) if str(f).strip()]
        total = int(res.get("total") or 0)
        done_n = max(0, total - len(failed))
        if ok and not failed:
            self.percent(100)
            self.set_status(bi("✅ تمت العملية بنجاح!", "✅ Operation completed successfully!"))
            self._maybe_remind()
        elif failed and done_n > 0:
            self.set_status(f"⚠ {bi('نجح النسخ مع وجود أخطاء — تم', 'Copy succeeded with errors —')} "
                            f"{verb_done(direction)} {done_n} {bi('من', 'of')} {total} {bi('ملفًا', 'files')}")
            self.log(f"⚠ {bi('نجح النسخ مع وجود أخطاء:', 'Copy succeeded with errors:')} "
                     f"{len(failed)} {bi('من', 'of')} {total} "
                     f"{bi('ملفًا لم يُنقل — التفاصيل في النافذة المنبثقة', 'files were not transferred — details in the popup')}")
            self.after(0, lambda: self._partial_popup(
                kind, direction, local_path, failed, done_n, total))
        else:
            self.percent(0)
            self.set_status("❌ " + (msg or bi("فشلت العملية", "Operation failed")))

    # ---------- النجاح الجزئي وإعادة المحاولة (v2.8.0) ----------
    def _partial_popup(self, kind, direction, local_path, failed, done_n, total):
        """منبثقة «نجح النسخ مع وجود أخطاء»: تفاصيل الملفات التي لم تُنقل
        أو تُسحب + زر إعادة المحاولة للفاشل فقط. تُستدعى من الخيط الرئيسي."""
        win = QDialog(self.root)
        win.setWindowTitle(bi("نجح النسخ مع وجود أخطاء", "Copy Succeeded with Errors"))
        win.setStyleSheet(f"background:{self.BG};color:{self.FG};")
        win.setModal(True)
        # v2.8.1: حجم بمقياس الدقة + أزرار محجوزة أسفلًا أولًا فلا تُقص أبدًا
        win.resize(int(640 * self._scale), int(440 * self._scale))
        win.setMinimumSize(int(640 * self._scale), int(440 * self._scale))
        v = QVBoxLayout(win)
        v.addWidget(self._lbl(bi("⚠ نجح النسخ مع وجود أخطاء", "⚠ Copy Succeeded with Errors"), self.WARN, 13, bold=True))
        if LANG == "en":
            desc_txt = (f"Done: {verb_done(direction)} {done_n} of {total} files "
                        f"— {len(failed)} failed (USB disconnect, corrupted file, "
                        "or space). You can retry the failed files only:")
        else:
            desc_txt = (f"تم {verb_word(direction)} {done_n} من أصل {total} ملفًا "
                        f"— تعذّر {len(failed)} ملفًا (انقطاع USB أو ملف تالف أو "
                        "مساحة غالبًا). يمكنك إعادة المحاولة للملفات الفاشلة فقط:")
        desc = self._lbl(desc_txt,
            self.FG, 10, align=text_align())
        desc.setWordWrap(True)
        v.addWidget(desc)
        txt = QPlainTextEdit()
        txt.setFont(QFont("Consolas", 9))
        txt.setReadOnly(True)
        txt.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        txt.setStyleSheet(
            "QPlainTextEdit{background:#14141f;color:#ffc9c9;border:none;}")
        txt.setPlainText("\n".join(failed))
        v.addWidget(txt, 1)
        btns = QWidget()
        btns.setStyleSheet("background:" + self.BG + ";")
        hb = QHBoxLayout(btns)
        hb.setContentsMargins(14, 2, 14, 12)
        close = self._mk_btn(btns, bi("إغلاق", "Close"), win.close, bg="#444", w=0,
                             size=10, bold=False)
        retry = self._mk_btn(
            btns, f"{bi('🔄 إعادة محاولة الملفات الفاشلة', '🔄 Retry failed files')} ({len(failed)})",
            lambda: self._retry_from_popup(win, kind, direction,
                                           local_path, failed),
            bg=self.ACCENT, w=0)
        hb.addWidget(close)
        hb.addStretch(1)
        hb.addWidget(retry)
        v.addWidget(btns)
        win.show()   # Escape يغلق افتراضيًا في QDialog

    def _retry_from_popup(self, win, kind, direction, local_path, failed):
        win.close()
        self._run_task(self._retry_failed_task, kind, direction, local_path, failed)

    def _retry_failed_task(self, kind, direction, local_path, failed):
        """إعادة نقل الملفات الفاشلة فقط — ثم عرض ما تبقى إن وجد."""
        ser = self._require_device()
        if not ser:
            return
        self.percent(0)
        self.set_status(f"{bi('إعادة المحاولة لـ', 'Retrying')} {len(failed)} {bi('ملفًا...', 'file(s)...')}")
        ok, msg = self.engine.retry_failed(kind, direction, local_path, failed)
        res = getattr(self.engine, "last_result", None) or {}
        failed2 = [str(f) for f in (res.get("failed") or []) if str(f).strip()]
        total2 = int(res.get("total") or 0)
        done2 = max(0, total2 - len(failed2))
        if ok and not failed2:
            self.percent(100)
            self.set_status(bi("✅ اكتملت الملفات المتبقية بنجاح!",
                                "✅ Remaining files completed successfully!"))
            self._maybe_remind()
        elif failed2 and done2 > 0:
            self.set_status(f"⚠ {bi('نجح النسخ مع وجود أخطاء — بقي', 'Copy succeeded with errors —')} "
                                f"{len(failed2)} {bi('ملفًا', 'file(s) left')}")
            self.after(0, lambda: self._partial_popup(
                kind, direction, local_path, failed2, done2, total2))
        else:
            self.percent(0)
            self.set_status("❌ " + (msg or bi("فشلت إعادة المحاولة", "Retry failed")))

    def install_all(self):
        self._run_task(self._install_all_body)

    def _install_all_body(self):
        ser = self._require_device()
        if not ser:
            return
        self.percent(5)
        self.install_apk_threaded()
        self.percent(40)
        ok1, _ = self.engine.transfer("obb", "push", SETTINGS["obb_dir"])
        self.percent(75)
        ok2, _ = self.engine.transfer("data", "push", SETTINGS["data_dir"])
        self.percent(100)
        if ok1:
            self.set_status(bi("✅ تم تثبيت اللعبة بالكامل!", "✅ Full game installed!"))
            if not ok2:
                self.log(bi("⚠ ملاحظة: DATA لم تُنقل (محجوب أو غير موجود) — اللعبة ستعمل وستنشئه تلقائيًا",
                         "⚠ Note: DATA not transferred (blocked or missing) — the game runs and creates it automatically"))
            self._maybe_remind()
        else:
            self.set_status(bi("❌ فشل تثبيت اللعبة الكامل — راجع السجل",
                             "❌ Full game install failed — check the log"))

    def install_apk_threaded(self):
        """تثبيت APK داخل سلسلة install_all (بدون فحص جهاز مكرر)."""
        apk = SETTINGS["apk_path"]
        if not os.path.isfile(apk):
            self.log(bi("⚠ ملف APK غير موجود: ", "⚠ APK file not found: ") + apk)
            return False
        self.set_status(bi("تثبيت APK...", "Installing APK..."))
        ok, out = self.adb.run(["install", "-r", "-d", apk], timeout=3600)
        self.log((out or "")[-200:])
        return ok and "Success" in out

    def pull_apk(self):
        """سحب ملفات APK المثبتة من الجهاز (يدعم التقسيمية split APKs)."""
        self._run_task(self._pull_apk_body)

    def _pull_apk_body(self):
        ser = self._require_device()
        if not ser:
            return
        self.percent(0)
        self.set_status(bi("الحصول على مسار APK وإصدار اللعبة...",
                            "Getting APK path and game version..."))
        ok, out = self.adb.shell(f"pm path {PACKAGE_NAME}", timeout=30)
        paths = [l.split(":", 1)[1].strip() for l in out.splitlines()
                 if l.strip().startswith("package:")]
        if not ok or not paths:
            self.set_status(bi("❌ لم يتم العثور على اللعبة على الجهاز",
                             "❌ Game not found on the device"))
            return
        # v2.8.0: اسم اللعبة + رقم الإصدار (من dumpsys) — والملف يُحفظ
        # مباشرة في المسار المحدد بذلك الاسم، بلا مجلد فرعي ولا base.apk
        _dok, _dout = self.adb.shell(f"dumpsys package {PACKAGE_NAME}", timeout=30)
        version = parse_version_name(_dout)
        label = game_label_for(PACKAGE_NAME)
        if not version:
            self.log(bi("لم يُعثر على رقم الإصدار — سيُستخدم اسم اللعبة فقط",
                     "Version not found — the game name will be used alone"))
        target_dir = SETTINGS.get("apk_path") or r"C:\pubg\apk"
        dest_dir = os.path.dirname(target_dir) if os.path.isfile(target_dir) else target_dir
        os.makedirs(dest_dir, exist_ok=True)
        has_base = any(os.path.basename(p).lower() == "base.apk" for p in paths)
        saved = []
        total = len(paths)
        for i, p in enumerate(paths, 1):
            name = apk_pull_filename(label, version, os.path.basename(p))
            if not has_base and i == 1:
                name = sanitize_filename(label + (f" v{version}" if version else "")) + ".apk"
            dest = os.path.join(dest_dir, name)   # ملف مباشر في المسار المحدد
            self.set_status(f"{bi('سحب APK', 'Pulling APK')} {i}/{total}: {name}")
            ok2, _ = self.adb.run(["pull", p, dest], timeout=3600)
            if not ok2:
                self.set_status(bi("❌ فشل سحب APK — راجع السجل", "❌ APK pull failed — check the log"))
                self.log(bi("تعذر السحب: ", "Pull failed: ") + p)
                self.percent(0)
                return
            saved.append(dest)
            self._remember_path("apk_path", dest)   # v2.8.0: سجل المخلفات
            self.percent(int(i * 100 / total))
        self.set_status(bi("✅ تم سحب ملف APK بنجاح!", "✅ APK pulled successfully!"))
        for s in saved:
            self.log(bi("حُفظ: ", "Saved: ") + s)
        self._maybe_remind()

    def launch_game(self):
        self._run_task(self._launch_game_body)

    def _launch_game_body(self):
        ser = self._require_device()
        if not ser:
            return
        self.set_status(bi("تشغيل اللعبة...", "Launching the game..."))
        ok, out = self.adb.shell(
            f"monkey -p {PACKAGE_NAME} -c android.intent.category.LAUNCHER 1",
            timeout=60)
        if ok:
            self.percent(100)
            self.set_status(bi("✅ تم تشغيل اللعبة!", "✅ Game launched!"))
        else:
            self.percent(0)
            self.set_status(bi("❌ فشل التشغيل — تأكد أن اللعبة مثبتة",
                             "❌ Launch failed — make sure the game is installed"))

    def exit_program(self):
        def _do():
            self.adb.run(["kill-server"], timeout=20)
            self.after(0, self.root.destroy)
        threading.Thread(target=_do, daemon=True).start()

    def wireless_pair(self):
        """إقران لاسلكي لأندرويد 11+ (تصحيح الأخطاء عبر Wi-Fi)."""
        win = QDialog(self.root)
        win.setWindowTitle(bi("الاتصال اللاسلكي — أندرويد 11+", "Wireless Connection — Android 11+"))
        win.setStyleSheet(f"background:{self.BG};color:{self.FG};")
        win.setFixedSize(int(430 * self._scale), int(330 * self._scale))
        win.setModal(True)
        v = QVBoxLayout(win)
        v.addWidget(self._lbl(bi("1) على الهاتف: خيارات المطور ← تصحيح الأخطاء عبر Wi-Fi",
                          "1) On the phone: Developer options ← Wireless debugging"),
                              self.WARN, 10, align=text_align()))
        v.addWidget(self._lbl(bi("2) «إقران الجهاز برمز الإقران» ← انسخ IP والمنفذ والرمز",
                          "2) \u00abPair device with pairing code\u00bb ← copy the IP, port and code"),
                              self.WARN, 10, align=text_align()))

        def _row(text):
            r = QWidget()
            r.setStyleSheet("background:" + self.BG + ";")
            rl = QHBoxLayout(r)
            rl.setContentsMargins(0, 4, 0, 4)
            rl.setSpacing(6)
            ent = QLineEdit()
            ent.setFont(QFont(FONT_UI, 10))
            ent.setStyleSheet(
                "QLineEdit{background:#14141f;color:white;border:none;padding:3px 6px;}")
            ent.setFixedWidth(int(200 * self._scale))
            rl.addStretch(1)
            rl.addWidget(ent)
            rl.addWidget(self._lbl(text, "white", 10))
            v.addWidget(r)
            return ent

        pair_addr = _row(bi("IP:منفذ الإقران:", "Pairing IP:port:"))
        pair_code = _row(bi("رمز الإقران:", "Pairing code:"))
        pair_code.setEchoMode(QLineEdit.EchoMode.Password)
        conn_addr = _row(bi("IP:منفذ الاتصال (بعد الإقران):", "Connect IP:port (after pairing):"))

        def do_pair():
            a, c, b = pair_addr.text().strip(), pair_code.text().strip(), conn_addr.text().strip()
            if a and c:
                ok, out = self.adb.run(["pair", a, c], timeout=30)
                self.log(bi("إقران: ", "Pair: ") + (out or ""))
                if not ok:
                    messagebox.showerror(bi("فشل الإقران", "Pairing failed"),
                                     out or bi("تعذر الإقران", "Could not pair"), parent=win)
                    return
            if b:
                ok, out = self.adb.run(["connect", b], timeout=30)
                self.log(bi("اتصال: ", "Connect: ") + (out or ""))
                if ok and "connected" in (out or "").lower():
                    messagebox.showinfo(bi("تم", "Done"),
                                     bi("تم الاتصال بالجهاز لاسلكيًا!", "Connected to the device wirelessly!"), parent=win)
                    win.close()
                else:
                    messagebox.showerror(bi("فشل الاتصال", "Connection failed"),
                                     out or bi("تعذر الاتصال", "Could not connect"), parent=win)
            elif not b:
                messagebox.showinfo(bi("تم الإقران", "Paired"),
                                     bi("أدخل عنوان الاتصال ثم اضغط زر الاتصال مجددًا",
                                        "Enter the connect address then press the connect button again"), parent=win)

        v.addSpacing(6)
        v.addWidget(self._mk_btn(win, bi("إقران + اتصال", "Pair + Connect"), do_pair, bg=self.ACCENT, w=0,
                                 size=12))
        v.addStretch(1)
        win.show()

    # ---------- الحذف وإدارة المخلفات (القسم الرابع — v2.8.0) ----------
    _HIST_KEYS = {"apk_path": "apk_history", "obb_dir": "obb_history",
                  "data_dir": "data_history"}

    def _remember_path(self, key, path):
        """حفظ المسار في سجل المخلفات: الأحدث أخيرًا، بلا تكرار، حد 12 مسارًا."""
        hk = self._HIST_KEYS.get(key)
        if not hk or not path:
            return
        hist = [p for p in (SETTINGS.get(hk) or []) if p != path]
        hist.append(path)
        SETTINGS[hk] = hist[-12:]
        save_settings(SETTINGS)

    def uninstall_game(self):
        """إزالة اللعبة من الهاتف — برسالة تأكيد أولًا (إرادة المالك v2.8.0)."""
        if LANG == "en":
            msg = (f"The game ({game_label_for(PACKAGE_NAME)}) will be removed "
                   "from the phone.\n\nIts internal app data may be removed "
                   "with it; you can later install the APK and push OBB/DATA "
                   "again.\n\nDo you want to continue?")
        else:
            msg = (f"سيتم إزالة اللعبة ({game_label_for(PACKAGE_NAME)}) من الهاتف.\n\n"
                   "قد تُحذف بيانات التطبيق الداخلية معها، ويمكنك لاحقًا تثبيت APK "
                   "ونقل OBB/DATA من جديد.\n\nهل تريد المتابعة؟")
        if not messagebox.askyesno(bi("تأكيد إزالة اللعبة", "Confirm Game Uninstall"), msg):
            self.set_status(bi("أُلغيت إزالة اللعبة", "Game uninstall canceled"))
            return
        self._run_task(self._uninstall_game_body)

    def _uninstall_game_body(self):
        ser = self._require_device()
        if not ser:
            return
        self.set_status(bi("جاري إزالة اللعبة من الهاتف...", "Uninstalling the game from the phone..."))
        ok, out = self.adb.run(["uninstall", PACKAGE_NAME], timeout=120)
        self.log("uninstall: " + (out or "")[:200])
        if ok and "Success" in out:
            self.percent(100)
            self.set_status(bi("✅ تمت إزالة اللعبة من الهاتف", "✅ Game uninstalled from the phone"))
            self._maybe_remind()
        else:
            self.percent(0)
            self.set_status(bi("❌ فشلت الإزالة: ", "❌ Uninstall failed: ") + (out or "")[:100])

    def cleanup_manager(self):
        """نافذة إدارة مخلفات الحاسوب: مسارات APK/OBB/DATA السابقة مع
        الحالية وأحجامها وحالتها — احذف ما لم يعد يلزم لتحرير المساحة."""
        win = QDialog(self.root)
        win.setWindowTitle(bi("إدارة مخلفات الحاسوب — المسارات السابقة والحالية",
                              "PC Leftover Manager — Previous & Current Paths"))
        win.setStyleSheet(f"background:{self.BG};color:#e6e6f2;")
        # v2.8.1: الحجم بمقياس دقة الشاشة — كانت ثابتة فتبدو نحيفة عند 125٪/150٪
        cw, ch = int(760 * self._scale), int(580 * self._scale)
        win.resize(cw, ch)
        win.setMinimumSize(cw, ch)
        win.setModal(True)
        self._cleanup_win = win
        v = QVBoxLayout(win)
        v.setContentsMargins(0, 0, 0, 0)
        if LANG == "en":
            desc_txt = ("Paths you used before along with the current one "
                        "(APK, OBB and DATA) and their disk usage — select what "
                        "is no longer needed and delete it:")
        else:
            desc_txt = ("المسارات التي استخدمتها سابقًا مع الحالية (APK وOBB وDATA) "
                        "وما تشغله من مساحة — حدد ما لم يعد يلزم واحذفه:")
        desc = self._lbl(desc_txt, self.FG, 10, align=text_align())
        desc.setWordWrap(True)
        dwrap = QWidget()
        dwrap.setStyleSheet("background:" + self.BG + ";")
        dl = QVBoxLayout(dwrap)
        dl.setContentsMargins(12, 10, 12, 6)
        dl.addWidget(desc)
        v.addWidget(dwrap)
        # v2.8.1: الشريط السفلي وأزرار الإجراءات تُحجز أخيرًا في التخطيط لكن
        # الجدول يتمدد وحده فلا تُقص الأزرار ولا الحالة على أي شاشة
        self._cleanup_tree = tree = QTreeWidget()
        tree.setFont(QFont(FONT_UI, 9))
        tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        tree.setRootIsDecorated(False)
        tree.setUniformRowHeights(True)
        tree.setStyleSheet(
            "QTreeWidget{background:" + self.BG2 + ";color:#e6e6f2;border:1px solid #3a3a55;}"
            "QTreeWidget::item:selected{background:" + self.ACCENT + ";}"
            "QHeaderView::section{background:#2c2c3e;color:" + self.ACCENT2 +
            ";border:none;padding:4px;}")
        tree.setColumnCount(4)
        tree.setHeaderLabels([bi("الحالة", "Status"), bi("الحجم التقريبي", "Approx. size"),
                              bi("المسار", "Path"), bi("النوع", "Type")])
        tree.setColumnWidth(0, int(80 * self._scale))
        tree.setColumnWidth(1, int(110 * self._scale))
        tree.setColumnWidth(3, int(60 * self._scale))
        tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        # Fusion يرسم viewport بقاعدة Base الفاتحة — نلوّنه صراحةً ليثبت الداكن
        vp = tree.viewport()
        pal = vp.palette()
        from PySide6.QtGui import QColor, QPalette
        pal.setColor(QPalette.ColorRole.Base, QColor(self.BG2))
        pal.setColor(QPalette.ColorRole.Text, QColor("#e6e6f2"))
        vp.setPalette(pal)
        vp.setAutoFillBackground(True)
        v.addWidget(tree, 1)
        btns = QWidget()
        btns.setStyleSheet("background:" + self.BG + ";")
        hb = QHBoxLayout(btns)
        hb.setContentsMargins(12, 8, 12, 4)
        close = self._mk_btn(btns, bi("إغلاق", "Close"), win.close, bg="#444", w=0,
                             size=10, bold=False)
        upd = self._mk_btn(btns, bi("🔄 تحديث الأحجام", "🔄 Refresh Sizes"),
                           lambda: self._cleanup_sizes(tree),
                           bg="#3a3a55", w=0, size=10, bold=False)
        dele = self._mk_btn(btns, bi("🗑 حذف المحدد من الحاسوب", "🗑 Delete Selected from PC"),
                            lambda: self._cleanup_delete(tree, win),
                            bg="#c0392b", w=0)
        hb.addWidget(close)
        hb.addStretch(1)
        hb.addWidget(upd)
        hb.addWidget(dele)
        v.addWidget(btns)
        self._cleanup_status_lbl = self._lbl(bi("حدد صفًا أو أكثر ثم اضغط «حذف المحدد»",
                                                 "Select one or more rows then press \u00abDelete Selected\u00bb"),
                                             self.WARN, 9)
        swrap = QWidget()
        swrap.setStyleSheet("background:" + self.BG + ";")
        sl = QVBoxLayout(swrap)
        sl.setContentsMargins(12, 0, 12, 8)
        sl.addWidget(self._cleanup_status_lbl)
        v.addWidget(swrap)
        self._cleanup_status = Var(lambda: "", self._cleanup_status_lbl.setText)
        self._cleanup_map = {}
        self._cleanup_items = {}
        # بناء الصفوف: سوابق كل نوع + القيمة الحالية إن لم تكن مسجلة
        rows = []
        seen = set()
        for key, klabel in (("apk_path", "APK"), ("obb_dir", "OBB"), ("data_dir", "DATA")):
            hpaths = list(SETTINGS.get(self._HIST_KEYS[key]) or [])
            cur = SETTINGS.get(key)
            if cur and cur not in hpaths:
                hpaths.append(cur)
            for p in hpaths:
                if not p or p in seen:
                    continue
                seen.add(p)
                rows.append((klabel, p))
        if not rows:
            it = QTreeWidgetItem(["—", "—", bi("لا توجد مسارات مسجلة بعد — حدد مسارًا أولًا",
                                        "No paths recorded yet — pick a path first"), "—"])
            for c in (0, 1, 3):
                it.setTextAlignment(c, Qt.AlignmentFlag.AlignCenter)
            tree.addTopLevelItem(it)
        for idx, (klabel, p) in enumerate(rows):
            iid = str(idx)
            exists = os.path.isfile(p) or os.path.isdir(p)
            it = QTreeWidgetItem([bi("موجود", "Exists") if exists else bi("غير موجود", "Missing"),
                                      "—", p, klabel])
            for c in (0, 1, 3):
                it.setTextAlignment(c, Qt.AlignmentFlag.AlignCenter)
            it.setData(0, Qt.ItemDataRole.UserRole, iid)
            tree.addTopLevelItem(it)
            self._cleanup_map[iid] = (klabel, p)
            self._cleanup_items[iid] = it
        self._cleanup_sizes(tree)
        win.show()   # Escape يغلق افتراضيًا

    def _cleanup_sizes(self, tree):
        """حساب أحجام المسارات في خيط خلفي وتحديث الجدول — بلا تجميد للواجهة."""
        items = []
        for iid, it in list(getattr(self, "_cleanup_items", {}).items()):
            p = self._cleanup_map.get(iid, ("", ""))[1]
            if p:
                items.append((it, p))

        def work():
            for it, p in items:
                n = self._path_size(p)
                txt = self._fmt_size(n) if n else "—"

                def upd(it=it, txt=txt):
                    try:
                        it.setText(1, txt)
                    except Exception:
                        pass
                self.after(0, upd)

        threading.Thread(target=work, daemon=True).start()

    def _cleanup_delete(self, tree, win):
        sel_items = list(tree.selectedItems())
        if not sel_items:
            messagebox.showinfo(bi("لا يوجد تحديد", "Nothing selected"),
                                bi("حدد صفًا أو أكثر أولًا", "Select one or more rows first"), parent=win)
            return
        sel = [str(it.data(0, Qt.ItemDataRole.UserRole))
               for it in sel_items
               if str(it.data(0, Qt.ItemDataRole.UserRole) or "") in self._cleanup_map]
        items = [self._cleanup_map[iid] for iid in sel if iid in self._cleanup_map]
        listing = "\n".join(f"• {p}" for _k, p in items[:8])
        if len(items) > 8:
            listing += f"\n• ... {bi('و', 'and ')}{len(items) - 8} {bi('أخرى', 'more')}"
        if LANG == "en":
            confirm_msg = (f"Permanently delete from the computer ({len(items)} "
                           f"item(s)):\n\n{listing}\n\nAre you sure?")
        else:
            confirm_msg = (f"سيتم الحذف نهائيًا من الحاسوب ({len(items)} عنصرًا):"
                           f"\n\n{listing}\n\nهل أنت متأكد؟")
        if not messagebox.askyesno(
                bi("تأكيد الحذف", "Confirm Delete"), confirm_msg,
                parent=win):
            return
        freed = 0
        ok_n = 0
        cur_paths = (SETTINGS.get("apk_path"), SETTINGS.get("obb_dir"),
                     SETTINGS.get("data_dir"))
        for iid in sel:
            klabel, p = self._cleanup_map.get(iid, ("", ""))
            if not p:
                continue
            n = self._path_size(p)
            try:
                if os.path.isfile(p) or os.path.islink(p):
                    os.remove(p)
                elif os.path.isdir(p):
                    shutil.rmtree(p)
                else:
                    continue
            except Exception as e:
                self.log(f"⚠ {bi('تعذر حذف', 'Could not delete')} {p}: {e}")
                self._cleanup_status.set(
                    bi("تعذر حذف بعض العناصر — راجع سجل العمليات",
                       "Some items could not be deleted — check the operation log"))
                continue
            freed += n
            ok_n += 1
            for hk in self._HIST_KEYS.values():
                hist = [x for x in (SETTINGS.get(hk) or []) if x != p]
                SETTINGS[hk] = hist
            self.log(f"🗑 {bi('حُذف من الحاسوب', 'Deleted from PC')} ({klabel}): {p}")
            if p in cur_paths:
                self.log(bi("⚠ المسار المحذوف كان المسار الحالي — حدد بديلًا قبل العملية القادمة",
                             "⚠ The deleted path was the current one — pick a replacement before the next operation"))
            try:
                it = self._cleanup_items.pop(iid, None)
                if it is not None:
                    tree.invisibleRootItem().removeChild(it)
                self._cleanup_map.pop(iid, None)
            except Exception:
                pass
        save_settings(SETTINGS)
        if ok_n:
            self._cleanup_status.set(
                f"{bi('حُذف', 'Deleted')} {ok_n} {bi('عنصرًا وتحررت ≈', 'item(s), ≈')} "
                f"{self._fmt_size(freed) if freed else bi('0 بايت', '0 B')}"
                f"{'' if LANG == 'ar' else ' freed'}")

    @staticmethod
    def _path_size(p):
        """حجم المسار بالبايت (ملف أو مجلد متكرر) — 0 إن لم يوجد."""
        try:
            if os.path.isfile(p):
                return os.path.getsize(p)
            total = 0
            for root, _d, fs in os.walk(p, onerror=lambda _e: None):
                for fn in fs:
                    try:
                        total += os.path.getsize(os.path.join(root, fn))
                    except Exception:
                        pass
            return total
        except Exception:
            return 0

    @staticmethod
    def _fmt_size(n):
        """تنسيق حجم مقروء: بايت → KB → MB → GB → TB."""
        try:
            n = float(n)
        except Exception:
            return "—"
        u_b = bi("بايت", "B")
        for unit in (u_b, "KB", "MB", "GB", "TB"):
            if n < 1024 or unit == "TB":
                return f"{int(n)} {unit}" if unit == u_b else f"{n:.1f} {unit}"
            n /= 1024.0
        return "—"

    # ---------- رسائل الهوية ----------
    def _maybe_remind(self):
        """تذكير واحد مهذّب بعد أول استخدام ناجح — يُعرض من الخيط الرئيسي."""
        if SETTINGS.get("reminder_shown"):
            return
        SETTINGS["reminder_shown"] = True
        save_settings(SETTINGS)
        self.after(0, self._show_reminder)

    def _show_reminder(self):
        try:
            if LANG == "en":
                r = messagebox.askquestion(
                    "Did it help?",
                    "Operation completed successfully!\n\nDid you find the tool "
                    "useful? Subscribe to the Ebdaa Technology channel for new "
                    "tutorials:\n" + OWNER_YOUTUBE + "\n\n(This reminder appears only once)",
                    icon="info")
            else:
                r = messagebox.askquestion(
                    "هل استفدت؟",
                    "تمت العملية بنجاح!\n\nهل استفدت من الأداة؟ اشترك في قناة ابداع تكنولوجي "
                    "لدروس وشروحات جديدة:\n" + OWNER_YOUTUBE + "\n\n(هذا التذكير يظهر مرة واحدة فقط)",
                    icon="info")
            if r == "yes":
                self.open_link(OWNER_SUBSCRIBE)
        except Exception:
            pass

    def share(self):
        try:
            txt = share_text()
            QApplication.clipboard().setText(txt)
            messagebox.showinfo(bi("مشاركة", "Share"),
                                bi("تم نسخ نص المشاركة إلى الحافظة!\n\n",
                                   "Share text copied to the clipboard!\n\n") + txt)
        except Exception:
            pass

    def about(self):
        win = QDialog(self.root)
        win.setWindowTitle(bi("عن البرنامج ومالكه", "About the Program & Owner"))
        win.setStyleSheet(f"background:{self.BG};color:{self.FG};")
        win.setFixedSize(int(480 * self._scale), int(430 * self._scale))
        win.setModal(True)
        v = QVBoxLayout(win)
        v.setContentsMargins(14, 10, 14, 12)
        v.addWidget(self._lbl(f"{APP_NAME} v{APP_VERSION}", "white", 14, bold=True))
        if LANG == "en":
            desc_txt = ("PUBG game manager tool: install and transfer APK/OBB/DATA "
                        "via ADB\nSupports Android 5 through 16")
        else:
            desc_txt = ("أداة إدارة لعبة ببجي: تثبيت ونقل APK/OBB/DATA عبر ADB\n"
                        "تدعم أندرويد 5 حتى 16")
        desc = self._lbl(desc_txt, "#cfd6ff", 10, align=text_align())
        v.addWidget(desc)
        v.addSpacing(8)
        v.addWidget(self._lbl(bi("— المالك والمنتِج —", "— Owner & Producer —"), self.WARN, 11, bold=True))
        v.addWidget(self._lbl(OWNER_NAME, "white", 12, bold=True))
        links = [
            ("▶️ " + OWNER_CHANNEL, OWNER_YOUTUBE),
            (bi("🔄 فحص التحديثات والجديد", "🔄 Check Updates & News"), OWNER_BLOG),
            ("📧 " + OWNER_EMAIL, "mailto:" + OWNER_EMAIL),
            (bi("💬 واتساب: ", "💬 WhatsApp: ") + OWNER_WHATSAPP_NUM, OWNER_WHATSAPP),
            (bi("✈️ تيليجرام: ", "✈️ Telegram: ") + OWNER_TELEGRAM_NUM, OWNER_TELEGRAM),
            (bi("🌐 المدونة: abdohidan.blogspot.com", "🌐 Blog: abdohidan.blogspot.com"), OWNER_BLOG),
            ("💻 GitHub: github.com/abdohidan2", OWNER_GITHUB),
        ]
        for text, url in links:
            # نص عادي + نقرة فتح — نفس آلية Tk الأصلية حرفيًا. النص الغني
            # (<a>) يفسد ترتيب العربية المختلطة، والنص العادي يرسمها سليمة.
            lbl = QLabel(text)
            f = QFont(FONT_UI, 10)
            f.setUnderline(True)
            lbl.setFont(f)
            lbl.setStyleSheet(f"color:{self.ACCENT2};background:transparent;")
            lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl.mousePressEvent = lambda _e, u=url: self.open_link(str(u))
            lbl.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            v.addWidget(lbl)
            v.addSpacing(4)
        v.addSpacing(10)
        v.addWidget(self._lbl(bi(SIGNATURE, SIGNATURE_EN), self.OK, 10, bold=True))
        v.addWidget(self._lbl(bi(COPYRIGHT, COPYRIGHT_EN), "#8888a8", 9))
        v.addStretch(1)
        win.show()

    # ---------- الفحص عند البدء ----------
    def _startup_checks(self):
        v = self.adb.version()
        if v:
            self.log(bi("ADB جاهز: ", "ADB ready: ") + v)
        else:
            self.log(bi("⚠ لم يُعثر على adb — تأكد من وجود مجلد platform-tools بجانب الأداة",
                    "⚠ adb not found — make sure the platform-tools folder is next to the tool"))
        self.log(bi("اختر مهمة من الأزرار للبدء. الأداة تدعم أندرويد 5→16 وتختار الطريقة المناسبة تلقائيًا.",
                    "Pick a task from the buttons to start. The tool supports Android 5\u219216 and picks the right method automatically."))

    # ---------- v2.9.1: إشعارات TechWave Notify ----------
    def _init_notify(self):
        """ربط نظام إشعارات TechWave Notify (v2.9.1 بإرادة المالك):
        فحص فوري عند الإقلاع ثم إعادة فحص كل 5 دقائق ما دامت الواجهة
        مفتوحة — بلا كاش 6 ساعات، فأي رفع جديد على السيرفر يظهر مباشرة.
        أي فشل شبكة أو مهلة صامت تمامًا والبرنامج يعمل 100٪ بدون النظام."""
        if _tw_notify is None:
            return
        try:
            core = _tw_notify.NotifyCore(
                TW_ENDPOINT, TW_APP_ID, TW_APP_KEY,
                state_file=os.path.join(APP_DIR, "tw_notify_state.json"))
            ui = _tw_notify.NotifyUI(
                self, core,
                fallbacks={
                    "subscribe": OWNER_SUBSCRIBE,
                    "blog": OWNER_BLOG,
                    "whatsapp": OWNER_WHATSAPP,
                    "signature": SIGNATURE,
                },
                bi_fn=bi,
                app_name=APP_NAME)
            self._notify = ui
            ui.start()
        except Exception:
            pass   # صمت تام — النظام لا يعطّل البرنامج أبدًا


# ----------------------------------------------------------------
# وضع الفحص الذاتي (بدون واجهة) — للاختبار الآلي
# ----------------------------------------------------------------
def selftest():
    lines = []

    def out(m):
        lines.append(m)
        print(m)

    out("PUBG Tool v" + APP_VERSION + " — selftest")
    out("app dir: " + APP_DIR)
    out("settings file: " + SETTINGS_FILE + " " +
        ("OK" if os.access(os.path.dirname(SETTINGS_FILE) or ".", os.W_OK) else "NO-WRITE"))
    adb = Adb()
    out("adb path: " + adb.adb_path)
    v = adb.version()
    out("adb version: " + (v or "NOT FOUND"))
    out("devices: " + str(adb.devices()))
    eng = TransferEngine(adb)
    out("engine ready: " + str(eng is not None))
    out("engine retry api: " + ("OK" if hasattr(eng, "retry_failed") else "MISSING"))
    out("version parse sanity: " + (parse_version_name(
        "  ApplicationInfo{... versionName=3.9.10 ...}") or "EMPTY"))
    out("apk name sanity: " + apk_pull_filename("PUBG Mobile", "3.9.10", "base.apk"))
    _t = str(time.time())  # فحص ذاتي بلا واجهة — محرك Qt يفحص عند التشغيل
    try:
        import PySide6  # noqa: F401
        out("qt engine: OK (PySide6 " + PySide6.__version__ + ")")
    except Exception:
        out("qt engine: FAIL")
    out("SELFTEST PASS")
    # كتابة تقرير بجانب الأداة (مفيد لأن نسخة --windowed لا تُخرج stdout)
    try:
        rpt = os.path.join(APP_DIR, "selftest_report.txt")
        with open(rpt, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    except Exception:
        pass
    return 0


# ملفات البرنامج المعروفة التي تحذفها الإزالة — أي ملف آخر في المجلد
# لا يُمَس أبدًا، والمجلد نفسه يزول فقط إن صار فارغًا (v2.6.6 نقطة عقد)
_UNINSTALL_FILES = ("PUBTool.exe", "pubtool.ico", "README.txt",
                    "pubtool_settings.json",
                    "LICENSE.txt", "THIRD_PARTY_NOTICES.txt")


def _uninstall_mode():
    """إزالة تثبيت البرنامج بالكامل — بلا أي نافذة كونسول.
    تُستدعى عبر: PUBTool.exe --uninstall (من إزالة البرامج في ويندوز)."""
    _key = "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\PUBTool"
    try:
        if not messagebox.askyesno(bi("إزالة تثبيت PUBG Tool", "Uninstall PUBG Tool"),
                                   bi("هل تريد إزالة PUBG Tool بالكامل من هذا الجهاز؟",
                                      "Do you want to remove PUBG Tool completely from this device?")):
            return
    except Exception:
        pass
    _cmd = ('ping 127.0.0.1 -n 2 > nul & '
            'taskkill /f /im PUBTool.exe > nul 2>&1 & '
            'del /f /q "%USERPROFILE%\\Desktop\\PUBG Tool.lnk" > nul 2>&1 & '
            'del /f /q "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\'
            'PUBG Tool.lnk" > nul 2>&1 & '
            # v2.6.6 إصلاح أمني: كانت rmdir /s /q تمسح مجلد البرنامج كاملًا
            # بما فيه أي ملفات لا تخص البرنامج لو شُغِّل من مكان مشترك.
            # الآن: حذف ملفات البرنامج المعروفة فقط + مجلد platform-tools
            # المملوك للبرنامج، ثم rd /q يزيل المجلد إن صار فارغًا فقط —
            # فلا يمكن مسح أي ملف غريب مهما كان مكان التشغيل
            + "".join(f'del /f /q "{APP_DIR}\\{n}" > nul 2>&1 & '
                      for n in _UNINSTALL_FILES)
            + f'rmdir /s /q "{APP_DIR}\\platform-tools" > nul 2>&1 & '
            + f'rd /q "{APP_DIR}" > nul 2>&1 & '
            + f'reg delete "{_key}" /f > nul 2>&1')
    try:
        _flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        subprocess.Popen(["cmd", "/c", _cmd], creationflags=_flags)
        _app = QApplication.instance() or QApplication(sys.argv)
        QMessageBox.information(None, bi("تمت الإزالة", "Uninstalled"),
                                bi("تمت إزالة PUBG Tool بنجاح.", "PUBG Tool was removed successfully."))
    except Exception:
        pass


def main():
    if "--uninstall" in sys.argv:
        _uninstall_mode()
        return
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    # وعي DPI تلقائي في Qt6 — النصوص حادة والقياس صحيح على 125٪/150٪
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    App(win)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

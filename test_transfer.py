#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================
  اختبارات محرك النقل المتوازي (v2.6.7) — بلا جهاز حقيقي
  + النتيجة الجزئية وإعادة المحاولة وتسمية APK (v2.8.0)
  python -m unittest test_transfer -v
================================================================
  من إنتاج قناة ابداع تكنولوجي — TechWavehard
  © 2026 عبد الرقيب حيدان
"""

import os
import shutil
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubg_tool as pt


class FakeAdb:
    """adb وهمي: يسجل أوامر shell ويؤدي push/pull فعليًا على القرص —
    مسارات الجهاز الوهمية (/sdcard/...) تُسندها إلى مجلد تجريبي محلي."""

    def __init__(self, fail_substrings=None, delay=0.0, find_result=""):
        self.shell_calls = []
        self.push_calls = []
        self.pull_calls = []
        self.fail = fail_substrings or []
        self.delay = delay
        self.find_result = find_result
        self.root = tempfile.mkdtemp(prefix="fake_dev_")
        self._lock = threading.Lock()

    def _map(self, p):
        return os.path.join(self.root, str(p).lstrip("/").replace("\\", "/"))

    def shell(self, cmd, timeout=30):
        with self._lock:
            self.shell_calls.append(str(cmd))
        if str(cmd).startswith("find "):
            return True, self.find_result
        return True, ""

    def run(self, args, timeout=600, check=False):
        time.sleep(self.delay)
        a = [str(x) for x in args]
        with self._lock:
            if a[0] == "push":
                self.push_calls.append((a[1], a[2]))
                src, dst = a[1], self._map(a[2])   # dst مسار جهاز وهمي
                bad = any(s in a[2] for s in self.fail)
            else:
                self.pull_calls.append((a[1], a[2]))
                src, dst = a[1], a[2]              # dst مسار حاسوبي حقيقي
                bad = any(s in a[1] for s in self.fail)
        if bad:
            return False, "simulated failure"
        if os.path.isdir(dst):
            return True, ""          # سحب مجلد كامل — محاكاة نجاح بلا ملف
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        # push: نسخ المحتوى الحقيقي؛ pull: محاكاة ببايتات ثابتة
        if a[0] == "push" and os.path.isfile(a[1]):
            shutil.copy2(a[1], dst)
        else:
            with open(dst, "wb") as f:
                f.write(b"remote-data")
        return True, ""


def make_engine(adb):
    events = {"status": [], "percent": [], "log": []}
    eng = pt.TransferEngine(adb,
                            status_cb=events["status"].append,
                            percent_cb=events["percent"].append,
                            log_cb=events["log"].append)
    return eng, events


def make_source(tmp, n=12, subdirs=3):
    """مجلد مصدر بملفات متعددة في مجلدات فرعية متداخلة."""
    src = os.path.join(tmp, "com.test.game")
    for i in range(n):
        d = os.path.join(src, f"sub{i % subdirs}", f"deep{i % 2}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"f{i}.bin"), "wb") as f:
            f.write(bytes([i]) * 100)
    return src


class TestParallelPush(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pt_push_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_push_folder_parallel_transfers_all(self):
        src = make_source(self.tmp, n=12)
        adb = FakeAdb()
        eng, ev = make_engine(adb)
        ok = eng._push_folder(src, "/sdcard/x", "TEST")
        self.assertTrue(ok)
        self.assertEqual(len(adb.push_calls), 12)
        # كل ملف وصل بمكانه الصحيح ومحتواه سليم
        for root, _d, fnames in os.walk(src):
            for fn in fnames:
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, os.path.dirname(src)).replace("\\", "/")
                dst = "/sdcard/x/" + rel
                found = [p for _s, p in adb.push_calls if p == dst]
                self.assertTrue(found, "missing push for " + dst)
        # المجلدات الهدف أُنشئت دفعة واحدة — نداءات mkdir قليلة
        mkdirs = [c for c in adb.shell_calls if c.startswith("mkdir -p")]
        self.assertLessEqual(len(mkdirs), 2)   # ~4 مجلدات → دفعة واحدة

    def test_push_reports_failure_and_continues(self):
        src = make_source(self.tmp, n=10)
        adb = FakeAdb(fail_substrings=["f3.bin", "f7.bin"])
        eng, ev = make_engine(adb)
        ok = eng._push_folder(src, "/sdcard/x", "TEST")
        self.assertFalse(ok)                    # فشل ملفان
        self.assertEqual(len(adb.push_calls), 10)   # الباقي حُاول نقله كلها
        self.assertTrue(any("فشل" in m for m in ev["log"]))
        transferred = sum(1 for _s, _d in adb.push_calls)
        self.assertEqual(transferred, 10)

    def test_progress_reaches_100_from_transfer_thread(self):
        src = make_source(self.tmp, n=8)
        adb = FakeAdb()
        eng, ev = make_engine(adb)
        eng._push_folder(src, "/sdcard/x", "TEST")
        self.assertEqual(ev["percent"][-1], 100)
        self.assertGreater(len(ev["status"]), 0)

    def test_parallel_is_actually_parallel(self):
        src = make_source(self.tmp, n=8)
        # 8 ملفات × 0.15 ثانية = 1.2 ثانية تسلسليًا؛ 4 خيوط ≈ 0.3-0.5 ثانية
        adb = FakeAdb(delay=0.15)
        eng, ev = make_engine(adb)
        t0 = time.time()
        eng._push_folder(src, "/sdcard/x", "TEST")
        elapsed = time.time() - t0
        self.assertLess(elapsed, 0.95, "النقل المتوازي لا يعمل؟")


class TestParallelPull(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pt_pull_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_pull_folder_parallel_transfers_all(self):
        remote = "/sdcard/Android/obb/com.test.game"
        listing = "\n".join(f"{remote}/sub{i}/f{i}.bin" for i in range(6))
        adb = FakeAdb(find_result=listing)
        eng, ev = make_engine(adb)
        dest = os.path.join(self.tmp, "out")
        ok = eng._pull_folder(remote, dest, "TEST")
        self.assertTrue(ok)
        self.assertEqual(len(adb.pull_calls), 6)
        for i in range(6):
            p = os.path.join(dest, f"sub{i}", f"f{i}.bin")
            self.assertTrue(os.path.isfile(p), "missing " + p)
        self.assertEqual(ev["percent"][-1], 100)

    def test_pull_failure_keeps_others(self):
        remote = "/data/data/com.test.game"
        listing = "\n".join(f"{remote}/f{i}.db" for i in range(5))
        adb = FakeAdb(find_result=listing, fail_substrings=["f2.db"])
        eng, ev = make_engine(adb)
        dest = os.path.join(self.tmp, "out")
        ok = eng._pull_folder(remote, dest, "TEST")
        self.assertFalse(ok)
        self.assertEqual(len(adb.pull_calls), 5)     # كلها حُاولت
        arrived = sum(1 for i in range(5)
                      if os.path.isfile(os.path.join(dest, f"f{i}.db")))
        self.assertEqual(arrived, 4)
        self.assertTrue(any("فشل" in m for m in ev["log"]))

    def test_pull_empty_listing_falls_back_to_whole_folder(self):
        adb = FakeAdb(find_result="")            # find فشل/فارغ
        eng, ev = make_engine(adb)
        dest = os.path.join(self.tmp, "out")
        ok = eng._pull_folder("/sdcard/obb/x", dest, "TEST")
        self.assertTrue(ok)                       # سحب المجلد كاملًا (محاكاة)
        self.assertEqual(len(adb.pull_calls), 1)  # نداء واحد للمجلد


class TestPartialResultAndRetry(unittest.TestCase):
    """v2.8.0: last_result يتتبع الفاشل + retry_failed يعيد الفاشل فقط."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pt_retry_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_last_result_tracks_failed_push(self):
        src = make_source(self.tmp, n=10)
        adb = FakeAdb(fail_substrings=["f3.bin", "f7.bin"])
        eng, ev = make_engine(adb)
        ok = eng._push_folder(src, pt.DEVICE_OBB_BASE, "OBB")
        self.assertFalse(ok)
        res = eng.last_result
        self.assertEqual(res["total"], 10)
        self.assertEqual(len(res["failed"]), 2)
        self.assertTrue(any("f3.bin" in f for f in res["failed"]))
        self.assertTrue(any("f7.bin" in f for f in res["failed"]))

    def test_retry_failed_push_transfers_only_failed(self):
        src = make_source(self.tmp, n=6)
        adb = FakeAdb(fail_substrings=["f2.bin"])
        eng, ev = make_engine(adb)
        eng._push_folder(src, pt.DEVICE_OBB_BASE, "OBB")
        before = len(adb.push_calls)
        failed = list(eng.last_result["failed"])
        self.assertEqual(len(failed), 1)
        adb.fail = []                      # رُفع سبب الفشل — المحاولة القادمة تنجح
        ok, _msg = eng.retry_failed("obb", "push", src, failed)
        self.assertTrue(ok)
        # الفاشل فقط لا الكل — مع استبعاد نداء الـ probe التابع لاختيار الطريقة
        real = [c for c in adb.push_calls
                if not str(c[1]).endswith(pt.TransferEngine.PROBE_NAME)]
        self.assertEqual(len(real), before + 1)
        self.assertEqual(eng.last_result["failed"], [])
        rel = failed[0].replace("\\", "/")
        self.assertTrue(os.path.isfile(adb._map(pt.DEVICE_OBB_BASE + "/" + rel)))

    def test_retry_failed_pull_transfers_only_failed(self):
        remote = pt.DEVICE_DATA_DIR
        listing = "\n".join(f"{remote}/f{i}.db" for i in range(5))
        adb = FakeAdb(find_result=listing, fail_substrings=["f4.db"])
        eng, ev = make_engine(adb)
        dest = os.path.join(self.tmp, "out")
        ok = eng._pull_folder(remote, dest, "DATA")
        self.assertFalse(ok)
        before = len(adb.pull_calls)
        failed = list(eng.last_result["failed"])
        adb.fail = []
        ok2, _msg = eng.retry_failed("data", "pull", dest, failed)
        self.assertTrue(ok2)
        self.assertEqual(len(adb.pull_calls), before + 1)   # الفاشل فقط لا الكل
        self.assertEqual(eng.last_result["failed"], [])
        self.assertTrue(os.path.isfile(os.path.join(dest, "f4.db")))

    def test_retry_failed_empty_list_is_noop(self):
        adb = FakeAdb()
        eng, ev = make_engine(adb)
        ok, _msg = eng.retry_failed("obb", "push", self.tmp, [])
        self.assertTrue(ok)
        self.assertEqual(adb.push_calls, [])


class TestApkNaming(unittest.TestCase):
    """v2.8.0: تسمية APK المسحوب — اسم اللعبة ورقم الإصدار، بلا base.apk."""

    def test_parse_version_name(self):
        out = ("  ApplicationInfo{12345 com.tencent.ig}\n"
               "  versionName=3.9.10\n  versionCode=39010\n")
        self.assertEqual(pt.parse_version_name(out), "3.9.10")
        self.assertEqual(pt.parse_version_name("no version here"), "")

    def test_game_label_known_and_unknown(self):
        self.assertEqual(pt.game_label_for("com.tencent.ig"), "PUBG Mobile")
        self.assertEqual(pt.game_label_for("com.unknown.pkg"), "com.unknown.pkg")

    def test_sanitize_filename_removes_illegal(self):
        self.assertEqual(pt.sanitize_filename('PUBG: Mobile "v1"?'), "PUBG Mobile v1")
        self.assertEqual(pt.sanitize_filename("a\\b/c*d"), "a b c d")
        self.assertEqual(pt.sanitize_filename(""), "app")

    def test_apk_pull_filename_base_and_split(self):
        self.assertEqual(pt.apk_pull_filename("PUBG Mobile", "3.9.10", "base.apk"),
                         "PUBG Mobile v3.9.10.apk")
        self.assertEqual(
            pt.apk_pull_filename("PUBG Mobile", "3.9.10", "split_config.arm64_v8a.apk"),
            "PUBG Mobile v3.9.10 - split_config.arm64_v8a.apk")
        self.assertEqual(pt.apk_pull_filename("PUBG Mobile", "", "base.apk"),
                         "PUBG Mobile.apk")


class TestUiBiDi(unittest.TestCase):
    """v2.8.1 (محرك Qt): لا معالجة bidi إطلاقًا — Qt يرسم العربية أصلًا
    (تشكيل متصل + ترتيب صحيح)، فصارت rbidi عابرة تحمي استدعاءات المنطق."""

    def test_rbidi_is_passthrough(self):
        s = "نجح النسخ — done count: 5"
        self.assertEqual(pt.rbidi(s), s)          # النص كما هو حرفيًا

    def test_rbidi_no_hidden_marks(self):
        # لا علامات تحكم ولا صور عرض — النص يبقى قابلًا للبحث والنسخ
        s = pt.rbidi("الحالة: done count 5")
        self.assertNotIn("\u200f", s)
        self.assertFalse(any(0xFE70 <= ord(c) <= 0xFEFF for c in s))
        self.assertFalse(any(0x202A <= ord(c) <= 0x202E for c in s))

    def test_rbidi_empty_stays_empty(self):
        self.assertEqual(pt.rbidi(""), "")
        self.assertEqual(pt.rbidi(None), "")

    def test_rbidi_coerces_non_string(self):
        self.assertEqual(pt.rbidi(123), "123")


if __name__ == "__main__":
    unittest.main()

#!/bin/bash
# بناء PUBTool.exe لويندوز داخل Sandbox لينكس باستخدام Wine + PyInstaller
set -e
export WINE=/home/z/my-project/work/wine/bin/wine
export WINEPREFIX=/home/z/my-project/work/prefix
export WINEDLLOVERRIDES="mscoree,mshtml="
export WINEDEBUG=-all
export PATH="$HOME/.venv/bin:/usr/local/bin:/usr/bin:/bin"
B=/home/z/my-project/work/build_assets
S=/home/z/my-project/scripts/src
STAGE=/home/z/my-project/work/dist

STAGE_NO=$1

echo "== STAGE $STAGE_NO =="

if [ "$STAGE_NO" = "1" ]; then
  # تهيئة prefix
  $WINE wineboot --init || true
  sleep 2
  $WINE wineboot -u || true
  echo "PREFIX READY"
fi

if [ "$STAGE_NO" = "2" ]; then
  # تثبيت بايثون لويندوز بصمت
  $WINE "$B/python-3.11.9-amd64.exe" /quiet InstallAllUsers=1 TargetDir='C:\Python311' \
        Include_test=0 Include_doc=0 Include_dev=0 Include_launcher=0 AssociateFiles=0 Shortcuts=0
  echo "PYTHON EXIT=$?"
  $WINE 'C:\Python311\python.exe' --version
  echo "PYTHON INSTALLED"
fi

if [ "$STAGE_NO" = "3" ]; then
  $WINE 'C:\Python311\python.exe' -m pip install --no-warn-script-location --upgrade pip
  $WINE 'C:\Python311\python.exe' -m pip install --no-warn-script-location pyinstaller==6.11.1 PySide6==6.12.1
  echo "PYINSTALLER INSTALLED"
fi

if [ "$STAGE_NO" = "4" ]; then
  # تقليم tcl/tk لتقليل الحجم (tzdata/msgs/demos غير مستخدمة)
  P="$WINEPREFIX/drive_c/Python311"
  du -sh "$P/tcl" 2>/dev/null || true
  rm -rf "$P/tcl/tcl8.6/tzdata" "$P/tcl/tcl8.6/msgs" "$P/tcl/tk8.6/demos" \
         "$P/tcl/tk8.6/images" "$P/tcl/tcl8.6/opt0.4" "$P/tcl/dde1.4" \
         "$P/tcl/tcl8.6/http1.0" 2>/dev/null || true
  echo "PRUNED:"
  du -sh "$P/tcl"
  echo "TCL PRUNED"
fi

if [ "$STAGE_NO" = "5" ]; then
  mkdir -p "$STAGE"
  cd "$S"
  $WINE 'C:\Python311\python.exe' -m PyInstaller --noconfirm --onefile --windowed \
      --icon /home/z/my-project/scripts/src/pubtool.ico --version-file /home/z/my-project/scripts/build/version_info.txt \
      --name PUBTool --distpath "$STAGE" --workpath /home/z/my-project/work/pyi_work \
      --specpath /home/z/my-project/work/pyi_work \
      --add-data "/home/z/my-project/scripts/src/fonts;fonts" \
      --add-data "/home/z/my-project/scripts/src/pubtool.ico;." \
      pubg_tool.py \
      --exclude-module unittest --exclude-module pydoc --exclude-module doctest \
      --exclude-module lib2to3 --exclude-module xmlrpc --exclude-module turtle
  echo "BUILD EXIT=$?"
  ls -la "$STAGE"
  echo "EXE BUILT"
fi


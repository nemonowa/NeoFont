#!/bin/bash
# NeoFont.ttf を最初から最後まで一括ビルドする。
#
# 使い方:
#   ./build_all.sh <unifont本体.otf> <出力先.ttf> [unifont_upper.otf] [version]
#
# 例(絵文字あり):
#   ./build_all.sh unifont-17.0.05.otf NeoFont.ttf unifont_upper-17.0.05.otf 2.1
# 例(絵文字なし):
#   ./build_all.sh unifont-17.0.05.otf NeoFont.ttf "" 2.0

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SRC="$1"
OUT="$2"
UPPER="$3"
VERSION="${4:-1.0}"

if [ -z "$SRC" ] || [ -z "$OUT" ]; then
  echo "使い方: $0 <unifont本体.otf> <出力先.ttf> [unifont_upper.otf] [version]"
  exit 1
fi

echo "== 1/4: CFF -> TrueType 変換 =="
python3 "$SCRIPT_DIR/01_convert_to_truetype.py" "$SRC" "$OUT"

echo "== 2/4: アイコングリフ追加 =="
python3 "$SCRIPT_DIR/02_add_icons.py" "$OUT"

if [ -n "$UPPER" ]; then
  echo "== 3/4: 絵文字マージ =="
  python3 "$SCRIPT_DIR/03_merge_emoji.py" "$OUT" "$UPPER"
else
  echo "== 3/4: (スキップ: unifont_upperが指定されていないため絵文字マージなし) =="
fi

echo "== 4/4: メタデータ最小化 =="
python3 "$SCRIPT_DIR/04_set_minimal_metadata.py" "$OUT" "$VERSION"

echo "== 検証: stb_truetypeで実際にロード =="
if [ ! -f "$SCRIPT_DIR/verify_with_stb" ]; then
  gcc -O2 -o "$SCRIPT_DIR/verify_with_stb" "$SCRIPT_DIR/verify_with_stb.c" -lm
fi
"$SCRIPT_DIR/verify_with_stb" "$OUT"

echo ""
echo "完成: $OUT"

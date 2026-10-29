#!/usr/bin/env python3
"""
GNU Unifont (CFF/PostScriptアウトラインのOpenType) を TrueType(glyf) 形式へ変換する。

なぜ必要か:
  stb_truetype (LWJGL/自作エンジンでよく使われる軽量ラスタライザ) は
  `glyf`テーブルしか解釈できず、CFF(PostScriptアウトライン)を読めない。
  Unifontは公式配布がCFF形式のOpenTypeのため、これを変換しないと
  stb_truetype環境では一切ロードできない。

前提:
  Unifontの全グリフは直線(lineTo)のみで構成されるピクセルアートであり、
  曲線(curveTo/qCurveTo)を含まない。そのためcu2quのような曲線近似変換は不要で、
  単純にTTGlyphPenへ描き直すだけで無劣化変換できる。
  (念のため本スクリプトは変換前に全グリフの曲線混入チェックを行う)

使い方:
  python 01_convert_to_truetype.py <入力.otf> <出力.ttf>

例:
  python 01_convert_to_truetype.py unifont-17.0.05.otf NeoFont.ttf
"""
import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen


def check_no_curves(font):
    """全グリフに曲線が含まれていないことを確認する(Unifont系フォント特有の前提)。"""
    gs = font.getGlyphSet()
    for name in font.getGlyphOrder():
        pen = RecordingPen()
        gs[name].draw(pen)
        for op, _args in pen.value:
            if op in ("curveTo", "qCurveTo"):
                raise ValueError(
                    f"グリフ '{name}' に曲線が見つかりました。"
                    "このスクリプトは直線のみのビットマップ系フォント専用です。"
                    "cu2qu等での変換に切り替えてください。"
                )


def convert(src_path: str, out_path: str):
    f = TTFont(src_path)
    glyphOrder = f.getGlyphOrder()
    gs = f.getGlyphSet()
    print(f"読み込み完了: {src_path} (グリフ数 {len(glyphOrder)})")

    print("曲線混入チェック中...")
    check_no_curves(f)
    print("OK: 全グリフが直線のみで構成されています")

    glyf_glyphs = {}
    for name in glyphOrder:
        pen = TTGlyphPen(gs)
        gs[name].draw(pen)
        glyf_glyphs[name] = pen.glyph()
    print("glyf変換完了")

    if "CFF " in f:
        del f["CFF "]
    # stb_truetypeはGSUB/GPOSによるシェーピングを行わないため、
    # サイズ削減のため削除する(機能的な損失はない)。
    if "GSUB" in f:
        del f["GSUB"]
    if "GPOS" in f:
        del f["GPOS"]

    f["loca"] = newTable("loca")
    f["glyf"] = newTable("glyf")
    f["glyf"].glyphOrder = glyphOrder
    f["glyf"].glyphs = glyf_glyphs

    maxPoints = 0
    maxContours = 0
    for g in glyf_glyphs.values():
        if getattr(g, "coordinates", None) is not None:
            maxPoints = max(maxPoints, len(g.coordinates))
        if getattr(g, "endPtsOfContours", None) is not None:
            maxContours = max(maxContours, len(g.endPtsOfContours))

    maxp = newTable("maxp")
    maxp.tableVersion = 0x00010000
    maxp.numGlyphs = len(glyphOrder)
    maxp.maxPoints = maxPoints
    maxp.maxContours = maxContours
    maxp.maxCompositePoints = 0
    maxp.maxCompositeContours = 0
    maxp.maxZones = 1
    maxp.maxTwilightPoints = 0
    maxp.maxStorage = 0
    maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = 0
    maxp.maxStackElements = 0
    maxp.maxSizeOfInstructions = 0
    maxp.maxComponentElements = 0
    maxp.maxComponentDepth = 0
    f["maxp"] = maxp

    f.sfntVersion = "\x00\x01\x00\x00"
    f.save(out_path)
    print(f"保存完了: {out_path} (グリフ数 {len(glyphOrder)})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])

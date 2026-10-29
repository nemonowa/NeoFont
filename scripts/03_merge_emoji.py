#!/usr/bin/env python3
"""
unifont_upper-*.otf (Unicode補助多言語面担当ファイル) から
絵文字関連ブロックのみを抽出し、対象フォントへマージする。

なぜ「絵文字ブロックのみ」か:
  TrueTypeはグリフIDが16bitのため、1ファイルにつき最大65,535グリフという
  フォーマット上の制約がある。unifont_upper全体(5万5千グリフ超)を
  ベースフォント(Unifont本体, 5万7千グリフ超)にそのまま足すと
  上限を超えてしまう。実用上必要な絵文字ブロックだけに絞り込むことで、
  この制約を回避しつつ実際に必要な機能(チャット等での絵文字表示)を満たす。

既知の制限(stb_truetype等シェーピングエンジン非搭載のレンダラー向け):
  - ZWJ(U+200D)による複数絵文字の合成(家族絵文字など)は1つの絵文字に結合されない
  - 肌色修飾子(Fitzpatrick modifiers, U+1F3FB-1F3FF)は直前の絵文字と合成されない
  - 国旗(Regional Indicator 2文字組み合わせ)は実際の旗の絵柄にはならない
  単体の絵文字(😀🎮など)はそのまま正しく表示される。

使い方:
  python 03_merge_emoji.py <対象ttf> <unifont_upper-*.otf>
  ※ <対象ttf> は 01_convert_to_truetype.py で変換済みのTrueTypeファイルを想定
  ※ インプレースで <対象ttf> に上書き保存する

事前に必ず、マージ後のグリフ数が65,535を超えないか確認すること
(スクリプトが自動でチェックし、超える場合はエラー終了する)。
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen

MAX_GLYPHS = 65535

# 絵文字関連ブロック一覧(必要に応じて追加可能。ただしグリフ数上限に注意)
EMOJI_BLOCKS = [
    (0x1F300, 0x1F5FF),  # Misc Symbols and Pictographs
    (0x1F600, 0x1F64F),  # Emoticons
    (0x1F680, 0x1F6FF),  # Transport and Map Symbols
    (0x1F900, 0x1F9FF),  # Supplemental Symbols and Pictographs
    (0x1FA70, 0x1FAFF),  # Symbols and Pictographs Extended-A
    (0x1F1E6, 0x1F1FF),  # Regional Indicator Symbols (国旗用文字)
]


def in_emoji_blocks(cp):
    return any(lo <= cp <= hi for lo, hi in EMOJI_BLOCKS)


def merge(base_path: str, upper_path: str):
    base = TTFont(base_path)
    upper = TTFont(upper_path)

    upper_cmap = upper.getBestCmap()
    smp_map = {cp: g for cp, g in upper_cmap.items() if cp > 0xFFFF and in_emoji_blocks(cp)}
    print(f"マージ対象コードポイント数(絵文字ブロックのみ): {len(smp_map)}")

    current_count = base["maxp"].numGlyphs
    projected = current_count + len(set(smp_map.values()))
    print(f"現在のグリフ数: {current_count}  マージ後の見込み: {projected}")
    if projected > MAX_GLYPHS:
        raise ValueError(
            f"グリフ数がTrueTypeの上限({MAX_GLYPHS})を超えます。"
            "EMOJI_BLOCKSを絞り込むか、ベースフォント側の不要な文字をsubsetしてください。"
        )

    upper_gs = upper.getGlyphSet()
    upper_hmtx = upper["hmtx"]
    glyf = base["glyf"]
    hmtx = base["hmtx"]

    name_map = {}
    added = 0
    for cp, oldname in smp_map.items():
        if oldname not in name_map:
            newname = "smp_" + oldname
            name_map[oldname] = newname
            pen = TTGlyphPen(upper_gs)
            upper_gs[oldname].draw(pen)
            glyf[newname] = pen.glyph()
            hmtx[newname] = upper_hmtx[oldname]
            added += 1
    print(f"新規追加グリフ数: {added}")

    target_table = None
    for table in base["cmap"].tables:
        if table.platformID == 3 and table.platEncID == 10:
            target_table = table
            break
    if target_table is None:
        raise ValueError(
            "format12 (platformID=3, platEncID=10) のcmapサブテーブルが見つかりません。"
            "補助面(SMP)の絵文字にはformat12が必須です(format4は0xFFFF超を扱えません)。"
        )

    for cp, oldname in smp_map.items():
        target_table.cmap[cp] = name_map[oldname]

    base.setGlyphOrder(glyf.glyphOrder)
    base["maxp"].numGlyphs = len(glyf.glyphOrder)

    base.save(base_path)
    print(f"保存完了: {base_path} (総グリフ数 {base['maxp'].numGlyphs})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    merge(sys.argv[1], sys.argv[2])

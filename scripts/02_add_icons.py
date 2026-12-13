#!/usr/bin/env python3
"""
NeoFont.ttf に、ゲーム用のオリジナルアイコングリフをUnicode私用領域(PUA)へ追加する。

設計方針:
  - Unifontの通常グリフと同じグリッド仕様に合わせる
      unitsPerEm = 64, 1ピクセル = 4ユニット, 16x16ピクセルグリッド
      x: 0(左)〜64(右)、y: -8(下端)〜56(上端)、ベースラインはy=0
  - 色はゲームエンジン側のシェーダーで付与する前提のため、
    フォント側は単色シルエット(アルファ形状)のみを持つ
  - 各ピクセルを独立した矩形輪郭として描画し、TrueTypeのnonzero fillで結合する
    (同一巻き方向で隣接させれば、境界線が溶けて1つの塗り面になる)

現在使用中のPUAコードポイント(新規追加時は末尾に追記し、絶対に上書きしないこと):
  U+E000  剣 (icon_sword)
  U+E001  盾 (icon_shield)
  U+E002  ハート・満タン (icon_heart_full)
  U+E003  ハート・半分   (icon_heart_half)
  U+E004  ハート・空     (icon_heart_empty)
  U+E005〜U+E021  UI アイコン29種（ui_icons.py の並び順。ゲームの画面の13種＋汎用16種）

新しいアイコンを追加する場合:
  1. ICONS辞書に "名前": (コードポイント, 16x16のASCIIアート) を追記
     コードポイントは上記リストの続き(0xE005以降)を使うこと
  2. 対象フォントに対して本スクリプトを実行
  3. 追加後は必ず ../scripts/04_verify_with_stb.sh で実機検証すること
  4. このファイル冒頭のコードポイント一覧も更新すること

使い方:
  python 02_add_icons.py <対象ttf>   ※インプレースで追記保存する
"""
import sys
from fontTools.ttLib import TTFont

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ui_icons import UI_ICONS, FIRST_CODEPOINT, to_grid16

GRID_SIZE = 16
UNIT_PER_PIXEL = 4
Y_TOP = 56  # 16行 x 4unit = 64、y_top(56) - 16*4 = -8 = descent下端と一致

# ---- 16x16 ピクセルアート定義 ('#'=塗り, '.'=抜き) ----

SWORD = [
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    "....########....",
    ".......##.......",
    ".......##.......",
    ".......##.......",
    "......####......",
    "................",
]

SHIELD = [
    "....########....",
    "...##########...",
    "..############..",
    "..############..",
    "..############..",
    "..############..",
    "..############..",
    "...##########...",
    "...##########...",
    "....########....",
    ".....######.....",
    "......####......",
    ".......##.......",
    "................",
    "................",
    "................",
]

HEART_FULL = [
    "................",
    "..####....####..",
    ".######..######.",
    "################",
    "################",
    "################",
    ".##############.",
    "..############..",
    "...##########...",
    "....########....",
    ".....######.....",
    "......####......",
    ".......##.......",
    "................",
    "................",
    "................",
]


def to_grid(rows):
    g = [list(r) for r in rows]
    assert len(g) == GRID_SIZE, f"{GRID_SIZE}行である必要があります"
    assert all(len(r) == GRID_SIZE for r in g), f"各行は{GRID_SIZE}文字である必要があります"
    return g


def half_heart(grid):
    """左半分だけ残し、右半分を消して『半分のHP』を表現。"""
    g2 = [row[:] for row in grid]
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE // 2, GRID_SIZE):
            g2[r][c] = "."
    return g2


def outline_heart(grid):
    """内部を消して輪郭線だけを残す。"""
    g2 = [row[:] for row in grid]
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if grid[r][c] != "#":
                continue
            interior = True
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                rr, cc = r + dr, c + dc
                if not (0 <= rr < GRID_SIZE and 0 <= cc < GRID_SIZE) or grid[rr][cc] != "#":
                    interior = False
                    break
            if interior:
                g2[r][c] = "."
    return g2


def grid_to_contours(grid):
    contours = []
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if grid[r][c] != "#":
                continue
            x0, x1 = c * UNIT_PER_PIXEL, c * UNIT_PER_PIXEL + UNIT_PER_PIXEL
            y_top = Y_TOP - r * UNIT_PER_PIXEL
            y_bot = y_top - UNIT_PER_PIXEL
            contours.append([(x0, y_bot), (x0, y_top), (x1, y_top), (x1, y_bot)])
    return contours


def build_glyph(font, contours):
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    pen = TTGlyphPen(font.getGlyphSet())
    for pts in contours:
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.glyph()


def get_icons():
    heart_full_grid = to_grid(HEART_FULL)
    return {
        "icon_sword": (0xE000, to_grid(SWORD)),
        "icon_shield": (0xE001, to_grid(SHIELD)),
        "icon_heart_full": (0xE002, heart_full_grid),
        "icon_heart_half": (0xE003, half_heart(heart_full_grid)),
        "icon_heart_empty": (0xE004, outline_heart(heart_full_grid)),
        # 0xE005 から：UI アイコン（絵は ui_icons.py。足す時は ui_icons.py の並びの末尾へ）
        **{name: (FIRST_CODEPOINT + i, to_grid16(art)) for i, (name, art, _ja) in enumerate(UI_ICONS)},
    }


def main(font_path: str):
    f = TTFont(font_path)
    cmap = f.getBestCmap()

    icons = get_icons()
    glyf = f["glyf"]
    hmtx = f["hmtx"]
    ADVANCE = 64  # フルwidth(16px)と同じ

    for gname, (codepoint, grid) in icons.items():
        if codepoint in cmap:
            print(f"スキップ: U+{codepoint:04X} は既にグリフ '{cmap[codepoint]}' が割り当て済み")
            continue
        contours = grid_to_contours(grid)
        glyph = build_glyph(f, contours)
        glyf[gname] = glyph
        hmtx[gname] = (ADVANCE, 0)
        print(f"追加: U+{codepoint:04X} -> {gname}")

    f.setGlyphOrder(glyf.glyphOrder)
    f["maxp"].numGlyphs = len(glyf.glyphOrder)

    for table in f["cmap"].tables:
        if table.platformID == 3 and table.platEncID in (1, 10):
            for gname, (codepoint, _grid) in icons.items():
                if codepoint not in cmap:
                    table.cmap[codepoint] = gname

    f.save(font_path)
    print(f"保存完了: {font_path} (総グリフ数 {f['maxp'].numGlyphs})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])

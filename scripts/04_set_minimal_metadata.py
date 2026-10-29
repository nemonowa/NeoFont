#!/usr/bin/env python3
"""
フォントの name テーブルを、OFLライセンス上必要な項目 + 機能上必須な項目のみに揃える。

含める項目(それ以外は削除):
  0  Copyright              -- 元の著作権表示を保持しつつ、改変内容を追記
  1  Family                 -- "NeoFont"
  2  Subfamily              -- "Regular"
  3  Unique Identifier
  4  Full Name
  5  Version
  6  PostScript Name
  13 License Description    -- OFL 1.1への参照
  14 License Info URL       -- https://scripts.sil.org/OFL

デザイナー名・説明文・サンプルテキスト・ベンダーURLなど、
ライセンス上も機能上も不要な項目は含めない。

使い方:
  python 04_set_minimal_metadata.py <対象ttf> <version文字列 例: "2.1">

Unifont本体の著作権者リストは変わることがあるため、
ベースにしたUnifontのバージョンが変わった場合は
COPYRIGHT_BASEの年号・バージョン言及を見直すこと。
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._n_a_m_e import table__n_a_m_e

COPYRIGHT_BASE = (
    "Copyright (c) 1998-2026 Roman Czyborra, Paul Hardy, Qianqian Fang, "
    "Andrew Miller, Johnnie Weaver, David Corbett and other GNU Unifont "
    "contributors. Portions Copyright (c) 2026 NeoFont contributors "
    "(TrueType outline conversion and additional PUA icon glyphs)."
)
LICENSE_DESC = (
    "This Font Software is a derivative of GNU Unifont, licensed under the "
    "SIL Open Font License, Version 1.1. This license is available with a "
    "FAQ at: https://scripts.sil.org/OFL"
)
LICENSE_URL = "https://scripts.sil.org/OFL"


def set_minimal_metadata(font_path: str, version: str, extra_copyright_note: str = ""):
    f = TTFont(font_path)

    copyright_text = COPYRIGHT_BASE
    if extra_copyright_note:
        copyright_text += " " + extra_copyright_note

    new_name = table__n_a_m_e()
    new_name.names = []
    records = [
        (0, copyright_text),
        (1, "NeoFont"),
        (2, "Regular"),
        (3, f"{version};NEOF;NeoFont-Regular"),
        (4, "NeoFont Regular"),
        (5, f"Version {version}"),
        (6, "NeoFont-Regular"),
        (13, LICENSE_DESC),
        (14, LICENSE_URL),
    ]
    for name_id, value in records:
        new_name.setName(value, name_id, 3, 1, 0x409)  # Windows / Unicode BMP / en-US

    f["name"] = new_name
    f.save(font_path)
    print(f"メタデータ更新完了: {font_path} (version={version})")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    note = sys.argv[3] if len(sys.argv) > 3 else ""
    set_minimal_metadata(sys.argv[1], sys.argv[2], note)

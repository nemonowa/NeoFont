# アイコン用ピクセルグリッド仕様

NeoFontの通常グリフ(Unifont由来)と視覚的に統一感を持たせるため、
独自アイコンは以下の仕様に厳密に合わせて設計する。

## フォント全体の座標系

- `unitsPerEm = 64`
- 1ピクセル = 4 font units
- フルwidthグリフの advance width = 64 units(16px)
- ベースライン: y = 0
- 縦方向の範囲: y = -8(下端、ディセンダ2px分) 〜 y = 56(上端、アセンダ14px分)
  → 合計16px(64 units)、行の下から2px目にベースラインがある

## 16x16ピクセルグリッドとfont units変換

行(row) 0が最上段、列(col) 0が左端。

```
x_left  = col * 4
x_right = col * 4 + 4
y_top   = 56 - row * 4
y_bot   = y_top - 4
```

各"塗り"ピクセルは、この矩形を時計回り(左下→左上→右上→右下)で1つの輪郭として描画する。
隣接ピクセル同士は同じ巻き方向であればTrueTypeのnonzero fillにより自然に結合し、
境界線が透けずに1つの塗り面として見える。

## 色について

**フォント自体には色情報を持たせない。** 単色シルエット(アルファ形状)として設計し、
ゲームエンジン側のシェーダーで着色する(HPハートを赤く、剣を白銀に、等)。
これは開発方針として確定済みの前提であり、sbix/COLR等のカラーフォント技術は使用しない。

## 登録済みPUAコードポイント一覧(絶対に重複させないこと)

| コードポイント | グリフ名 | 内容 |
|---|---|---|
| U+E000 | icon_sword | 剣 |
| U+E001 | icon_shield | 盾 |
| U+E002 | icon_heart_full | ハート(満タン) |
| U+E003 | icon_heart_half | ハート(半分、左半分のみ塗り) |
| U+E004 | icon_heart_empty | ハート(空、輪郭のみ) |

新規アイコンは **U+E005から順に** 割り当てること。
Unifont本体・unifont_upperの両方ともU+E000番台のBMP PUAは
(v15.1.01, v17.0.05の時点では)未使用であることを確認済みだが、
Unifontの将来バージョンでPUA使用状況が変わる可能性があるため、
新バージョン取り込み時は`02_add_icons.py`実行前に必ず以下で衝突チェックすること:

```python
from fontTools.ttLib import TTFont
f = TTFont("変換後のNeoFont.ttf")
cmap = f.getBestCmap()
for cp in range(0xE000, 0xE010):
    print(hex(cp), cp in cmap)
```

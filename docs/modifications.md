# NeoFont の改変内容

GNU Unifont を元にした派生フォントです（v1.0〜v1.1 は 15.1.01、v2.1 は 17.0.05 が元）。

## ライセンス
SIL Open Font License 1.1(同梱の `license.txt` 参照)。
GNU Unifontはデュアルライセンス(OFL 1.1 / GPL2+ with Font Embedding Exception)ですが、
本派生物は **OFL 1.1のみ** を選択して配布します(ライセンス条文が定める許容範囲内の選択です)。

元の著作権表示は `name` テーブルの Copyright フィールド(nameID 0)にそのまま保持し、
末尾に本改変についての追記を行っています。

## 行った改変
1. **アウトライン形式の変換**: 元はCFF(PostScriptアウトライン)形式のOpenTypeでしたが、
   ゲームエンジン側で使用する `stb_truetype` がCFFを解釈できないため、
   全57,088グリフをTrueType(`glyf`)形式に変換しました。
   Unifontの全グリフは直線のみで構成されるピクセルアートのため、曲線変換によるロスは一切ありません。
2. **アイコングリフの追加**(Unicode私用領域 U+E000〜U+E004):
   - `U+E000` 剣 (sword)
   - `U+E001` 盾 (shield)
   - `U+E002` ハート(満タン) (heart_full)
   - `U+E003` ハート(半分) (heart_half)
   - `U+E004` ハート(空) (heart_empty)
   いずれもUnifontと同じ16x16ピクセルグリッド(unitsPerEm=64, 1px=4units)で設計した単色シルエットです。
   色付けはゲームエンジン側のシェーダーで行う前提のため、フォント自体には色情報を持たせていません。
3. **メタデータの最小化**: `name` テーブルをライセンス上必要な項目 + フォントとして機能上必須な項目のみに削減
   (Copyright, Family, Subfamily, Unique ID, Full Name, Version, PostScript Name, License Description, License URL)。
   デザイナー名・説明文・サンプルテキスト・ベンダーURLなど、必須でない項目はすべて削除しています。

## 絵文字対応(v1.1)
`unifont_upper.otf`(GNU Unifontの補助多言語面担当ファイル)から、以下の絵文字関連ブロックのみを
抽出してマージしました(1,402グリフ追加、単色シルエット)。

- Emoticons (U+1F600–1F64F)
- Misc Symbols and Pictographs (U+1F300–1F5FF)
- Transport and Map Symbols (U+1F680–1F6FF)
- Supplemental Symbols and Pictographs (U+1F900–1F9FF)
- Symbols and Pictographs Extended-A (U+1FA70–1FAFF)
- Regional Indicator Symbols / 国旗用文字 (U+1F1E6–1F1FF)

**なぜ全部マージしなかったか**: TrueTypeはグリフIDが16bitのため1ファイルにつき最大65,535グリフという
フォーマット上の制約があります。`unifont_upper.otf`全体(55,372グリフ)をベースフォント(57,093グリフ)
に足すと112,465グリフになり上限を超えるため、実用上必要な絵文字ブロックのみに絞り込みました。

**既知の制限(シェーピングエンジン非搭載のため)**:
- ZWJ(U+200D)で複数の絵文字を合成する表現(家族絵文字👨‍👩‍👧‍👦、職業絵文字など)は、
  1つの絵文字に結合されず個々のグリフが並んで表示されます
- 肌色修飾子(Fitzpatrick modifiers, U+1F3FB–1F3FF)は単体のグリフとして表示され、
  直前の絵文字と合成されません(例: 👍🏽は👍と肌色サンプルが並んで表示される)
- 国旗(🇯🇵など)はRegional Indicator2文字の組み合わせで表現される仕様のため、
  2つの文字型グリフが並ぶだけで実際の旗の絵柄にはなりません
これらはフォント内蔵の絵文字データの限界ではなく、`stb_truetype`がOpenTypeのシェーピング機能
(HarfBuzz相当)を持たないことに起因する、エンジン側の構造的な制約です。

## バージョン履歴
- **v1.0**: GNU Unifont 15.1.01(Ubuntuパッケージ版)をベースにTrueType変換 + アイコン5種追加
- **v1.1**: `unifont_upper-15.1.01`から絵文字ブロックのみ抽出しマージ
- **v2.1(現行)**: `unifont_upper-17.0.05.otf`から絵文字関連ブロック(1,402グリフ)を抽出しマージ。
  v1.1相当の絵文字対応をv17ベースで復元。総グリフ数 60,318(上限65,535に対し余裕あり)。

## 検証
実際に `stb_truetype.h`(nothings/stb)を用いたCプログラムでフォントをロードし、
既存文字(`A`, `中`)と追加アイコン全種のラスタライズが正しく行えることを確認済みです。

## ファイルサイズについて
57,000超のグリフをTrueTypeアウトラインとして保持しているため約9.7MBあります。
実ゲームで使う際は、実際に使用する文字種(日本語の常用漢字+かな+英数字など)に
`fonttools subset` でサブセット化することを推奨します。

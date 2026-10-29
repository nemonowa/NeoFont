---
name: neofont-builder
description: GNU Unifont(OFLライセンス)を元にした自作ゲームフォント「NeoFont」のビルド・更新手順をまとめたスキル。Unifontの新バージョン取り込み、私用領域(PUA)へのオリジナルアイコン追加、絵文字ブロックのマージ、CFF→TrueType変換、ライセンス上必要な最小メタデータへの整形、stb_truetype実機検証までを一括カバーする。「NeoFontを更新して」「アイコンを追加して」「Unifontの新しいバージョンを取り込んで」「絵文字を追加して」など、このフォントに関する作業を依頼されたら必ずこのスキルを参照すること。フォント名を明示していなくても、Unifont・stb_truetype・LWJGL向けの独自ゲームフォント作成/改変の話題が出たら参照する。
---

# NeoFont Builder

GNU Unifont(SIL Open Font License 1.1)をベースに、LWJGL + stb_truetype環境向けに
再構築したオリジナルゲームフォント「NeoFont」の運用手順。

## 前提となる技術的制約(必ず踏まえること)

1. **stb_truetypeはCFF(PostScriptアウトライン)を読めない**
   Unifontの公式配布はCFF形式のOpenType(.otf)。TrueType(`glyf`テーブル)への変換が必須。
2. **stb_truetypeはOpenTypeのシェーピング機能(GSUB/GPOS)を一切持たない**
   これによりアラビア語・インド系文字などの複雑な文字体系は正しく組めない。
   絵文字のZWJ合成・肌色修飾子・国旗の2文字合成も同様の理由で結合されない。
   → 詳細は `docs/known-limitations.md`
3. **TrueTypeはグリフIDが16bitのため、1ファイル最大65,535グリフ**
   unifont_upper(絵文字含む補助面ファイル)は5万5千グリフ超あり、
   本体と単純結合すると上限を超える。**絵文字関連ブロックのみ抽出**してマージすること。
4. Unifontの全グリフは直線(lineTo)のみで構成されるピクセルアートであり、曲線を含まない。
   これが崩れる将来バージョンが出た場合は`01_convert_to_truetype.py`のcheck_no_curvesで検知される。

## ディレクトリ構成

```
(リポジトリのルート)
├── README.md
├── NeoFont.ttf                     成果物(ビルドの出力先)
├── license.txt                     OFL 1.1(成果物と一緒に配る)
├── skills/                         作業の手順書(このファイル・星座風への変換)
├── source/                         元にする Unifont(本体・upper)
├── scripts/
│   ├── 01_convert_to_truetype.py   CFF(.otf) -> TrueType(.ttf)変換
│   ├── 02_add_icons.py             独自PUAアイコングリフの追加
│   ├── 03_merge_emoji.py           unifont_upperから絵文字ブロックを抽出しマージ
│   ├── 04_set_minimal_metadata.py  nameテーブルをライセンス上必要な最小構成に
│   ├── build_all.sh                上記を一括実行するラッパー
│   ├── verify_with_stb.c           実機(stb_truetype)検証ツール
│   └── stb_truetype.h              検証用(nothings/stb, パブリックドメイン)
└── docs/
    ├── icon-grid-spec.md           アイコン用ピクセルグリッド仕様・現在の登録済みPUA一覧
    ├── known-limitations.md        シェーピング非対応に起因する既知の制限一覧
    └── unifont-source-notes.md     Unifont本体/upperファイルの入手方法・バージョン間の違い
```

## 典型的な作業フロー

### A. ゼロからNeoFontをビルドする

1. Unifont本体(`unifont-X.Y.Z.otf`)を入手する。入手経路は`docs/unifont-source-notes.md`参照
   (Ubuntu/Debianパッケージ `fonts-unifont` に含まれる場合はバージョンが古いことが多い点に注意)
2. 絵文字も必要なら、同バージョンの`unifont_upper-X.Y.Z.otf`も入手する
   (本体とは別ファイル。**ネットワーク環境によっては配布元に直接アクセスできない場合があるので、
   その際はユーザーに公式ダウンロードリンクを提示してアップロードを依頼すること**)
3. `bash scripts/build_all.sh source/<本体.otf> NeoFont.ttf [source/<upper.otf>] <version>` を実行
4. 出力された`NeoFont.ttf`を必ず`present_files`でユーザーに提示する

### B. Unifontの新バージョンに乗り換える

1. 新バージョンの本体ファイル(+必要ならupperファイル)を入手/アップロードしてもらう
2. `01_convert_to_truetype.py`で新バージョンを変換
3. 独自アイコン(剣・盾・ハート等)を`02_add_icons.py`で再追加
   (アイコン定義はバージョン非依存なので、スクリプトはそのまま使い回せる)
4. 絵文字が必要なら`03_merge_emoji.py`を実行
5. `04_set_minimal_metadata.py`でメタデータ更新。バージョン文字列と著作権注記の年号を確認
6. 旧バージョンとの文字カバレッジ差分を確認したい場合は、両方のcmapを比較する
   (差分確認の実装例は本SKILLの過去のやり取りを参照。標準パターン:
   `set(old_cmap) - set(new_cmap)` で「新版で失われた文字」、逆で「新規追加された文字」)

### C. 新しいアイコンを追加する

1. `scripts/02_add_icons.py`の`get_icons()`に新しい16x16ピクセルアートを追記
   (グリッド仕様は`docs/icon-grid-spec.md`を参照。既存のU+E000〜E004は絶対に変更しない)
2. 使用する新しいPUAコードポイントは`0xE005`以降から順番に割り当てる
3. スクリプトを実行(既存アイコンは`if codepoint in cmap: skip`によりスキップされ上書きされない)
4. `verify_with_stb`で新アイコンが実際に描画できるか確認する

### D. 絵文字ブロックを追加/変更する

1. `scripts/03_merge_emoji.py`の`EMOJI_BLOCKS`にブロックを追加
2. 実行前に必ずグリフ数上限(65,535)チェックのログを確認する。超える場合はブロックを絞るか、
   本体側で使用頻度の低い文字をsubsetして枠を確保する
3. マージ後は`verify_with_stb`で対象コードポイントを直接指定して確認する
   (例: `./verify_with_stb NeoFont.ttf 0x1F600`)

## 検証は必ず実施する

このフォントの用途はLWJGL + stb_truetypeでの実運用のため、fontToolsでロードできることの確認だけでは不十分。
**必ず`verify_with_stb`(実際のstb_truetype.hを使ったCプログラム)でラスタライズまで確認すること。**
gccが無い環境では `raw.githubusercontent.com/nothings/stb/master/stb_truetype.h` から取得しビルドする。

```bash
gcc -O2 -o scripts/verify_with_stb scripts/verify_with_stb.c -lm
./scripts/verify_with_stb NeoFont.ttf          # 標準チェック一式
./scripts/verify_with_stb NeoFont.ttf 0x1F600  # 特定コードポイントのみ確認
```

## ライセンスに関する注意

GNU Unifontはデュアルライセンス(OFL 1.1 / GPL2+ with Font Embedding Exception)。
NeoFontは**OFL 1.1のみを選択**して配布する方針(ライセンス条文上許容される選択)。
そのため:
- 元の著作権表示(`name`テーブルnameID 0)は必ず保持し、改変内容を追記する形にする
- OFLの条文(`license.txt`)は成果物と一緒に必ず同梱する
- 新しいUnifontバージョンを取り込むたびに、著作権者リストが増えていないか
  (`unifont-X.Y.Z.otf`のオリジナルの`name`テーブルnameID 0)を確認し反映する

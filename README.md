<div align="center">

<img src="docs/images/hero.png" alt="NeoFont" width="100%">

# NeoFont

**16ドットのドット絵で、ほぼすべての文字を1つのファイルに。**<br>
艦長が自作のゲームのために作った、ゲーム用のフォント。

![Version](https://img.shields.io/badge/version-2.1-5ee7ff)
![Glyphs](https://img.shields.io/badge/glyphs-60%2C346-ffd36b)
![Base](https://img.shields.io/badge/base-GNU%20Unifont%2017.0.05-2ea44f)
![License](https://img.shields.io/badge/license-OFL%201.1-blue)

**[NeoFont.ttf をダウンロード](NeoFont.ttf)**

</div>

---

## ❱ 特徴【Highlights】

| | |
|---|---|
| 🔠 **ほぼすべての文字** | ラテン・ひらがな・カタカナ・漢字（約2万1千字）・简体中文・한국어・ギリシャ・キリルなど、約6万字 |
| 😀 **絵文字もドット絵** | 顔・食べ物・乗り物・記号などの絵文字を、文字と同じ16ドットで |
| ⚓ **UI アイコン29種** | 錨・歯車・家・検索・保存・閉じる・再生など、画面づくりに使うアイコンを文字として打てる |
| ⚔️ **ゲーム用のアイコン** | 剣・盾・ハート（満タン・半分・空） |
| 🎮 **ゲームでそのまま読める形** | 軽い描画の仕組みでも読める TrueType。ファイルは1つだけ |

---

## ❱ 見本【Specimen】

<img src="docs/images/specimen.png" alt="文字の見本" width="100%">

16の倍数の大きさ（16・32・48・64px…）で使うと、ドットが崩れずにいちばんくっきり見える。

---

## ❱ ゲームの中で【In Game】

ボクセルのゲーム「Project NEXUS」で、画面のすべての文字に使っている。

<table>
<tr>
<td width="50%"><img src="docs/images/ingame-title.png" alt="画面の中央のタイトル"></td>
<td width="50%"><img src="docs/images/ingame-menu.png" alt="メニューのボタン"></td>
</tr>
<tr>
<td colspan="2"><img src="docs/images/ingame-samples.png" alt="チャットに出したいろいろな文字と装飾"></td>
</tr>
</table>

チャットには、かな・漢字・ギリシャ・キリル・記号と、太字・下線・斜め・打ち消しの装飾を並べた。

---

## ❱ Windows で【On Windows】

<img src="docs/images/windows-preview.png" alt="Windows のフォントビューアで開いた NeoFont" width="100%">

`NeoFont.ttf` をダブルクリックすると見本が開く。「インストール」を押せば、ほかのソフトでも使える。

---

## ❱ 使い方【Usage】

1. [`NeoFont.ttf`](NeoFont.ttf) をダウンロードする
2. ダブルクリックしてインストールするか、ソフトのフォントの設定で指定する
3. 配る時は [`license.txt`](license.txt) を一緒に入れる

```text
Font     : NeoFont
Version  : 2.1
Base     : GNU Unifont 17.0.05（unifont_upper の絵文字を含む）
Format   : TrueType (.ttf)
Glyphs   : 60,346
Size     : 約 10MB
Author   : argonaute_nemo
```

約 10MB ある。ゲームに入れる時は、使う文字だけに絞ると軽くなる。

### アイコン

| 文字 | 絵 |
|---|---|
| `U+E000` | 剣 |
| `U+E001` | 盾 |
| `U+E002` | ハート（満タン） |
| `U+E003` | ハート（半分） |
| `U+E004` | ハート（空） |

### UI アイコン

<img src="docs/images/ui-icons.png" alt="UI アイコン29種" width="100%">

文字と同じ16ドットの線の絵。ボタンや見出しに、文字と並べてそのまま使える。黄色の13種は Project NEXUS の画面で使っている絵。

<details>
<summary>コードポイントの一覧</summary>

| 文字 | 絵 |
|---|---|
| `U+E005` | 錨（始める） |
| `U+E006` | 歯車（設定） |
| `U+E007` | 人（アカウント） |
| `U+E008` | ハンガー（着替え） |
| `U+E009` | 入る |
| `U+E00A` | 出る |
| `U+E00B` | 画面 |
| `U+E00C` | 音楽 |
| `U+E00D` | 地球（サイト） |
| `U+E00E` | 電球（ヒント） |
| `U+E00F` | 碑（貢献者） |
| `U+E010` | チェック（空） |
| `U+E011` | チェック（済み） |
| `U+E012` | 家 |
| `U+E013` | 虫眼鏡（検索） |
| `U+E014` | フォルダ |
| `U+E015` | 保存 |
| `U+E016` | ごみ箱 |
| `U+E017` | 鍵 |
| `U+E018` | 閉じる |
| `U+E019` | 足す |
| `U+E01A` | 引く |
| `U+E01B` | 再生 |
| `U+E01C` | 一時停止 |
| `U+E01D` | やり直し |
| `U+E01E` | 注意 |
| `U+E01F` | 情報 |
| `U+E020` | ダウンロード |
| `U+E021` | アップロード |

</details>

---

## ❱ 制限【Limitations】

- アラビア文字・タイ文字など、文字をつなげて組む言語は正しく並ばない
- 家族・肌の色・国旗のような、いくつかを組み合わせる絵文字は1つにまとまらない
- 縦書きには対応しない
- 16の倍数でない大きさ、特に16pxより小さく使うと、ドットがつぶれて読みにくい

詳しくは [docs/known-limitations.md](docs/known-limitations.md)。

---

## ❱ 更新履歴【ChangeLog】

- **最新（v2.1）：** 元を Unifont 17.0.05 にして、絵文字を入れ直した。UI アイコン29種（U+E005〜U+E021）を加えた。
- **v1.1：** 絵文字を加えた。
- **v1.0：** 最初の版。剣・盾・ハートのアイコンを加えた。
- **元のフォントから変えた所：** [docs/modifications.md](docs/modifications.md)

---

## ❱ 作り方【Build】

```bash
bash scripts/build_all.sh source/unifont-17.0.05.otf NeoFont.ttf source/unifont_upper-17.0.05.otf 2.1
```

Python の fontTools と gcc が要る。手順の詳細は [skills/neofont-builder.md](skills/neofont-builder.md)。

文字を点と線で描く星座風の版も作れる。手順は [skills/pixelfont-constellation.md](skills/pixelfont-constellation.md)。

このページの見出し・見本・アイコンの画像は、[docs/images/src/](docs/images/src/) の HTML から作っている。

---

## ❱ ライセンス【License】

SIL Open Font License 1.1。GNU Unifont の作者の著作権表示と条文は [license.txt](license.txt) にある。

<div align="center">

# 🔤｜NeoFont - Game Font

**説明：** 艦長が自作のゲーム用に作ったドット絵のフォント。<br>GNU Unifont を元に、ゲームで使うアイコンと絵文字を足した。

*Every pixel, every letter. One file.*

![Version](https://img.shields.io/badge/version-2.1-555)
![Base](https://img.shields.io/badge/base-GNU%20Unifont%2017.0.05-2ea44f)
![License](https://img.shields.io/badge/license-OFL%201.1-blue)

</div>

---

## ❱ 情報【Information】

16 ドットのドット絵で、日本語を含むほぼすべての文字を1つのファイルで表示できるフォント。<br>
NeoNote・neo などの自作ソフトで使う。

```text
Font     : NeoFont
Version  : 2.1
Base     : GNU Unifont 17.0.05（unifont_upper の絵文字を含む）
Format   : TrueType (.ttf)
Glyphs   : 約 6 万字
Author   : argonaute_nemo
```

---

## ❱ 特徴【Highlights】

- 🔠 **幅広い文字**：ラテン・キリル・ギリシャ・かな・漢字・ハングルなど
- 😀 **絵文字**：顔・乗り物・記号などの絵文字を、同じドット絵で表示する
- ⚔️ **ゲーム用のアイコン**：剣・盾・ハートを文字として打てる
- 🎮 **ゲームでそのまま読める形**：軽い描画の仕組みでも読み込める形に変換してある

---

## ❱ 導入【Introduction】

1. `NeoFont.ttf` をダウンロードする
2. ダブルクリックしてインストールするか、ソフトのフォントの設定で指定する
3. 配る時は `license.txt` を一緒に入れる

約 10MB ある。ゲームに入れる時は、使う文字だけに絞ると軽くなる。

---

## ❱ アイコン【Icons】

| 文字 | 絵 |
|---|---|
| `U+E000` | 剣 |
| `U+E001` | 盾 |
| `U+E002` | ハート（満タン） |
| `U+E003` | ハート（半分） |
| `U+E004` | ハート（空） |

---

## ❱ 制限【Limitations】

- アラビア文字・タイ文字など、文字をつなげて組む言語は正しく並ばない
- 家族・肌の色・国旗のような、いくつかを組み合わせる絵文字は1つにまとまらない
- 縦書きには対応しない

詳しくは [docs/known-limitations.md](docs/known-limitations.md)。

---

## ❱ 更新履歴【ChangeLog】

- **最新（v2.1）：** 元を Unifont 17.0.05 にして、絵文字を入れ直した。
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

---

## ❱ ライセンス【License】

SIL Open Font License 1.1。GNU Unifont の作者の著作権表示と条文は [license.txt](license.txt) にある。

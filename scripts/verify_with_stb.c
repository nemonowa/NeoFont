/*
 * NeoFont.ttf が実際に stb_truetype (LWJGL/自作エンジン想定) で
 * ロード・ラスタライズできるかを検証するツール。
 *
 * ビルド:
 *   gcc -O2 -o verify_with_stb verify_with_stb.c -lm
 *
 * 使い方:
 *   ./verify_with_stb <フォントパス> [コードポイント(16進, 複数可)]
 *   例: ./verify_with_stb NeoFont.ttf 0x41 0x4e2d 0xE000 0x1F600
 *
 * コードポイントを省略した場合は、標準的な健全性チェック
 * (ラテン文字, CJK, 独自アイコン, 絵文字の代表点) を実行する。
 */
#define STB_TRUETYPE_IMPLEMENTATION
#include "stb_truetype.h"
#include <stdio.h>
#include <stdlib.h>

static void dump_char(stbtt_fontinfo *info, int codepoint) {
    int w, h, xoff, yoff;
    unsigned char *bitmap = stbtt_GetCodepointBitmap(
        info, 0, stbtt_ScaleForPixelHeight(info, 16), codepoint, &w, &h, &xoff, &yoff);
    if (!bitmap) {
        printf("U+%04X: グリフ取得失敗\n", codepoint);
        return;
    }
    printf("=== U+%04X  %dx%d ===\n", codepoint, w, h);
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            unsigned char v = bitmap[y * w + x];
            putchar(v > 128 ? '#' : (v > 32 ? '.' : ' '));
        }
        putchar('\n');
    }
    stbtt_FreeBitmap(bitmap, NULL);
}

int main(int argc, char **argv) {
    if (argc < 2) {
        printf("使い方: %s <フォントパス> [コードポイント(16進) ...]\n", argv[0]);
        return 1;
    }
    FILE *fp = fopen(argv[1], "rb");
    if (!fp) { printf("フォントを開けません: %s\n", argv[1]); return 1; }
    fseek(fp, 0, SEEK_END);
    long size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    unsigned char *buf = malloc(size);
    if (fread(buf, 1, size, fp) != (size_t)size) { printf("読み込みエラー\n"); return 1; }
    fclose(fp);

    stbtt_fontinfo info;
    if (!stbtt_InitFont(&info, buf, stbtt_GetFontOffsetForIndex(buf, 0))) {
        printf("フォント初期化に失敗しました\n");
        return 1;
    }
    printf("フォント初期化OK。numGlyphs=%d\n", info.numGlyphs);

    if (argc > 2) {
        for (int i = 2; i < argc; i++) {
            int cp = (int)strtol(argv[i], NULL, 0);
            dump_char(&info, cp);
        }
    } else {
        int defaults[] = {'A', 0x4e2d, 0xE000, 0xE001, 0xE002, 0xE003, 0xE004, 0x1F600, 0x1F3AE};
        for (size_t i = 0; i < sizeof(defaults) / sizeof(defaults[0]); i++) {
            dump_char(&info, defaults[i]);
        }
    }
    return 0;
}

# 同梱ライブラリ

## budoux-ja-phrases.js

スマートフォンで日本語の文が単語の途中で改行されないよう、文節の区切りに `<wbr>` を入れるスクリプトです。文字そのものは変えません。

- 元: [BudouX](https://github.com/google/budoux) 0.7.0（Google LLC、Apache License 2.0。全文は `budoux-LICENSE.txt`）
- 日本語モデルと HTML 処理部分だけを 1 ファイルにまとめています。
- 元のコード: `budoux-ja-phrases.src.js`

作り直す手順（作業用フォルダで）:

```bash
npm install budoux@0.7.0 esbuild@0.24.0
npx esbuild budoux-ja-phrases.src.js --bundle --minify --format=iife --target=es2017 --legal-comments=inline --outfile=budoux-ja-phrases.js
```

# 再現手順

Python 3.11以上（`-P` 利用時）、標準ライブラリ。最適化モードを使わないこと。ディレクトリ直下で実行：

```sh
sha256sum -c SHA256SUMS.txt
for f in verifier/*.py; do python3 "$f" || exit 1; done
```

PDF再生成（TeX Live 日本語環境）：

```sh
cd paper
uplatex -interaction=nonstopmode -halt-on-error article_ja.tex
uplatex -interaction=nonstopmode -halt-on-error article_ja.tex
dvipdfmx -o PAPER1_computational_v1.0-ja.pdf article_ja.dvi
```

学習ノートは `cd learning; sh build.sh`。PDF生成時の日時等によりハッシュが変わる可能性がある。有限検証は一般証明を代替しない。

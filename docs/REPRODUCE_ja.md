# 再現手順（日英公開稿）

## 環境・版の確認

ZIP 全体を展開し、配布ルートで実行する。推奨環境は Python 3.11 以降（標準ライブラリのみ、-P は3.11以降）。`-O`、`-OO`、`PYTHONOPTIMIZE` は使わない。SageMath 等の外部パッケージは不要。TeX のビルド環境とは独立である。

```sh
sha256sum -c CERTIFICATE_SHA256SUMS.txt
```

`sha256sum` がない環境では次の Python コマンドを使用できる。

```sh
python3 -c "import hashlib,pathlib; rows=pathlib.Path('CERTIFICATE_SHA256SUMS.txt').read_text().splitlines(); results=[(p,hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h) for h,p in (s.split(maxsplit=1) for s in rows)]; print(results); raise SystemExit(0 if len(results)==3 and all(ok for p,ok in results) else 1)"
```

第10節の値とも比較する。ハッシュはファイルの版の同一性を保証するもので、数学的検証の代用ではない。固定版 v1.0-ja（コミット 65faa9ecb13960b349714d1c1a82188201e1c10f）の3証明書とバイト単位で同一。`SHA256SUMS.txt` は本配布物のソース・文書・検証器・PDFを識別する（再コンパイル後にPDFのバイト列は変わり得る）。

## 主検査

```sh
python3 verifier/check_article_inputs.py
python3 verifier/check_tex_inputs.py
python3 verifier/verify_345.py
python3 verifier/verify_bridge.py
python3 verifier/verify_id204.py
```

最初の二つは異なる構文解析器で日英両版の境界例（各15項・11項）を証明書と照合する。第1の照合器は、日英両版の第8.2節の証明に表示した矢の昇順も読み取り、集合としてではなく順序付き列として証明書の `order_increasing` と完全一致することを照合する（隣接する二つの矢を入れ替えた表示12通りの拒否試験を含む）。また334型の重み5の複体次元も計数する。一般TeX解釈器ではなく、本稿の特定の表示形式に対応する。日英それぞれで、両照合器は345型の6種類の改変（符号変更、添字変更、道の走行順への因子反転、外側の矢の付け替え、内側・外側の加算記号の脱落）と346型の5種類の改変（添字変更、符号変更、項削除、内側・外側の加算記号の脱落）の拒否を試験する。345型は31段すべてについて命題5.2の条件1--3を検証し（族元の基底・積像および各段の J の基底に a を加えた行列に対する単位小行列式つき階数条件、計99）、出力の124 colon 等式はその帰結として命題5.2の証明から従う次数0--3の colon 等式の個数（31段×4次数）であって個別に数えた検査の数ではない。架橋開始例は144段・6橋指定（各開始例について証明書の巡回順 (X,Z,Y) の方向別非空状態数も出力し、第7.3節の表と照合できる）、346型は29モニック規則・47重なり・包含0、36状態・89遷移・全状態延長、9端点それぞれ45係数の照合を行う。

数学的な積 zyx は証明書では移動順 (x,y,z) と符号化される。支持の添字順は第7節で (X,Z,Y)、第8節で (X,Y,Z)。

## 補助検算・統合回帰検査

```sh
python3 run_regression.py
```

全12検証器を通常・安全パス(-P)・別ディレクトリ起動の3種類で実行する。`--mode normal`、`--mode safe`、`--mode outside` で分割でき、`--script NAME.py`（複数指定可）で対象を選べる。個別ログとJSON記録は `regression_logs/`。タイムアウトは成功に数えない。

全36実行の終了コードが0であることを確認する。補助検算4本と改変入力試験3本の位置づけは第10節および英語手順書を参照。

## 原稿のビルド

`paper/` で実行する。英語はpdfLaTeX、日本語はupLaTeX・dvipdfmx・jsarticle の標準書体（本文は明朝、見出しはゴシック）に対応する日本語フォントマップが必要（以下は原ノ味フォントの例）。日英共通の `references.bib` と標準の BibTeX・`amsalpha.bst` を使用する（データベースは ASCII のため通常の `bibtex` で両稿を処理できる）。初回からのビルドは次の順序で行う。

```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
uplatex -interaction=nonstopmode -halt-on-error article_ja.tex
bibtex article_ja
uplatex -interaction=nonstopmode -halt-on-error article_ja.tex
uplatex -interaction=nonstopmode -halt-on-error article_ja.tex
dvipdfmx -f ptex-haranoaji.map -f uptex-haranoaji.map article_ja.dvi
```

`references.bib` および分割 TeX を一緒に保持する。`.bbl` は生成物であり、投稿先が要求する場合は最新のビルドから同梱する。参照・目次の再実行警告が出る場合は LaTeX を追加実行し、各 `.blg` と最終 `.log` に未定義の引用・参照がないことを確認する。日本語フォント埋め込みは `pdffonts article_ja.pdf` で確認できる。英語版は T1 エンコーディングを用いるため、cm-super の Type 1 フォントを導入しておくと、ビットマップ（Type 3）ではなくアウトラインフォントが埋め込まれる。TeXを正本とし、旧Markdownは未同期のため同梱しない。

## 検証の範囲

有限検証は一般の全次数・全標数の証明、人間の専門家による査読、または論文全体の形式検証を代替しない。AI利用およびLean形式化の範囲は現行論文の末尾を参照する。

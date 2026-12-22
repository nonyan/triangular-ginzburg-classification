# 三角箙における Ginzburg 正則ポテンシャルの存在分類
# Existence Classification of Ginzburg-Regular Potentials on Triangular Quivers

著者 / Author：中村 章仁（Akihito Nakamura）

現行版 / Current version：v1.3.1（変更点は[改訂履歴](CHANGELOG.md) / see the changelog）

プレプリント / Preprint：[Hexagon 2612.05766v1](https://hexagonmath.org/2612.05766v1)（2026-12-22、v1.3.1 の英語稿 / English manuscript of v1.3.1）

任意の体 k と正整数 a,b,c に対し、三角箙 Q(a,b,c) 上の斉次三次 Ginzburg 正則ポテンシャルの存在は C=a²+b²+c²−abc ≤ 0 かつ C≠−2 と同値。許容型には任意の可換環に共通する整数係数例が存在する。

## 論文 / Manuscripts

- [日本語PDF / Japanese PDF](paper/article_ja.pdf)
- [English PDF](paper/main.pdf)
- TeX sources: `paper/article_ja.tex`, `paper/main.tex` and its five included files; shared bibliography `paper/references.bib` (BibTeX, `amsalpha`).

日英両稿の数学的内容は共通である。著者は日本語版の数学的議論と証明を読み確認した。英語版は日本語版をもとに生成AIを用いて作成し、日英の整合性の確認にも生成AIを用いた。AI利用、著者による検証の範囲、Lean形式化との関係は各論文の末尾を参照。Hexagonでの公開は学術誌による査読・受理を意味しない。

The two manuscripts have the same mathematical content. The author examined the mathematical arguments and proofs of the Japanese manuscript; the English manuscript was prepared from the Japanese version using generative AI, and consistency between the two versions was also checked using generative AI. See the end of each manuscript for the disclosure of AI use, the scope of the author's verification and the relation to the Lean formalization.

## 再現 / Reproduction

- [日本語手順](docs/REPRODUCE_ja.md) / [English instructions](docs/REPRODUCE_en.md)
- `certificates/`: three fixed certificates, identical to the earlier public release [v1.0-ja](https://github.com/nonyan/triangular-ginzburg-classification/tree/65faa9ecb13960b349714d1c1a82188201e1c10f).
- `verifier/`: 12 Python scripts; `run_regression.py`: regression runner.
- `CERTIFICATE_SHA256SUMS.txt` and `SHA256SUMS.txt`: file identity.

Use Python 3.11+ without optimization. Run `python3 run_regression.py` from the distribution root. Finite checks must be combined with the general mathematical arguments.

## Lean形式化 / Lean formalization

主定理に対応する定理の Lean 形式化は別リポジトリで公開されている / A Lean formalization of a theorem corresponding to the main theorem is published separately:
[nonyan/triangular-ginzburg-lean-formalization](https://github.com/nonyan/triangular-ginzburg-lean-formalization)（固定コミット / fixed commit `18c321108c47ee960805d9f1506d997535602e68`）。主定理との関係と検証の範囲は各論文の「Lean による形式化について」/ "Lean Formalization" を参照。

## 研究履歴 / History

[研究成立年表](RESEARCH_HISTORY.md)・[重要な旧版](history/README.md)・[来歴と検証範囲](PROVENANCE.md)・[引用案内](CITATION.md)・[改訂履歴](CHANGELOG.md)。

旧公開版は固定コミットで参照できる。学習ノートは現行配布物には含めない。旧版の履歴は変更しない。

# Reproduction instructions (bilingual preprint)

## Requirements and file identity

Extract the entire archive, and run the commands from its root. The recommended environment is Python 3.11 or later (standard library only; `-P` is available from 3.11). Do not use `-O`, `-OO`, or `PYTHONOPTIMIZE`: several checks use assertions. No SageMath, Singular, or external Python packages are required. The TeX build is separate from the finite computations.

Verify the original bytes of the three certificates first:

```sh
sha256sum -c CERTIFICATE_SHA256SUMS.txt
```

Alternatively, use Python (no shell hash utility needed):

```sh
python3 -c "import hashlib,pathlib; rows=pathlib.Path('CERTIFICATE_SHA256SUMS.txt').read_text().splitlines(); results=[(p,hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h) for h,p in (s.split(maxsplit=1) for s in rows)]; print(results); raise SystemExit(0 if len(results)==3 and all(ok for p,ok in results) else 1)"
```

Compare the digests with Section 10 of the manuscript. The JSON files are unchanged from the fixed release `v1.0-ja`, commit `65faa9ecb13960b349714d1c1a82188201e1c10f` (see README). Hashes identify files, not mathematical correctness. `SHA256SUMS.txt` identifies the distributed source, documents, verifier code, and PDFs. Run its check before altering any of these files; the build may change the PDF bytes even if the rendered content is unchanged.

## Core finite checks

```sh
python3 verifier/check_article_inputs.py
python3 verifier/check_tex_inputs.py
python3 verifier/verify_345.py
python3 verifier/verify_bridge.py
python3 verifier/verify_id204.py
```

| Script | Expected result and role |
|---|---|
| `check_article_inputs.py` | Supplementary check: compare the two boundary displays in each language to the certificates and fixed transcriptions; read the increasing arrow order printed in the proof of Theorem 8.2 in each language and require exact agreement with the certificate's `order_increasing` as an ordered sequence, not as a set (each of the 12 adjacent transpositions of the displayed order is rejected); reject altered displays and altered certificate tensors; independently count the (3,3,4) weight-five complex dimensions (8, 163, 450, 324), Euler characteristic 29. |
| `check_tex_inputs.py` | Supplementary check: a separate restricted parser checks both languages and rejects altered displays. |
| `verify_345.py` | 15 terms; verification of conditions 1--3 of Proposition 5.2 for all 31 steps, using 99 characteristic-independent rank checks (bases and product images of the family members, and the rows of J together with a for each step). The reported 124 colon equalities are a consequence of these verified conditions (degrees 0--3 for each of the 31 steps, by the proof of Proposition 5.2), not separately counted checks. |
| `verify_bridge.py` | Five initial examples, 144 nonempty states/steps, six bridge specifications. It also prints the nonempty states per family in the certificate cyclic order (X,Z,Y) for comparison with the table in Section 7.3. |
| `verify_id204.py` | 29 monic rules, 47 overlaps, zero inclusions, 36 reachable DFA states, 89 transitions, extension from every state, 45 exact coefficients for each of nine endpoint pairs. |

The two display parsers check the particular grouped TeX syntax in Theorems 8.1 and 8.2; they are not general TeX interpreters or checks of the complete proofs. In the manuscript, the product `zyx` corresponds to the certificate's traversal sequence `(x,y,z)`. Section 7 uses support indices in order `(X,Z,Y)`, whereas Section 8 uses `(X,Y,Z)`. The different term orders in Sections 6 and 8.2 are explained in Section 10.

## Supplementary and negative checks

`check_334.py`, `check_common_homology.py`, `check_pbw.py`, and `check_coverage.py` are finite diagnostic tests, not premises of the general proofs. `test_345.py`, `test_bridge.py`, and `test_verifier.py` test rejection of corrupted inputs. In each language, both display checkers test rejection of six type-345 mutations (sign change, index change, reversal to traversal-order factors, reassignment of an outer arrow, and omission of an inner or outer additive separator) and five type-346 mutations (index change, sign change, term deletion, and omission of an inner or outer additive separator).

Run all 12 scripts in three invocation modes:

```sh
python3 run_regression.py
```

For a smaller run, use `--mode normal`, `--mode safe` (uses `-P`), or `--mode outside` (an unrelated working directory and absolute script paths); optionally repeat `--script NAME.py` to select scripts. Each invocation writes a log and a JSON record to `regression_logs/`. Success requires exit code zero; a timeout is recorded as a failure, not a pass.

All 36 invocations should complete with exit code zero.

## Build the manuscripts

From the distribution root, change to `paper/`. The English manuscript requires a TeX installation with pdfLaTeX and the packages listed in `main.tex`. The Japanese manuscript requires upLaTeX, dvipdfmx, and Japanese font maps for the standard jsarticle typefaces (Mincho for the body text, Gothic for headings); the commands below use Harano Aji. Both manuscripts use the shared `references.bib`, standard BibTeX, and the AMS `amsalpha.bst` style; the database is ASCII, so standard `bibtex` works for both manuscripts. For a clean build, run:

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

Keep `references.bib` together with the TeX sources. The `.bbl` files are generated; include the matching generated files in a submission package if required by the venue. Repeat the corresponding LaTeX pass if the log requests another run for labels or the table of contents, and check each `.blg` and final `.log` for unresolved citations or references. Use `pdffonts article_ja.pdf` to inspect Japanese font embedding (Poppler is optional). The English manuscript uses the T1 font encoding; install the cm-super Type 1 fonts so that pdfLaTeX embeds outline fonts rather than bitmap (Type 3) fonts. The TeX sources are authoritative. No synchronized Markdown rendering is supplied. `main.tex` and its included sources are needed together.

## Scope

The finite checks certify the inputs used in the proof. The implications in every characteristic and degree follow from the general mathematical arguments in Sections 5–9, not from testing selected fields or truncated degrees. Refer to the current manuscript for the disclosure of AI use, the author's verification and the scope of Lean formalization. Neither publication in this repository nor the finite checks constitute independent human peer review.

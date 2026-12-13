# Question 9.1 — Exact-girth 3-dimensional matching

**Research manuscript / candidate solution — not peer-reviewed.**

This repository collects a candidate answer to Question 9.1 in Janosch Döcker, Britta Dorn, Hannah Van Santvliet and Katrin Willger, [Connecting k-Dimensional Matching and Exact Cover by k-Sets (arXiv:2611.31145v1)](https://arxiv.org/abs/2611.31145v1), together with proof manuscripts, finite verification programs and recorded results.

## Main claims

- For every fixed integer r ≥ 4, 3-dimensional matching remains NP-complete when each element occurs exactly three times and the incidence graph is 3-vertex-connected with girth exactly 2r.
- On the same class, exact counting is #P-complete under a polynomial-time metric reduction: one counting query and exact integer division. This is not a parsimonious reduction.
- The strengthened manuscript additionally claims hardness for a family with girth at least (log₂ N)/40, where N is the number of vertices of the resulting incidence graph. The counting reduction uses two nonadaptive queries and polynomial-time arithmetic.
- The strengthened manuscript supplies a self-contained hardness starting point and an explicit finite-group construction with a polynomial size bound for the growing-girth case.

The construction replaces variables and clauses of a tripartitioned positive 1-in-3 SAT template by two kinds of components, which respectively enforce equality and exactly-one constraints. It preserves the required tripartition, cubicity, 3-connectivity and exact girth. For fixed source size n, the component extension counts satisfy Z_out = D^(n/3) Z_in, with D = α₀α₁α₂β₁β₀² > 0 (see the strengthened manuscript for definitions).

## Files / 研究材料

| File | Contents |
|---|---|
| [Q9.1.md](Q9.1.md) | 原始中文候选证明：固定精确围长及增长围长 |
| [review.md](review.md) | 加强证明、独立推导的困难性起点与改进的围长界 |
| [check_q91.py](check_q91.py) | 围长 8、10、12 的有限验证 |
| [q91.json](q91.json) | 对应正例、反例及校准计数的原始记录 |
| [validate_q.py](validate_q.py) | 矩阵约化字、端口权重和校准实例的有限验证 |
| [validate_q.txt](validate_q.txt) | 上述验证的历史输出 |
| [source_test.py](source_test.py) | 自包含困难性起点的结构和计数检查 |
| [source_test.txt](source_test.txt) | 上述检查的历史输出 |

## 复现 / Reproduction

Python 3.10+; standard library only. Keep assertions enabled (do not use -O). Run from the repository root:

```sh
python check_q91.py
python validate_q.py
python source_test.py
```

Compare the first command's JSON to q91.json and the remaining outputs to the corresponding .txt files. These finite checks test specific constructions and counting identities; they are not a substitute for the general proof.

### Recorded results / 已有验证记录

| Exact girth | Positive instance vertices | Positive count | Negative count | Calibration count |
|---:|---:|---:|---:|---:|
| 8 | 738 | 192 | 0 | 12 |
| 10 | 2034 | 192 | 0 | 12 |
| 12 | 3222 | 1119744 | 0 | 216 |

The additional validation records report 49,149 reduced matrix words, a 42-vertex host, a 246-vertex calibrator, and 12,288 solutions for a 63-variable source example.

## 中文说明

本专题针对上述预印本 Question 9.1。候选结论为：对于每个固定整数 r ≥ 4，在关联图三正则、三点连通且围长恰为 2r 的三维匹配实例中，判定完美匹配是否存在仍为 NP 完全，计数在允许算术后处理的度量归约下为 #P 完全。加强稿还给出对数围长限制下的困难性结果，并明确区分固定围长和可增长围长时的计数归约。

**证据边界：** 两篇研究稿均待独立数学复核和同行评议；有限程序检验不能证明无限族定理。全球学术优先权尚未确认，未声称已有同行认可的解答，也未声称解决一般 P 与 NP 问题。本库保留原始研究稿及历史验证输出，不把本次资料迁移描述为新的实验或证明。

## Provenance / 来源

The eight original research files are copied from the matching/ research directory (original path: RingSAT/matching/) at source commit d5baf077c5aa7d6312abf4b774e881f7c4e1b510. The README is an editorial summary prepared for this standalone repository; it is not part of the original proof. No unrelated research material is included.

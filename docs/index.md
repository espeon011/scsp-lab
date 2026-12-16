# 最短共通超配列問題 (SCSP)

Shortest Common Supersequence Problem (SCSP) は与えられた複数の配列に対し,
その全てを部分配列に持つ配列 (共通超配列) の中で長さが最小のものを見つける問題.

この問題は ($\mathrm{P} = \mathrm{NP}$ でなければ) 多項式時間線形近似アルゴリズムを持たない事が示されており[^1],
本質的に難しい問題である.

## 記号

- $\Sigma$: アルファベットの集合
- $S = \{ s_1, \dots, s_n \}$: 文字列の集合
- $q = |\Sigma|$: アルファベットの数
- $k = \max_{s \in S} |s|$: 最大文字列長
- $n = |S|$: 文字列の数

## インストール

```sh
uv add "scsp-lab[all] @ git+https://github.com/espeon011/scsp-lab"
```

## 使い方

```python
import scsp

instance = scsp.example.load("uniform_q26n004k015-025.txt")
model = scsp.model.dp.Model(instance)
print(model.solve())
```

[^1]: Tao Jiang and Ming Li. 1995. On the Approximation of Shortest Common Supersequences and Longest Common Subsequences. SIAM J. Comput. 24, 5 (Oct. 1995), 1122–1139. https://doi.org/10.1137/S009753979223842X

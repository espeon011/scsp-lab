# Shortest Common Supersequence Problem

Shortest Common Supersequence Problem (SCSP) は与えられた複数の配列に対し,
その全てを部分配列に持つ配列 (共通超配列) の中で長さが最小のものを見つける問題. 

この問題は ($\mathrm{P} = \mathrm{NP}$ でなければ) 多項式時間線形近似アルゴリズムを持たない事が示されており[^1], 
本質的に難しい問題である. 

## 記号

- $\Sigma$: アルファベットの集合
- $S = \\{ s_1, \dots, s_n \\}$: 文字列の集合
- $q = |\Sigma|$: アルファベットの数
- $k = \max_{s \in S} |s|$: 最大文字列長
- $n = |S|$: 文字列の数

## モデル

- `DP` 動的計画法[^5]
- `ALPHABET` アルファベットアルゴリズム[^3]
- `ALPHABET_REDUCTION` アルファベットアルゴリズム + 後処理
- `MM` Majority Merge アルゴリズム[^1]
- `WMM` Weighted Majority Merge アルゴリズム[^4]
- `LA_SH` Look-Ahead Sum-Height アルゴリズム[^7]
- `LA_SW` Look-Ahead Sum-Height を WMM を元に拡張してみた
- `DR` Deposition and Reduction アルゴリズム[^9]
- `IBS_SCS` IBS_SCS アルゴリズム[^2]
- `DESCENDING` 2 つの文字列の SCS を DP で求める方法を用いて長い方から 2 個ずつマージする方法
- `LINEAR1_SCIP` 整数線形計画モデル(SCIP)
- `LINEAR1_HIGHS` 整数線形計画モデル(HiGHS)
- `LINEAR1_CPSAT` 整数線形計画モデル(CP-SAT)
- `LINEAR1_CHOCO` 整数線形計画モデル(Choco)
- `LINEAR1_HEXALY` 整数線形計画モデル(Hexaly)
- `AUTOMATON_CPSAT` オートマトン制約を用いた数理計画モデル(CP-SAT)
- `WMM_HEXALY` Weighted Majority Merge アルゴリズムの重みの部分を Hexaly の決定変数で置き換えたもの
- `WMM_HEXALY_INIT` 上記モデルにおいて初期重みを `WMM` と同じになるよう設定したもの
- `DIDP` DIDP ソルバーを用いた定式化[^8][^6]
- `DR_ALPHABET_CPSAT` アルファベットアルゴリズムで構築した解の部分配列の中を探索(CP-SAT)
- `DR_ALPHABET_CHOCO` アルファベットアルゴリズムで構築した解の部分配列の中を探索(Choco)
- `DR_ALPHABET_HEXALY` アルファベットアルゴリズムで構築した解の部分配列の中を探索(Hexaly)

## ベンチマーク

数理最適化ソルバーは時間制限を 1 分に設定して実行. (最適化ソルバー側が有利すぎるか...? )

| モデル名 | UNIFORM <br> $q=26$ <br> $15 \leq k \leq 25$ <br> $n=4$ | UNIFORM <br> $q=26$ <br> $15 \leq k \leq 25$ <br> $n=8$ | UNIFORM <br> $q=26$ <br> $15 \leq k \leq 25$ <br> $n=16$ | UNIFORM <br> $q=5$ <br> $k=10$ <br> $n=10$ | UNIFORM <br> $q=5$ <br> $k=10$ <br> $n=50$ | NUCLEOTIDE <br> $k=10$ <br> $n=10$ | NUCLEOTIDE <br> $k=50$ <br> $n=50$ | PROTEIN <br> $k=10$ <br> $n=10$ | PROTEIN <br> $k=50$ <br> $n=50$ |
| :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `DP`                 | **62*** 🥇 | -         | -          | -          | -         | -          | -          | -         | -          |
| `ALPHABET`           | 625        | 650       | 650        | 50         | 50        | 40         | 250        | 190       | 1000       |
| `ALPHABET_REDUCTION` | 79         | 155       | 256        | 45         | 50        | 39         | 201        | 71        | 782        |
| `MM`                 | 74         | 148       | 198        | 32         | 36        | 27         | 150        | 62        | 536        |
| `WMM`                | 75         | 128       | 176        | 32         | 37        | 26         | 146        | 57        | 475        |
| `LA_SH`              | 70         | 132       | 170        | 31         | 38        | 28         | 144        | 51        | 497        |
| `LA_SW`              | 68         | 111       | 153        | 31         | 36        | 26         | 139        | 51        | **419** 🥇 |
| `DR`                 | 68         | 127       | 168        | 30         | 36        | 27         | 141        | 50        | 491        |
| `IBS_SCS`            | 73         | 114       | 171        | 28         | **34** 🥇 | **24** 🥇  | **132** 🥇 | 50        | 462        |
| `DESCENDING`         | 65         | 105       | 148        | 35         | 49        | 31         | 165        | 50        | 456        |
| `LINEAR1_SCIP`       | 72         | 175       | -          | 52         | -         | 42         | -          | 70        | -          |
| `LINEAR1_HIGHS`      | 75         | 148       | -          | 49         | -         | 30         | -          | 63        | -          |
| `LINEAR1_CPSAT`      | 64         | 130       | 287        | 28         | 240       | **24** 🥇  | -          | 48        | -          |
| `LINEAR1_CHOCO`      | 67         | 116       | 170        | **27** 🥇  | 37        | 25         | 176        | 46        | 678        |
| `LINEAR1_HEXALY`     | 64         | 154       | 280        | 34         | 358       | 29         | -          | 52        | -          |
| `AUTOMATON_CPSAT`    | 69         | 134       | 243        | 28         | 39        | 24         | -          | 48        | -          |
| `WMM_HEXALY`         | **62** 🥇  | 102       | 160        | **27** 🥇  | **34** 🥇 | **24** 🥇  | 138        | **44** 🥇 | 499        |
| `WMM_HEXALY_INIT`    | 64         | 105       | 150        | **27** 🥇  | **34** 🥇 | **24** 🥇  | 138        | 45        | 454        |
| `DIDP`               | **62*** 🥇 | **99** 🥇 | 149        | **27*** 🥇 | **34** 🥇 | **24*** 🥇 | 133        | **44** 🥇 | 489        |
| `DR_ALPHABET_CPSAT`  | **62** 🥇  | 102       | 141        | 29         | **34** 🥇 | **24** 🥇  | 136        | 46        | 444        |
| `DR_ALPHABET_CHOCO`  | 64         | 109       | 152        | 29         | **34** 🥇 | **24** 🥇  | 138        | 47        | 457        |
| `DR_ALPHABET_HEXALY` | **62** 🥇  | 100       | **137** 🥇 | 29         | 38        | **24** 🥇  | 144        | 46        | 457        |
| | | | | | | | | | |

- 実行環境は
  - CPU: AMD Ryzen 5 5500 (12 core)
  - RAM: 32GB
- 「*」 マークがついているものは最適性の証明ができたもの.
- パラメータを持つアルゴリズムについては下記の設定で実行
  - `IBS_SCS` $\beta = 100$, $\kappa = 7$. 
  - `LA_SH` $m = 3$, $l = 1$.
  - `LA_SW` $m = 3$, $l = 1$.
  - `DR` Deposition プロセス, Reduction プロセスは両方とも $(3, 1)$-LA-SH を採用. 
  - `LINEAR1_CHOCO` は `ParallelPortfolio` でスレッド数 4. 
    モデルの複製 1 つごとにメモリを消費するため, 最大のインスタンスに合わせて抑えている. 
  - `DR_ALPHABET_CHOCO` は `ParallelPortfolio` でスレッド数 8. 

## 解法の分類

| 探索法\構築法 | 前から1文字ずつ取ってくる | 大きい解から削減 | その他 |
| --- | --- | --- | --- |
| 貪欲 | `MM` <br> `WMM` <br> `LA_SH` <br> `LA_SW` | `ALPHABET_REDUCTION` <br> `DR`| `ALPHABET` <br> `DESCENDING` |
| ビームサーチ | `IBS_SCS` <br> `DIDP` | | |
| 全探索 | `DP` <br> `DIDP` | `DR_ALPHABET_CPSAT` <br> `DR_ALPHABET_CHOCO` | `LINEAR1_SCIP` <br> `LINEAR1_HIGHS` <br> `LINEAR1_CPSAT` <br> `LINEAR1_CHOCO` <br> `AUTOMATON_CPSAT` |
| アニーリング? | `WMM_HEXALY` <br> `WMM_HEXALY_INIT` | `DR_ALPHABET_HEXALY` | `LINEAR1_HEXALY` |

### 解の構成法

- 前から1文字ずつ取ってきて構成する ... `DP`, `MM`, `WMM`, `LA_SH`, `LA_SW`, `IBS_SCS`, `WMM_HEXALY`, `WMM_HEXALY_INIT`, `DIDP`
- 大きい解から不要なものを削減 ... `ALPHABET_REDUCTION`, `DR`, `DR_ALPHABET_CPSAT`, `DR_ALPHABET_CHOCO`, `DR_ALPHABET_HEXALY`
- その他 ... `ALPHABET`, `DESCENDING`, `LINEAR1_SCIP`, `LINEAR1_HIGHS`, `LINEAR1_CPSAT`, `LINEAR1_CHOCO`, `LINEAR1_HEXALY`, `AUTOMATON_CPSAT`

### 探索法

解を直接構成する方法で他に分類できないものは貪欲に分類している.
また, 全探索に分類されるモデルは理論的に最適解に到達できるものだが,
(制限) とあるものは探索範囲がより狭いため本来の問題の最適解に到達できない可能性がある. 

- 貪欲 ... `ALPHABET`, `ALPHABET_REDUCTION`, `MM`, `WMM`, `LA_SH`, `LA_SW`, `DESCENDING`, `DR`
- ビームサーチ ... `IBS_SCS`, `DIDP`
- 全探索 ... `DP`, `DIDP`, `LINEAR1_SCIP`, `LINEAR1_HIGHS`, `LINEAR1_CPSAT`, `LINEAR1_CHOCO`, `AUTOMATON_CPSAT`, `DR_ALPHABET_CPSAT` (制限), `DR_ALPHABET_CHOCO` (制限)
- アニーリング? ... `WMM_HEXALY`, `WMM_HEXALY_INIT`, `DR_ALPHABET_HEXALY`, `LINEAR1_HEXALY`

[^1]: Tao Jiang and Ming Li. 1995. On the Approximation of Shortest Common Supersequences and Longest Common Subsequences. SIAM J. Comput. 24, 5 (Oct. 1995), 1122–1139. https://doi.org/10.1137/S009753979223842X. 
[^2]: Sayyed Rasoul Mousavi, Fateme Bahri, Farzaneh Sadat Tabataba, An enhanced beam search algorithm for the Shortest Common Supersequence Problem, Engineering Applications of Artificial Intelligence, Volume 25, Issue 3, 2012, Pages 457-467, ISSN 0952-1976, https://doi.org/10.1016/j.engappai.2011.08.006.
[^3]: Paolo Barone, Paola Bonizzoni, Gianluca Delta Vedova, and Giancarlo Mauri. 2001. An approximation algorithm for the shortest common supersequence problem: an experimental analysis. In Proceedings of the 2001 ACM symposium on Applied computing (SAC '01). Association for Computing Machinery, New York, NY, USA, 56–60. https://doi.org/10.1145/372202.372275
[^4]: Branke, J., Middendorf, M. & Schneider, F. Improved heuristics and a genetic algorithm for finding short supersequences. OR Spektrum 20, 39–45 (1998). https://doi.org/10.1007/BF01545528
[^5]: Timkovskii, V.G. Complexity of common subsequence and supersequence problems and related problems. Cybern Syst Anal 25, 565–580 (1989). https://doi.org/10.1007/BF01075212
[^6]: https://github.com/okaduki/opt100, 2025-09-09 アクセス. 
[^7]: Ning, K., Choi, K. P., Leong, H. W., & Zhang, L. (2005). A post-processing method for optimizing synthesis strategy for oligonucleotide microarrays. Nucleic acids research, 33(17), e144. https://doi.org/10.1093/nar/gni147
[^8]: https://zenn.dev/okaduki/articles/7f9a3f3c54bc98, 2025-09-09 アクセス. 
[^9]: Ning, K., Leong, H.W. Towards a better solution to the shortest common supersequence problem: the deposition and reduction algorithm. BMC Bioinformatics 7 (Suppl 4), S12 (2006). https://doi.org/10.1186/1471-2105-7-S4-S12

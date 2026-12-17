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

[^1]: Tao Jiang and Ming Li. 1995. On the Approximation of Shortest Common Supersequences and Longest Common Subsequences. SIAM J. Comput. 24, 5 (Oct. 1995), 1122–1139. https://doi.org/10.1137/S009753979223842X. 
[^2]: Sayyed Rasoul Mousavi, Fateme Bahri, Farzaneh Sadat Tabataba, An enhanced beam search algorithm for the Shortest Common Supersequence Problem, Engineering Applications of Artificial Intelligence, Volume 25, Issue 3, 2012, Pages 457-467, ISSN 0952-1976, https://doi.org/10.1016/j.engappai.2011.08.006.
[^3]: Paolo Barone, Paola Bonizzoni, Gianluca Delta Vedova, and Giancarlo Mauri. 2001. An approximation algorithm for the shortest common supersequence problem: an experimental analysis. In Proceedings of the 2001 ACM symposium on Applied computing (SAC '01). Association for Computing Machinery, New York, NY, USA, 56–60. https://doi.org/10.1145/372202.372275
[^4]: Branke, J., Middendorf, M. & Schneider, F. Improved heuristics and a genetic algorithm for finding short supersequences. OR Spektrum 20, 39–45 (1998). https://doi.org/10.1007/BF01545528
[^5]: Timkovskii, V.G. Complexity of common subsequence and supersequence problems and related problems. Cybern Syst Anal 25, 565–580 (1989). https://doi.org/10.1007/BF01075212
[^6]: https://github.com/okaduki/opt100, 2025-09-09 アクセス. 
[^7]: Ning, K., Choi, K. P., Leong, H. W., & Zhang, L. (2005). A post-processing method for optimizing synthesis strategy for oligonucleotide microarrays. Nucleic acids research, 33(17), e144. https://doi.org/10.1093/nar/gni147
[^8]: https://zenn.dev/okaduki/articles/7f9a3f3c54bc98, 2025-09-09 アクセス. 
[^9]: Ning, K., Leong, H.W. Towards a better solution to the shortest common supersequence problem: the deposition and reduction algorithm. BMC Bioinformatics 7 (Suppl 4), S12 (2006). https://doi.org/10.1186/1471-2105-7-S4-S12

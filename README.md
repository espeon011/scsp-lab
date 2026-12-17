# scsp-lab

最短共通超配列問題 (Shortest Common Supersequence Problem, SCSP) の解法の実装とベンチマーク.

解法の説明とベンチマーク結果は <https://espeon011.github.io/scsp-lab/> を参照.

## 使い方

このリポジトリ自体をパッケージとしてインポートすることができます. 
配布名は `scsp-lab`、import 名は `scsp` です.

```sh
uv add "scsp-lab[all] @ git+https://github.com/espeon011/scsp-lab"         # 全ソルバー
uv add "scsp-lab[cpsat,highs] @ git+https://github.com/espeon011/scsp-lab" # 必要なものだけ
```

ソルバーは extras として分かれています. 純 Python のモデル (`alphabet`, `dp`, `mm`, `wmm` など) は extras なしで動きます.

| extra | ソルバー | 使うモデル |
| --- | --- | --- |
| `cpsat` | OR-Tools CP-SAT | `*_cpsat` |
| `highs` | HiGHS | `*_highs` |
| `scip` | SCIP | `*_scip` |
| `choco` | Choco | `*_choco` |
| `hexaly` | Hexaly (要ライセンス) | `*_hexaly`, `wmm_hexaly_init` |
| `didp` | DIDPPy | `didp`, `didp_*` |
| `numba` | (ソルバーではなく高速化用) Numba | `wmm_hexaly_numba*`, `wmm_hexaly_cfunc*` (`hexaly` と併用) |
| `all` | 上記すべて | |

例えば次のように使用する. 

```python
>>> import scsp
>>> instance = scsp.example.load("uniform_q26n008k015-025.txt")
>>> model = scsp.model.wmm.Model(instance)
>>> solution = model.solve()
>>> scsp.util.show(instance, solution)
--- Solution (of length 128) ---
 Sol: pioyjpbilrdeqtxfgknwzxubcevgolndcqkazbfpruvdghmpxjbrinqtvxcflcdgtdvyzscoebhmsrucdtqfzbrovpsviguimprvoxzpcqvxsdsbnnplbgiwxfdehops
str1: -------------t---k---------g--n---k------u---hmpx----n--------------------h------tq----------g-------xz---vx----------i--------s
str2: -io-j--i----q--f------------oln------b----------x--------xc-------v--s--------u---q------p-vi---------------s-sb--------xf------
str3: ----------------------u------l--c-------------------in-------------y--co----s----------ov-----------o-zp----------pl----------p-
str4: -i--------------g--------ev--------az-------g-----br----------d--d-------b-----c----------sv------rv------------nn---g---f------
str5: p--y-p--lr----------zxu-c--------------p------m-------q-v------gtd-----------------f----------ui---v----c----dsb-------------o--
str6: p-----b---de--------------v----dc---------vd---p-----------f--------zs-----ms--------bro-----------------qv----b----b-------h---
str7: -----------e------n----bc-----------z-f----------j-----tvx--------------e----r------zbr-v---ig---p-----------------l-------e----
str8: ---------r----x----w-x-----------qk-----r--d-------r--------lc--t------o--------dt--------------mpr----p---x-----------w--d-----
```

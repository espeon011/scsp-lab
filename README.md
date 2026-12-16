# 数理最適化自由帳

数理最適化関連で勉強した内容を Marimo のノートブック形式で `notebooks` 配下にアップロードしています. 
Marimo の Jupyter Export 機能を使って `.ipynb` 形式で `__marimo__` 配下に Jupyter Notebook に変換されたものが保存されています. 
更に nbconvert を使って Jupyter Notebook を Markdown に変換したものもアップロードしています. 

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

## Marimo 起動

```shell
uv run marimo edit --headless --host 0.0.0.0 --sandbox --no-token <ノートブックのパス>
```

Marimo をリモートマシンで起動している場合,
表示された IP アドレスをリモートマシンの IP アドレスに変更してブラウザからアクセスする. 

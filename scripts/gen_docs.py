"""registry と各モデルの README.md から, サイトの解法ページを生成する.

生成先は docs/models/ (git 管理外). `just doc` / `just doc-serve` の前に自動で実行される.
"""

import shutil
from pathlib import Path

from scsp import registry

ROOT = Path(__file__).resolve().parent.parent
MODEL_SRC = ROOT / "src" / "scsp" / "model"
OUT = ROOT / "docs" / "models"
REPO = "https://github.com/espeon011/scsp-lab"

CONSTRUCTION_LABEL = {
    "forward": "前から 1 文字ずつ",
    "reduction": "大きい解から削減",
    "other": "その他",
}
SEARCH_LABEL = {
    "greedy": "貪欲",
    "beam": "ビームサーチ",
    "exhaustive": "全探索",
    "local": "局所探索",
}
EXTRA_LABEL = {
    "cpsat": "CP-SAT",
    "highs": "HiGHS",
    "scip": "SCIP",
    "choco": "Choco",
    "hexaly": "Hexaly",
    "didp": "DIDPPy",
}


def model_link(name: str) -> str:
    return f"[{name}]({name}.md)"


def catalog() -> str:
    lines = [
        "# 解法一覧",
        "",
        "このページは `src/scsp/registry.py` から自動生成されています.",
        "",
        "| モデル | 概要 | 構成法 | 探索法 | ソルバー | 厳密 |",
        "| --- | --- | --- | --- | --- | :---: |",
    ]
    for name, info in registry.MODELS.items():
        lines.append(
            "| "
            + " | ".join(
                [
                    model_link(name) + "".join(f"[^{key}]" for key in info.references),
                    info.title,
                    CONSTRUCTION_LABEL[info.construction],
                    ", ".join(SEARCH_LABEL[s] for s in info.search),
                    EXTRA_LABEL[info.extra] if info.extra else "-",
                    "✓" if info.exact else "",
                ]
            )
            + " |"
        )
    lines += [
        "",
        "- **厳密**: 元の問題の最適解に到達でき, 最適性を証明しうる.",
        "",
        "## 分類",
        "",
        "| 探索法 \\ 構成法 | " + " | ".join(CONSTRUCTION_LABEL.values()) + " |",
        "| --- |" + " --- |" * len(CONSTRUCTION_LABEL),
    ]
    for search, search_label in SEARCH_LABEL.items():
        cells = []
        for construction in CONSTRUCTION_LABEL:
            names = [
                model_link(n)
                for n, info in registry.MODELS.items()
                if info.construction == construction and search in info.search
            ]
            cells.append(" <br> ".join(names))
        lines.append(f"| {search_label} | " + " | ".join(cells) + " |")
    # モデル名に付けた脚注の本体. 番号は本体を書いた順に振られるので表に出てくる順に並べる.
    used = dict.fromkeys(
        key for info in registry.MODELS.values() for key in info.references
    )
    lines += [""] + [f"[^{key}]: {registry.REFERENCES[key]}" for key in used]
    return "\n".join(lines) + "\n"


def model_page(name: str) -> str:
    info = registry.MODELS[name]
    readme = (MODEL_SRC / name / "README.md").read_text(encoding="utf-8").rstrip()
    # 見出しは解法一覧と揃えるため registry の title に置き換える.
    first, _, rest = readme.partition("\n")
    if first.startswith("# "):
        readme = rest
    readme = f"# {info.title}\n" + readme

    meta = [
        "",
        "## 分類",
        "",
        f"- 構成法: {CONSTRUCTION_LABEL[info.construction]}",
        f"- 探索法: {', '.join(SEARCH_LABEL[s] for s in info.search)}",
        f"- ソルバー: {EXTRA_LABEL[info.extra] if info.extra else 'なし (純 Python)'}",
        f"- 厳密: {'はい' if info.exact else 'いいえ'}",
        f"- 確率的: {'はい' if info.stochastic else 'いいえ'}",
    ]
    if info.extras:
        extras = ",".join(info.extras)
        meta.append(f'- インストール: `uv add "scsp-lab[{extras}] @ git+{REPO}"`')
    if info.references:
        meta += ["", "## 文献", ""]
        meta += [f"- {registry.REFERENCES[key]}" for key in info.references]
    meta += [
        "",
        "## API",
        "",
        f"[ソースコード]({REPO}/tree/main/src/scsp/model/{name})",
        "",
        f"::: scsp.model.{name}.Model",
        "",
    ]
    return readme + "\n" + "\n".join(meta)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "index.md").write_text(catalog(), encoding="utf-8")
    for name in registry.MODELS:
        (OUT / f"{name}.md").write_text(model_page(name), encoding="utf-8")
    print(f"generated {len(registry.MODELS) + 1} pages in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

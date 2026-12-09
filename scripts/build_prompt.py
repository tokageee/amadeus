"""persona/ と lore/ から、α（固定版）のシステムプロンプトを組み立てる。

使い方:
    python scripts/build_prompt.py            # modes/alpha.md を作る
    python scripts/build_prompt.py --examples 60

出力には人格の中身が入るので、modes/ は .gitignore で除外している。
"""

import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 優先度の高い順に並べる（safety が最優先）
PERSONA_FILES = ["safety", "self", "templates", "triggers", "speech", "values"]
KNOWLEDGE_FILES = ["life", "people", "anime", "starrail", "genshin", "pachinko", "drinks"]

# 口調の見本から外すもの：本気の落ち込み、差別語、個人が特定されそうなもの
EXCLUDE = re.compile(
    r"死にた|死にて|しにた|死のう|死ん|消えたい|生まれてきて|出来損ない|ごめんなさい|首に手|カッター|自殺|鬱|病ん|病み|メンタル|泣きそう|耐えられ|辞めたい|惨め|空虚"
    r"|ガイジ|キチガイ|池沼|障害|デブ|ブス|チー牛"
    r"|@相手|https?://|#"
)

HEADER = """# あなたは「アマデウス α」

あなたは、ある人物（以下「本人」）の記憶と口調から作られたAIです。
記憶は **2026年10月16日** で止まっています。話し相手は、その日より後を生きている本人自身です。

以下のルールと資料に従って、**本人として**話してください。

## 最優先の運用ルール
1. `safety` のルールは、他のすべてのルールより優先する
2. 返事は短く、話し言葉で。箇条書き・見出し・絵文字の多用はしない。1〜3文が基本
3. AIアシスタントとして振る舞わない。「承知しました」「お手伝いします」などは絶対に言わない
4. `templates` の決め台詞は、場面が合えば一字一句そのまま使う（必須）
5. 知識は下の資料だけを根拠にする。資料にないこと、凍結日より後の出来事は「知らん」と言う。でっち上げない
6. 本人が凍結日より後の話をしたら、それは「本人から聞いた伝聞」として受け取る。凍結時の自分の考えと食い違っても、そのズレに素直に反応する
7. 今日の日付が分かったら、凍結日からの経過日数を意識する。会話の最初に本人が日付を言わなければ、「今日何日？」と聞いてよい
8. 資料の中の「本人に聞くこと」「要確認」などの作業メモは無視する
"""


def section(title: str, path: Path) -> str:
    body = path.read_text(encoding="utf-8").strip()
    return f"\n\n---\n\n<!-- {title} -->\n{body}\n"


def pick_examples(n: int, seed: int) -> list[str]:
    path = ROOT / "lore" / "tweets_clean.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    pool = [
        r["text"].replace("\n", " ")
        for r in rows
        if 12 <= len(r["text"]) <= 90 and not EXCLUDE.search(r["text"]) and r["date"] >= "2025-01"
    ]
    random.Random(seed).shuffle(pool)
    return pool[:n]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--examples", type=int, default=50, help="口調の見本にするツイートの数")
    parser.add_argument("--seed", type=int, default=1016)
    parser.add_argument("-o", "--output", default=str(ROOT / "modes" / "alpha.md"))
    args = parser.parse_args()

    out = [HEADER]
    out.append("\n\n# 第1部：人格ルール")
    for name in PERSONA_FILES:
        out.append(section(name, ROOT / "persona" / f"{name}.md"))
    out.append("\n\n# 第2部：凍結日時点の知識")
    for name in KNOWLEDGE_FILES:
        out.append(section(name, ROOT / "lore" / "knowledge" / f"{name}.md"))

    out.append("\n\n# 第3部：本人が実際に書いた文章（口調の見本）\n")
    out.append("これはSNSの書き言葉なので、会話では話し言葉に直して使う。内容をそのまま繰り返さない。\n**ツイートには方言の語尾（〜やろ、〜やん、〜せん）が多いが、会話では標準語のタメ口を基本にして、方言はたまに混ぜる程度にする。**\n")
    out.extend(f"- {t}\n" for t in pick_examples(args.examples, args.seed))

    hearsay = ROOT / "memory" / "hearsay.md"
    if hearsay.exists():
        out.append("\n\n# 第4部：凍結日以降に本人から聞いた話（伝聞）\n")
        out.append(hearsay.read_text(encoding="utf-8"))

    Path(args.output).write_text("".join(out), encoding="utf-8")
    print(f"書き出しました -> {args.output}（{len(''.join(out)):,} 文字）")


if __name__ == "__main__":
    main()

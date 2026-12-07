"""Xのデータアーカイブ（tweets.js）から、凍結日までの自分のツイートを取り出して整形する。

- 凍結日以降のツイートとリツイートを除外する
- URLを削除し、リプライ先や本文中の @ID を「@相手」に伏せる
- 日付（日本時間）、リプライかどうか、本文を JSON で書き出す

使い方:
    python scripts/prepare_tweets.py private/tweets.js --freeze 2026-10-16 -o private/tweets_clean.json

入力も出力も個人情報なので、private/ に置くこと（.gitignore で除外済み）。
"""

import argparse
import json
import re
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))


def load_archive(path: str) -> list:
    text = open(path, encoding="utf-8").read()
    # 先頭の "window.YTD.tweets.part0 = " を取り除いて JSON として読む
    return json.loads(text[text.index("["):])


def clean_text(text: str) -> str:
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"^(@\w+\s*)+", "", text)  # 先頭のリプライ先
    text = re.sub(r"@\w+", "@相手", text)  # 本文中のメンション
    return text.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", help="tweets.js のパス")
    parser.add_argument("--freeze", required=True, help="凍結日 (YYYY-MM-DD)。この日まで（当日を含む）を残す")
    parser.add_argument("-o", "--output", default="private/tweets_clean.json")
    args = parser.parse_args()

    cutoff = datetime.strptime(args.freeze, "%Y-%m-%d").replace(tzinfo=JST) + timedelta(days=1)

    rows = []
    for item in load_archive(args.archive):
        tweet = item["tweet"]
        created = datetime.strptime(tweet["created_at"], "%a %b %d %H:%M:%S %z %Y").astimezone(JST)
        if created >= cutoff or tweet["full_text"].startswith("RT @"):
            continue
        text = clean_text(tweet["full_text"])
        if not text:
            continue
        rows.append({
            "date": created.strftime("%Y-%m-%d %H:%M"),
            "reply": bool(tweet.get("in_reply_to_status_id_str")),
            "text": text,
        })

    rows.sort(key=lambda r: r["date"])
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{len(rows)} 件を書き出しました -> {args.output}")


if __name__ == "__main__":
    main()

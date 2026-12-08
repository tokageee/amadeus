# lore/ — 素材

人格の「血肉」になる生の素材を置く場所。**中身はすべて非公開**（.gitignore で除外）。

ここにあるのは事実と記録だけで、ルールは書かない。ルールは `persona/` に抜き出す。

| ファイル | 内容 |
|---|---|
| `raw/tweets.js` | X のデータアーカイブから取り出した元データ |
| `tweets_clean.json` | 凍結日までの自分のツイート（`scripts/prepare_tweets.py` で整形） |
| `profile_notes.md` | 分析メモ、自己申告、周りの人からの評価、tier表の理由など |
| `anime_tier.png` | アニメの tier 表 |
| `survey/` | 匿名アンケートの回答（CSV） |

素材を追加したら、`persona/` のどこに反映するかを考える。

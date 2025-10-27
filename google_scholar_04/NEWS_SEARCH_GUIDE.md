# 📰 ニュース検索機能ガイド（v0.4）

## 🌟 新機能概要

Google Newsから記事を検索する機能を大幅に強化しました。

### ✨ 追加された機能

1. **期間フィルター** - 過去1時間〜1年の範囲で絞り込み
2. **並び替えオプション** - 関連度 or 日付順
3. **トレンドニュース検索** - 人気記事を自動取得
4. **詳細情報** - ソース、日付、サムネイル、スニペット

---

## 🛠️ ツール詳細

### 1️⃣ find_news_tool（強化版）

**基本使用法:**
```python
find_news_tool(
    query="人工知能",
    num_results=5,
    time_period=None,
    sort_by="relevance",
    language="ja"
)
```

**パラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `query` | str | - | 検索クエリ（必須） |
| `num_results` | int | 5 | 結果数（最大10） |
| `time_period` | str | None | 期間フィルター |
| `sort_by` | str | "relevance" | 並び替え |
| `language` | str | "ja" | 言語コード |

**time_period オプション:**
- `"hour"` - 過去1時間
- `"day"` - 過去24時間
- `"week"` - 過去1週間
- `"month"` - 過去1ヶ月
- `"year"` - 過去1年
- `None` - すべて（デフォルト）

**sort_by オプション:**
- `"relevance"` - 関連度順（デフォルト）
- `"date"` - 日付順（最新優先）

**返り値:**
```python
{
    "articles": [
        {
            "index": 1,
            "title": "記事タイトル",
            "link": "https://...",
            "source": "出版社名",
            "date": "1時間前",
            "snippet": "記事の抜粋...",
            "thumbnail": "https://..."
        },
        # ...
    ],
    "metadata": {
        "query": "人工知能",
        "total_results": 5,
        "time_period": "week",
        "sort_by": "date",
        "language": "ja"
    },
    "success": True
}
```

---

### 2️⃣ find_trending_news_tool（新機能）

**基本使用法:**
```python
find_trending_news_tool(
    topic="technology",
    num_results=5
)
```

**パラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|-----------|---|-----------|------|
| `topic` | str | None | トピック（オプション） |
| `num_results` | int | 5 | 結果数（最大10） |

**特徴:**
- 過去24時間の人気記事を自動検索
- 日付順（最新優先）で並び替え
- トピック指定でフィルタリング可能

**返り値:**
```python
{
    "articles": [...],
    "metadata": {
        "query": "technology trending",
        "total_results": 5,
        "trending": True,
        "time_period": "day"
    },
    "success": True
}
```

---

## 💡 使用例

### 例1: 過去1週間のAIニュース

**ユーザークエリ:**
```
「人工知能の過去1週間のニュースを検索」
```

**エージェントの動作:**
```python
find_news_tool(
    query="人工知能",
    time_period="week",
    num_results=10
)
```

**期待される結果:**
```
📰 人工知能の過去1週間のニュース

🔹 1. 【タイトル】Google、新しいAIモデルを発表
   出典: TechCrunch
   日付: 2日前
   リンク: https://...

🔹 2. 【タイトル】OpenAIがGPT-5を予告
   出典: The Verge
   日付: 5日前
   リンク: https://...

...
```

---

### 例2: 最新ニュースを日付順で

**ユーザークエリ:**
```
「機械学習の最新ニュースを日付順で5件」
```

**エージェントの動作:**
```python
find_news_tool(
    query="機械学習",
    sort_by="date",
    time_period="day",
    num_results=5
)
```

---

### 例3: トレンドニュース

**ユーザークエリ:**
```
「テクノロジーのトレンドニュースを教えて」
```

**エージェントの動作:**
```python
find_trending_news_tool(
    topic="technology",
    num_results=5
)
```

**期待される結果:**
```
🔥 テクノロジーのトレンドニュース（過去24時間）

🔹 1. 【タイトル】AppleがVision Pro 2を発表
   出典: Bloomberg
   日付: 3時間前
   🔥 トレンド中

🔹 2. 【タイトル】Tesla、完全自動運転を実現
   出典: Reuters
   日付: 8時間前
   🔥 トレンド中

...
```

---

### 例4: 過去1ヶ月の研究ニュース

**ユーザークエリ:**
```
「量子コンピュータの過去1ヶ月のニュースを調べて」
```

**エージェントの動作:**
```python
find_news_tool(
    query="量子コンピュータ",
    time_period="month",
    num_results=10
)
```

---

## 🎯 実装のポイント

### SerpAPI パラメータマッピング

```python
# 期間フィルター
time_mapping = {
    "hour": "qdr:h",   # Past hour
    "day": "qdr:d",    # Past day
    "week": "qdr:w",   # Past week
    "month": "qdr:m",  # Past month
    "year": "qdr:y"    # Past year
}
params["tbs"] = time_mapping.get(time_period, "")

# 並び替え
if sort_by == "date":
    params["sort"] = "date"

# 地域・言語
params["gl"] = "jp"      # Geographic location
params["hl"] = language  # Language (default: "ja")
```

---

## 🧪 テストケース

### テストケース1: 期間フィルター
```python
# 過去24時間のAIニュース
result = find_news_tool(
    query="人工知能",
    time_period="day",
    num_results=5
)

assert result["success"] == True
assert len(result["articles"]) <= 5
assert result["metadata"]["time_period"] == "day"
```

### テストケース2: 日付順並び替え
```python
# 最新ニュースを日付順で
result = find_news_tool(
    query="機械学習",
    sort_by="date",
    time_period="week"
)

assert result["metadata"]["sort_by"] == "date"
# 記事が日付順に並んでいることを確認
```

### テストケース3: トレンドニュース
```python
# テクノロジーのトレンド
result = find_trending_news_tool(
    topic="technology",
    num_results=5
)

assert result["success"] == True
assert result["metadata"]["trending"] == True
assert result["metadata"]["time_period"] == "day"
```

---

## 🔧 トラブルシューティング

### エラー: SERPAPI_API_KEY not found

**原因:** 環境変数が設定されていない

**解決策:**
```bash
# .envファイルに設定
echo "SERPAPI_API_KEY=your-key-here" >> .env

# または環境変数として設定
export SERPAPI_API_KEY=your-key-here
```

### エラー: No results found

**原因:** クエリが一般的すぎる、または期間が短すぎる

**解決策:**
1. より具体的なクエリを使用
2. 期間を広げる（`time_period="week"` → `"month"`）
3. 言語設定を確認（`language="ja"` or `"en"`）

### エラー: Rate limit exceeded

**原因:** SerpAPIの無料枠を超えた

**解決策:**
1. 有料プランにアップグレード
2. クエリ数を減らす
3. キャッシュを活用

---

## 📊 機能比較表

### Before（v0.2）vs After（v0.4）

| 機能 | Before | After |
|-----|--------|-------|
| 期間フィルター | ❌ | ✅ hour/day/week/month/year |
| 並び替え | ❌ | ✅ relevance/date |
| トレンドニュース | ❌ | ✅ 専用ツール |
| 詳細情報 | タイトル、リンクのみ | ✅ ソース、日付、スニペット、サムネイル |
| 結果数 | 固定5件 | ✅ 1〜10件で指定可能 |
| 言語設定 | ❌ | ✅ 日本語/英語等 |
| メタデータ | ❌ | ✅ 検索条件を含む詳細情報 |

---

## 🎨 エージェントの応答例

### ケース1: 期間指定検索

**ユーザー:** "人工知能の過去1週間のニュースを検索"

**エージェント:**
```
📰 人工知能の過去1週間のニュース（10件）

🔹 1. Google、次世代AIモデル「Gemini 2.0」を発表
   出典: TechCrunch
   日付: 2日前
   要約: Googleが最新のAIモデルを発表し、性能が大幅に向上...
   🔗 https://techcrunch.com/...

🔹 2. OpenAI、GPT-5の詳細を公開
   出典: The Verge
   日付: 4日前
   要約: OpenAIが次世代モデルGPT-5の技術詳細を...
   🔗 https://theverge.com/...

（以下8件省略）

📊 検索結果:
- 期間: 過去1週間
- 総件数: 10件
- 並び順: 関連度順

💡 次のアクション:
- 「最新順で並び替えて」
- 「特定の記事を詳しく教えて」
- 「過去1ヶ月に範囲を広げて」
```

---

### ケース2: トレンドニュース

**ユーザー:** "AIのトレンドニュースを教えて"

**エージェント:**
```
🔥 AIのトレンドニュース（過去24時間）

🔹 1. 【速報】Meta、LLaMA 3を無料公開
   出典: Reuters
   日付: 3時間前
   🔥 大注目
   🔗 https://reuters.com/...

🔹 2. Anthropic、Claude 4を発表
   出典: Bloomberg
   日付: 6時間前
   🔥 話題沸騰中
   🔗 https://bloomberg.com/...

（以下3件省略）

📊 トレンド情報:
- 総件数: 5件
- 期間: 過去24時間
- 特徴: 最新の人気記事

💡 おすすめアクション:
- 「もっと詳しく教えて」
- 「過去1週間のトレンドも見せて」
```

---

## 🚀 今後の拡張可能性

### 追加機能のアイデア

1. **カテゴリフィルター**
   - テクノロジー、ビジネス、科学等
   
2. **地域フィルター**
   - 日本、アメリカ、グローバル等

3. **感情分析**
   - ポジティブ、ネガティブ、中立

4. **キーワード抽出**
   - 記事から重要キーワードを自動抽出

5. **要約機能**
   - 記事内容をAIで自動要約

---

## ✅ チェックリスト

実装前の確認:
- [ ] SerpAPI APIキーが設定されている
- [ ] `find_news.py`が更新されている
- [ ] `agent.py`に`find_trending_news_tool`が登録されている
- [ ] テストが正常に動作する
- [ ] ドキュメントが最新

---

**ニュース検索機能が大幅に強化されました！** 📰✨

期間フィルター、トレンド検索、詳細情報取得により、より便利で実用的なニュース検索が可能になりました。

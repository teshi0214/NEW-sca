# 🎓 Google Scholar Agent v0.4

Google Scholar検索、PDF分析、著者情報検索をサポートする多機能リサーチエージェント

## 🌟 新機能（v0.4）

### ✨ 強化されたニュース検索
- **期間フィルター**: 過去1時間〜1年の範囲で絞り込み
- **並び替え**: 関連度 or 日付順
- **トレンドニュース**: 人気記事を自動検索
- **詳細情報**: ソース、日付、サムネイルも取得

### 🔒 セキュリティ改善
- すべてのAPIキーを環境変数化
- `.env.example`テンプレート提供
- ハードコードされたキーを完全削除

### 📊 グラフ可視化（v2）
- PNG画像として実際のグラフを生成
- 著者ネットワーク、引用タイムライン等
- matplotlib + networkx 実装

### 📄 PDF分析強化
- Gemini APIによるAI要約
- 全文テキスト抽出
- 参考文献リスト抽出

---

## 📦 インストール

### 1. 依存関係のインストール

```bash
cd google_scholar_04
pip install -r requirements.txt
```

### 2. 環境変数の設定

```bash
# .env.exampleをコピー
cp .env.example .env

# エディタで編集
nano .env
```

```.env
# 必須設定
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_STORAGE_BUCKET=your-bucket-name
GOOGLE_GENAI_USE_VERTEXAI="True"

# SerpAPI (必須)
SERPAPI_API_KEY=your-serpapi-key

# Gemini API (PDF要約用、オプション)
GOOGLE_API_KEY=your-gemini-key
```

---

## 🚀 使用方法

### ローカル開発（ADK WEB）

```bash
cd google_scholar_04
adk web agent.py
```

ブラウザで `http://localhost:8000` を開く

### デプロイ（Agent Engine）

```bash
# エージェントを作成
python -m google_scholar_04.deploy --create

# デプロイ済みエージェント一覧
python -m google_scholar_04.deploy --list

# エージェント削除
python -m google_scholar_04.deploy --delete --resource_id=projects/.../reasoningEngines/xxx
```

---

## 🛠️ 搭載ツール

### 🔍 検索系（4つ）
1. **find_papers_tool** - 論文検索
2. **find_author_tool** - 著者検索
3. **find_author_details_tool** - 著者詳細情報
4. **find_news_tool** ✨NEW - 強化版ニュース検索
   - 期間フィルター対応
   - トレンドニュース取得
5. **find_trending_news_tool** ✨NEW - トレンド記事検索

### 📄 PDF処理系（2つ）
6. **analyze_pdf_tool** - PDF分析（要約、全文、メタデータ）
7. **analyze_pdf_production** - 内部処理エンジン

### 📊 分析・可視化系（3つ）
8. **analyze_papers_tool** - 論文比較・分析
9. **visualize_research_tool_v2** ✨NEW - グラフ画像生成
10. **google_search_agent** - 一般Google検索

---

## 💡 使用例

### 論文検索
```
"機械学習の論文を10件検索して"
"2020年以降の深層学習論文を見せて"
```

### 著者情報
```
"Andrew Ng について教えて"
"この著者の論文リストを見せて"
```

### PDF分析
```
"このPDFを要約して: https://arxiv.org/pdf/1706.03762.pdf"
"参考文献リストを抽出して"
```

### ニュース検索 ✨NEW
```
"人工知能の過去1週間のニュースを検索"
"機械学習のトレンドニュースを教えて"
"最新のAI関連ニュースを日付順で"
```

### グラフ可視化
```
"著者の共著関係をグラフ化して"
"引用数の推移をグラフにして"
```

---

## 📊 ニュース検索の新機能

### 期間フィルター
```python
find_news_tool(
    query="人工知能",
    time_period="week",  # hour | day | week | month | year
    num_results=10
)
```

### 並び替え
```python
find_news_tool(
    query="機械学習",
    sort_by="date",  # relevance | date
    num_results=5
)
```

### トレンドニュース
```python
find_trending_news_tool(
    topic="technology",
    num_results=5
)
```

---

## 🔒 セキュリティ

### APIキー管理
- ✅ すべてのAPIキーは`.env`ファイルで管理
- ✅ `.gitignore`で`.env`を除外
- ✅ `.env.example`をテンプレートとして提供

### 必要なAPIキー
1. **SERPAPI_API_KEY** - Google Scholar/News検索（必須）
   - 取得: https://serpapi.com/manage-api-key
2. **GOOGLE_API_KEY** - PDF要約機能（オプション）
   - 取得: https://aistudio.google.com/app/apikey

---

## 📚 ドキュメント

- **TOOLS_GUIDE.md** - 全ツールの詳細ガイド
- **SECURITY_FIX.md** - APIキー管理のベストプラクティス
- **GRAPH_VISUALIZATION_GUIDE.md** - グラフ可視化の実装ガイド
- **PDF_SUMMARY_GUIDE.md** - PDF分析機能ガイド
- **NEWS_SEARCH_GUIDE.md** ✨NEW - ニュース検索機能ガイド

---

## 🎯 主な改善点（v0.2 → v0.4）

### セキュリティ
- ✅ APIキーのハードコード削除
- ✅ 環境変数化
- ✅ .env.example テンプレート作成

### 機能追加
- ✅ ニュース検索の期間フィルター
- ✅ トレンドニュース検索
- ✅ グラフ画像生成（V2）
- ✅ PDF要約機能

### コード品質
- ✅ パッケージ名を google_scholar_04 に統一
- ✅ deploy.py の完全更新
- ✅ requirements.txt の最新化

---

## 🐛 トラブルシューティング

### 環境変数が読み込まれない
```bash
# .envファイルの確認
cat .env

# python-dotenvのインストール確認
pip install python-dotenv
```

### matplotlib エラー
```bash
# 可視化ライブラリの再インストール
pip install matplotlib networkx seaborn --upgrade
```

### SerpAPI エラー
```bash
# APIキーの確認
echo $SERPAPI_API_KEY

# .envファイルに正しく設定されているか確認
grep SERPAPI_API_KEY .env
```

---

## 📝 バージョン履歴

### v0.4（2025-10-28）
- ニュース検索強化（期間フィルター、トレンド）
- セキュリティ改善（APIキー環境変数化）
- パッケージ名変更（google_scholar_04）

### v0.3
- グラフ可視化V2（画像生成）
- PDF要約機能追加

### v0.2
- PDF分析機能
- 著者詳細情報

### v0.1
- 基本的な論文検索機能

---

## 🤝 コントリビューション

Issues、Pull Requestsは大歓迎です！

---

## 📄 ライセンス

MIT License

---

## 🙏 謝辞

- **SerpAPI** - Google Scholar/News検索API
- **Google Gemini** - PDF要約機能
- **Anthropic Claude** - 開発サポート

---

**Made with ❤️ by Research Team**

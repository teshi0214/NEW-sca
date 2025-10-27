# 🎉 google_scholar_04 移行完了ガイド

## 📋 変更サマリー

`google_scholar_02` から `google_scholar_04` への移行が完了しました。

---

## 🔄 主な変更点

### 1️⃣ パッケージ名の変更

**Before:**
```
google_scholar_02/
├── agent.py
├── deploy.py
└── tools/
```

**After:**
```
google_scholar_04/
├── agent.py
├── deploy.py
└── tools/
```

---

### 2️⃣ deploy.py の更新

#### インポートパス
```python
# Before
from google_scholar_02.settings import Settings
from google_scholar_02.agent import agent as adk_app

# After
from google_scholar_04.settings import Settings
from google_scholar_04.agent import agent as adk_app
```

#### extra_packages
```python
# Before
extra_packages=["google_scholar_02"]

# After
extra_packages=["google_scholar_04"]
```

#### 実行コマンド
```bash
# Before
python -m google_scholar_02.deploy --create

# After
python -m google_scholar_04.deploy --create
```

---

### 3️⃣ requirements.txt の拡充

#### 追加されたライブラリ

```txt
# PDF処理
PyPDF2>=3.0.1
pdfplumber>=0.10.3

# AI要約
google-genai

# グラフ可視化
matplotlib>=3.5.0
networkx>=3.0
seaborn>=0.12.0
```

**デプロイ時のrequirements:**
```python
requirements=[
    "google-adk>=0.0.2,<2.0.0",
    "google-cloud-aiplatform[agent_engines,adk]>=1.111.0",
    "google-genai>=1.5.0,<2.0.0",
    "pydantic>=2.10.6,<3.0.0",
    "absl-py>=2.2.1,<3.0.0",
    "beautifulsoup4>=4.12.0,<5.0.0",
    "lxml>=4.9.0,<6.0.0",
    "requests>=2.31.0,<3.0.0",
    "pandas>=2.0.0,<3.0.0",
    "PyPDF2>=3.0.1",         # ✨NEW
    "pdfplumber>=0.10.3",    # ✨NEW
    "matplotlib>=3.5.0",     # ✨NEW
    "networkx>=3.0",         # ✨NEW
    "seaborn>=0.12.0",       # ✨NEW
    "cloudpickle==3.1.1",
    "python-dotenv>=1.0.0,<2.0.0",
]
```

---

### 4️⃣ 新機能の追加

#### ニュース検索強化
```python
# tools/find_news.py
def find_news_tool(
    query: str,
    num_results: int = 5,
    time_period: Optional[Literal["hour", "day", "week", "month", "year"]] = None,  # ✨NEW
    sort_by: Optional[Literal["relevance", "date"]] = "relevance",  # ✨NEW
    language: str = "ja"  # ✨NEW
) -> dict:
```

#### トレンドニュース検索（新ツール）
```python
# tools/find_news.py
def find_trending_news_tool(
    topic: Optional[str] = None,
    num_results: int = 5
) -> dict:
```

#### agent.pyへの登録
```python
# agent.py
from .tools.find_news import find_news_tool, find_trending_news_tool  # ✨NEW

tools=[
    find_papers_tool,
    find_news_tool,
    find_trending_news_tool,  # ✨NEW
    find_author_tool,
    find_author_details_tool,
    analyze_papers_tool,
    analyze_pdf_tool,
    visualize_research_tool,
    agent_tool.AgentTool(agent=google_search_agent),
]
```

---

## 🚀 セットアップ手順

### Step 1: ディレクトリ移動

```bash
cd /path/to/GoogleScholarAgent/google_scholar_04
```

### Step 2: 依存関係インストール

```bash
pip install -r requirements.txt
```

### Step 3: 環境変数設定

```bash
# .envファイルをコピー（まだない場合）
cp .env.example .env

# エディタで編集
nano .env
```

**必須設定:**
```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_STORAGE_BUCKET=your-bucket-name
GOOGLE_GENAI_USE_VERTEXAI="True"
SERPAPI_API_KEY=your-serpapi-key
```

### Step 4: ローカルテスト

```bash
adk web agent.py
```

ブラウザで `http://localhost:8000` を開く

### Step 5: デプロイ

```bash
# エージェント作成
python -m google_scholar_04.deploy --create

# デプロイ確認
python -m google_scholar_04.deploy --list
```

---

## 🧪 テスト方法

### テスト1: ニュース検索（基本）
```
クエリ: "人工知能のニュースを5件検索して"
期待: 5件のニュース記事が返される
```

### テスト2: 期間フィルター
```
クエリ: "機械学習の過去1週間のニュースを検索"
期待: 過去1週間の記事のみが返される
```

### テスト3: トレンドニュース
```
クエリ: "テクノロジーのトレンドニュースを教えて"
期待: 過去24時間の人気記事が返される
```

### テスト4: 日付順並び替え
```
クエリ: "AI関連の最新ニュースを日付順で"
期待: 最新記事から順に表示される
```

### テスト5: グラフ可視化
```
クエリ1: "深層学習の論文を10件検索して"
クエリ2: "著者の関係をグラフ化して"
期待: PNG画像が生成される
```

### テスト6: PDF要約
```
クエリ: "このPDFを要約して: https://arxiv.org/pdf/1706.03762.pdf"
期待: 論文の要約が生成される
```

---

## 📂 ファイル構造

```
google_scholar_04/
├── .env                              # 環境変数（Gitに含めない）
├── .env.example                      # 環境変数テンプレート
├── .gitignore                        # Git除外設定
├── README.md                         # ✨更新済み
├── agent.py                          # ✨更新済み
├── deploy.py                         # ✨更新済み
├── prompt.py
├── settings.py
├── requirements.txt                  # ✨更新済み
│
├── tools/
│   ├── find_papers.py               # ✅セキュア化
│   ├── find_news.py                 # ✨強化版
│   ├── find_author.py               # ✅セキュア化
│   ├── find_author_details.py       # ✅セキュア化
│   ├── analyze_papers.py
│   ├── analyze_pdf.py
│   ├── analyze_pdf_production.py
│   ├── visualize_research.py
│   └── visualize_research_v2.py     # ✨画像生成
│
└── docs/
    ├── TOOLS_GUIDE.md               # 全ツールガイド
    ├── SECURITY_FIX.md              # セキュリティ改善
    ├── NEWS_SEARCH_GUIDE.md         # ✨NEW ニュース検索ガイド
    ├── GRAPH_VISUALIZATION_GUIDE.md # グラフ可視化
    ├── PDF_SUMMARY_GUIDE.md         # PDF分析
    └── MIGRATION_GUIDE.md           # ✨NEW 移行ガイド（このファイル）
```

---

## 🎯 デプロイチェックリスト

デプロイ前に確認:

- [ ] パッケージ名が`google_scholar_04`に統一されている
- [ ] `deploy.py`のインポートが更新されている
- [ ] `requirements.txt`に全ライブラリが含まれている
- [ ] `.env`ファイルが正しく設定されている
- [ ] ローカルテストが正常に動作する
- [ ] すべてのAPIキーが環境変数化されている

---

## 🔧 トラブルシューティング

### エラー: ModuleNotFoundError: No module named 'google_scholar_02'

**原因:** 古いパッケージ名が残っている

**解決策:**
```bash
# すべてのファイルで google_scholar_02 を検索
grep -r "google_scholar_02" google_scholar_04/

# 見つかったら google_scholar_04 に置換
```

### エラー: ImportError: cannot import name 'find_trending_news_tool'

**原因:** agent.pyのインポートが更新されていない

**解決策:**
```python
# agent.py を確認
from .tools.find_news import find_news_tool, find_trending_news_tool
```

### エラー: ModuleNotFoundError: No module named 'matplotlib'

**原因:** 可視化ライブラリ未インストール

**解決策:**
```bash
pip install matplotlib networkx seaborn
```

---

## 📊 移行前後の比較

### パッケージ名
| Before | After |
|--------|-------|
| google_scholar_02 | google_scholar_04 |

### デプロイコマンド
| Before | After |
|--------|-------|
| `python -m google_scholar_02.deploy --create` | `python -m google_scholar_04.deploy --create` |

### ツール数
| Before | After |
|--------|-------|
| 8ツール | 10ツール（+2） |

### 機能
| 機能 | Before | After |
|-----|--------|-------|
| ニュース期間フィルター | ❌ | ✅ |
| トレンドニュース | ❌ | ✅ |
| グラフ画像生成 | ❌ | ✅ |
| PDF要約 | ❌ | ✅ |
| APIキー環境変数化 | ❌ | ✅ |

---

## 🎊 v0.4の新機能まとめ

### ✨ 機能追加
1. **ニュース検索強化**
   - 期間フィルター（hour/day/week/month/year）
   - 並び替え（関連度/日付）
   - 詳細情報（ソース、日付、サムネイル）

2. **トレンドニュース検索**
   - 過去24時間の人気記事
   - トピックフィルター

3. **グラフ可視化v2**
   - PNG画像生成
   - 4種類のグラフタイプ

4. **PDF要約機能**
   - Gemini APIによるAI要約

### 🔒 セキュリティ改善
1. すべてのAPIキーを環境変数化
2. `.env.example`テンプレート提供
3. ハードコード削除

### 📚 ドキュメント整備
1. README.md - 完全版ガイド
2. NEWS_SEARCH_GUIDE.md - ニュース検索詳細
3. MIGRATION_GUIDE.md - 移行手順

---

## 🚀 次のステップ

### 推奨アクション

1. **テストの実行**
   ```bash
   # ローカルテスト
   adk web agent.py
   ```

2. **デプロイの実行**
   ```bash
   python -m google_scholar_04.deploy --create
   ```

3. **動作確認**
   - ニュース検索の期間フィルター
   - トレンドニュース検索
   - グラフ可視化
   - PDF要約機能

4. **ドキュメント確認**
   - README.md
   - NEWS_SEARCH_GUIDE.md
   - TOOLS_GUIDE.md

---

## 📝 バージョン情報

- **v0.2** → **v0.4**
- **パッケージ:** google_scholar_02 → google_scholar_04
- **リリース日:** 2025-10-28
- **主な変更:** ニュース検索強化、セキュリティ改善、パッケージ名変更

---

**移行完了！google_scholar_04 で新機能をお楽しみください** 🎉

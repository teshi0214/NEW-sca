# 🧪 ADK WEBでのローカルテストガイド

## 🚀 クイックスタート

### 1. ADK WEBサーバー起動
```bash
cd /path/to/GoogleScholarAgent/google_scholar_02
adk web agent.py
```

起動メッセージ:
```
Starting ADK web server...
Server running at http://localhost:8000
```

### 2. ブラウザでアクセス
```
http://localhost:8000
```

---

## 🎯 テストクエリ集

### 基本的な論文検索
```
骨格筋肥大とβ2-アゴニストの論文を5件検索して
```

期待される動作:
- `find_papers`ツールが呼び出される
- Google Scholarから論文リストを取得
- タイトル、著者、引用数、年を表示

---

### 著者検索
```
Andrew Ng の論文を10件教えて
```

期待される動作:
- `find_author`で著者情報取得
- `find_author_details`で論文リスト取得
- 論文タイトル、引用数、年を表示

---

### PDF分析（オープンアクセス）
```
https://arxiv.org/pdf/1706.03762.pdf を分析して
```

期待される動作:
- `analyze_pdf`ツールが呼び出される
- メタデータ抽出（タイトル、著者、ページ数）
- 全文テキスト抽出（成功）
- ✅ 結果を表示

**テスト用URL:**
- ArXiv: `https://arxiv.org/pdf/1706.03762.pdf` (Attention Is All You Need)
- BioRxiv: `https://www.biorxiv.org/content/10.1101/2023.01.01.522544v1.full.pdf`

---

### PDF分析（ペイウォール）
```
https://www.nature.com/articles/s41586-021-03819-2.pdf を分析して
```

期待される動作:
- `analyze_pdf`ツールが呼び出される
- ❌ ダウンロード失敗
- エラーメッセージ: "Could not download PDF. Possible reasons: paywall, authentication required..."
- 代替案を提示（オープンアクセス版を探す等）

---

### 論文比較・分析
```
機械学習と深層学習の最新論文を比較して
```

期待される動作:
- `find_papers`で複数論文を検索
- `analyze_papers`で比較分析
- 引用数、年、トレンドを比較

---

### 研究トレンド可視化
```
過去5年間の機械学習研究のトレンドを可視化して
```

期待される動作:
- `find_papers`で複数論文を検索
- `visualize_research`でグラフ生成
- 年ごとの論文数、引用数推移を表示

---

## 🔍 デバッグ方法

### ターミナルでログ確認
ADK WEBサーバーを起動したターミナルで、リアルタイムでログが表示されます：

```
[INFO] Tool called: find_papers
[INFO] Arguments: {"query": "骨格筋肥大", "num_results": 5}
[INFO] Result: 5 papers found
```

### エラーが発生した場合

**SerpAPIエラー:**
```
Error: SERPAPI_KEY not found or invalid
```
→ `.env`ファイルに`SERPAPI_KEY`を設定

**PDF分析エラー:**
```
Error: Could not download PDF
```
→ オープンアクセスURLを使用（ArXiv、BioRxiv等）

**Import エラー:**
```
ModuleNotFoundError: No module named 'PyPDF2'
```
→ `pip install -r requirements.txt`を実行

---

## 📊 期待される応答時間

| 操作 | 期待時間 |
|-----|---------|
| 論文検索 | 3-5秒 |
| 著者検索 | 5-8秒 |
| PDF分析（成功） | 10-20秒 |
| PDF分析（失敗） | 2-5秒 |
| 論文比較 | 10-15秒 |
| 可視化 | 15-30秒 |

---

## ✅ チェックリスト

テスト前に確認：
- [ ] `.env`に`PROJECT_ID`と`REGION`を設定
- [ ] `.env`に`SERPAPI_KEY`を設定（オプション）
- [ ] `pip install -r requirements.txt`を実行
- [ ] `adk web agent.py`でサーバー起動
- [ ] ブラウザで`http://localhost:8000`にアクセス

---

## 🎯 成功の判定基準

### ✅ テスト成功
- 論文検索でタイトル・著者・引用数が表示される
- PDF分析（オープンアクセス）でメタデータ・全文が取得できる
- PDF分析（ペイウォール）で適切なエラーメッセージが表示される
- エージェントが適切なツールを選択・実行できる

### ❌ テスト失敗
- エラーメッセージが意味不明
- ツールが呼び出されない
- 無限ループ・タイムアウト
- 結果が空

---

## 📝 テスト結果のメモ

各テストの結果を記録してください：

```
[テスト1: 論文検索]
クエリ: "骨格筋肥大とβ2-アゴニスト"
結果: ✅ 5件の論文を取得
所要時間: 4秒

[テスト2: PDF分析 - ArXiv]
URL: https://arxiv.org/pdf/1706.03762.pdf
結果: ✅ メタデータ・全文抽出成功
所要時間: 12秒

[テスト3: PDF分析 - Nature]
URL: https://www.nature.com/articles/xxx.pdf
結果: ❌ ペイウォール検出（期待通り）
エラーメッセージ: "Could not download PDF..."
所要時間: 3秒
```

---

**テスト完了後、問題なければデプロイ可能です！** 🚀

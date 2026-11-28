# 休業日カレンダー作成ツール — Store Holiday Calendar

### 休業日をクリックするだけ。印刷用の6面カレンダーまで、ひとつのアプリで。

**Python / Tkinter / PyMuPDF で開発した、Windows向けのカレンダー作成ツールです。**日付の選択、祝日の表示、デザインの調整、A4横1ページへの6面付け、PDF保存までを一つの作業フローにまとめました。毎月繰り返す実務を、使いやすい画面と再利用可能なデータで支えることを目指しています。

**[機能紹介を見る（画像・技術的な工夫）](https://e-ohtsuka.github.io/store-holiday-calendar/)**　|　**[操作ガイドを見る（初心者向け）](https://e-ohtsuka.github.io/store-holiday-calendar/操作ガイド.html)**　|　[PDF出力見本を見る](docs/PDF出力見本.pdf)

> **公開デモ版 v1.13**：`SAMPLE SHOP`、電話番号、背景ロゴ、休業日設定は公開用の架空サンプルです。実在する店舗・企業のデータは含みません。生成済みEXEはこのGitHubリポジトリには含めていません。

## 実際の画面

**① 編集画面 — 日付をクリックして休業日を切り替え**

[![公開デモ版の編集画面。2026年11月の休業日カレンダーを表示](docs/使い方_01_編集画面.png)](docs/使い方_01_編集画面.png)

**② PDF出力プレビュー — A4横・3列×2段の6面付け**

[![公開デモ版のPDF出力プレビュー。1ページに同じカレンダーを6面配置](docs/使い方_02_PDFプレビュー.png)](docs/使い方_02_PDFプレビュー.png)

[設定画面を拡大して見る](docs/使い方_04_設定画面.png)　|　[位置調整画面を拡大して見る](docs/使い方_03_位置調整.png)

**4枚ともWindows版v1.13の実画面です。** 画像内の文字・フォント・ロゴは描き直していません。表示月の「2026年11月」は撮影例であり、通常起動時はPCの当月が表示されます。

## 解決したかった課題

| 現場の作業 | アプリでの対応 |
| --- | --- |
| 毎月の休業日を入力し直す | 日付クリックで編集し、年月ごとにJSONへ保存 |
| カレンダーを複数枚配置する | 1枚を編集するだけでA4横1ページに6面付け |
| 印刷位置のずれを調整する | 列別・段別の位置を0.1mm刻みで調整できる画面を用意 |
| 祝日を調べて転記する | 内閣府の祝日CSVを取得・キャッシュし、祝日名を表示 |
| 店舗の印刷物として仕上げる | 背景ロゴの色・彩度・明度・不透明度、休業日色を調整 |
| 別PCでもデータを使いたい | 保存場所の確認・変更、コピー時のファイル衝突保護 |

## エンジニアリングの工夫

**1. 操作に対する応答性**日付クリック後は、描画済み画像の対象セルを更新する設計です。クリックのたびにPDF全体を生成し直すことを避け、編集操作を軽くしています。

**2. 画面と印刷物の一貫性**`CalendarRenderer`を中心にPyMuPDFでカレンダーを描画。画面プレビューとPDF生成で共通の描画処理を使い、完成イメージのずれを抑えています。A4横6面付けと裁断マークにも対応しています。

**3. 保存データの保護**`closed_days.json`に月別休業日、`settings.json`に設定を保存。保存先を切り替える際は既存ファイルとの衝突を検出して、不意の上書きを防ぎます。

**4. 配布後まで考えたWindows EXE化**高DPI対応を追加し、PyInstallerによる配布に必要な`fontTools`を収集対象へ指定。ビルド後は**生成したEXE自身でPDFを出力する検査**を実施し、失敗した場合は配布用ZIPを作りません。

**5. 公開データと実運用データの分離**公開版は架空のロゴ・サンプル情報だけを含みます。実行時に作成される`data/`、ログ、個人の設定はGit管理・配布ZIPから除外する構成です。

→ 実装の説明は [技術解説](docs/技術解説.md) を参照してください。

## 技術スタック

| 用途 | 技術 |
| --- | --- |
| デスクトップGUI | Python / Tkinter / ttk |
| ベクター描画・PDF生成 | PyMuPDF |
| GUIプレビュー画像 | Pillow |
| データ永続化・祝日情報 | JSON / CSV / 内閣府公開データ |
| Windows配布 | PyInstaller / fontTools / DPIマニフェスト |
| 検証 | `unittest` / PDF生成テスト / EXEビルド後チェック |

## 起動方法（開発者向け）

Windowsでリポジトリを取得した後、PowerShellから実行します。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe store_calendar.py
```

画面なしでPDF出力を確認する場合：

```powershell
.\.venv\Scripts\python.exe store_calendar.py --demo --year 2026 --month 11 --output demo.pdf
```

テスト：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Windows用EXEを作る場合は`build_exe.bat`を実行します。成功時は`dist/StoreCalendarDemo_windows_v1.13.zip`を生成する構成です。**GitHubのソースZIPにはEXEは含まれません。** 配布先PCへ渡すときは、作成した配布ZIPを展開して使用してください。

### 検証状況と制約

- Pythonの自動テストとPDF生成テストは実施しています。ただし、新たなWindows環境でのEXE動作は各環境で確認が必要です。
- PDFの書体はインストール済みフォントの影響を受けます。**フォントファイルは再配布していません。**
- 保存データの初期保存先は通常、EXEの横に作られる`data/`です。書き込めない場合はユーザー領域を利用します。
- 祝日のオンライン更新が利用できない場合は、保存済みキャッシュや同梱データへ切り替えます。同梱データは対象年が限定されています。

## リポジトリ構成

```text
store-holiday-calendar/
├── store_calendar.py             アプリ本体
├── build_windows.py              Windows EXEの作成と検査
├── build_exe.bat                 EXE作成バッチ
├── requirements.txt              Python依存ライブラリ
├── StoreCalendarDemo.manifest    Windows DPI設定
├── 機能紹介.html                   GitHub Pages用の紹介ページ
├── 操作ガイド.html                 ユーザー向け説明書
├── index.html / .nojekyll        GitHub Pages設定
├── docs/                         実画面4枚・PDF見本・技術解説
├── assets/                       公開用の架空素材
└── tests/                        自動テスト
```

## 開発・公開について

実際の利用手順を想定して仕様を検討し、操作性・PDF出力・保存・配布を段階的に改善しています。AIは要件整理、実装補助、テスト、ドキュメント作成にも活用しています。ソースとテストで確認できた内容を中心に説明し、未検証事項とは区別しています。

祝日データの参照先：[内閣府「国民の祝日について」](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html)  
※本リポジトリには現時点で明示的なソフトウェアライセンスを付与していません。

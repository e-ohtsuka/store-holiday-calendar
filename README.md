# 休業日カレンダー作成ツール | Store Holiday Calendar

### 休業日をクリックして、印刷用カレンダーをつくる。

**現場での編集操作と、印刷品質を両立したPython製デスクトップツール。** 月ごとの休業日をクリックで指定し、A4横のPDFに**同一カレンダーを3列×2段・合計6面**で配置します。画面の使いやすさ、カレンダーのデザイン、用紙上の配置調整、データ保存まで一つのアプリで扱えます。

> **最初に読む：[機能紹介（Webページ）](https://e-ohtsuka.github.io/store-holiday-calendar/)**  
> **実際に使う：[操作ガイド（Webページ）](https://e-ohtsuka.github.io/store-holiday-calendar/%E6%93%8D%E4%BD%9C%E3%82%AC%E3%82%A4%E3%83%89.html)**  
> ※ WebページはGitHub Pagesの有効化後に閲覧できます。ソースに含むHTMLはダウンロードしてブラウザからも閲覧できます。

**公開デモ版 v1.13** — 実店舗の名前・電話番号・ロゴ・休業日設定は含めず、架空のサンプル素材に置き換えています。Windowsでの実運用を想定したアプリですが、配布用EXEはリポジトリには含めていません。

## 画面と出力結果

| 編集画面 | PDF出力プレビュー |
| :---: | :---: |
| ![公開デモの実際の編集画面](docs/使い方_01_編集画面.png) | ![公開デモのPDF出力プレビュー](docs/使い方_02_PDFプレビュー.png) |

**[PDF出力見本を見る](docs/PDF出力見本.pdf)**　／　**[位置調整の画面](docs/使い方_03_位置調整.png)**　／　**[設定画面](docs/使い方_04_設定画面.png)**

※画像は公開デモ用の画面見本です。説明のために文字やロゴを描き直した模擬画面ではありません。PDF見本は公開用のサンプルです。

## このツールが解決すること

- **休業日を直感的に設定** — 日付をクリックして休業日を切り替え。年月を移動しても、設定した日付を月ごとに記録します。
- **手作業の面付けを減らす** — 編集するのはカレンダー1枚だけ。PDFはA4横・6面付けで出力します。
- **紙面上の位置も調整** — 3列それぞれの横位置、上下段の縦位置をmm単位で調整できます。裁断目印の表示切替にも対応します。
- **祝日情報を扱う** — 内閣府公開の祝日CSVを取得し、ローカルキャッシュと同梱の代替データでオフライン時も利用可能にします。
- **デザインと運用を両立** — 背景・色・透過度などを画面で調整し、設定を保存します。

## 実装上の工夫

| テーマ | 技術的な工夫 |
|---|---|
| **操作への反応** | 日付クリック後、描画済み画像から対象セルだけを差し替え。毎回PDF全体を再生成しない設計 |
| **画面と印刷の整合性** | PyMuPDFによる描画ロジックを共有して、編集プレビューと出力結果の差を抑制 |
| **データの保護** | JSON形式で月別の休業日を保存。保存先変更時は衝突を検知して意図しない上書きを防止 |
| **Windows高DPI** | Tkの生成前にシステムDPI認識を設定し、ウィンドウ・操作部品のサイズを調整 |
| **EXE配布の品質** | `fontTools`などの動的依存を同梱。ビルド後は**生成されたEXE自身でPDF出力を検査**し、成功した場合だけ配布ZIPを生成 |
| **デモの安全性** | 配布ZIPから`data`と利用者固有のログなどを除外し、公開用サンプル素材だけを同梱 |

詳しくは **[技術解説](docs/技術解説.md)** を参照してください。

## 使用技術

**Python / Tkinter・ttk / PyMuPDF / Pillow / fontTools / PyInstaller / JSON / CSV / unittest**

## ローカルで動かす（Python利用者向け）

WindowsのPowerShellで、プロジェクトフォルダを開いて実行してください。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe store_calendar.py
```

**PDFだけ生成**する場合（画面は開きません）：

```powershell
.\.venv\Scripts\python.exe store_calendar.py --demo --year 2026 --month 11 --output demo.pdf
```

`--demo`の年月はサンプル出力用の指定です。**通常起動ではPCの当日の年月が開きます。**

## 自動テスト・Windows用EXE

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

EXEを作成する場合は、Windows上で**`build_exe.bat`**を実行します。ビルド用PCにはPythonが必要ですが、**配布先PCにはPythonをインストールする必要がない構成**を目指しています。

ビルドスクリプトは、ソースのテスト、PyInstallerでのEXE作成、**生成したEXEでのPDF出力テスト**を順番に実施します。失敗した場合は配布ZIPを作成しません。成功時は`dist/StoreCalendarDemo_windows_v1.13.zip`を生成します。

**検証範囲について：** 自動テストは開発環境で実施しています。Windows実機での新しいEXEのビルド・別PCでのPDF出力・指定フォントの見え方は、実際の配布前に確認が必要です。公開リポジトリにあるソースだけであらゆるPCでの表示を保証するものではありません。

## リポジトリの構成

```text
store-holiday-calendar/
├── store_calendar.py           Pythonアプリ本体
├── build_windows.py            テスト付きWindows EXEビルド
├── build_exe.bat               EXE作成を起動
├── StoreCalendarDemo.manifest  Windows DPI宣言
├── requirements.txt            実行依存関係
├── 機能紹介.html                 HTML形式の機能紹介
├── 操作ガイド.html               HTML形式の操作説明書
├── index.html / .nojekyll      GitHub Pages用
├── docs/                       画面画像、見本PDF、技術解説
├── assets/                     架空の公開用素材
└── tests/                      回帰テスト
```

`data/`、`.venv/`、`build/`、`dist/`、バックアップファイルはGit管理から除外します。ロゴやフォントの権利に配慮し、フォントファイルは再配布していません。

## 開発について

実際の使用手順を想定した仕様検討と改良を重ねています。生成AIも仕様整理や実装支援、テスト・説明書の整備に活用し、提案内容についてはソースの確認や動作検証で判断しています。未検証の事項は検証済みと区別して記載しています。

祝日情報： [内閣府「国民の祝日について」](https://www8.cao.go.jp/chosei/shukujitsu/gaiyou.html)

※本リポジトリには、現時点で明示的なソフトウェアライセンスを付与していません。

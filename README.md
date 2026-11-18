# Flask ToDo App

大学の授業（認知情報科学演習）で作成したタスク管理Webアプリです。
授業で作成したものをベースに、個人で機能の改善・拡張を行っています。

## アプリの概要

ユーザーごとにタスクを管理できるWebアプリです。メールアドレスによる本人確認や、他のユーザーとのタスク共有にも対応しています。

### 主な機能

**アカウント**
- ユーザー登録・ログイン・ログアウト
- メールアドレスの認証（登録時に認証用リンクをメールで送信）
- パスワードの再設定（再設定用リンクをメールで送信）
- マイページでのユーザー情報の変更、パスワードの変更、退会
- パスワードはハッシュ化して保存

**タスク**
- タスクの作成・編集（タスク名、締切日時、色、ピン留め、共有の設定）
- ゴミ箱機能（削除したタスクを復元・完全削除できる）、複数タスクの一括削除
- タスク名での検索、色での絞り込み
- タスク名・締切日時・作成日時・色での並び替え
- 他のユーザーが共有したタスクの一覧表示

## 使用技術

| 分類 | 技術 |
| --- | --- |
| 言語 | Python 3, HTML, CSS |
| フレームワーク | Flask |
| ライブラリ | Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Jinja2, PyMySQL |
| UI | Bootstrap |
| データベース | MariaDB 11 |
| 実行環境 | Podman |
| バージョン管理 | Git / GitHub |
| etc. | Mailpit |

### 構成

1つのPodの中で、3つのコンテナが動いています。

![構成図](doc/architecture.drawio.svg)


## 起動方法

### 必要な環境
- Windows 10 / 11（WSL2 が有効になっていること）
- Podman
- Git

### 手順

1. リポジトリをクローンする
   ```powershell
   git clone https://github.com/yu-mini/flask_todo_app.git
   cd flask_todo_app
   ```

2. Podman の仮想マシンを起動する（初回のみ `podman machine init` も実行）
   ```powershell
   podman machine init
   podman machine start
   ```

3. Flask用のイメージを作成する
   ```powershell
   podman build -t flask .
   ```

4. `exercise.yml` の `volumes` に書かれたパスを、自分の環境に合わせて書き換える
   ```yaml
   path: ../../mnt/c/Users/<ユーザー名>/flask_todo_app/app
   path: ../../mnt/c/Users/<ユーザー名>/flask_todo_app/db
   ```

5. Pod を起動する
   ```powershell
   podman kube play exercise.yml
   ```

6. データベースのテーブルを作成する（初回のみ）
   ```powershell
   podman exec -it exercise-app flask db upgrade
   ```

7. ブラウザで開く
   - アプリ：http://localhost:5000
   - 受信メールの確認（Mailpit）：http://localhost:8025

### 停止

```powershell
podman pod stop exercise
podman machine stop
```

2回目以降は `podman machine start` → `podman pod start exercise` で起動できます。

## 使い方（ユーザー登録とメール認証）

開発環境では、アプリが送信するメールは外部には送られず、Mailpit が受け取ります。
そのため、架空のメールアドレス（例：`test1@example.com`）でも登録・認証を試せます。

1. http://localhost:5000/register で、ユーザーID・メールアドレス・パスワード・氏名を入力して登録する
2. http://localhost:8025 （Mailpit）を開くと、「Todoリスト メールアドレスの確認」というメールが届く
3. メール内のリンクをクリックすると認証が完了し、ログインできるようになる

- メールアドレスの認証が完了するまでは、ログインできません
- 認証前に同じメールアドレスでもう一度登録すると、新しい認証メールが送られます（古いリンクは無効になります）
- パスワードを忘れた場合は、ログイン画面の「パスワードをお忘れですか？」から再設定用のメールを受け取れます（こちらも Mailpit で確認できます）

> Mailpit の受信箱は、Pod を作り直すと空になります。


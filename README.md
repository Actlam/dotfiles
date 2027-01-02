# dotfiles

新しい Mac でターミナル環境をすぐ再現するための個人用 dotfiles で、[chezmoi](https://www.chezmoi.io/) で管理している。

日々の使い方、設定の変え方、困ったときの対処は [USAGE.md](./USAGE.md) にまとめている。

## 方針

- ターミナルで使う設定だけを管理する
- zsh は `~/.zshrc` と `~/.zshenv` で設定し、`ZDOTDIR` は使わない
- シークレット、トークン、認証情報は入れない
- 自動化より手数の少なさを優先し、`chezmoi diff` と `git status` で状態が分かる範囲に留める
- 新しいツールは手で試し、使い続けると決めてから `Brewfile` に足す

## 管理しているもの

- シェルとターミナル: zsh、starship、Ghostty、WezTerm
- Git と GitHub: Git、GitHub CLI の通常設定、gwq
- パッケージ: Homebrew の `Brewfile`、mise のグローバル設定
- エディタ: Zed の設定とキーマップ
- AI エージェント
  - Codex、Claude Code、Gemini CLI が読む共通指示 `~/.agents/AGENTS.md`
  - Herdr のタブ名と各 CLI のセッション名をそろえる `herdr-title`
  - Claude Code の安全設定（git push の警告フック、`permissions.deny`、帰属表記の無効化）
  - Claude と Codex のプラグイン設定の一部（`dot_agents/settings-policy.json`）
  - Claude Code のステータスライン用スクリプト（`dot_claude/status-line.py`）

Claude と Codex の設定ファイルはマシンごとに中身が違うため、まるごとは管理しない。chezmoi の適用時に、`run_onchange_after_*` スクリプトが担当する項目だけを書き換える。

## 管理しないもの

- 認証情報: `~/.ssh`、`~/.config/gh/hosts.yml`、`.env`、`.npmrc`、トークン類
- nvim と fish の設定
- macOS の defaults と、セットアップを自動で進める bootstrap スクリプト

設定の詳細は各ファイルを直接見る。

## セットアップ

初回の `chezmoi init` でGitのメールアドレスを入力する。公開コミットに個人のアドレスを載せたくない場合は、[GitHubのメール設定](https://github.com/settings/emails)で「Keep my email addresses private」を有効にし、表示される `noreply` アドレスを使う。入力値は各PCのchezmoi設定に保存する。

リポジトリは `~/ghq/github.com/Actlam/dotfiles` に置く（ghq の root を変えた場合はその下）。新しい Mac では、先に Xcode Command Line Tools と Homebrew を入れる。

```sh
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"

brew install ghq chezmoi jq python
ghq get https://github.com/Actlam/dotfiles.git
chezmoi init --source ~/ghq/github.com/Actlam/dotfiles  # Git の名前とメール、ghq の root（既定は ~/ghq）を聞かれる
chezmoi diff && chezmoi apply

brew bundle --file ~/ghq/github.com/Actlam/dotfiles/Brewfile  # 対話シェルで実行する
mise install                                                  # node、bun、npm の CLI を入れる
herdr integration install codex
herdr integration install claude

exec zsh
```

`brew bundle` は必ず対話シェルで実行し、sudo のパスワードを入力する。非対話シェルでは `/Applications` のアプリが消えることがある。詳しくは [USAGE.md のトラブルと復旧](./USAGE.md#トラブルと復旧) を参照する。

`/etc/zshenv` に `ZDOTDIR` が書かれている Mac では、`chezmoi apply` の前にその行を消す。手順は同じ節にある。

### 初回の認証

認証情報はリポジトリに入れないため、`exec zsh` のあとにマシンごとに手で済ませる。

| 対象 | 操作 | 補足 |
|---|---|---|
| GitHub CLI | `gh auth login` | https で接続する設定なので SSH 鍵は要らない |
| Claude Code | `claude` を起動 | ブラウザで認証する |
| Codex | `codex` を起動 | 同上 |
| Gemini CLI | `gemini` を起動 | 同上 |
| Grok Build | `grok login` | ブラウザで認証したあと、プロジェクトのディレクトリで `grok` を起動する |
| Google Workspace CLI（任意） | `gws auth login` / `gws-personal auth login` | 会社用は `~/.config/gws`、個人用は `~/.config/gws-personal` に OAuth クライアント JSON を置いて分離する |
| Atuin（任意） | `atuin login` | 履歴を別のマシンと同期するときだけ |
| 1Password CLI | 1Password アプリの 設定 → 開発者 で「1Password CLI と連携」を有効にする | `op vault list` を実行し、Touch ID で承認できれば完了。`op` が固まるときは [トラブルと復旧](./USAGE.md#トラブルと復旧) へ |
| SSH 鍵（任意） | なし | SSH でしか接続できないリモートを使うときだけ別に用意する |

`gws-personal` はアカウントの取り違えを防ぐため、次の場合に起動を止める。

- `GOOGLE_WORKSPACE_CLI_TOKEN`、`GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE`、`GOOGLE_WORKSPACE_CLI_CLIENT_ID`、`GOOGLE_WORKSPACE_CLI_CLIENT_SECRET`、`GOOGLE_APPLICATION_CREDENTIALS` のいずれかが設定されている。個人用のシェルで該当する変数を解除する。
- 現在のディレクトリかその親に `.env` がある。内容にかかわらず停止するため、`.env` のない場所から実行する。

個人用の認証が使えない場合も gcloud の既定の認証情報には切り替えない。`gws-personal auth login` で再認証する。

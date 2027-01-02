# 使い方

この dotfiles を入れた環境で、やりたいことごとに使うコマンドをまとめている。導入手順は [README.md](./README.md) にある。

## キーバインド

| キー | 機能 | 担当 |
|---|---|---|
| `Ctrl+R` | 履歴を TUI で検索する | atuin |
| `↑` | 入力中の文字で絞り込んだ履歴を開く | atuin |
| `→` | グレーで出ている補完候補を確定する | zsh-autosuggestions |
| `Ctrl+T` | カレント以下のファイルを fzf で選ぶ | fzf + fd |
| `Alt+C` | カレント以下のディレクトリを fzf で選んで移動する | fzf + fd |
| `Ctrl+]` | ghq 配下のリポジトリを fzf で選んで移動する | `.zshrc` の関数 |
| `Tab` | コマンド、ファイル、CLI の引数を補完する | zsh と各 CLI の補完 |

## ファイルとディレクトリを探す

| やりたいこと | 使うもの |
|---|---|
| 前に移動したディレクトリへ戻る | `cd <部分文字列>`（zoxide。`cd dot` で最もよく使う候補へ移動） |
| 移動先の候補を TUI で選ぶ | `cdi [<query>]`（zoxide） |
| カレント以下のファイル名を探す | `fd <pattern>` または `Ctrl+T` |
| カレント以下のディレクトリへ移動する | `Alt+C` |
| コード内の文字列を探す | `rg <pattern>` |
| ghq 配下のリポジトリへ移動する | `Ctrl+]` |
| ファイルを TUI で見る、画像をプレビューする | `y`（yazi。終了すると最後にいたディレクトリへ移動する） |

`fd` と `rg` は `.gitignore` に従うため、`node_modules` などを検索しない。

yazi の画像、動画、PDF のプレビューは Kitty Graphics Protocol に対応した端末（Ghostty、WezTerm、kitty）で使える。Alacritty や macOS 標準のターミナルでは文字情報だけになる。

## ターミナルの出力を調整する

| やりたいこと | 使うもの |
|---|---|
| ページャを使わずにファイルを表示する | `cat <file>`（`bat --paging=never` のエイリアス） |
| アイコンなしの `ls` 出力を貼り付ける | `command ls`（eza のエイリアスを通さない） |
| コマンドの正体を確かめる | `which <cmd>`（関数なら本体を表示）、`whence -p <cmd>`（実行ファイルのパスだけ） |

## AI エージェントを並べて動かす

Claude Code、Codex、Gemini CLI を同時に動かすときは、エージェントごとに worktree を分けて作業がぶつからないようにする。gwq は worktree をリポジトリの外の `~/worktrees/<host>/<owner>/<repo>/<branch>` に作る。

```sh
gwq add -b feature/agent-a    # worktree を作る
gwq cd feature/agent-a        # 今のシェルのまま移動する
claude                        # エージェント A を起動する

# 別のタブで
gwq add -b feature/agent-b
gwq cd feature/agent-b
codex                         # エージェント B を起動する

gwq list                      # worktree の一覧
gwq remove feature/agent-a    # 使い終わった worktree を消す
```

`gwq cd [<pattern>]` はパターンを省くと fzf で選べる。

`.zshrc` で `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` を設定しているので、tmux のセッション内では Claude Code の Agent Teams で複数のエージェントを並べて動かせる。

## 差分を見る、レビューする

| やりたいこと | コマンド |
|---|---|
| 作業中の差分をブラウザで見る | `difit`（タブを閉じるとサーバーも止まる） |
| HEAD のコミットだけ見る | `difit HEAD` |
| main からの差分をすべて見る | `difit main HEAD` |
| GitHub の PR を見る | `difit --pr <PR URL>` |
| スクリプトや grep で比べる | `git diff` |
| TUI でステージ、コミット、ログを扱う | `lg`（lazygit） |

`git diff` の出力は git-delta が色付けする。

## 言語のバージョンをプロジェクトごとに切り替える

```sh
cd ~/ghq/github.com/foo/bar
mise use node@22              # ./mise.toml に node = "22" を書く
mise current                  # 今どのバージョンが有効かを見る
```

リポジトリに入ると、mise が `mise.toml` のバージョンへ自動で切り替える。`.zshenv` で mise の shims を PATH に入れているため、AI エージェントが実行する非対話シェルでも同じバージョンが使われる。プロジェクトで使う Node のバージョンをエージェントに毎回伝える必要はない。

グローバルな既定は `mise use -g node@lts` のように指定する。

## CLI を追加、更新、削除する

Homebrew で入れるものは `brew install <name>` で試し、使い続けるなら `Brewfile` に `brew "<name>"` を手で書き足す。`brew bundle dump --force` は関係のないものまで書き出すため使わない。別のマシンで反映するときは `brew bundle --file Brewfile` を実行する。

npm で配布される CLI は mise で入れる。

```sh
mise use -g npm:<package>          # ~/.config/mise/config.toml に追記され、すぐ使える
mise use -g npm:<package>@<ver>    # バージョンを固定する
mise outdated                      # 更新できるものを確認する
mise upgrade                       # すべて更新する（個別なら mise upgrade npm:<package>）
mise install                       # 設定ファイルの内容を入れ直す
```

グローバル設定の多くは `latest` を指定しているので、ときどき `mise upgrade` を実行する。

削除するときは、`~/.config/mise/config.toml` から該当行を消してから `mise uninstall npm:<package>` を実行する。`mise install` は足りないものを入れるだけで、行を消したツールは残る。

npm 以外は backend を変える（`mise use -g cargo:<crate>`、`pipx:<package>`、`go:<package>` など）。

`bun install -g` は使わない。`~/.bun/bin` に入って mise の管理から外れるからだ。プロジェクトでの `bun install`、`bun add`、`bun run` は問題ない。

## dotfiles を編集する

```sh
chezmoi cd                    # リポジトリへ移動する（コミットと push はここで）
chezmoi diff                  # ホームとリポジトリの差分を見る
chezmoi apply                 # リポジトリの内容をホームに反映する
chezmoi add <path>            # ホーム側で編集したファイルを取り込む
chezmoi managed               # 管理対象の一覧
chezmoi edit-config           # Git の名前とメール（[data]）を変える
exec zsh                      # 今のシェルに反映する
```

`chezmoi apply` のあとも、今開いているシェルは古い `.zshrc` のままなので、`exec zsh` で読み直す。

### Gitのメールアドレスを変更する

既存のPCでは `chezmoi init` を再実行しても保存済みの値を使う。`chezmoi edit-config` で `[data]` の `email` を[GitHubのメール設定](https://github.com/settings/emails)に表示される `noreply` アドレスに変更し、次のコマンドで反映する。

```sh
chezmoi apply ~/.gitconfig
git config --global --get user.email
git config --show-origin --get user.email  # 対象リポジトリで個別設定の有無も確認する
```

変更は今後のコミットに適用される。過去のコミットのメールアドレスは変わらない。

### コミット前にシークレットを確認する

```sh
git diff --cached --name-only
rg -n "token|secret|password|oauth|ghp_|gho_|github_pat|AKIA[0-9A-Z]{16}|BEGIN .*PRIVATE KEY"
```

`~/.ssh`、`hosts.yml`、`.env`、`.npmrc`、`.netrc`、トークン、秘密鍵、認証情報はコミットしない。

### エージェントの共通指示を変える

共通指示の本体は `~/.agents/AGENTS.md`（リポジトリでは `dot_agents/AGENTS.md`）で、各 CLI は次のファイルから同じ内容を読む。

- Codex: `~/.codex/AGENTS.md`（本体へのシンボリックリンク）
- Claude Code: `~/.claude/CLAUDE.md`（本体を import）
- Gemini CLI: `~/.gemini/GEMINI.md`（本体を import）

各 CLI のファイルには共通指示を書かず、本体だけを編集する。セッション名の付け方や差分表示の手順は `dot_agents/session-tools.md` にある。

```sh
${EDITOR:-vi} ~/.agents/AGENTS.md
chezmoi diff ~/.agents/AGENTS.md
chezmoi add ~/.agents/AGENTS.md
chezmoi cd                    # コミット、push、PR
```

ほかのマシンでは、PR をマージしたあとに `chezmoi update` を実行し、各エージェントを起動し直す。

### エージェントの設定を変える

`dot_agents/settings-policy.json` で管理しているのは次の2つだけだ。権限、フック、MCP の接続などマシンごとの設定には触れない。

- Claude の自動モードの環境記述。`$defaults` を引き継ぎ、特定のリポジトリや公開範囲は書かない
- 無効にするプラグイン。今は pstack と i-have-adhd を無効にして、普段は自動で使われないようにしている

初回と、`settings-policy.json` か `agent-settings-sync` を変えたあとの `chezmoi apply` で、`agent-settings-sync` がこの内容を `~/.claude/settings.json` と `~/.codex/config.toml` に反映する。TOML の読み込みに Python 3.11 以上を使うため、初回の `chezmoi apply` の前に Homebrew の Python を入れておく。

変更したら、リポジトリで次のコマンドを実行して確認する。`--dry-run` は書き換えずに、変わるファイルを表示する。`chezmoi apply` のあとでも同じコマンドで確認できる。

```sh
python3 dot_local/bin/executable_agent-settings-sync --policy dot_agents/settings-policy.json --dry-run
python3 -m unittest discover -s tests -v
```

pstack を一時的に使うときは、その CLI のプラグイン管理で有効にする。常に有効へ戻すなら `settings-policy.json` からも外す。設定ファイルの機密値はリポジトリにコピーしない。

Claude Code の安全設定（git push の警告フック、`permissions.deny`、帰属表記の無効化）は `run_onchange_after_claude-safety-merge.sh` が `~/.claude/settings.json` に書き込む。ほかの項目はそのまま残る。

### Raindrop MCP を Codex につなぐ

接続設定の元ファイルは [dot_codex/mcp/raindrop.toml](./dot_codex/mcp/raindrop.toml) だ。`chezmoi apply` はこのファイルを `~/.codex/mcp/raindrop.toml` に置くだけで、Codex はこのディレクトリを読み込まない。

1. Node.js と npm が使える状態で、ファイル内の `[mcp_servers.raindrop]` テーブルを `~/.codex/config.toml` に追加する。同じ名前のテーブルがあれば置き換え、ほかの設定は残す。
2. `codex mcp get raindrop` で登録内容を確認する。
3. 初回は次のコマンドを実行し、開いたブラウザで Raindrop にログインしてアクセスを許可する。つながったら `Ctrl+C` で止め、Codex のセッションを再開するか新しく起動する。

```sh
npx -y mcp-remote@0.8.4 https://api.raindrop.io/rest/v2/ai/mcp
```

[Raindrop の公式手順](https://help.raindrop.io/integrations/mcp)にある `mcp-remote` を使い、動作を確かめたバージョンに固定している。Codex から直接 HTTP でつなぐと OAuth のクライアント登録が拒否されたため、`codex mcp login raindrop` は使わない。初回はダウンロードに時間がかかるので、起動の待ち時間を60秒にしている。

認証情報は `mcp-remote` が `~/.mcp-auth` に保存する。dotfiles には取り込まない。公式の MCP は閲覧と編集の権限を求めるため、ブックマークの更新や削除は依頼内容を確かめてから実行する。

## トラブルと復旧

### brew bundle で /Applications のアプリが消える

`/Applications` に手で入れた WezTerm、Zed、Ghostty を Homebrew が引き取るとき、内部で `sudo chmod -R a+rX` を実行する。非対話シェルでは sudo が失敗し、Homebrew が `.app` ごと削除する。

`brew bundle` は対話シェルで実行し、sudo のパスワードを入力する。

### 以前の失敗で残ったシンボリックリンクで再インストールが失敗する

次のパスに、リンク先のないシンボリックリンクが残っていないか確かめる。

```sh
ls -la /opt/homebrew/bin/zed
ls -la /opt/homebrew/bin/wezterm
ls -la /opt/homebrew/etc/bash_completion.d/wezterm
```

残っていれば `rm`（root 所有なら `sudo rm`）で消し、`brew install --cask <name>` をやり直す。

### /etc/zshenv に ZDOTDIR が残っている

古い設定で `/etc/zshenv` に `ZDOTDIR=$HOME/.config/zsh` が書かれていると、chezmoi が置く `~/.zshrc` が読まれない。`sudoedit /etc/zshenv` でその行だけを消す。`/etc/zshenv` 自体は残す。

### 1Password CLI が固まる

macOS 26 では、Caskroom 配下の `op` が起動直後に止まることがある。別のパスにコピーすると起動する。経緯と、この対処をやめる条件は `dot_local/bin/executable_op-fix` のコメントにある。

| 症状 | 対処 |
|---|---|
| `brew install` や `brew upgrade` で 1password-cli の補完の生成が止まる | `pkill -x op` で先へ進める。`op` は使えるが、シェルの補完が入らないことがある |
| `op --version` などで起動そのものが止まる | `op-fix` を実行する。chezmoi が `~/.local/bin` に置いている。upgrade でシンボリックリンクに戻るたびに実行し直す |
| `op read` など認証が必要なコマンドだけ止まる | そのコマンドに `--cache=false` を付けて1回試す。直らなければ別の原因として調べる |

---
title: AGR コマンドリファレンス
---

# AGR コマンドリファレンス

スキルを導入するなら `agr add`、一度だけ実行するなら `agrx`。導入から試す手順は [AGR CLIガイド](cli.md) にあります。

| やりたいこと | コマンド |
| --- | --- |
| スキルを導入・削除する | [`agr add`](#agr-add) · [`agr remove`](#agr-remove) |
| スキルの構成を揃える・確認する | [`agr sync`](#agr-sync) · [`agr list`](#agr-list) |
| 設定を作る・変更する | [`agr init`](#agr-init) · [`agr onboard`](#agr-onboard) · [`agr config`](#agr-config) |
| スキルを一度だけ実行する | [`agrx`](#agrx) |
| 設定ファイルの項目を調べる | [`agr.toml`](#agrtoml-format) |

<a id="common-workflows"></a>
旧ルールやコマンドをスキルに移すときは `agrx kasperjunge/migrate-to-skills` を使います。

<a id="global-options"></a>
## 共通オプション

- `--quiet`, `-q` — エラー以外の出力を抑える（全コマンド共通）
- `--version`, `-v` — バージョンを表示して終了

<a id="cli-commands"></a>
## コマンド

### agr add

GitHubまたは手元のパスからスキルを導入します。配置先はツールのスキルフォルダ（例：`.claude/skills/`、`.codex/skills/`、`.cursor/skills/`、`.opencode/skill/`、`.github/skills/`、`.agent/skills/`）。

```bash
agr add <handle>...
```

**引数**

- `handle` — スキル名（`user/skill` または `user/repo/skill`）か、手元のパス（`./path`）

**オプション**

- `--overwrite`, `-o` — 既存のスキルを上書き
- `--source <name>` — `agr.toml` で定義した取得元を指定
- `--global`, `-g` — `~/.agr/agr.toml` とツールのグローバルフォルダを使い、ユーザー全体で利用できるようにする

**使用例**

```bash
agr add anthropics/skills/frontend-design
agr add -g anthropics/skills/frontend-design
agr add kasperjunge/commit kasperjunge/pr
agr add ./my-skill
agr add anthropics/skills/pdf --overwrite
agr add anthropics/skills/pdf --source github
```

### agr remove

スキルを削除します。

```bash
agr remove <handle>...
```

**オプション**

- `--global`, `-g` — グローバルのスキルフォルダから削除

**使用例**

```bash
agr remove anthropics/skills/frontend-design
agr remove -g anthropics/skills/frontend-design
agr remove kasperjunge/commit
agr remove ./my-skill
```

### agr sync

```bash
agr sync
agr sync -g
```

`agr.toml` にある未導入のスキルを導入します。

### agr list

```bash
agr list
agr list -g
```

`agr.toml` にあるスキルと導入状況を表示します。

### agr init

```bash
agr init              # 設定ファイルを作る
agr init <name>       # スキルのひな形を作る
```

`agr init` はリポジトリ内の設定ファイルやフォルダから利用ツールを判断し、`agr.toml` を作ります。名前を渡すとスキルのひな形を作ります。スキルを探したり既存スキルを取り込んだりする場合は `agr onboard` を使います。

**オプション**

- `--tools` — カンマ区切りのツール一覧（例：`claude,codex,opencode`）
- `--default-tool` — `agrx` と指示ファイルの同期に使う既定のツール
- `--sync-instructions/--no-sync-instructions` — `agr sync` で指示ファイルも同期するか
- `--canonical-instructions` — 指示の正本（`AGENTS.md` または `CLAUDE.md`）

**使用例**

```bash
agr init                    # 現在のリポジトリに設定ファイルを作る
agr init my-skill           # スキルのひな形を作る
agr init --tools claude,codex,opencode --default-tool claude
agr init --sync-instructions --canonical-instructions CLAUDE.md
```

### agr onboard

案内に沿ってツールの選択、スキルの検索、ツールのフォルダから `./skills/` への移行、設定を行います。

```bash
agr onboard
```

**オプション**

- `--no-migrate` — 既存スキルを移行するかの質問を省く

**使用例**

```bash
agr onboard                # 案内に沿って設定する
agr onboard --no-migrate   # 移行の案内を省く
```

### agr config

変更する前に `agr config path` で、対象がプロジェクトの設定かユーザー全体の設定かを確認します。必要な操作は、値を置き換えるのか、一覧の一部だけを変えるのかで選びます。

| やりたいこと | `agr config` の操作 |
| --- | --- |
| 設定を読む | 全体は `show`、一項目なら `get` |
| 値や一覧全体を置き換える | `set` |
| 一覧の一部だけを変える | 追加は `add`、削除は `remove` |
| 設定値を既定に戻す | `unset` |

```bash
agr config path                    # 対象ファイルのパス
agr config show                    # 設定の一覧
agr config get <key>               # 1項目を読む
agr config edit                    # $VISUAL または $EDITOR で開く
agr config set <key> <values>      # 値を設定、または一覧を置換
agr config add <key> <values>      # 一覧に追加
agr config remove <key> <values>   # 一覧から削除
agr config unset <key>             # 既定に戻す
```

**設定キー** `tools`, `default_tool`, `default_source`, `sync_instructions`, `canonical_instructions`, `sources`

**全サブコマンド共通**

- `--global`, `-g` — プロジェクト側ではなく `~/.agr/agr.toml` を操作

**`add` のみ**

- `--type` — 取得元の種類（キーが `sources` の場合）
- `--url` — 取得元のURL（キーが `sources` の場合）

**使用例**

```bash
agr config set tools claude codex opencode
agr config set default_tool claude
agr config add tools cursor
agr config remove tools cursor
agr config set sync_instructions true
agr config set canonical_instructions CLAUDE.md
agr config add sources my-source --type git --url "https://git.example.com/{owner}/{repo}.git"
agr config unset default_tool
```

旧コマンドの `agr config tools list/add/set/remove` と `agr config default-tool set/unset` は警告付きで動きます。新しく書くときは上の共通コマンドを使います。

### agrx

GitHubのスキルを一時配置し、指定したツールのCLIで実行します。`agr.toml` にスキルを登録せず、実行後に一時ファイルを片づけます。手元のスキルを使うときは `agr add` を選びます。

```bash
agrx <handle> [options]
```

| 変えたいこと | オプション |
| --- | --- |
| スキルへの指示を加える | `--prompt`, `-p` |
| 対話モードで実行する | `--interactive`, `-i`。ツールによっては実行時の承認を省きます |
| 設定の `default_tool` と違うCLIを使う | `--tool`, `-t`。実行対応は Claude Code、Cursor、Codex、OpenCode、GitHub Copilot。Antigravityは `agr` で導入できます |
| リポジトリの外で使う | `--global`, `-g`。ツールのグローバルフォルダに一時配置します |
| 設定済みの取得元を使う | `--source <name>`, `-s` |

```bash
agrx anthropics/skills/pdf
agrx anthropics/skills/pdf -p "Extract tables from report.pdf"
agrx kasperjunge/commit -i
agrx kasperjunge/commit --source github
```

<a id="agrtoml-format"></a>
## agr.toml の書き方

```toml
default_source = "github"
tools = ["claude", "codex", "opencode"]
default_tool = "claude"
sync_instructions = true
canonical_instructions = "CLAUDE.md"

dependencies = [
    {handle = "anthropics/skills/frontend-design", type = "skill"},
    {handle = "kasperjunge/commit", type = "skill"},
    {path = "./local-skill", type = "skill"},
]

[[source]]
name = "github"
type = "git"
url = "https://github.com/{owner}/{repo}.git"
```

依存関係には次を指定できます。

- `handle` — リモートのスキル名
- `path` — 手元のパス
- `source` — リモートから取得するときの取得元（任意）
- `type` — 現在は `skill` のみ

`dependencies` は最初の `[[source]]` より前に置きます。

<a id="top-level-keys"></a>
### ファイル全体の設定

- `default_source` — リモートからの導入に使う既定の `[[source]]` 名
- `tools` — 指示・スキルを同期するツールの一覧
- `default_tool` — `agrx` が使う既定のツール
- `sync_instructions` — `agr sync` で指示ファイルも同期するか
- `canonical_instructions` — 指示の正本（`AGENTS.md` または `CLAUDE.md`）

<a id="troubleshooting"></a>
## 困ったとき

<a id="skill-not-found"></a>
### スキルが見つからない

リポジトリは取得できたのにスキルが見つからない場合は、そのリポジトリの既定ブランチで、次のいずれかに `SKILL.md` があるか確認します。

- `resources/skills/{name}/SKILL.md`
- `skills/{name}/SKILL.md`
- `{name}/SKILL.md`

<a id="skill-already-exists"></a>
### 同じスキルがある

上書きするときは `--overwrite` を指定します。

```bash
agr add user/skill --overwrite
```

<a id="repository-not-found"></a>
### リポジトリが見つからない

`user/skill` で探す先は、まず `user/skills` です。スキルが別のリポジトリにあるなら `user/repo/skill` で場所を指定し、そのリポジトリを開けるか確認します。

<a id="git-not-installed"></a>
### Gitが見つからない

リモートからの導入には `git` が必要です。

<a id="not-in-a-git-repository"></a>
### Gitリポジトリの外で実行した

プロジェクトだけで使うなら、そのGitリポジトリ内で実行します。プロジェクト外で使うなら `--global` を指定します。

```bash
agrx user/skill --global
```

<a id="network-errors"></a>
### 通信に失敗する

リポジトリが公開されているか、ネットに接続できるかを確認します。

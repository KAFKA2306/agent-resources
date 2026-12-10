---
title: AGR コマンドリファレンス
---

# AGR コマンドリファレンス

スキルを残すなら [`agr add`](#agr-add)、一度だけ実行するなら [`agrx`](#agrx)。初めて使うときは [AGR CLIガイド](cli.md) を開きます。

| やりたいこと | コマンド |
| --- | --- |
| 導入・削除する | [`agr add`](#agr-add) · [`agr remove`](#agr-remove) |
| 構成を揃える・確認する | [`agr sync`](#agr-sync) · [`agr list`](#agr-list) |
| 設定を作る・変更する | [`agr init`](#agr-init) · [`agr onboard`](#agr-onboard) · [`agr config`](#agr-config) |
| 一度だけ実行する | [`agrx`](#agrx) |
| 設定キーを調べる | [`agr.toml`](#agrtoml-format) |

<a id="common-workflows"></a>
旧ルール・コマンドをスキルに移す：`agrx kasperjunge/migrate-to-skills`。

<a id="global-options"></a>
## 共通オプション

- `--quiet`, `-q` — エラー以外の出力を抑える（全コマンド共通）
- `--version`, `-v` — バージョンを表示して終了

<a id="cli-commands"></a>
## コマンド

### agr add

スキルを各ツールのフォルダに配置します（例：`.claude/skills/`、`.codex/skills/`、`.cursor/skills/`、`.opencode/skill/`、`.github/skills/`、`.agent/skills/`）。

```bash
agr add <handle>...
```

`handle` は `user/skill`、`user/repo/skill`、手元のパス（`./path`）のいずれか。

- `--overwrite`, `-o` — 既存のスキルを上書き
- `--source <name>` — `agr.toml` にある取得元を選ぶ
- `--global`, `-g` — `~/.agr/agr.toml` とツールのグローバルフォルダに導入

```bash
agr add anthropics/skills/frontend-design
agr add -g anthropics/skills/frontend-design
agr add kasperjunge/commit kasperjunge/pr
agr add ./my-skill
agr add anthropics/skills/pdf --overwrite
agr add anthropics/skills/pdf --source github
```

### agr remove

```bash
agr remove <handle>...
```

- `--global`, `-g` — グローバルのスキルフォルダから削除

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

`agr.toml` の登録と導入状況を表示します。

### agr init

`agr init` は既存の設定・フォルダからツールを判定して `agr.toml` を作ります。名前を渡すと、設定ファイルではなくスキルのひな形を作ります。

```bash
agr init
agr init <name>
agr init my-skill
agr init --tools claude,codex,opencode --default-tool claude
agr init --sync-instructions --canonical-instructions CLAUDE.md
```

- `--tools`：同期するツールをカンマで区切る（例：`claude,codex,opencode`）。
- `--default-tool`：`agrx` と指示を同期するときの既定のツール。
- `--sync-instructions/--no-sync-instructions`：`agr sync` で指示ファイルも揃えるか選ぶ。
- `--canonical-instructions`：指示の正本を `AGENTS.md` または `CLAUDE.md` に指定する。

### agr onboard

ツールやスキルを対話で選ぶなら `agr onboard`。既存スキルを使う場合は、ツール側のフォルダから `./skills/` に移して設定します。移行の案内を省くなら `agr onboard --no-migrate`。

### agr config

変更前に `agr config path` で対象ファイルを確認します。どの操作でも `--global`（`-g`）を付けると、プロジェクトではなく `~/.agr/agr.toml` が対象です。

| やりたいこと | コマンド |
| --- | --- |
| 設定全体を読む | `agr config show` |
| 1項目を読む | `agr config get <key>` |
| エディターで開く | `agr config edit`（`$VISUAL` または `$EDITOR`） |
| 値や一覧を置き換える | `agr config set <key> <values>` |
| 一覧に追加する | `agr config add <key> <values>` |
| 一覧の一部を削除する | `agr config remove <key> <values>` |
| 既定値に戻す | `agr config unset <key>` |

設定キーは `tools`、`default_tool`、`default_source`、`sync_instructions`、`canonical_instructions`、`sources`。`add` で取得元を設定するときは `--type` と `--url` を指定できます。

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

旧形式の `agr config tools list/add/set/remove` と `agr config default-tool set/unset` は警告付きで動きます。新しい手順では表の操作を使います。

### agrx

GitHubのスキルをツールのCLIで一度だけ実行します。`agr.toml` への登録なしで一時配置し、終了後に片づけます。手元のスキルには [`agr add`](#agr-add) を使います。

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

`dependencies` は最初の `[[source]]` より前に置きます。リモートの `handle` または手元の `path` を指定し、`type` は `skill`。リモートの `source` は必要なときだけ指定します。

<a id="top-level-keys"></a>
### ファイル全体の設定

- `default_source` — リモートからの導入に使う既定の `[[source]]` 名
- `tools` — 指示・スキルを同期するツールの一覧
- `default_tool` — `agrx` が使う既定のツール
- `sync_instructions` — `agr sync` で指示ファイルも同期するか
- `canonical_instructions` — 指示の正本（`AGENTS.md` または `CLAUDE.md`）

<a id="troubleshooting"></a>
## 困ったとき

<a id="repository-not-found"></a>
### リポジトリが見つからない

まず、指定先のリポジトリを開けるか確認します。`user/skill` は `user/skills` を先に探します。別のリポジトリにあるなら `user/repo/skill` で指定します。

<a id="skill-not-found"></a>
### スキルが見つからない

リポジトリを開けるなら、既定ブランチで、指定したスキル名と同じ名前のフォルダの直下に `SKILL.md` があるか確認します。次は配置例です。リポジトリ直下の `SKILL.md` は対象外です。

- `resources/skills/{name}/SKILL.md`
- `skills/{name}/SKILL.md`
- `{name}/SKILL.md`

別の同名スキルが入るときは、[同名スキルの選び方](cli.md#handle-format)を確認します。

<a id="skill-already-exists"></a>
### 同じスキルがある

上書きするときは `--overwrite` を指定します。

```bash
agr add user/skill --overwrite
```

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

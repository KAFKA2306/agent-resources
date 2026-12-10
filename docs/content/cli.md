---
title: AGR CLI
---

# AGR CLIでスキルを使う

繰り返し使うスキルは `agr` で導入し、一度だけ使うときは `agrx` で実行します。チームで同じ構成を使う場合は、`agr.toml` に依存関係を書き、`agr sync` で未導入のものを追加します。

<a id="install"></a>
## AGRをインストールする

~~~bash
uv tool install git+https://github.com/KAFKA2306/agent-resources.git
~~~

<a id="common-workflows"></a>
<a id="install-a-skill"></a>
## スキルを導入する

~~~bash
agr add anthropics/skills/frontend-design
~~~

<a id="run-a-skill-once"></a>
## スキルを一度だけ使う

~~~bash
agrx anthropics/skills/pdf
agrx anthropics/skills/pdf -p "Extract tables from report.pdf"
agrx anthropics/skills/pdf -i
~~~

<a id="sync-team-dependencies"></a>
## チームで使うスキルを揃える

`agr.toml` に共有するスキルを指定します。`agr sync` は設定済みのツールに不足分を入れ、導入済みのスキルは上書きしません。更新する場合は [`agr add --overwrite`](reference.md#agr-add) を使います。

~~~toml
dependencies = [
    {handle = "anthropics/skills/frontend-design", type = "skill"},
    {handle = "anthropics/skills/skill-creator", type = "skill"},
]
~~~

~~~bash
agr sync
~~~

<a id="create-a-skill"></a>
## 自分のスキルを作る

~~~bash
agr init my-skill
~~~

<a id="handle-format"></a>
## スキルの場所を指定する

GitHubの所有者・リポジトリ・スキル名、または手元のパスを指定します。同じリポジトリに同名のスキルがあるときは、階層の浅い候補が選ばれます。別の候補を使うなら、手元に取得して `./` から始まるパスで指定します。

~~~bash
agr add user/skill
agr add user/repo/skill
agr add ./path/to/skill
~~~

<a id="quick-reference"></a>
<a id="next"></a>
- 導入済みのスキルは `agr list`、削除は `agr remove <handle>`。
- 設定ファイルは `agr init` で作成。案内に沿って始めるなら `agr onboard`。
- 詳しくは [CLIリファレンス](reference.md) と [スキルの作り方](creating.md)。

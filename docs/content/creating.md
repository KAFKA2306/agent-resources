---
title: スキルの作り方
---

# スキルの作り方

スキルは、エージェントに一つの仕事を任せる手順です。ここではPRレビュー用に、使う場面を `description`、作業と返す内容を本文に書き、手元のツールで試します。[AGRのインストール](cli.md#install)を済ませてから始めます。

<a id="quick-start"></a>

## ひな形を作る

```bash
agr init my-skill
```

`my-skill/SKILL.md` ができます。このリポジトリに収録するときは、フォルダごと `skills/` に移します。

<a id="skillmd-format"></a>

## SKILL.md に書く

| 項目 | 書くこと |
| --- | --- |
| `name`（必須） | ディレクトリ名と同じ。小文字・数字・ハイフンで最大64文字。先頭・末尾や連続するハイフンは不可 |
| `description`（必須） | 何ができて、いつ使うか。最大1024文字 |
| `license` | ライセンス名、または同梱する文書への参照 |
| `compatibility` | 必要なツール、パッケージ、ネットワーク。最大500文字 |
| `metadata` | 著者や版などの補足情報 |

```markdown
---
name: my-skill
description: プルリクエストを見直し、不具合と改善点を指摘する。
---

# コードレビュー

1. 不具合やプロジェクトの規約から外れた箇所を探す。
2. 該当行、問題が起きる条件、修正案を伝える。
```

本文は500行未満を目安に、作業の順序と必要な入出力を示します。詳しい資料は `references/`、コードは `scripts/`、ひな形やデータは `assets/` に置き、使う箇所から参照します。[Agent Skills仕様](https://agentskills.io/specification)・[実例](https://github.com/anthropics/skills)

<a id="test-your-skill"></a>

## 手元で使う

```bash
agr add ./my-skill
```

`skills/` に移した場合は `agr add ./skills/my-skill`。普段のエージェントに「このPRをレビューして」と頼み、指摘に該当行・問題が起きる条件・修正案がそろうか確かめます。

エージェントが読むのは導入時のコピーです。元の `SKILL.md` を直したら、[`agr add --overwrite`](reference.md#agr-add) で入れ直してから試します。

<a id="add-to-agrtoml-team-sync"></a>
<a id="share-with-others"></a>

## 共有する

**チームで揃える：** `agr.toml` に登録し、各自が `agr sync` を実行します。

```toml
dependencies = [
    {path = "./skills/my-skill", type = "skill"},
]
```

**GitHubから導入する：** 公開先に合わせて指定します。

```bash
agr add your-username/my-skill
agr add your-username/my-repo/my-skill
```

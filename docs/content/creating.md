---
title: スキルの作り方
---

# スキルの作り方

スキルは、エージェントに一つの仕事を任せるための手順です。まず `agr init` でひな形を作り、`SKILL.md` に「いつ使うか」と「何をするか」を書きます。

<a id="quick-start"></a>

## ひな形を作る

```bash
agr init my-skill
```

現在のディレクトリに `my-skill/SKILL.md` ができます。このリポジトリに追加するなら、`skills/my-skill/SKILL.md` に置きます。

<a id="skillmd-format"></a>

## SKILL.md に書く

| 項目 | 書くこと |
| --- | --- |
| `name`（必須） | ディレクトリ名と同じ名前。小文字・数字・ハイフンで最大64文字 |
| `description`（必須） | 何ができて、いつ使うか。最大1024文字 |
| `license` | ライセンス名、または同梱する文書への参照 |
| `compatibility` | 必要なツール、パッケージ、ネットワーク |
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

手順は一つの仕事に絞り、入出力が伝わりにくいときは例を添えます。`SKILL.md` は500行未満を目安にし、詳しい資料は `references/`、実行するコードは `scripts/`、ひな形やデータは `assets/` に置き、本文から参照します。形式は [Agent Skills仕様](https://agentskills.io/specification)、実例は [Anthropicの公開スキル](https://github.com/anthropics/skills) を参照してください。

<a id="test-your-skill"></a>

## 手元で使う

```bash
agr add ./skills/my-skill
```

別の場所に作った場合は、そのパスを指定します。設定済みのツールでエージェントを起動し、想定している依頼でスキルを呼び出します。

<a id="add-to-agrtoml-team-sync"></a>
<a id="share-with-others"></a>

## 共有する

チームで同じスキルを使うなら、`agr.toml` に登録し、各自が `agr sync` を実行します。

```toml
dependencies = [
    {path = "./skills/my-skill", type = "skill"},
]
```

GitHubに公開したスキルは、利用者が次のどちらかで導入できます。

```bash
agr add your-username/my-skill
agr add your-username/my-repo/my-skill
```

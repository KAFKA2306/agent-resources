https://agent-resources-one.vercel.app/

# agent-resources — Software Factory Control Tower

[![Skill catalog integrity](https://github.com/KAFKA2306/agent-resources/actions/workflows/skill-catalog.yml/badge.svg)](https://github.com/KAFKA2306/agent-resources/actions/workflows/skill-catalog.yml)
[![Build and Deploy Docs](https://github.com/KAFKA2306/agent-resources/actions/workflows/docs.yml/badge.svg)](https://github.com/KAFKA2306/agent-resources/actions/workflows/docs.yml)
[![Validate Control Tower](https://github.com/KAFKA2306/agent-resources/actions/workflows/dashboard-validate.yml/badge.svg)](https://github.com/KAFKA2306/agent-resources/actions/workflows/dashboard-validate.yml)

Software Factory Control Towerは、KAFKA2306の開発・配布がどこで止まったかを確認する公開画面です。リポジトリやGitHub、配布先の記録を横断し、表示から元の証拠にたどれます。

## 開発・配布の流れ

仕事の発見・担当決め → 実行・確認 → 修復・再確認 → 統合・配布 → 稼働確認 → 対応の完了と学び。配布後に問題があれば、切り戻すか、次の変更で直します。

目標はエージェントを増やすことではなく、日常の運用を人が手で回さなくて済むようにすることです。CIや配布の失敗、モデルや実行環境の停止、統合時の競合は、通知だけで終わらせず修復工程に戻します。

## 画面で分かること

画面はGitHub Pagesが生成した `dashboard.json` と `factory-state.json` を読みます。記録の生成時刻は `generatedAt`、元の版は `sourceRevision` で分かります。現在の状態は、元の証拠で確かめるまで `UNVERIFIED` と扱います。非公開リポジトリ、秘密情報、非公開の作業は表示しません。

[Control Towerの設計](https://agent-resources-one.vercel.app/site/control-tower/)

## 運用を何で測るか

- 人が介入した回数
- 工程全体の成功率と、初回で通った割合
- 完了までの時間（p50・p95）、待ち時間と実行時間
- 自動修復・統合・配布・切り戻しの成功率
- 頻出する失敗と再発の割合

## スキルを使う

`agr` はAIエージェント用のスキルを導入・共有し、`agrx` はスキルを一時実行します。

~~~bash
uv tool install git+https://github.com/KAFKA2306/agent-resources.git
agr add anthropics/skills/frontend-design
agrx anthropics/skills/pdf
agr sync
~~~

[CLIの使い方](https://agent-resources-one.vercel.app/site/cli/)

[Claude Code HOOTL lite runner](tools/claude-lite/README.md) は任意で使えます。隔離した環境で実行を再現し、評価値の停滞を記録し、Gitの切り戻し範囲を決めます。

## 証拠の参照先

実装は各リポジトリ、作業と統合はGitHubのIssue・PR・Actions・Checks・Rulesets、配布と稼働は配布先と本番環境が正本です。ビルドの経緯は成果物と証明書を参照します。このリポジトリは横断して見るための仕組みと、`agr`・`agrx`を管理します。

## Web画面の共通設計

共通の画面設計は [`KAFKA2306/design`](https://github.com/KAFKA2306/design) を使います。ここで決めるのは、工場の状態と証拠の見せ方だけです。

- [Web UI改善Skill](skills/kafka-evidence-ui/SKILL.md)
- [Agent plugin](plugins/kafka-evidence-ui/README.md)
## ファイルの配置

~~~text
dashboard/     Control Tower collectors / control contracts / tests
docs/dashboard/ public Control Tower UI
docs/content/   public documentation
api/            MCP / GitHub event integration APIs
infra/github/   Terraform GitHub control-plane drift contract
skills/         reusable agent skills
plugins/        packaged integrations
agr/            agr
agrx/           agrx
~~~


## 開発

~~~bash
uv run pytest
uv run ruff check .
uv run ty check
npm run test:dashboard
terraform -chdir=infra/github fmt -check -recursive
terraform -chdir=infra/github init -backend=false
terraform -chdir=infra/github plan
~~~

運用と公開のルールは [AGENTS.md](AGENTS.md) にあります。

## ライセンス

[MIT License](LICENSE)


## 構成要素と判断の関係

[構成要素の定義](ontology/project.yaml) は、証拠・判断・操作・結果の関係を共通の [Causal–Evidence Core](https://github.com/KAFKA2306/know/blob/main/ontology/causal-evidence-core.yaml) に対応づけます。この定義だけでは操作の実行や認可は行いません。

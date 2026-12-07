# agent-resources

開発・配布の状況は [Control Tower](https://agent-resources-one.vercel.app/) で調べる。スキルは `agr` で導入し、`agrx` で一度だけ使う。

## どの工程で止まったかを見分ける

**ビルドが通ったことと、公開先に届いたことは別。** Control Towerで工程を選び、Issue・PR・Actions・Checks・Rulesetsや配布先、成果物・証明書で裏を取る。画面に出るのは、GitHub Pagesに保存した公開リポジトリの記録（`dashboard.json`、`factory-state.json`）。`generatedAt` は生成時刻、`sourceRevision` は元の版。`UNVERIFIED` のときは、工程の元記録を開く。

目標は、普段の開発と配布に人の手をかけずに済むことです。[Control Towerの設計](https://agent-resources-one.vercel.app/site/control-tower/)に、止まった仕事を修復に戻す流れと、人の介入・成功率・所要時間（p50・p95）・再発率の見方をまとめています。

[証拠・判断・操作・結果の定義](ontology/project.yaml)は共通の [Causal–Evidence Core](https://github.com/KAFKA2306/know/blob/main/ontology/causal-evidence-core.yaml) に対応します。画面設計は [KAFKA2306/design](https://github.com/KAFKA2306/design) を使います。[Web UI改善Skill](skills/kafka-evidence-ui/SKILL.md)・[Agent plugin](plugins/kafka-evidence-ui/README.md)。

## スキルを導入・実行する

~~~bash
uv tool install git+https://github.com/KAFKA2306/agent-resources.git
agr add anthropics/skills/frontend-design
agrx anthropics/skills/pdf
agr sync
~~~

[CLIの使い方](https://agent-resources-one.vercel.app/site/cli/)・[Claude Code HOOTL lite runner](tools/claude-lite/README.md)（隔離環境での実行再現、評価値の停滞の記録、切り戻し範囲の特定）。

## 開発する

| 変更したいもの | 場所 |
| --- | --- |
| 状態の収集・制御契約・テスト | `dashboard/` |
| 公開画面・公開文書 | `docs/dashboard/`・`docs/content/` |
| MCP・GitHubイベントの連携API | `api/` |
| GitHub設定のTerraform定義 | `infra/github/` |
| スキル・プラグイン | `skills/`・`plugins/` |
| CLI | `agr/`・`agrx/` |

~~~bash
uv run pytest
uv run ruff check .
uv run ty check
npm run test:dashboard
terraform -chdir=infra/github fmt -check -recursive
terraform -chdir=infra/github init -backend=false
terraform -chdir=infra/github plan
~~~

[運用と公開のルール](AGENTS.md)・[MIT License](LICENSE)

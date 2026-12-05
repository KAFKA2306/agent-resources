https://agent-resources-one.vercel.app/

# agent-resources

[Control Tower](https://agent-resources-one.vercel.app/)で開発・配布がどこで止まったかを調べる。エージェントにスキルを導入するなら `agr`、一度だけ使うなら `agrx`。

## 開発・配布が止まった場所を調べる

Control Towerは、担当決めから実装、統合、配布、稼働確認までをたどる公開画面です。各表示からGitHubのIssue・PR・Actions・Checks・Rulesets、配布先、ビルド成果物と証明書を開けます。画面はGitHub Pagesが生成する `dashboard.json` と `factory-state.json` を読み、生成時刻を `generatedAt`、元の版を `sourceRevision` で示します。元の証拠で確かめるまで、状態は `UNVERIFIED` です。表示の対象は公開リポジトリの公開記録です。

目標は、普段の開発と配布に人の手をかけずに済むことです。CI・実行環境・統合・配布で止まった仕事は修復に戻し、配布後の問題は切り戻すか次の変更で直します。人の介入回数、初回と最終の成功率、所要時間（p50・p95）、待ち時間と実行時間、修復・統合・配布・切り戻しの成功率、失敗の種類と再発率で進み具合を見ます。

[Control Towerの設計](https://agent-resources-one.vercel.app/site/control-tower/)では、[証拠・判断・操作・結果の定義](ontology/project.yaml)を共通の [Causal–Evidence Core](https://github.com/KAFKA2306/know/blob/main/ontology/causal-evidence-core.yaml) に対応づけています。共通の画面設計は [KAFKA2306/design](https://github.com/KAFKA2306/design) を使います。[Web UI改善Skill](skills/kafka-evidence-ui/SKILL.md)・[Agent plugin](plugins/kafka-evidence-ui/README.md)。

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

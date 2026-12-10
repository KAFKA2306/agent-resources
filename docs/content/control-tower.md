---
title: Software Factory Control Tower
---

# Software Factory Control Tower

[Control Tower](https://agent-resources-one.vercel.app/)で止まった工程を見つけ、[その工程の記録](#authority-model)を開きます。ビルドの成功と本番で動くことは、別々に確かめます。

<a id="role"></a>
<a id="factory-flow"></a>
## 仕事が止まった工程を見つける

発見・担当決め → 実行 → 結果確認 → 統合 → 配布 → 稼働確認。人の手が必要だった箇所も、この流れの中で見ます。

<a id="authority-model"></a>
## 表示の根拠をたどる

画面は保存時点の状態です。判断に使うときは、表の記録で対象コミットと現在の状態を照合します。

| 知りたいこと | 開く記録 |
|---|---|
| 何を誰が進めているか | 担当リポジトリのIssue・PR |
| 変更が通ったか | 対象のコミットに紐づくActions・Checks |
| 統合されたか | GitHubのマージ状態 |
| 何が作られたか | ワークフローの実行結果、チェックサム、来歴・証明 |
| 配布先で動いているか | 配布先の記録、本番の稼働確認 |

<a id="evidence-states"></a>
## 表示の読み方

| 表示 | 意味 | 次に見るところ |
|---|---|---|
| `SNAPSHOT` | 保存済み | `generatedAt`（生成時刻）と `sourceRevision`（元の版） |
| `STALE` | 保存時刻が鮮度の基準を超えた | [画面用データの更新](#current-public-architecture) |
| `UNVERIFIED` | 保存済みの情報では現状を確認できない | [その工程の記録](#authority-model) |
| `PASS` | 必要な記録が対象コミットで成功を示す | 次の工程 |
| `FAIL` | 工程の記録が失敗を示す | [原因と修復先](#failure-handling) |

<a id="current-public-architecture"></a>
## 画面の数字が古いとき

Vercelの画面はGitHub Pagesの [画面用データ `dashboard.json`](https://kafka2306.github.io/agent-resources/dashboard/dashboard.json) を読みます。まずこのJSONの `generatedAt` を確認します。JSONも古ければ、リポジトリ・Actions・PRを集める [GitHub Pagesの生成・公開ジョブ](https://github.com/KAFKA2306/agent-resources/actions/workflows/docs.yml) を見ます。

他の仕組みから工房の状態を読むときは、[`factory-state.json`](https://kafka2306.github.io/agent-resources/dashboard/factory-state.json) を使います。

<a id="failure-handling"></a>
## 失敗に応じて修復先を決める

ビルド、モデル、提供元・実行環境、マージ競合、成果物・配布・稼働確認のうち、止まった工程の記録で原因を絞ります。

- **原因が分かる：** 既定の復旧手順へ。再試行は上限内で行い、提供元を替えたら記録します。
- **原因が分からない：** 調査・修正へ。実行経路を確かめられない間は `UNVERIFIED` のままにします。
- **配布後に起きた：** 切り戻すか修正し、別の担当が本番の結果を確かめます。

法的判断、契約、初回の外部認証、現実世界での不可逆操作は本人に残し、自律処理の件数や成功率の母数と分けます。

<a id="north-star-metrics"></a>
## 工房の改善を何で測るか

| 見ること | 指標 |
|---|---|
| 人の手がどれだけ減ったか | 介入の件数・割合、対応待ち時間、手動での再実行・統合・配布・再起動・モデルや提供元の切り替え |
| どこまで自動で終わったか | 初回成功率、最終成功率、全工程の完了率、CI・成果物作成・配布・本番稼働確認の各段階を通過した割合 |
| どこで時間がかかったか | 発見から着手、PR作成、統合、配布、本番稼働確認までの各区間。全体の中央値（p50）と95パーセンタイル（p95）を見る |
| 障害から戻れたか | 自動復旧の成功率、再試行回数、再発率、提供元の切り替え・実行環境の復旧・切り戻しや修正の成功率 |

普段の運用で人が介入した箇所を、優先して改善します。

<a id="improvement-evaluation"></a>
## 改善前後を同じ条件で比べる

最小構成と変更後のコミットを特定し、タスク群、入力と評価器の版、環境・権限・予算を揃えます。既存の記録から、上の指標に加えて失敗の内訳、資源・費用、試行回数とばらつきを比べます。状態を保持する仕組みは再起動前後も確認します。繰り返しても別のタスク群でも改善した変更を採ります。運用規則は [AGENTS.md](https://github.com/KAFKA2306/agent-resources/blob/main/AGENTS.md)、比較方法の参考は [ISUCON2026 準備編](https://zenn.dev/luvtechno/articles/isucon2026-preparation) です。

<a id="boundaries"></a>
画面は公開できる情報だけを扱います。実装と作業状態は各リポジトリが管理します。

<a id="source"></a>
[リポジトリ](https://github.com/KAFKA2306/agent-resources)・[Control Tower](https://agent-resources-one.vercel.app/)・[自律工房の設計 Issue #381](https://github.com/KAFKA2306/agent-resources/issues/381)

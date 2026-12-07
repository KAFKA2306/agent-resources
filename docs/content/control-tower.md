---
title: Software Factory Control Tower
---

# Software Factory Control Tower

[Control Tower](https://agent-resources-one.vercel.app/)で、仕事が止まった工程と、復旧に人の手が要ったかを見ます。PRが統合済みでも、使える状態かどうかは配布先の記録で判断します。

<a id="role"></a>
<a id="factory-flow"></a>
## 仕事が止まった工程を見つける

工程は、仕事の発見・担当決め → 実行 → 結果確認 → 統合 → 配布 → 稼働確認です。別の担当が結果を確認し、失敗した工程からやり直します。配布後に問題があれば、切り戻すか修正してから仕事を閉じます。

<a id="authority-model"></a>
## 表示の根拠をたどる

画面は保存時点の状態です。現在の状態を判断するときは、該当する工程の記録を開きます。

| 知りたいこと | 開く記録 |
|---|---|
| 何を誰が進めているか | 担当リポジトリのIssue・PR |
| 変更が通ったか | 対象のコミットに紐づくActions・Checks |
| 統合されたか | GitHubのマージ状態 |
| 何が作られたか | ワークフローの実行結果、チェックサム、来歴・証明 |
| 配布先で動いているか | 配布先の記録、本番の稼働確認 |

<a id="evidence-states"></a>
## 表示の読み方

| 表示 | 意味 |
|---|---|
| `SNAPSHOT` | 保存済み。生成時刻は `generatedAt`、元の版は `sourceRevision` |
| `STALE` | 保存時刻が鮮度の基準を超えた |
| `UNVERIFIED` | 保存済みの情報だけでは現在の状態を確認できない |
| `PASS` | 必要な記録が対象コミットで成功を示す |
| `FAIL` | 必要な記録が失敗を示す |

<a id="north-star-metrics"></a>
## 工房の改善を何で測るか

| 見ること | 指標 |
|---|---|
| 人の手がどれだけ減ったか | 介入の件数・割合、対応待ち時間、手動での再実行・統合・配布・再起動・モデルや提供元の切り替え |
| どこまで自動で終わったか | 初回成功率、最終成功率、全工程の完了率、CI・成果物作成・配布・本番稼働確認の各段階を通過した割合 |
| どこで時間がかかったか | 発見から着手、PR作成、統合、配布、本番稼働確認までの各区間。全体の中央値（p50）と95パーセンタイル（p95）を見る |
| 障害から戻れたか | 自動復旧の成功率、再試行回数、再発率、提供元の切り替え・実行環境の復旧・切り戻しや修正の成功率 |

通常運用で人の手が必要だった箇所を、次の改善対象にします。

<a id="improvement-evaluation"></a>
## 改善前後を同じ条件で比べる

最小構成と変更後を、同じタスク群・入力と評価器の版・環境・権限・予算で比べます。コミットを特定し、上の指標に加えて、失敗の内訳、資源・費用、試行回数とばらつきを既存の記録から読みます。状態の保持が要件なら再起動前後も見ます。一度の最高値ではなく、繰り返しと別のタスク群でも改善したかで採否を決めます。運用規則は [AGENTS.md](https://github.com/KAFKA2306/agent-resources/blob/main/AGENTS.md)、比較方法の参考は [ISUCON2026 準備編](https://zenn.dev/luvtechno/articles/isucon2026-preparation) です。

<a id="failure-handling"></a>
## 失敗に応じて修復先を決める

ビルド失敗、モデル非対応、提供元や実行環境の停止、マージ競合、成果物・配布・稼働確認の失敗は、原因で分類します。既知の原因には既定の処理を使い、それ以外は原因の調査と修正へ回します。修復した担当とは別に結果を確認し、再試行は上限を設け、提供元を切り替えた場合は区別して記録します。実行できる経路がない未知の障害は、自動修復できたとは数えず、元の記録で未確認として扱います。

法的判断、契約、初回の外部認証、現実世界での不可逆操作は本人に残し、自律処理の件数や成功率の母数と分けます。

<a id="current-public-architecture"></a>
## 画面は保存済みデータを表示する

GitHubのリポジトリ・Actions・PRから `dashboard.json` と `factory-state.json` を生成し、GitHub PagesとVercelで同じスナップショットを表示します。別の仕組みから状態を読む入口は `factory-state.json`。現在の `PASS` や `LIVE` を判断するときは、[工程ごとの記録](#authority-model)を開きます。

<a id="boundaries"></a>
画面は公開できる情報だけを扱います。実装と作業状態は各リポジトリが管理します。

<a id="source"></a>
[リポジトリ](https://github.com/KAFKA2306/agent-resources)・[Control Tower](https://agent-resources-one.vercel.app/)・[自律工房の設計 Issue #381](https://github.com/KAFKA2306/agent-resources/issues/381)

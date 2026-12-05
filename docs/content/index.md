---
title: Home
---

# Software Factory Control Tower

[Control Towerを開く](https://agent-resources-one.vercel.app/)と、KAFKA2306の開発・配布がどこで止まっているかを確認できます。表示を起点に、GitHubのIssue・PR・Actionsや配布先の記録までたどれます。

<a id="何を変えるのか"></a>
## 工房の目的

仕事の発見から実装、統合、配布、稼働確認までをつなぎ、途中の失敗は上限付きで修復に戻します。配布後の問題は切り戻すか次の変更で直します。目標は、普段の運用に人の手が要らなくなることです。

<a id="2つの公開面"></a>
<a id="原則"></a>
## 状態と根拠を調べる

[Control Towerの設計](control-tower.md)では、どの状態を表示し、どの記録から確かめられるかを説明します。根拠が欠けた工程は未確認と表示し、公開画面は公開できる記録を扱います。

<a id="agr-cli-skills"></a>
<a id="次に読む"></a>
## スキルを使う・作る

- [AGR CLI](cli.md)：`agr` でスキルを導入・共有し、`agrx` で一度だけ実行する。
- [スキルの作り方](creating.md)：自作のスキルを用意する。
- [CLIのコマンド一覧](reference.md)：引数や操作を調べる。

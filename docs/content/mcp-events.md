# GitHubの公開イベントをChatGPTのタスクへ渡す

[MCPエンドポイント](https://agent-resources-one.vercel.app/mcp)は、`KAFKA2306/agent-resources` の公開イベントでChatGPT Work／Dotsのタスクを起動します。MCP Eventsの版は `2026-07-28`。非公開データの取得とGitHubへの書き込みは対象外です。

## 購読を有効にする

1. Vercelの `agent-resources` プロジェクトに非公開のBlobストアを接続します。OIDC接続なら長期の `BLOB_READ_WRITE_TOKEN` は不要です。
2. ChatGPTの開発者モードでMCPエンドポイントを個人用プラグインに追加し、イベントを再スキャンします。
3. [稼働状態](https://agent-resources-one.vercel.app/api/mcp-events-health)の `storageConfigured` が `true` になったら、`events/subscribe` を利用できます。

GitHub Actionsは初期設定中のHTTP 404や保存先停止中の503を未稼働として扱います。

## どの変更でタスクが起動するか

GitHub Actionsが短命のOIDCトークンで `/api/github-events` に通知します。購読条件に一致したイベントだけが、署名付きHTTPS通知でタスクに届きます。

| 変更 | イベント |
| --- | --- |
| Issueの作成・クローズ・再開 | `github.issue.opened`、`github.issue.closed`、`github.issue.reopened` |
| Issueコメントの作成 | `github.issue_comment.created` |
| PRの作成・更新・クローズ・再開 | `github.pull_request.opened`、`github.pull_request.updated`、`github.pull_request.closed`、`github.pull_request.reopened` |
| PRレビューの提出 | `github.pull_request_review.submitted` |
| ワークフローの完了 | `github.workflow_run.completed` |

## 受信・配信・購読の条件

| 確認する場所 | 条件 |
| --- | --- |
| GitHubからの受信 | 指定リポジトリのGitHub Actions OIDCトークンだけを受け付ける。対象サービス（`audience`）は `agent-resources-mcp-events` |
| タスクへの配信 | HTTPSの443番ポートのみ。接続前にDNSを確認し、非公開・ローカル・予約済みアドレスや公開アドレスとの混在を拒否する。リダイレクトは追わない |
| 通知の内容 | Standard WebhooksのHMACで署名し、256 KiBまで。Issue・PR・レビュー・コメントの本文は命令ではなくデータとして渡す |
| 購読の保存 | 非公開のVercel Blobを使い、停止中は新規購読を拒否する。同じ購読IDは既存の購読を更新する。署名鍵の更新時だけ短時間、旧鍵も使える |

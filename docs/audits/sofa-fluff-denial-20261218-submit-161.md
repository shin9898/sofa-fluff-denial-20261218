# Sofa Fluff Denial 提出 — チケット 161 レポート（154 の再提出）

- slug: `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`
- 実施: 2026-12-18 14:34〜14:40 JST（05:34〜05:40 UTC）、worktree `~/claude-queue/worktrees/161`
- 作業ファイル: `~/claude-queue/artifacts/sofa-fluff-denial-161/`（mode 700。リポジトリ外）

## 結論

**bundle の dry-run（引数の検証）で止めた。kit check と submit は実行していない。提出 ID はない。**

指示書は `--prompt-origin other` を指定し、`--prompt-via` を付けないよう求めている。しかし kit の CLI は、`other` には `--prompt-via` を必須としていて、付けないと引数エラー（rc=1）で終わる。指示書の禁止事項（別経路での回避）に従い、`--prompt-via` を自分で足すことはしなかった。

| 段階 | 結果 |
|---|---|
| 1. 資格情報の存在確認 | OK（存在と mode のみ。中身は開いていない） |
| 2. 提出対象コミット | OK: `44fc1e2fd64e216f4a6954c06d86ec051d916017`（origin に存在） |
| 3. requirements / kit 照合 | OK: 受付中、entry_fee null、bundle_sha256 一致 |
| 4. bundle（dry-run） | **停止**: `--prompt-origin other` に `--prompt-via` が必要（引数エラー） |
| 5. kit check | 未実施（bundle が作れないため） |
| 6. submit | 未実施（0 回）。この版への提出枠は未使用のまま |

## 1. 資格情報と gh

`ls -la` で存在と mode だけ確認した。

| ファイル | mode | bytes |
|---|---|---|
| `~/claude-queue/.makefun/credentials` | 600 | 458 |
| `~/claude-queue/.makefun/keypair.json` | 600 | 225 |
| `~/claude-queue/assets/makefun/prompt-free0.txt` | 644 | 128 |
| `~/claude-queue/assets/makefun/redact.txt` | 644 | 54 |

`/usr/local/bin/gh auth status` → `Logged in to github.com account shin9898 (keyring)`、Active account: true。

## 2. 提出対象コミット

- ブランチ: `maint/sofa-fluff-denial-20261218-build-153`
- `git ls-remote origin refs/heads/maint/sofa-fluff-denial-20261218-build-153` → `44fc1e2fd64e216f4a6954c06d86ec051d916017`
- ローカルの `origin/maint/sofa-fluff-denial-20261218-build-153` も同じ SHA（154 で記録した SHA と同じ）

## 3. requirements と kit（05:34Z に再取得）

- `GET https://make.fun/api/competitions/<slug>/requirements` → HTTP 200
  - `competition.status` = `open`、`escrow.status` = `open`
  - `entry_fee` = `null`（参加費 $0）
  - `deadlines.entries_close` = `2026-12-19T00:01:00.000Z`（09:01 JST）。確認時点で締切前
  - `quota.max_per_day` = 5
- `GET https://make.fun/c/<slug>/kit` → HTTP 200、application/gzip、9,014,293 bytes、sha256 `b4f93882d0570e7bd578dcd9c274702862424789a063670c7e9dbea166755a28`（154 と同じ tarball）
- `cli/makefun.mjs` sha256 `fafba713b42dc5272c7e0d0428c5702c432d1360e2d2cfb56183100f8ec84473`、node v22.18.0

| 出所 | bundle_sha256 |
|---|---|
| kit 側（`kit.json` の `bundle_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |
| サイト側（`/api/competitions/<slug>/kit` の `bundle_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |
| サイト側（requirements の `escrow.hashes.rules_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |

**一致**。

## 4. bundle（dry-run）

構築セッション（worktree 153 は削除済みで discovery では見つからない。154 §4 と同じ）を `--session` で指定した。

```
node cli/makefun.mjs bundle --repo /Users/apple/claude-queue/worktrees/161 \
  --session ~/.claude/projects/-Users-apple-claude-queue-worktrees-153/03ddfbb0-5795-43e2-9525-8160bb06c340.jsonl \
  --session ~/.claude/projects/-Users-apple-claude-queue-worktrees-153/116d6385-b2b1-4980-91e7-791ec5789132.jsonl \
  --prompt-file ~/claude-queue/assets/makefun/prompt-free0.txt --prompt-origin other \
  --redact-file ~/claude-queue/assets/makefun/redact.txt \
  --out ~/claude-queue/artifacts/sofa-fluff-denial-161/bundle.tar.gz --dry-run
```

結果: rc=1。出力（原文。node の SQLite ExperimentalWarning 2 行を除く）:

> makefun bundle: --prompt-origin other names what started the run with --prompt-via "<what started it>"

引数の検証で終わっているため、discovery・instruction files の収集・redact の段には入っていない。

CLI の help（`bundle --help`、原文抜粋）も、`typed` 以外では via が要ると書いている:

> say how they reached you with --prompt-origin typed|scheduled|handed-off|other and, unless they were typed, say in one line what started the run with --prompt-via "<what started it>".

154 で kit が出した fix 文も、`other` に切り替える場合は via を付けるよう求めていた:

> pass it with --prompt-file, --prompt-origin other and a --prompt-via line saying where it came from

## 5〜6. kit check と submit

未実施。bundle が無いため check に渡すものが無い。submit は 0 回で、この版への提出枠は未使用のまま。

## koki が判断・対応すること（締切 2026-12-19 09:01 JST）

1. **`--prompt-via` に書く一行を決める。** プロンプト「gameシリーズに限らず…」がどこから来たか（例: どのアプリで書いたか、どう渡したか）を、事実に沿って koki が書く。実装役が推測で書くと、提出物の出所の記述を作ることになるため書かなかった
2. 上の一行を入れた提出チケットを再投入する（`--prompt-origin other --prompt-via "<一行>"`、`--parent-session` なし）。bundle → check → submit は 10 分の署名有効期間内に続けて流す
3. help には「If the session you run in was started by another agent session, ... its parent chats go up too」ともある。via を付けても、kit が構築セッションの親チャット（キューのウォッチャー経由の起動）を求めて、154 と同じ `missing: the parent chats` を出す可能性は残る。今回は引数エラーでその段に届いておらず、確かめられていない
4. 153 の DEBT の `repo_about`（GitHub About の homepage と topic `makefun`）は未確認のまま

## 矛盾・気づき

- **指示書の前提「originのother/typed系ではCLIがvia併用を拒否する」は、この kit（`makefun.mjs` sha256 `fafba713…`）では逆だった。** 拒否されるのは via が無いほうで、`other` には via が必須。`typed` で via を付けると拒否される前例を、`other` にも当てはめたものと見られる
- 154 のレポートで引用した fix 文が、すでに「`--prompt-origin other` and a `--prompt-via` line」と書いていた。指示書の手順 5 はこれと合わない

## 資格情報の扱い

credentials と keypair.json は `ls -la` で存在と mode を見ただけ。読み取り・出力・コピーはしていない。本レポートに資格情報の値や redact 対象語は含まない。

# Sofa Fluff Denial 提出 — チケット 164 レポート（161 の再々提出）

- slug: `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`
- 実施: 2026-12-18 16:16〜16:19 JST（07:16〜07:19 UTC）、worktree `~/claude-queue/worktrees/164`
- 作業ファイル: `~/claude-queue/artifacts/sofa-fluff-denial-164/`（mode 700。リポジトリ外）

## 結論

**submit の段で止めた。kit が保存している make.fun の API キーの期限が切れていた（2026-12-17T06:03:46Z 失効）。提出 ID はない。**

bundle（`--prompt-origin other` ＋ `--prompt-via`）は今回初めて作成でき、kit check はローカルで実行する項目がすべて pass した（15 pass / 0 fail / 5 skip）。submit はキーの期限を確かめる段階で rc=2 となり、1 秒で終わった。CLI は再 register か login を求めている。どちらも範囲外（対話的 login・資格情報の変更）で、別経路での回避にも当たるため実行していない。

| 段階 | 結果 |
|---|---|
| 1. 資格情報の存在確認 | OK（存在と mode のみ。中身は開いていない） |
| 2. 提出対象コミット | OK: `44fc1e2fd64e216f4a6954c06d86ec051d916017`（origin と GitHub に存在） |
| 3. requirements / kit 照合 | OK: 受付中、entry_fee null、bundle_sha256 一致 |
| 4. bundle | OK: dry-run で `missing` なし → 本番の bundle を作成 |
| 5. kit check | OK: 15 pass / 0 fail / 5 skip（submit 時に確かめる項目が 5 つ） |
| 6. submit | **停止**: API キーの期限切れ（rc=2）。submission id なし |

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
- `git ls-remote origin refs/heads/maint/sofa-fluff-denial-20261218-build-153` → `44fc1e2fd64e216f4a6954c06d86ec051d916017`（154・161 と同じ SHA）
- ローカルの `origin/maint/...-build-153` も同じ SHA
- GitHub 側: `gh api repos/shin9898/sofa-fluff-denial-20261218/commits/44fc1e2…` → 同じ SHA。リポジトリは PUBLIC、作成 2026-12-18T02:12:23Z（競技開始 2026-12-16T00:01Z より後）、owner `shin9898`

## 3. requirements と kit（07:16Z に再取得）

- `GET https://make.fun/api/competitions/<slug>/requirements` → HTTP 200
  - `competition.status` = `open`、`escrow.status` = `open`
  - `entry_fee` = `null`（参加費 $0）
  - `deadlines.entries_close` = `2026-12-19T00:01:00.000Z`（09:01 JST）。確認時点で締切前
  - `quota.max_per_day` = 5
- `GET https://make.fun/c/<slug>/kit` → HTTP 200、application/gzip、9,014,293 bytes、sha256 `b4f93882d0570e7bd578dcd9c274702862424789a063670c7e9dbea166755a28`（154・161 と同じ tarball）
- `cli/makefun.mjs` sha256 `fafba713b42dc5272c7e0d0428c5702c432d1360e2d2cfb56183100f8ec84473`、node v22.18.0

| 出所 | bundle_sha256 |
|---|---|
| kit 側（`kit.json` の `bundle_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |
| サイト側（`/api/competitions/<slug>/kit` の `bundle_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |
| サイト側（requirements の `escrow.hashes.rules_sha256`） | `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1` |

**一致**。

## 4. bundle

構築セッションは discovery で見つからない（worktree 153 は削除済み。154・161 と同じ）ため、`--session` で 2 本を指定した。`--parent-session` は付けていない。

```
node cli/makefun.mjs bundle --repo /Users/apple/claude-queue/worktrees/164 \
  --session ~/.claude/projects/-Users-apple-claude-queue-worktrees-153/03ddfbb0-5795-43e2-9525-8160bb06c340.jsonl \
  --session ~/.claude/projects/-Users-apple-claude-queue-worktrees-153/116d6385-b2b1-4980-91e7-791ec5789132.jsonl \
  --prompt-file ~/claude-queue/assets/makefun/prompt-free0.txt --prompt-origin other \
  --prompt-via "the person's instruction in the Muse chat on 2026-12-18 to enter every free-entry make.fun bounty, relayed through the folder queue by the Muse orchestrator session" \
  --redact-file ~/claude-queue/assets/makefun/redact.txt \
  --out ~/claude-queue/artifacts/sofa-fluff-denial-164/bundle.tar.gz   # 1 回目は --dry-run
```

### dry-run（rc=0、`dry run: nothing written`）

- sessions 3 本: `--session` の 2 本（構築 28 turns、レビュー 5 turns）と、discovery で見つかった本セッション（`9800e63c`）
- instruction files: collected（55 files）、system prompt: in-session、MCP servers: none used
- run record の prompt（原文）: `prompt (other, via the person's instruction in the Muse chat on 2026-12-18 to enter every free-entry make.fun bounty, relayed through the folder queue by the Muse orchestrator session, from …/prompt-free0.txt)`
- **`missing` 行は出なかった**（154 で出た `missing: the parent chats` は今回は無い）
- context session 7 本: いずれも `~/tools/workbench` などの `begun-before`。競技開始より前に始まったため evidence から外された（154 と同じ warning）
- 自動除去: email 11、home path 1,411、username 720、credential 34
- `--redact-file` の 5 語はいずれも「matched nothing」（定型の note）
- Warp のローカル会話は 20 秒で検索が終わらず除外（このビルドは Warp を使っていない）

### 本番（07:17:37Z 開始、rc=0）

> wrote /Users/apple/claude-queue/artifacts/sofa-fluff-denial-164/bundle.tar.gz (13977996 bytes, sha256 5869c16fe7fcb9ca4eee0e88f41ed74adf586902ee7efba1f5c6872c131616f4)

## 5. kit check（07:18:20Z、rc=0）

```
node cli/makefun.mjs check --kit <kit> --repo /Users/apple/claude-queue/worktrees/164 \
  --commit 44fc1e2fd64e216f4a6954c06d86ec051d916017 --transcripts <bundle.tar.gz>
```

| 結果 | 項目 | 要旨 |
|---|---|---|
| pass | competition_open | 開始と締切の間 |
| pass | snapshot | 5 files、101,130 bytes。上限内 |
| pass | license_osi | MIT |
| pass | entrypoint | `main.py`（python3.13） |
| skip | strategy_note | この競技は求めていない |
| pass | repo_readme | make.fun バッジ 3 つとリンクあり |
| skip | committed_secret | `--dotenv` なし |
| pass | transcripts_present | 3 sessions（claude-code） |
| pass | transcripts_recorded | 3 sessions |
| pass | thinking_wellformed | 109 messages。結果の無い tool call 1 件（実行中の本セッション） |
| pass | thinking_in_window | 140 timestamps がすべて期間内 |
| skip | thinking_committed | 未署名のため。submit の署名で確かめる |
| pass | thinking_reproduces | 467 行中 455 行（97.4%）が authored。下限 30% |
| skip | thinking_on_task | harness が task terms を持たない |
| pass | thinking_turns | 14 turns（下限 5） |
| pass | thinking_priced | 48 usage records |
| pass | thinking_revised | `main.py` は 2 メッセージで書かれた（下限 2） |
| skip | thinking_fresh | beacon root なし |
| pass | transcripts_run_record | other の prompt、instruction files collected (55)、MCP なし |
| pass | thinking_own_work | 467 行中 455 行が agent 自身の記述 |
| at submission | repo_public / repo_owner / repo_created_after_open / commit_in_repo / duplicate_snapshot | サイトが submit 時に確かめる。gh で見た範囲では、public・owner `shin9898`・作成が開始後・コミットが GitHub にある、の 4 つは満たしている（§2） |

最終行（原文）:

> 15 passed, 0 failed, 5 skipped, 5 checked at submission
> ok: every check run here passes; the rest are the site's at submission

note: gitleaks は未インストール（組み込みルールだけで redact された）。

## 6. submit（1 回、07:18:37Z、rc=2）

```
HOME=/Users/apple/claude-queue node cli/makefun.mjs submit \
  --competition u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1 \
  --repo-url https://github.com/shin9898/sofa-fluff-denial-20261218 \
  --commit 44fc1e2fd64e216f4a6954c06d86ec051d916017 \
  --bundle <bundle.tar.gz> --kit <kit>
```

`HOME` の上書きは 154 に記録された前例（submit だけ `HOME=/Users/apple/claude-queue`）に従った。

エラー原文（node の ExperimentalWarning を除く全文）:

> makefun submit: the API key stored for https://make.fun (wallet 6RtmsjKh9DBk7KTeT21gc5xiVPXetKQwBZCAoEYoNnzc) expired at 2026-12-17T06:03:46.818Z: run register --keypair <file> again, or login if it came from a person's account
> (makefun submit --help for usage)

- submission id: **なし**
- ステータス: 未提出。CLI は保存済みキーの期限を見た時点で終わっている（開始 07:18:37Z、終了 07:18:38Z）。bundle のアップロードや署名の段には進んでいないと見られる
- 再試行はしていない。`register` / `login` も実行していない

## koki が判断・対応すること（締切 2026-12-19 09:01 JST）

1. **make.fun の API キーを更新する。** CLI の指示は「`register --keypair <file>` をやり直すか、人のアカウント由来なら `login`」。キーは 2026-12-17 15:03 JST に失効済み。更新は資格情報の書き換えになるため、koki 本人が行うか、行ってよいと決める
2. 更新後に提出チケットを再投入する。bundle・check の結果は今回と同じ手順で再現できる（同じ引数で `missing` なし・0 fail）。bundle → check → submit は続けて流す
3. 154 で挙がった 153 の DEBT `repo_about`（GitHub About の homepage と topic `makefun`）は今回も未確認

## 矛盾・気づき

- **前提条件の点検に make.fun の API キーの有効期限が含まれていない。** 154・161 は bundle の段で止まったため、キー切れは今回初めて表に出た。失効は 2026-12-17 06:03Z で、154（12-18 04:11Z）の時点ですでに切れていた
- 161 の懸念（via を付けても `missing: the parent chats` が出るかもしれない）は、今回の kit では出なかった。`other` ＋ via では親チャットを求めない
- submit の help は `--keypair` を省くと login/register で保存した signer を使うと書いている。今回はキー期限で先に止まったため、署名経路は確かめられていない

## 資格情報の扱い

credentials と keypair.json は `ls -la` で存在と mode を見ただけ。読み取り・出力・コピーはしていない。エラー原文に出たウォレットアドレスは公開鍵（公開情報）で、秘密の値ではない。本レポートに API キーや鍵の値、redact 対象語は含まない。

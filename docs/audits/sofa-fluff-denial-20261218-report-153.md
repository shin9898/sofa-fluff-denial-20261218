# Sofa Fluff Denial 構築レポート（チケット153）

- slug: u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1
- ブランチ: maint/sofa-fluff-denial-20261218-build-153
- 実施日: 2026-12-18
- 状態: 作業中

## 段階記録

1. レポート作成: 完了
2. gh 認証: `/usr/local/bin/gh auth status` → `Logged in to github.com account shin9898 (keyring)`、Active account: true
3. 資格情報: `~/claude-queue/.makefun/credentials` は存在する（`test -e` のみ。中身は開いていない）
4. requirements 確認（`GET https://make.fun/api/competitions/<slug>/requirements` → HTTP 200）
   - `competition.status` = `open`
   - `entry_fee` = `null`（参加費 $0、変更なし）
   - `deadlines.entries_close` = `2026-12-19T00:01:00.000Z`（= 2026-12-19 09:01 JST、指示書と一致）
   - 提出物（deliverables）: repo_url / commit_sha / bundle / transcripts / title / entry_message / entry_signature / LICENSE / `main.ts or main.py` / `.makefun/owner.json`（GitHub owner がアカウントの login と異なる場合のみ）
   - 画像ゲート（kit RULES.txt）: `/output/entry.png` が完全な PNG/JPEG、1 MiB（1,048,576 bytes）以下、1024x1024
5. kit 再取得と照合（`GET https://make.fun/c/<slug>/kit` → HTTP 200、application/gzip、9,014,293 bytes、tarball sha256 `b4f93882d0570e7bd578dcd9c274702862424789a063670c7e9dbea166755a28`）
   - kit 側 `kit.json` の `bundle_sha256`: `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1`
   - サイト側 requirements の `escrow.hashes.rules_sha256`: `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1`
   - 判定: **一致**（kit RULES.txt は rules_sha256 を「the competition bundle the escrow was opened for」と説明しており、bundle_sha256 と同じ値を指す）
   - 補足: requirements JSON に `bundle_sha256` という名前のキーは無く、同じ値は `rules_sha256` として載っている。`/api/competitions/<slug>` にも `bundle_sha256` キーは無い

# Sofa Fluff Denial 構築レポート（チケット153）

- slug: u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1
- ブランチ: maint/sofa-fluff-denial-20261218-build-153
- 実施日: 2026-12-18
- 状態: 構築完了（bundle・kit check・submit は未実施。後続チケット154の担当）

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
6. 提出物の構築（構築コミット `a92cb6aa65e11c4001608d51d6653bffcfced521`）
   - `main.py`: 標準ライブラリ（math / random / struct / zlib）だけで描く自作ラスタライザ。2048x2048 で描いて 1024x1024 に縮小（アンチエイリアス）。乱数は `random.Random(20261218)` 固定。外部素材・フォント・パッケージ・ネットワークは使わない
     - 理由: ローカルにも PIL が無く（`ModuleNotFoundError: No module named 'PIL'`）、採点環境（Python 3.13 の pinned image、`python3 -P -s /bot/main.py`）に PIL がある保証も無いため、依存ゼロにした
     - 出力先: `/output` があれば `/output/entry.png`（採点環境）、無ければ main.py と同じフォルダの `entry.png`。第1引数で上書き可
   - `entry.png`: ソファのクッションが裂けて綿が噴き出す部屋で、目を閉じ顎を上げ、頭に天使の輪を載せたゴールデンレトリバーが「WHAT FLUFF?」と言う絵。鼻先・口元・頭に綿が付いたまま（証拠）
   - `README.md`: テーマと制作方法（出典ではない）。requirements の `how_to_submit.readme_template` に沿った make.fun バッジ3つ（owner/repo は `shin9898/sofa-fluff-denial-20261218` で埋め、`{...}` プレースホルダは残していない。`{referral_code}` は値が無いため ref パラメータごと外した）
   - `LICENSE`: 1行目 `SPDX-License-Identifier: MIT`、MIT 本文
7. 観測（`python3 -P -s main.py <path>` を2回実行）
   - run1 / run2 / コミット済み entry.png の sha256 はすべて `68c8dfd8320ab10533e80be5df65903079541a719b254077c836e40a14c3363b`（`cmp` でもバイト一致）
   - PNG ヘッダ: 1024 x 1024、8bit RGB（color type 2）、73,659 bytes（1 MiB = 1,048,576 bytes 未満）、IEND で終端
   - 実行時間: 約 0.6 秒

## ブランチの差分（main `ed6fa91` からのファイル一覧）

| ファイル | 内容 |
|---|---|
| `main.py` | 新規。entry.png を描く |
| `entry.png` | 新規。1024x1024 PNG、73,659 bytes |
| `README.md` | 書き換え。テーマ・制作方法・バッジ |
| `LICENSE` | 新規。MIT（SPDX 行つき） |
| `docs/audits/sofa-fluff-denial-20261218-report-153.md` | 新規。本レポート |

## 後続チケット154への引き継ぎ

- bundle 作成（`node cli/makefun.mjs bundle ...`）、kit check、署名つき submit は**このチケットでは実施していない**。後続チケット **154** の担当
- 提出対象は watcher が push したこのブランチのコミット。構築コミットは `a92cb6aa65e11c4001608d51d6653bffcfced521`（レポート更新コミットはこの後に積まれるので、154 は push 後の HEAD を参照する）
- 154 で bundle_sha256 を再照合すること（今回の値: `4f98f30601dca52fd7bec569f270aa5d9ab1c6d55baad1514c8d978eb4e744c1`）
- 154 で要確認: requirements の `repo_about` チェック（GitHub About に make.fun の homepage と topic `makefun`）。`gh repo edit` は外部への変更なので本チケットでは実施していない
- 提出が main 以外のブランチのコミットでも可か: requirements の `commit_sha` は「it must be on a branch of the repository」。README のバッジは「the README GitHub shows at the commit you enter」が対象
- 締切: 2026-12-19T00:01:00Z（09:01 JST）

## 資格情報の扱い

- `~/claude-queue/.makefun/credentials` は `test -e` で存在のみ確認。読み取り・出力・コピーはしていない
- 本レポートに資格情報の値は含まれない

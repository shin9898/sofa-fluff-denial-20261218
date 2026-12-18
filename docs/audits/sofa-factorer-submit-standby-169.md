# sofa・factorer submit 待機 — チケット 169 レポート

- 実施: 2026-12-18 21:49〜21:55 JST（12:49〜12:55 UTC）、worktree `~/claude-queue/worktrees/169`
- 対象:
  - sofa: `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1`（締切 2026-12-19 09:01 JST）
  - factorer: `u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb`（締切 2026-12-19 10:00 JST）

## 結論

**キーは失効のまま。submit は 0 回（sofa 0 回・factorer 0 回）。本人のキー更新待ち。**

認証つきの読み取り（`makefun status --competition <sofa slug>`）が、164・165 と同じ失効エラーで rc=2 になった。受け入れ基準 2 に従い、submit は実行していない。提出枠は 2 件とも未使用のまま。

| 段階 | 結果 |
|---|---|
| 1. レポートの初期コミット | OK（`16229ab`） |
| 2. 資格情報の存在確認 | OK（存在と mode のみ。中身は開いていない） |
| 3. キーの有効性判定 | **失効**（rc=2、失効エラー） |
| 4. submit | **実行せず**（0 回）。停止理由: キー失効。本人のキー更新待ち |
| 5. 待機の前提一覧 | 2 件分を下に記録 |

## 1. 資格情報と gh

`ls -la` で存在・mode・更新時刻だけを確かめた。

| ファイル | mode | bytes | 更新時刻 |
|---|---|---|---|
| `~/claude-queue/.makefun/credentials` | 600 | 458 | Nov 29 21:31 |
| `~/claude-queue/.makefun/keypair.json` | 600 | 225 | Dec 4 15:53 |

credentials のサイズと更新時刻は 164 の記録（458 bytes）から変わっていない。キー更新が行われていないことと一致する。

参考: 実 HOME 側の `~/.makefun/` には `compress.json` と `trials/` だけがあり、`credentials` は無い。

`/usr/local/bin/gh auth status` → `Logged in to github.com account shin9898 (keyring)`、Active account: true。

## 2. キーの有効性判定

- 判定方法: kit CLI の読み取り専用コマンド `status --competition <slug>`（自分の提出一覧の取得）。書き込みも署名もしない。164 の submit と同じく `HOME=/Users/apple/claude-queue` を付けて、`~/claude-queue/.makefun/credentials` を読ませた
- CLI: `~/claude-queue/artifacts/crack-128-factorer-165/kit/<kit>/cli/makefun.mjs`（165 で使った kit）
- 実行: 2026-12-18T12:50:11Z に 1 回。rc=2、1 秒以内に終了
- 出力（node の ExperimentalWarning を除く全文。キーの値は含まれていない）:

> makefun status: the API key stored for https://make.fun (wallet 6RtmsjKh9DBk7KTeT21gc5xiVPXetKQwBZCAoEYoNnzc) expired at 2026-12-17T06:03:46.818Z: run register --keypair <file> again, or login if it came from a person's account
> (makefun status --help for usage)

- 判定: **失効**。根拠は、CLI が保存済みキーの期限（2026-12-17T06:03:46.818Z）を理由に、リクエストを出す前に止めたこと。164・165 の submit で出たエラーと同じ文面
- 再試行はしていない。`register` と `login` も実行していない

## 3. submit

**実行回数: 0 回**（sofa 0・factorer 0）。

停止理由: キーが失効している。失効のまま submit しても 164・165 と同じ rc=2 で終わり、得るものがない。**本人のキー更新を待つ。**

## 4. 待機 submit の前提一覧（キー更新後にすぐ投入するためのもの）

### sofa

| 項目 | 値 |
|---|---|
| slug | `u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1` |
| 締切 | 2026-12-19T00:01:00Z（09:01 JST） |
| entry_fee | null（$0） |
| 構築ブランチ | `maint/sofa-fluff-denial-20261218-build-153` |
| 先端 SHA | `44fc1e2fd64e216f4a6954c06d86ec051d916017`（`git ls-remote` で origin 上の値を再確認） |
| repo-url | `https://github.com/shin9898/sofa-fluff-denial-20261218` |
| bundle | `~/claude-queue/artifacts/sofa-fluff-denial-164/bundle.tar.gz`、13,977,996 bytes、sha256 `5869c16fe7fcb9ca4eee0e88f41ed74adf586902ee7efba1f5c6872c131616f4`（今回再計算し、164 の記録と一致）。`--prompt-origin other` ＋ `--prompt-via` で作成 |
| kit check | 15 passed / 0 failed / 5 skipped / 5 checked at submission（164、07:18:20Z） |
| kit | `~/claude-queue/artifacts/sofa-fluff-denial-164/kit/`（kit tarball sha256 `b4f93882…5a28`） |

### factorer

| 項目 | 値 |
|---|---|
| slug | `u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb` |
| 締切 | 2026-12-19T01:00:00Z（10:00 JST） |
| entry_fee | null（$0） |
| 構築ブランチ | `maint/crack-128-factorer-build-156` |
| 先端 SHA | `1ab88ebdd9cf2f79db9d7336e7e5cd89505b4127`（`git ls-remote` で origin 上の値を再確認） |
| repo-url | `https://github.com/shin9898/crack-128-factorer` |
| bundle | `~/claude-queue/artifacts/crack-128-factorer-165/bundle.tar.gz`、sha256 `77442b6e82ef53733fb8e640fc7bb913a70ea1be82e159368964e16953f29397`（今回再計算し、165 の記録と一致） |
| kit check | 17 passed / 0 failed / 5 skipped / 5 checked at submission（`check.log`、165 の 07:28:36Z） |
| kit | `~/claude-queue/artifacts/crack-128-factorer-165/kit/` |

`--prompt-via` の文面（164・165 と同じ）:

> the person's instruction in the Muse chat on 2026-12-18 to enter every free-entry make.fun bounty, relayed through the folder queue by the Muse orchestrator session

## 5. キー更新後に残る手順（submit 専用チケット用）

1. **本人**が make.fun の API キーを更新する（CLI の案内は `register --keypair <file>` をやり直すか、人のアカウント由来なら `login`）。資格情報の書き換えで、対話的な操作を含むため実装役の範囲外
2. 統括が submit 専用チケットを投入する。チケットの最初の段で、本レポート §2 と同じ `status --competition <slug>` を流し、キーが有効であることを確かめる
3. bundle の鮮度を見る。既存の bundle は 164・165 の各セッションで作ったもので、そのセッションの transcript を含む。164・165 の手順どおり、submit するセッションで kit check を流し直し、0 fail を確かめる。fail が出たら正典 R11 のレシピ（164 §4 と同じ引数）で作り直し、kit check で 0 fail を確認する
4. sofa → factorer の順に各 1 回だけ submit する（164 §6 の形。`HOME=/Users/apple/claude-queue`、`--repo-url`・`--commit`・`--bundle`・`--kit`）。403 や失効エラーが出たら、そこで止めて残りも出さない
5. 締切: sofa 2026-12-19 09:01 JST、factorer 2026-12-19 10:00 JST

## 矛盾・気づき

- 本人は 2026-12-18 21:38 に「全部進めて」と決めたが、21:50 時点でキーは更新されていない（credentials の更新時刻が Nov 29 のまま）。「進めて」だけでは submit まで進めない。キーの更新という本人の操作が先に要る
- 164 の DEBT（submit で `HOME` を上書きしていること）は今回の判定でも同じ形を使った。CLI は `~/.makefun/credentials` を読む作りで、実 HOME 側に credentials が無いため、上書きしないと「未ログイン」になると見られる。この形を正典の手順書に明記するかは、まだ決まっていない
- 締切の直前（sofa は 09:01 JST）は、本人がキーを更新できる時間帯かどうかに左右される。factorer との差は 59 分しかない

## 資格情報の扱い

credentials と keypair.json は `ls -la` で存在・mode・サイズ・更新時刻を見ただけ。読み取り・出力・コピーはしていない。判定の出力に出たウォレットアドレスは公開鍵（公開情報）で、秘密の値ではない。本レポートに API キーや鍵の値は含まない。64 桁の hex は bundle と kit の sha256、40 桁の hex はコミット SHA。

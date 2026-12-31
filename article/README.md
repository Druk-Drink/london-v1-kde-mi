# Qiita記事の管理

| ファイル | 内容 | Qiita記事 | 状態 |
|---|---|---|---|
| `qiita_part1.md` | 第1部: Clarke (1946) の再現 | [限定共有 985b2570…](https://qiita.com/LocationTech/private/985b2570a3c3928793f7) | 推敲中 |
| `qiita_part2.md` | 第2部: KDE＋相互情報量による再検定 | [限定共有 4b8f942d…](https://qiita.com/LocationTech/private/4b8f942dc17514b74435) | 推敲中 |
| `draft.md` | 分割前の旧統合ドラフト | — | アーカイブ |

## 運用ルール

- **原稿の正本はこのリポジトリ**。修正はここを直してQiita APIでPATCHする（Qiitaエディタでは直接編集しない）
- 図の対応: `00_map/`・`01_clarke/` → 第1部、`02_mi/` → 第2部
- 図はGitHub raw URLで参照。**再生成したらURL末尾の `?v=...` を更新**（Qiitaの画像キャッシュ対策）
- 第2部を投稿するときは `POST /api/v2/items`（private: true）で新しい記事IDを作る

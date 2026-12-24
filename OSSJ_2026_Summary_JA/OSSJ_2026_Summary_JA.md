---
marp: true
theme: default
size: 16:9
lang: ja
paginate: false
style: |
  section {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 62px 72px;
    font: 30px/1.65 "Noto Sans CJK JP", "Hiragino Sans", sans-serif;
    color: #301020;
    background: linear-gradient(125deg, #fff8fc, #fff2f8 70%, #ffd8eb);
  }
  p { margin: 0; }
  code { background: transparent; padding: 0; color: inherit; }
  strong, th { color: #99004a; }
  table {
    display: table;
    width: 100%;
    margin: 0;
    font-size: 28px;
    font-variant-numeric: tabular-nums;
  }
  table tr, table tr:nth-child(even) { background: transparent; border: 0; }
  table th, table td { padding: 12px 0; border: 0; border-bottom: 1px solid #e5b5cc; }
  table th { border-bottom: 3px solid #bd3275; }
  th:first-child { width: 49%; }
  th:last-child { width: 23%; }
---

KernelCI は CIP のセルフテスト `memfd` のビルドを **PASS** と記録した\
ログには**コンパイルエラー**が残り、実行ファイル `memfd_test` は生成されなかった

| 調査したビルド（ARM64、GCC 14） | PASS 判定のスイート数 | うちビルド失敗 |
| :--- | ---: | ---: |
| CIP v5.10.275-cip80 | 62件 | **8件** |
| stable v5.10.276 | 62件 | **8件** |
| stable-rc linux-6.6.y | 90件 | **3件** |

誤判定を防ぐため、kernelci-core でテストスイートごとに\
**ビルドとインストールの成否**を個別に記録する仕組みを提案した

<!--
各ツリーで調べたのは1ビルドずつで、テストの実行結果とは区別する

出典
- https://aliceinwire.github.io/presentations/OSSJ_2026/examples/CIP_Selftest_Report.html
- https://aliceinwire.github.io/presentations/OSSJ_2026/examples/Tree_Build_Status.html
- https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
-->

---

linux-6.6.y ではテストの失敗が**142件減った**が、\
同じ条件のテストを個別に比べると、**リグレッションの候補が1件**見つかった

| テスト結果（2026年10月5日の比較） | 比較元 | 比較先 |
| :--- | ---: | ---: |
| テスト総数 | 5,873件 | 7,380件 |
| 失敗件数 | 1,093件 | 951件 |
| ウォッチドッグのタイムアウト値の取得 | PASS | **FAIL** |

kci-dev の Python API で、機種やビルド設定をそろえて結果を自動比較できる\
MCP 経由で失敗したテストのログを取得し、原因を調べられる

<!--
2026年10月5日の比較で、wdt-get-timeout が PASS から FAIL に変わった
この結果だけでは、どの変更が原因かは特定できない

出典
- https://github.com/aliceinwire/presentations/blob/e0a8e6ab03609dd8afc594c81653ad5bcd5ab01d/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
- https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
- https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
-->

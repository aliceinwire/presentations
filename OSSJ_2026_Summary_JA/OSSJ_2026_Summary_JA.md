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
    justify-content: center;
    gap: 56px;
    padding: 64px 88px;
    font: 36px/1.6 "Noto Sans CJK JP", "Hiragino Sans", sans-serif;
    color: #301020;
    background: linear-gradient(125deg, #fff8fc, #fff2f8 70%, #ffd8eb);
  }
  p { margin: 0; }
  strong { color: #99004a; }
  p:first-child strong { font-size: 1.5em; margin-right: 0.12em; }
---

CIP カーネルのテスト準備で、KernelCI が「成功」とした\
**62件のうち8件**でエラーが起きていた

例えば、テストを起動するファイルはあったが、\
**テスト本体が作られていなかった**

途中の失敗を見逃さないよう、プログラムの作成と\
インストールの結果を別々に記録する仕組みを提案した

<!--
CIP v5.10.275-cip80（ARM64、GCC 14）の1回のビルドで、セルフテストのビルド結果が PASS だった62スイートのうち、8スイートで一部のターゲットが失敗した
memfd ではスクリプトが残っていたが、コンパイルに失敗した memfd_test の実行ファイルはなかった
ここでの PASS はビルドに対する判定で、実機でのテスト結果はこの記録からは分からない
kernelci-core の改善案では、スイートごとにビルドとインストールの終了状態を記録する

出典
- https://aliceinwire.github.io/presentations/OSSJ_2026/examples/CIP_Selftest_Report.html
- https://aliceinwire.github.io/presentations/OSSJ_2026/examples/Tree_Build_Status.html
- https://github.com/aliceinwire/kernelci-core/blob/35a028a7afd020ac96150f69d00012c4f881665f/kernelci/kselftest_make.py
-->

---

Linux 6.6 系では、テストの失敗が\
**1,093件から951件**に減った

ところが、同じ機種と設定で一つずつ比べると、\
**前回は成功し、今回は失敗したテストが1件**見つかった

kci-dev でこの比較を自動化すれば、\
開発者はまず、その1件のログから原因を調べられる

<!--
2026年10月5日に linux-6.6.y の2つのコミットを比較した例
テストの総数も5,873件から7,380件に変わっている
機種やビルド設定が一致する結果を照合すると、ウォッチドッグのタイムアウト値を取得する wdt-get-timeout が PASS から FAIL に変わった
これはリグレッションの候補で、原因を特定するにはログの確認や再現が必要になる
kci-dev の Python API で結果を比較し、MCP 経由で対象のログを確認できる

出典
- https://github.com/aliceinwire/presentations/blob/e0a8e6ab03609dd8afc594c81653ad5bcd5ab01d/LPC_2026_MC/notes/evidence/release-review-2026-10-05.json
- https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/api.py
- https://github.com/kernelci/kci-dev/blob/121e45044c50de414b6112bd9ead415e77ba9673/kcidev/mcp/tools_dashboard.py
-->

# 实验3 UDP协议分析与TCP连接管理

提交文件：`03_实验3_易治行_2023141220023.pdf`。可编辑源文件同名 `.docx`，使用群文件模板填写。

正式分析文件：`evidence/final/ex3-analysis.pcapng`，共191帧。第1、2帧为真实UDP DNS请求与响应；第3—191帧为一次真实Chromium浏览器上传的完整TCP连接（`tcp.stream == 0`）。第145帧重组出POST，第184帧为HTTP 200，第188—191帧为完整正常释放。报告TCP序号统一使用相对序号。

分析文件通过TShark选择原始捕获中的完整事务，再由mergecap按时间合并；分组字节、时间戳未修改。UDP来自 `evidence/ex3-20261029-124658.pcapng` 的第59、60帧；TCP来自 `evidence/browser-20261029-131227.pcapng` 的原始tcp.stream 4。原始捕获保留。`evidence/final/manifest.json`记录文件大小和SHA-256。

`files/alice.txt`为实验服务器公开文件，共152138字节。`scripts/analyze-final.py`验证上传内容逐字节相同、双方FIN均得到ACK、所选流没有RST。结果保存于 `evidence/final/summary.json`、`packets.json`、`follow-stream.txt`、`decoded-packets.txt`。

本机系统代理曾导致浏览器流量不符合直连捕获过滤器。正式捕获期间经本人运行管理员脚本临时添加实验域名的代理例外，脚本结束已恢复原列表。首次Safari流的RST、首次Chromium流不完整的关闭，以及curl对照上传均作为预实验保留，未混入正式分析流。

浏览器成功结果页在正常退出后恢复显示并截图。报告中的截图均来自实际应用界面；裁剪只截取相关内容，避开操作鼠标标记。原始截图保留于 `evidence/`及`evidence/final/`。

构建脚本：`scripts/build-report.py`。渲染与逐页检查记录保留于工作目录 `tmp/pdfs/ex3/report/`，不属于提交PDF。

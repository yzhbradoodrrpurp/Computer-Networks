# 实验4 ICMP协议分析

学生：易治行，2023141220023，102班。
实验日期：2026年11月5日。目标：cs.scu.edu.cn（202.115.32.43）。

## 报告

- `03_实验4_易治行_2023141220023.pdf`：提交版本。
- 同名 `.docx`：可编辑原稿。

## 实际捕获

正式实验位于 `evidence/run-20261105-170801/`：

| 报告简称 | 原始捕获 | 内容 |
|---|---|---|
| P | task1-ping.pcapng | 5次32字节数据Ping |
| L | task2-large.pcapng | 5次2500字节数据Ping及分片 |
| T | task2-ttl.pcapng | TTL按2、1、3、4的顺序，每组5次 |
| R | task3-traceroute.pcapng | ICMP方式，TTL1至4，每跳3次 |

同目录 `.txt` 是命令标准输出，`.log` 是dumpcap捕获统计。原始pcapng未修改；报告帧号按各文件独立编号，显示过滤不重新编号。
`evidence/run-20261105-170350/` 为脚本输出格式错误导致提前结束的首轮，仅留作排错，未用作正式结果。
`evidence/ttl-low.txt` 与 `ttl-high.txt` 分别由对应TTL原始日志直接拼接，供文本编辑器显示截图，未改写命令输出。
`evidence/analysis/` 保存TShark解码、字段JSON、核验摘要与原始捕获SHA256。

## 脚本

- `scripts/capture-ex4.sh`：用户在管理员终端运行的dumpcap和真实命令流程，只捕获en0的IPv4协议1流量，不修改网络设置。
- `scripts/analyze-ex4.py`：离线解析与核验5组数据回显、分片长度、重组长度及探测序号，验证首个RTT和ICMP差错引用匹配。
- `scripts/build-report.py`：以保留的原始模板转换件为基准生成报告，不修改原模板。

本机为macOS，采用指导书允许的等效参数：`ping -c`为次数，`-s`为数据字节，`-m`为单播初始TTL；`traceroute -I`使用ICMP探测。此处macOS `ping -n`为禁用名称解析，与Windows `-n`的含义不同。

实测摘要：普通Ping5发5收，首个捕获RTT3.421ms；2500字节数据请求分为IPv4总长1500和1048两片；TTL2无反馈、TTL1补测有2个超时差错、TTL3有5个超时差错、TTL4首次收到目标应答。路径探测第1跳有1个反馈，第2跳全星号，第3跳3个超时差错，第4跳3个目标回显应答。

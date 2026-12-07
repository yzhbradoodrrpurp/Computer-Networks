# 传输层

## 传输层服务

传输层服务：给在不同主机上运行的进程提供逻辑通信机制。

- 发送方：将应用递交的消息分成一个或多个segment，并向下传给网络层
- 接收方：将接收到的segment组成消息，并向上交给应用层

> - 网络层：不同主机之间的逻辑通信
>
> - 传输层：提供应用进程之间的逻辑通信机制，依赖于网络层并对网络层提供增强

传输层协议有两个：

- TCP：可靠按序的传输服务，拥塞控制、流量控制、连接建立
- UDP：不可靠的传输服务

> 两种传输协议都不提供**延迟保障**和**带宽保障**。

## 多路分用和多路复用

### 概念

多路分用：接收端的传输层根据头部信息，将收到的segment交给正确的socket (即不同进程)。

多路复用：发送端的传输层从多个socket接收数据，分成一个或多个segment并为每块数据封装上头部信息，然后交给网络层。

![multianddemultiplexing](resources/multianddemultiplexing.png)

### 多路分用如何工作

多路分用的工作流程：

1. 主机收到IP datagram
2. 每个datagram都携带源IP地址、目的IP地址和一个传输层的segment
3. 每个segment都携带源端口号和目的端口号
4. 主机收到segment之后，传输层协议提取IP地址和端口号信息，将segment导向相应的socket

> 回顾[网络进程通信中的进程寻址](./5 network application.md)。

![howdemultiplexingworks](resources/howdemultiplexingworks.png)

> [!NOTE]
>
> IP datagram负责在网络层上将数据传送到哪个主机，segment负责在传输层 (同样也是该主机上) 上将数据传送到哪个socket。

#### 无连接的多路分用 (UDP)

无连接的多路分用：当主机接收到 UDP segment时，传输层会检查目的端口号，然后导给相应的socket。

![udpsegment](resources/udpsegment.png)

#### 有连接的多路分用 (TCP)

有连接的多路分用：TCP segment用四元组 `(source IP address, source port number, dest IP address, dest port number)` 进行标识。

> [!NOTE]
>
> 无/有连接的多路分用的区别：
>
> - 无连接的多路分用中，多个主机向同一主机同一端口发送数据报，接收端主机只有一个socket
> - 有连接的多路分用中，多个主机向同一主机同一端口发送数据报，接收端主机可以有多个socket

![tcpsegment](resources/tcpsegment.png)

## UDP

### 特点与用途

**UDP（User Datagram Protocol）**：提供无连接、尽力而为（best-effort）的传输服务。

- 发送前无需握手，两端无需维护 TCP 那样的连接状态
- 每个数据报独立处理，可能丢失也可能乱序到达
- UDP 本身没有重传和拥塞控制机制，需要可靠传输时可以由应用层实现

> 常见用途有 **DNS、SNMP 和部分实时音视频应用**。例如视频通话可以容忍少量丢包，但迟到的数据可能已经错过播放时间。应用可以根据播放期限决定是否恢复这些数据。
>

### UDP header

UDP 首部固定为 **8 字节**，由四个 16 位字段组成，后面紧跟应用数据（payload）。

| 字段 | 作用 |
| --- | --- |
| Source port（源端口） | 标识发送端的端口，可用于回复。 |
| Destination port（目的端口） | 帮助接收端把数据交给对应的 socket。 |
| Length（长度） | UDP 首部和数据的总长度，单位为字节。 |
| Checksum（校验和） | 用于检测传输中的比特错误。 |

![udpsegmentheader](resources/udpsegmentheader.png)

### UDP 校验和（Checksum）

校验和的目标是：检查UDP传输过程中是否有错误发生，比如翻转。

1. **发送端**将校验和设为 `0`，把参与校验的数据按 16 位分组相加。若最高位产生进位，就把进位加回最低位（wraparound）。最后将结果逐位取反，填入校验和字段。
2. **接收端**将收到的报文中的校验和字段暂视为 `0`，按发送端的同样方法重新计算校验和，再与报文中原有的校验和值比较。

**两者不同，表示检测到了错误；两者相同，表示未检测到错误，仍可能有错误未被检出**。

![checksumudp](resources/checksumudp.png)

## 可靠数据传输原理

### 基础

可靠传输层服务的实现可能是不可靠的。

![rdt](resources/rdt.png)

| 顺序                 | 谁调用                   | 做什么                                                      |
| -------------------- | ------------------------ | ----------------------------------------------------------- |
| `rdt_send(data)`     | 发送方应用               | 把原始 `data` 交给发送方的 rdt。                            |
| `udt_send(packet)`   | 发送方的 rdt             | 把 `data` 封装成 `packet`，交给底层不可靠信道发送。         |
| `rdt_rcv(packet)`    | 接收方底层在包到达时触发 | 把收到的 `packet` 交给接收方的 rdt 检查和处理。             |
| `deliver_data(data)` | 接收方的 rdt             | 确认这份数据可以交付后，从包里取出 `data`，交给接收方应用。 |

接下来一步步地发展出发送方和接收方的可靠数据传输。

工具：Finite State Machine (FSM) 来指明发送方和接收方。

![fsm](resources/fsm.png)

### rdt 1.0

drt 1.0假设传输层服务的底层通道是可靠的：

- 没有bit翻转错误
- 没有packet丢失

那么sender, receiver的FSM可以表示为：

- sender等待应用层调用，然后把数据分组并发送给底层通道
- receiver等待底层通道的packet，然后提取数据并交给应用层

![rdt1](resources/rdt1.png)

### rdt 2.0

rdt 2.0假设传输层服务的底层通道会发生bit error (翻转错误)。

解决方法：

- `ACK`：接收方明确告诉发送方packet传输正确，不用重传
- `NAK`：接收方明确告诉发送方packet是错误的，需要重传

可以看到rdt 2.0引入了新机制：

- 错误检测机制
- 接收方反馈的消息

那么sender, receiver的FSM可以表示为：

- sender等待应用层调用，然后把数据分组发送给底层通道
  - sender等待receiver返回ack/nak，如果是ack则返回等待应用层调用状态
  - sender等待receiver返回ack/nak，如果是nak则再次发送数据分组继续等待
- receiver等待底层通道的packet
  - 收到数据之后检查是否损坏，如果没有损坏则提取数据并交给应用层，返回ack
  - 收到数据之后检查是否损坏，如果有损坏则返回nak

![rdt2](resources/rdt2.png)

### rdt 3.0

rdt 3.0假设传输层服务的底层通道会发生bit error也会发生分组丢失。

解决方法：

- 发送方等待一定量的合理时间来得到ack，如果这段时间内没收到ack，则发送方重传
- 如果等待时间太短会发生过早超时

![rdt3](resources/rdt3.png)

![rdt3-](resources/rdt3-.png)

#### rdt 3.0的效率

假设链路速率 $R=1\ \mathrm{Gbps}$，单向传播时延为 $15\ \mathrm{ms}$，每个数据包长 $L=8000\ \mathrm{bit}=1000\ \mathrm{B}$。忽略 ACK 的传输时延和处理时延，往返时延 $RTT=2\times15=30\ \mathrm{ms}$。

发送方把一个包的所有比特送入链路只需 $L/R=8\ \mu\mathrm{s}=0.008\ \mathrm{ms}$。由于 rdt 3.0 采用停等机制，发完后还要等 ACK 返回才能发下一包。因此每个发送周期长 $L/R+RTT=30.008\ \mathrm{ms}$，发送方实际发送数据的时间占比为

$$
U_{\mathrm{sender}}=\frac{L/R}{RTT+L/R}=\frac{0.008}{30.008}\approx 0.00027=0.027\%.
$$

即使没有丢包，每约 $30\ \mathrm{ms}$ 也只能发一个 $1\ \mathrm{kB}$ 的包，吞吐量约为 $33\ \mathrm{kB/s}$。多数时间都用来等 ACK，所以 $1\ \mathrm{Gbps}$ 的链路也只能用到很小一部分。

![rdt3efficiency](resources/rdt3efficiency.png)

### 流水线协议

通过一次性发送多个packet来减少停-等时间，提高效率。

![pipelineprotocol](resources/pipelineprotocol.png)

有两种具体的流水线协议方式：

- Go-Back-N
- Selective Repeat

#### Go-Back-N (GBN)

GBN允许发送方在收到 ACK 之前连续发包，最多有 **\(N\) 个已发送但尚未确认的包**。

- 发送窗口：窗口大小是 \(N\)，左边界 `base` 是最早尚未确认的包，`nextseqnum` 是下一个新包的序号。只要 `nextseqnum < base + N`，发送方就能继续发。窗口满了才需要停下来等 ACK。
- 累计确认：`ACK n` 表示接收方已经按序收到直到 `pkt n` 为止的所有包。比如收到 `ACK 3`，发送方就知道 `0` 到 `3` 都已收到，可以把窗口左边界移到 `4`；接收方遇到乱序包会直接丢弃，并重复发送上一次的累计 ACK。
- 超时重传：发送方用一个计时器跟踪最早尚未确认的包，超时后从这个包开始重传所有**已发送但尚未确认**的包。

![gbn](resources/gbn.png)

实例：

| 发生了什么                       | 双方怎么处理                                                 |
| -------------------------------- | ------------------------------------------------------------ |
| 发送方连续发出 `0、1、2、3`      | 窗口 `[0, 1, 2, 3]` 已满，暂时等 ACK。                       |
| 发送方收到 `ACK0` 和 `ACK1`      | 窗口依次右移，腾出位置发送 `4` 和 `5`。此时窗口是 `[2, 3, 4, 5]`。 |
| 接收方收到 `3、4、5`，但还缺 `2` | 接收方丢弃这三个乱序包，每次都补发 `ACK1`，表示目前只连续收到 `1`。 |
| `pkt2` 超时                      | 发送方从 `2` 开始，重发 `2、3、4、5`。                       |

![gbninstance](resources/gbninstance.png)

#### Selective Repeat (SR)

SR和 GBN 一样允许发送方连续发多个包，区别在于，SR 的接收方会**缓存窗口内正确收到的乱序包并逐个确认**，哪个包超时发送方就只重传哪个包。

- 发送窗口：限制当前可以发送哪些序号，`ACK 3` 只确认 `pkt3`；如果窗口左边的 `pkt2` 还没确认，发送方会记下 `pkt3` 已确认，但窗口左边界仍停在 `2`。每个未确认的包有自己的计时器。
- 接收窗口：决定当前可以接收并缓存哪些包，收到窗口内的乱序包时，可以马上发 ACK，等缺失的包补齐后，再把连续的数据**按序交给上层**。

> [!NOTE]
>
> 发送窗口和GBN一样，收到ACK之后就可以向右继续移动发送packet。
>
> 接收窗口可以和发送窗口异步，接收到packet之后就可以向右移动继续等待接收新的packet。

![sr](resources/sr.png)

![srinstance](resources/srinstance.png)

#### SR Dilemma

header中用来表示序号的位数是固定的，能表示的编号有限，会出现循环使用的情况。

SR Dilemma：**序号循环使用后，接收方可能分不清一个包是上一轮的重传，还是下一轮的新数据。**

![srdilemma](resources/srdilemma.png)

## TCP

### 概述

TCP有以下特点：

- 点对点的传输方式：从发送方 (sender) 到接收方 (receiver)
- 可靠有序的字节流
- 流水线机制：有拥塞控制、流量控制，设置窗户尺寸
- 全双向流动的数据：同一连接中数据能够双向流动
- 面向连接：通信双方在传输正式数据前先握手 (交换控制信息)，初始化发送方和接收方状态

### 序列号和ACK

序列号：segment中第一个字节的编号，而不是segment的编号。

ACK：下一个希望接收到的字节的序列号，同时采用累计确认 (之前的segment都全部收到)。

实例：

1. A → B：`Seq=42, ACK=79, data='C'`，A 发出编号为 `42` 的字节 `C`，同时告诉 B：我接下来期待你的字节 `79`
2. B → A：`Seq=79, ACK=43, data='C'`，B 用 `ACK=43` 确认收到了 A 的字节 `42`，同时把 `C` 回显给 A；回显的 `C` 属于 B 的字节流，编号是 `79`
3. A → B：`Seq=43, ACK=80`，A 收到 B 回显的字节 `79`，于是回复 `ACK=80`；这条报文只带确认，没有应用数据，因此 A 下一次发数据仍从 `Seq=43` 开始

![tcptelnet](resources/tcptelnet.png)

### 可靠数据传输

#### TCP超时重传

设置一个合理的TCP超时重传时间间隔是很重要的。

1. 先通过大量采样RTT得到一个预计的RTT：

$$
EstimatedRTT = (1 - \alpha)*EstimatedRTT + \alpha SampleRTT
$$

2. 再得到这大量采样RTT和预计RTT的大概偏离值：

$$
DevRTT = (1 - \beta) DevRTT + \beta * |SampleRTT - EstimatedRTT|
$$

3. 通过预计RTT和安全边界得到最终的超时重传时间间隔：

$$
TimeoutInterval = EstimatedRTT + 4 * DevRTT
$$

![tcpretransmmit](resources/tcpretransmit.png)

#### 快速重传机制

等待整个超时重传时间间隔是很长的，可以通过检查是否有多个重复的ack来快速检查是否发生了丢失现象。

> 因为TCP采用的是累计确认，如果后面的多个segment到达而之前的segment丢失了，那么会发生重复ack的现象，ack停在第一个缺失字节。

TCP fast retransmit：如果连续收到3个相同的ack，则重传该ack之后的数据而不必等待到超时时间间隔。

![tcpfasttransmit](resources/tcpfasttransmit.png)

### 流量控制

**TCP 流量控制（flow control）**用来防止发送方发得太快，撑满接收方的 TCP 接收缓冲区。收到的数据先放入缓冲区，等接收方应用从 socket 读取。应用读得比数据到达得慢时，缓冲区的剩余空间就会变小。

1. **接收方通告空闲空间。** 接收窗口 `rwnd` 等于接收缓冲区的总容量减去已缓存、尚未被应用读取的字节数。接收方把 `rwnd` 写进发给发送方的 TCP 报文段首部。
2. **发送方限制在途数据。** 发送新数据时，发送方让已发出但尚未收到 ACK 的数据量（in-flight data）不超过对端通告的 `rwnd`。

![flowcontrol](resources/flowcontrol.png)

### 连接管理

#### 建立连接

在交换数据之前，sender/receiver需要握手。

| 次数 | 方向            | 报文             | 含义                                                         |
| ---- | --------------- | ---------------- | ------------------------------------------------------------ |
| ①    | 客户端 → 服务器 | `SYN, Seq=x`     | 客户端请求建立连接，并给出自己的初始序号 `x`。               |
| ②    | 服务器 → 客户端 | `Seq=y, ACK=x+1` | 服务器确认客户端的 `SYN`，并给出自己的初始序号 `y`。         |
| ③    | 客户端 → 服务器 | `ACK=y+1`        | 客户端确认收到了服务器的 `SYN`。服务器收到这个确认后进入 `ESTABLISHED`。 |

![tcphandshake](resources/tcphandshake.png)

#### 关闭连接

| 次数 | 方向            | 报文         | 含义                                             |
| ---- | --------------- | ------------ | ------------------------------------------------ |
| ①    | 客户端 → 服务器 | `FIN, Seq=x` | 客户端结束发送，仍可以接收服务器的数据。         |
| ②    | 服务器 → 客户端 | `ACK=x+1`    | 服务器确认客户端的 `FIN`，自己仍可以继续发送。   |
| ③    | 服务器 → 客户端 | `FIN, Seq=y` | 服务器也发完了，结束自己的发送方向。             |
| ④    | 客户端 → 服务器 | `ACK=y+1`    | 客户端确认服务器的 `FIN`，随后进入 `TIME_WAIT`。 |

![tcpfin](resources/tcpfin.png)

### 拥塞控制

#### 什么是拥塞

太多发送主机在一段时间内太快地发送太多数据，导致网络无法承受。

展现出的表现就是：

- 丢包 lost packet (buffer overflow at routers)
- 高延迟 long delay (queueing inrouter buffers)

> 流量控制防止撑满TCP接收缓冲区，拥塞控制防止沿途网络来不及转发。

TCP通过以下方法进行拥塞控制。

#### AIMD

第一个思想是Additive Increase, Multiplicative Decrease (AIMD)：

- Additive Increase：每个RTT将`cwnd`增加1 MSS直到发生拥塞
- Multiplicative Decrease：拥塞发生之后让`cwnd`减半

> `cwnd`：发送方已经发送但是还没有收到ack的字节数。
>
> MSS (Maximum Segment Size)：**单个 TCP 报文段**最多能装多少字节的数据。

![aimd](resources/aimd.png)

#### Slow Start

当连接才开始建立时，`cwnd`增长很慢，所以每个RTT将`cwnd`翻倍 (也就是每次收到ack之后)。

达到的效果就是，初始速度很慢但是呈现指数型增长。

![ss](resources/ss.png)

#### Slow Start到线性增长的转换

当`cwnd`到达上一次超时之前的`cwnd`一半是，从slow start转换到aimd。

![ssthreshold](resources/ssthreshold.png)

#### 对loss的响应

TCP协议有TCP Tahoe和TCP Reno两种经典变体。

| 丢包信号              | TCP Tahoe           | TCP Reno              |
| --------------------- | ------------------- | --------------------- |
| **超时**              | `cwnd` 降到 `1 MSS` | `cwnd` 降到 `1 MSS`   |
| **收到 3 个重复 ACK** | `cwnd` 降到 `1 MSS` | `cwnd` 降到原来的一半 |

### TCP性能

#### 吞吐率

假设发送方始终有数据可发，忽略慢启动，并把 RTT 视为固定值。令 $W$ 为发生丢包时的拥塞窗口大小，单位为字节。

每次丢包后，窗口从 $W$ 减半到 $W/2$，再线性增长到 $W$。因此，一个周期内的平均窗口大小为

$$
\frac{W/2+W}{2}=\frac{3W}{4}.
$$

在这个模型里，每个 RTT 平均可发送 $3W/4$ 字节，所以平均吞吐率约为

$$
\frac{3W}{4\,RTT}\quad\text{字节/秒}.
$$

#### 公平性

**TCP 公平性（fairness）**的目标是让共享同一条瓶颈链路的 $K$ 条 TCP 连接平分可用带宽。如果链路容量为 $R$，公平且充分利用链路时，每条连接的目标速率是 $R/K$​。

TCP中两个竞争的链路会收敛到 $R/K$。

![fairnesstcp](resources/fairnesstcp.png)

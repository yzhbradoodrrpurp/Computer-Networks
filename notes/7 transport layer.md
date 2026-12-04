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

## TCP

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

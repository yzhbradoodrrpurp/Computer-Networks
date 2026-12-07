# 网络层

## 什么是网络层

网络层将数据报从源主机发送到目的主机：

- 发送方：将段 (segment) 封装成数据报 (datagram)，然后将数据报发送给接收方

- 接收方：从数据报中解析出段，然后将段交给传输层

网络层的核心功能：

- 转发 forwarding：将packet从路由器的输入移动到合适的输出
- 路由 routing：确定packet从源主机到目的主机的路线

![networklayer](resources/networklayer.png)

## Data Plane & Control Plane

Data Plane：管理这个包到了这台路由器，该从哪个接口出去，发生在单台路由器上，这就是转发。

Control Plane：为了让包到达目的地，各台路由器应该把包交给谁，它根据网络中的连接情况和路由策略，为各台路由器确定下一跳，并更新转发表。

> [!NOTE]
>
> 控制平面负责更新转发表，数据平面用这张表处理每一个到达的数据报。

![plane](resources/plane.png)

## IP Router

### 整体结构

- **输入端口（input port）**接收数据，读取包头并查转发表，决定走哪个输出端口。
- **交换结构（switching fabric）**在路由器内部把数据报搬到选定的输出端口。
- **输出端口（output port）**把数据报封装成适合出站链路的帧，再发送出去。
- **路由处理器（routing processor）**运行路由协议、处理管理任务，并更新转发表。图中虚线上方是控制平面，下方是处理数据报的数据平面。

![routerinside](resources/routerinside.png)

### 输入端口

输入端口做什么：

1. 物理层：接收bit，把线路上传来的信号还原为bit
2. 链路层：从bit中取出IP数据报
3. 查表/排队： 用包头字段查本地转发表，选出出口，再把数据报交给交换结构；如果数据报到达速度比交换机构更快，那么就先在输入端口排队

> 分布式交换 (Decentralized Switching)：每个输入端口用自己内存里的转发表查找，可以并行处理到来的包。

![inputport](resources/inputport.png)

有两种转发方式：

- destination-based forwarding：路由器只拿 **IP datagram里的目的 IP 地址**查转发表
- generalized forwarding：路由器可以按规则组合匹配**多个首部字段**，比如 IP datagram首部里的目的 IP 和 TCP 首部里的目的端口

### 交换结构

交换结构：路由器内部负责搬运数据包的部件，将数据从输入缓冲区搬到输出缓冲区。

交换速率（switching rate）：衡量它每秒能从所有入口向出口搬运多少数据。比如有 4 个输入端口，每个都是 1 Gbps，如果它们同时满速收包，交换结构理想上要有 **4 Gbps 的总搬运能力**，才能跟上总输入速率。

有三种交换结构结构：

- 经内存 memory：输入端口先把包复制到系统内存，再从系统内存复制到输出端口

- 经共享总线 bus：数据包从输入端口的内存，通过共享总线直接到输出端口的内存

- 经交叉开关 crossbar：可以同时接通不同的输入和输出，去往不同出口的包可以并行搬运

![switchingfabrics](resources/switchingfabrics.png)

#### 队首阻塞

当数据包进入交换结构的速度慢于到达速度时，会发生：

1. 包就留在**输入缓冲区**里等待，等待会增加延迟
2. 如果缓冲区满了，会发生丢包

队首阻塞：两个红包争抢同一个出口是**输出端口争用**，这个争用连带挡住了去另一个出口的绿包，这就是队首阻塞。

![hol](resources/hol.png)

### 输出端口

#### 输出端口缓冲

多个输入端口可以把包送到**同一个输出端口**。如果出站链路速度慢于交换结构的速度，那么会产生**排队延迟**，缓冲区满了则可能**丢包**。

![outputport](resources/outputport.png)

#### 调度机制

调度机制：链路空闲后，从等待中的包里挑哪个先发。

| 调度方式                   | 怎么选下一个包                                               |
| -------------------------- | ------------------------------------------------------------ |
| **FIFO（先进先出）**       | 按到达顺序发送，先入队的先发。                               |
| **Priority（优先级调度）** | 每次从有包等待的最高优先级队列选包。图中高优先级的红包 `3` 虽然比绿包 `2` 晚到，还是先发。 |
| **RR（轮询）**             | 在各类别队列之间轮流选，每次从当前队列发一个完整的包，空队列就跳过。 |
| **WFQ（加权公平排队）**    | 按权重分配链路带宽。比如两个队列一直有包等着发，权重为 `2:1`，长期大约各用 `2/3` 和 `1/3` 的带宽。 |

## IP (Internet Protocol)

### 数据报格式

![ipdatagram](resources/ipdatagram.png)

#### 分片

不同链路的 **MTU（Maximum Transmission Unit）** 可以不同，它限制了该链路能承载的 IP 数据报总长度。当 IPv4 数据报超过下一跳链路的 MTU 且允许分片时，路由器会把它拆成多个分片（fragment）。每片都带有自己的 IPv4 首部，可以分别转发，最终由**目的主机**重组（reassembly）。

同一原始数据报的分片使用相同的 `Identification`。`MF` 为 `1` 表示后面还有分片，为 `0` 表示最后一片。`Fragment Offset` 表示该片载荷在原始载荷中的起始位置，单位是 **8 字节**，所以除最后一片外，每片的载荷长度必须是 8 的倍数。

![fragmentation](resources/fragmentation.png)

![ipdatagramfragmentation](resources/ipdatagramfragmentation.png)

### IPv4寻址


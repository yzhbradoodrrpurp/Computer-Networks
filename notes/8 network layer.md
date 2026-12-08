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

### Control Plane

控制平面的两种组织方式：

- **逐路由器控制（per-router control）**：每台路由器运行路由协议，与其他路由器交换路由信息，再计算自己的转发表。
- **逻辑集中式控制（logically centralized control）**：在 SDN 中，控制器与各台设备上的本地控制代理（Control Agent，CA）通信，收集网络状态，统一计算并下发转发规则。控制器可以由多台服务器协作实现，对设备提供统一的控制功能。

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

### 路由算法

#### 图

通常用图来抽象表示网络中的路由节点。

![graphrouter](resources/graphrouter.png)

#### 路由器算法分类

假设路由器 A 要算到 C 的最小代价。A 直连 C 的代价是 `5`，A 到 B 的代价是 `1`，B 到 C 的代价是 `2`。

- 静态：路由通常由管理员配置，长期保持稳定。比如手动指定「去 C 就走 B」
- 动态：路由会根据网络状态自动更新
  - 全局信息：A 拿到所在路由范围内的完整拓扑和链路代价，自己比较 `A → C` 的代价 `5` 和 `A → B → C` 的代价 `1 + 2 = 3`，代表是**link-state algorithm**
  - 分布式信息：A 知道自己到 B 的代价是 `1`，B 告诉 A「我到 C 的估计代价是 `2`」。A 算出经 B 到 C 的代价是 `3`，比直连的 `5` 小，于是也选 B，代表是**distance-vector algorithm**

> 全局信息是路由器本身有范围内的完整拓扑结构和链路代价。
>
> 分布式信息是邻居之间不断交换信息。

#### Link-State Algorithm 链路算法

有以下记号：

- $c(x, y)$：从 \(x\) 到 \(y\) 的**直连链路代价**。没有直连链路时记为 $\infty$
- $D(v)$：从源点到 \(v\) **目前找到的最小路径代价**，计算过程中可能变小
- $p(v)$：当前路径上**紧挨在 \(v\) 前面**的节点，叫前驱（predecessor）
- $N'$：从源点出发，**已经确认最短路径**的节点集合

链路算法的核心就是使用的Dijsktra算法：

1. **初始化。** 令 \(N'=\{u\}\)。对于其他节点 \(v\)，若 \(v\) 与 \(u\) 直连，令 \(D(v)=c(u,v)\)、\(p(v)=u\)。其余节点的 \(D(v)\) 设为 \(\infty\)
2. **选点。** 从 \(N'\) 外选出 \(D\) 最小的节点 \(w\)，把它加入 \(N'\)。此时 \(D(w)\) 就是从 \(u\) 到 \(w\) 的最短路径代价
3. **更新。** 对 \(w\) 的每个尚未加入 \(N'\) 的邻居 \(v\)，如果 \(D(w)+c(w,v)<D(v)\)，就把 \(D(v)\) 更新为这个更小的代价，并令 \(p(v)=w\)
4. **重复选点和更新。** 确认完所有可达节点后，沿 \(p(v)\) 从目的节点往回追溯，就能还原最短路径。

![link-state](resources/link-state.png)

#### Distance-Vector Algorithm 距离向量算法

有记号：

- $d_x(y)$：从 x 到 y 到最小代价

距离向量算法的核心是Bellman-Ford方程 (动态规划)：
$$
d_x(y) = min\{d_x(v) + c(v, y)\}
$$
每个路由节点 $x$ 维护以下信息：

- $c(x, y)$ 直链邻居的链路代价
- $D_x$ 网络中从 $x$ 到其余路由节点的最小代价的估计 $D_x = [D_x(y):y \in N]$

- $D_v$ 直链邻居到其余节点的最小代价的估计 $D_v = [D_v(y):y \in N]$

每间隔一段时间，每个节点将 $D_x$ 发送给直链邻居，直链邻居收到 $D_v$ 之后更新自己的 $D_x$。

> 之所以用 $D_x(y)$ 区分于 $d_x(y)$ 是因为：
>
> - $D_x(y)$ 根据**目前收到的邻居信息**算出的最小代价估计
> - $d_x(y)$ 是当前网络中从 \(x\) 到 \(y\) 的**实际最小代价**

每个节点更新 $D_x$ 给邻居都是异步的，只有触发以下条件才会更新给邻居：直链链路代价变了或者邻居送来的 $D_v$ 有变化，造成对任何其余节点的 $D_x$ 有变化。

![distance-vector](resources/distance-vector.png)

## IP (Internet Protocol)

### 数据报格式

![ipdatagram](resources/ipdatagram.png)

#### 分片 fragmentation

不同链路的 **MTU（Maximum Transmission Unit）** 可以不同，它限制了该链路能承载的 IP 数据报总长度。当 IPv4 数据报超过下一跳链路的 MTU 且允许分片时，路由器会把它拆成多个分片（fragment）。每片都带有自己的 IPv4 首部，可以分别转发，最终由**目的主机**重组（reassembly）。

同一原始数据报的分片使用相同的 `Identification`。`MF` 为 `1` 表示后面还有分片，为 `0` 表示最后一片。`Fragment Offset` 表示该片载荷在原始载荷中的起始位置，单位是 **8 字节**，所以除最后一片外，每片的载荷长度必须是 8 的倍数。

![fragmentation](resources/fragmentation.png)

![ipdatagramfragmentation](resources/ipdatagramfragmentation.png)

### IP地址

IP地址：分配给网络设备 (host, router) 接口的32位标志符。

interface：设备接入网络的连接点，比如电脑的 Wi‑Fi 接口或以太网接口。

> - router一般有多个接口，那么就有多个IP地址
> - host一般只有一个接口，那么只有一个IP地址

#### IP subnet (IP 子网)

32 位 IPv4 地址可以分为两部分：

1. 高位部分：网络号 subnet part
2. 低位部分：主机号 host part

IP 子网：网络设备的网络号相同，通常彼此之间物理联通，中间没有路由器。

> IP 子网可以看作是一个最小的[计算机网络](./1 computer networking.md#计算机网络##层级关系###计算机网络内部)。

![ipsubnet](resources/ipsubnet.png)

#### CIDR

CIDR：全称Classless Inter-Domain Routing (无类别域间路由)，用 `a.b.c.d/x` 表示一个 IPv4 地址前缀。`/x` 表示 **从左往右有 `x` 位是网络前缀**，IPv4 剩下的 `32 − x` 位是主机部分。

子网掩码：用来标出 IP地址的哪些位是网络前缀，哪些位是主机部分。掩码里的 `1` 对应网络前缀，`0` 对应主机部分。

> CIDR 允许按需选择前缀长度，比如 `/23`、`/24`，前缀也可以在一个字节的中间结束。

![cidr](resources/cidr.png)

#### DHCP

一个主机获取IP地址的方式有两种：

- 硬编码：管理员在主机的网络设置中指定 IP 地址、子网掩码等参数
- DHCP：主机从服务器动态获取IP地址、子网掩码等等

DHCP工作流程：

1. 当有新主机加入网络时，DHCP服务器会给主机分配IP地址、子网掩码、第一级跳的router等等
2. 分配的内容有租赁期，到期之后DHCP服务器会收回该IP地址并复用给新的主机；到期之前可以续约，主机继续使用原IP地址等等

![dhcp](resources/dhcp.png)

> DHCP服务器分配的IP地址中的subnet id来自ISP，ISP的subnet id经过层层ISP分配最终来自于ICANN (Internet Corporation for Assigned Names and Numbers)。

#### NAT

NAT：Network Address Translation，让多台使用私有IPv4地址的设备共享一个公网IPv4地址。

过程：

1. 发送出去的数据报将所有源IP地址、端口号替代为NAT IP地址和新端口号
2. 在NAT翻译表中记录 (source IP address, port) 和 (NAT IP address, new port) 的对应关系
3. 接收的数据报根据NAT翻译表的对应关系，将 (NAT IP address, new port) 转换为 (source IP address, port)

![nat](resources/nat.png)

### IPv6

IPv6地址长度128bits：

- header定长总共40 bytes (320bits)
- **为了更快的处理速度完全移除了checksum**
- **不支持fragmentation**

![ipv6](resources/ipv6.png)


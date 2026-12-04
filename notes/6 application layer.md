# 应用层

## Web and HTTP

### 概念

#### web

什么是web：

- web包含大量的网页 (web page)
- 网页之间相互连接

什么是网页 (web page)：

- 网页中包含多个对象 (object)，**每个对象都能通过URL寻址**

- 网页包含base HTML-file，其中有对于其他对象的引用的链接

> [!NOTE]
>
> URL格式：`scheme://host:port/path`
>
> - `scheme` 协议：如果是HTTP/HTTPS一般就直接省略
> - `host:port`：`port`一般省略了，和协议一样
> - `path` 路径：资源路径
>
> ![url](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/url.png)

> 网页中的对象包括：HHHTML file, JPEG image, Java applet, audio file

> HTTP协议默认端口号80，HTTPS协议默认端口号443。
>
> 在HTTP/HTTPS协议中，只有使用非默认端口时才需要手动写上端口号。

#### http

http全程 hypertext transfer protocol 超文本传输协议，是web的应用层协议，使用client-server架构。

- client - browser：请求、接收并展示web对象
- server - web server：响应客户的请求并发送对象

![http](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/http.png)

HTTP使用TCP作为传输层协议 (transport protocol)：

1. 客户端向服务器端口80发起TCP连接并创建socket
2. 服务器接受TCP连接
3. 浏览器 (http客户端) 和 web 服务器 (http服务器) 交换 http 信息
4. TCP连接关闭

> [!NOTE]
>
> **HTTP是无状态的 (stateless)：服务器不维护过去客户端请求的信息。**
>
> 有状态的协议非常复杂：
>
> - 过去的历史记录需要维护
> - 服务器/客户端失效会产生状态不一致，解决这种问题的代价高昂

### HTTP连接

#### non-persistent HTTP

每次TCP连接中只传送一个对象，随后TCP连接就会关闭。如果需要下载多个对象，则需要多次TCP连接。

Round Trip Time (RTT)：从客户端发送很小数据到服务器返回结果的时间。

**HTTP response time：$2RTT+ file \ transmission \ time$**

1. 1 RTT to initiate TCP connection with the server

2. 1 RTT for http request and first few bytes returned

3. transmission time for the whole pack of data from the server to the client

![non-persistent-http](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/non-persistent-http.png)

#### persistent HTTP

client-server之间的TCP连接一旦建立就保持住，然后传输多个对象。

- client遇到了需要索引的对象就立即发送请求
- **大约只需要1RTT来得到所有索引的对象**

### HTTP消息格式

HTTP/1.x消息的类型是ASCII，人能够直接阅读的格式。

#### request

![httprequest](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/httprequest.png)

HTTP请求的格式：

- method：`GET`, `POST`, `HEAD`, `PUT`, `DELETE`
- header lines：告诉服务器怎么处理这次请求
- entity body：承载客户端向服务器提交的内容，`POST`请求中需要

![httprequestformat](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/httprequestformat.png)

> - `HEAD`：只获取响应头，不返回响应体。查看文件是否存在、大小或最后修改时间，而不下载文件。
>
> - `PUT`：将请求体中的内容放到指定 URL，通常用于创建或整体替换资源。把一份用户资料保存到 `/users/42`。
>
> - `DELETE`：请求删除指定 URL 对应的资源。删除 `/users/42`。

有两种方式从客户端向服务器上传输入：

- `POST`请求：客户端需要上传的信息放在entity body中给服务器
- `GET`请求：上传内容通过URL中特定的字段

![getupload](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/getupload.png)

#### response

![httpresponse](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/httpresponse.png)

HTTP响应格式：

- protocol：使用的协议
- status code：`200`表示`OK`，`301`表示`Moved Permanently`，`400`表示`Bad Request`，`404`表示`Not Found`，`505`表示`HTTP Version Not Supported`
- status phrase：和status code一一对应
- header lines：响应携带的相关信息
- data：实际返回的响应数据

### Cookie

由于HTTP是无状态的 (stateless)，服务器不维护过去客户端的信息，所以诞生了cookie技术。

**Cookie的主要作用是让服务器在多次 HTTP 请求之间认出同一个客户端。**

- cookie信息被携带于HTTP request/response中的header lines
- cookie文件保存在客户端本地，被浏览器所管理

![cookie](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/cookie.png)

> 实际例子：
>
> 1. 浏览器提交账号密码
> 2. 服务器验证成功，在响应中发送：`Set-Cookie: session_id=abc123`
> 3. 浏览器保存这个 Cookie
> 4. 之后访问该网站时，浏览器在请求中带上：`Cookie: session_id=abc123`
> 5. 服务器根据 session_id 找到对应的登录状态

### Web Caches (Proxy Server)

代理服务器 (Proxy Server) ：在不访问原始服务器的前提下满足客户端HTTP请求的设计。

这么做的原因：

- 缩短客户端请求的响应时间
- 减少机构/组织的流量拥堵
- 在大范围内 (Internet) 实现有效的内容分发

流程：

1. 客户端向代理服务器发送HTTP请求
2. 如果请求内容在代理服务器上，直接将内容返回客户端
3. 如果请求内容不在代理服务器上，代理服务器向原始服务器请求并保存到代理服务器上，然后将内容返回客户端

![proxyserver](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/proxyserver.png)

> - Web Caches / Proxy Server同时充当客户端和服务器
>
> - Proxy Server一般由ISP安装，比如大学、公司等等

#### 条件性GET

Conditional GET：如果代理服务器上的数据已经是最新的，原始服务器不需要向代理服务器发送内容。

这么做的好处：

- 没有内容传输延迟
- 降低流量拥堵

流程：

1. 代理服务器在HTTP请求中申明已有缓存的日期
2. 原始服务器核查缓存是否是最新的
3. 如果是最新的，则原始服务器向代理服务器返回 `304 Not Modified`
4. 如果不是最新的，则原始服务器向代理服务器返回 `200 OK` 和实际的信息

![conditionalget](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/conditionalget.png)

## Email

### 电子邮件的组成

三个组成部分：

- 邮件客户端：用于读写邮件，与邮件服务器进行交互收发邮件
- 邮件服务器：存储发送给用户的邮件，存储等待发送的邮件
- 邮件传输协议 SMTP：邮件服务器之间传递消息使用的协议

![email](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/email.png)

### 协议

#### 邮件传送协议

邮件传送协议就是SMTP (Simple Mail Transfer Protocol)：

- SMTP协议使用TCP通信协议进行可靠的消息传输
- 直接传输：从发送服务器直接到接收服务器
- 三个传输过程：握手、消息传输、关闭
- 命令/响应交互模式 (和HTTP类似)：命令是ASCII文本，响应结果是状态码
- 信息只支持7位ASCII码

![emailscenario](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/emailscenario.png)

````shell
S: 220 hamburger.edu # TCP连接建立后服务器先发出220，表示SMTP服务已就绪
C: HELO crepes.fr # 客户端发送HELO并报上自己的主机名
S: 250  Hello crepes.fr, pleased to meet you # 服务器返回250确认HELO成功
C: MAIL FROM: <alice@crepes.fr> # 开始邮件投递并指定发件人
S: 250 alice@crepes.fr... Sender ok # 服务器返回250表示接受该发件人
C: RCPT TO: <bob@hamburger.edu> # 指定邮件收件人
S: 250 bob@hamburger.edu ... Recipient ok # 服务器返回250表示接受收件人
C: DATA # 表示开始实际发送内容
S: 354 Enter mail, end with "." on a line by itself # 服务器返回354表示客户端可以开始发送
C: Do you like ketchup?
C: How about pickles?
C: .
S: 250 Message accepted for delivery # 服务器返回250表示确认收到邮件
C: QUIT # 客户端接受SMTP会话
S: 221 hamburger.edu closing connection # 服务器返回221确认会话结束并关闭TCP连接
````

#### 邮件访问协议

邮件访问协议有：

- POP/POP3：用于授权、下载邮件
- IMAP：更多更复杂的功能，所有邮件都保存在服务器上，能够操纵服务器上存储的消息，让用户创建目录管理邮件，在多个客户端中保留用户状态之类的
- HTTP：网页浏览器上的QQ邮箱之类的

> - SMTP是邮件传输协议，用于在邮件服务器之间传递邮件
>
> - POP, IMAP是邮件访问协议，用于从邮件服务器获取邮件

##### POP3

![pop3](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/pop3.png)

POP3有两种模式：

- **download and delete** 模式：从服务器上获取邮件到客户端之后，服务器上的邮件就删除了
- **download and keep** 模式：从服务器上获取邮件到客户端之后，服务器上的邮件仍然保留

> 由于以前服务器的容量很小，所以采用**download and delete**模式，目前基本都是**download and keep**模式。

## DNS

### 什么是 DNS

DNS (Domain Name System)：

- 是一整套分布式数据库，许多域名服务器有层级地连接
- 是一种应用层协议，主机和域名服务器之间通信来解决域名和IP地址映射

### DNS 提供的服务

DNS 提供以下服务：

- 域名向IP地址的转换
- 给主机域名取别名
- 邮件服务器的别名
- 负载均衡，把访问同一个网站的请求分散给多台服务器处理

### 分布层次式的域名服务器

为什么不使用中心化的单一服务器，主要原因是难以扩大规模：

- 集中式的单点服务失败了的话，后果很严重
- 单个集中式的服务器难以对全球不同地区用户都提供低延迟服务
- 全球大量请求服务容易对单个服务器造成流量拥堵问题
- 单个服务器难以维护

![dns](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/dns.png)

> `www.amazon.com`查询过程：
>
> 1. 客户端先去 `root DNS server` 查找 `com DNS server` 
> 2. 客户端再去 `com DNS server` 查找 `amazon.com DNS server`
> 3. 客户端再去 `amazon.com DNS server` 查找 `www.amazon.com` 的 IP 地址

### 域名服务器的层次

不同层级的域名服务器：

- 根域名服务器：根据域名后缀，告诉解析器去问哪组顶级域名服务器
- 顶级域名服务器：管理 `.com`、`.org` 等顶级域的委派，委派解析器 `example.com` 的权威服务器
- 权威域名服务器：保存所管辖域名的正式 DNS 记录，例如返回 `www.example.com` 的 `A` 记录
- 本地域名服务器：通常是你的设备直接询问的递归解析器。有缓存就直接回答，缓存不够就代你去查，再把结果返回给你

> 本地域名服务器通常有缓存机制：
>
> - 本地域名服务器通常缓存顶级域名服务器中的内容，所以根域名服务器通常不会被访问
> - 缓存内容在一段时间内不用就会过期

有两种查询方式：

- 迭代式的查询：客户端先访问本地域名服务器，域名服务器再从根域名服务器到权威域名服务器一个一个去查找

- 递归式的查询：客户端先访问本地域名服务器，本地域名服务器去查询根域名服务器在继续深入，最后一次性返回给本地域名服务器

![iterative](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/iterative.png)

![recursive](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/recursive.png)

### DNS 记录与消息格式

#### 记录

DNS分布式域名服务器中存储资源记录 (Resource Record, RR)。

![dnsrr](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/dnsrr.png)

type有以下类型：

- `A`：`name` 是主机名，`value` 是ip地址
- `NS`：`name` 是域名，`value` 是域名主机名
- `CNAME`：`name` 是别名，`value` 是真实名字
- `MX`：`value` 是和 `name` 相关的邮件接收服务器

#### 消息格式

![dnsmessage](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/dnsmessage.png)

## P2P应用

### C-S与P2P架构的速度差异

服务器向 $N$ 个客户端传送大小为 $F$ 的文件：

- $u_s$：服务器上传文件的速度
- $u_i$：客户端上传文件的速度
- $d_i$：客户端下载文件的速度

![capacity](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/capacity.png)

C-S结构中：

1. 服务器线性地上传 $N$ 次文件，时长为 $N\frac{F}{u_s}$
2. 每个客户端同时下载一次文件，时长为 $\frac{F}{d_i}$

3. 总用时为 $max\{N\frac{F}{u_s}, \frac{F}{d_{min}}\}$

P2P结构中：

1. 服务器只用上传一次完整的文件，时长为 $\frac{F}{u_s}$
2. 每个客户端必须同时下载一次完整的文件，时长为 $\frac{F}{d_i}$
3. 不同的客户端之间上传交换不同的内容，时长为 $\frac{NF}{\sum{u_i} + u_s}$
4. 总时长为 $max\{\frac{F}{u_s}, \frac{F}{d_{min}}, \frac{NF}{\sum{u_i} + u_s}\}$

两者在大规模传输上的速度差异非常明显。

![capacitydifference](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/capacitydifference.png)

### BitTorrent

BitTorrent 是一种 P2P 文件分发协议。文件被切成多个块（chunks），peer 可以一边下载自己缺少的块，一边把已经收到的块上传给其他 peer。

- **Torrent 和 tracker**：torrent 指交换同一文件各个块的一组 peer。新 peer 向 tracker 注册并取得 peer 列表，然后与其中一部分建立连接。Tracker 帮忙发现 peer，文件块由 peer 之间传输。
- **请求块（rarest first）**：先了解相邻 peer 各自有哪些块，再优先请求自己缺少且在这些 peer 中最少见的块，避免稀有块因持有者离线而难以取得。
- **上传块（tit-for-tat）**：优先给当前向自己上传最快的 4 个 peer 发送块，每 10 秒重新评估。每 30 秒还会随机给另一个 peer 开放上传（optimistic unchoke），尝试发现更好的交换伙伴。

**Peer 可以随时加入或离开（churn）**。下载完成后，peer 可以离开，也可以继续留在 torrent 中给其他人上传。

## CDN

### 视频流（Video Streaming）

视频由连续播放的图像帧组成。编码可以压缩同一帧内的重复信息（空间冗余），也可以利用相邻帧的相似性（时间冗余）。编码码率可以固定（CBR），也可以随画面复杂度变化（VBR）。

**DASH（Dynamic Adaptive Streaming over HTTP）**：把视频切成多个片段，同一片段预先编码成不同码率的版本。客户端先获取清单文件（manifest），再按清单中的 URL 用 HTTP 请求片段，边下载边播放。客户端根据可用带宽和缓冲区状态决定何时请求、选哪个码率、从哪个可用节点下载。带宽变低时，可以改选较低码率以减少卡顿。

### 内容分发网络（CDN）

**CDN（Content Distribution Network）**在不同地区的节点保存内容副本，将用户引导到合适的节点下载。这样可以分散单台服务器的负载，缩短远端用户的访问路径。节点的选择可以考虑网络距离和拥塞情况。

- **Enter deep**：把较多节点部署到各地接入网络内部，让内容更靠近用户。
- **Bring home**：用数量较少、规模较大的集群，在接入网络附近提供服务。

![cdn](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/cdn.png)

> [!NOTE]
>
> 客户端通过 DNS 获得 CDN 节点的 IP，再向该节点发出 HTTP 请求。客户端取得 manifest 后，从 CDN 节点按 DASH 逐段下载。**CDN 解决从哪里取，DASH 解决每段取哪个码率的版本。**

## Socket Programming

Socket（套接字）是应用进程使用传输层服务的接口。应用通过 socket 读写数据，操作系统负责底层的网络传输。

![socket](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/socket.png)

### UDP Socket

UDP 提供无连接的数据报服务，发送前无需握手。每个数据报独立传输，可能丢失或乱序。

![socketprogrammingudp](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/socketprogrammingudp.png)

### TCP Socket

TCP 先建立连接，再提供可靠、有序的字节流。应用可以通过已连接的 socket 收发数据，每次发送时无需再指定对端地址。

![socketprogrammingtcp](/Users/yzhbradoodrrpurp/Desktop/Computer Networks/notes/resources/socketprogrammingtcp.png)
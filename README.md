# Packet Analysis Using Wireshark

Lab report capturing and reading five common protocols (ICMP, DNS, HTTP, TCP, TLS, DHCP, ARP and a plain-HTTP login) in Wireshark on Windows, using the command prompt to generate the traffic. Each step has the command, the Wireshark filter, the screenshots and what they show.

A Word version of the report is in [`Packet Analysis Using Wireshark redacted.docx`](<Packet Analysis Using Wireshark redacted.docx>).

## 1. ICMP Ping

ICMP is the protocol ping uses to check whether a host is reachable and how long a round trip takes. The sender transmits an Echo Request and the target answers with an Echo Reply.

Command: `ping -4 8.8.8.8`

![icmp ping command](images/01-icmp-ping-command.png)

*ping -4 8.8.8.8 sends four echo requests to Google's DNS server. All four were answered (0% loss) with an average round trip of 42 ms.*

![icmp wireshark](images/02-icmp-wireshark.png)

*Filter: icmp && ip.addr == 8.8.8.8. Each request leaves with TTL 128 (the Windows default) and each reply arrives with TTL 115, after passing through routers. A request and its reply share the same id and sequence number, and the details pane shows the Ethernet, IPv4 and ICMP layers.*

## 2. DNS

DNS translates names into IP addresses. The client sends a query (normally over UDP port 53) and the resolver replies with the matching records.

Command: `nslookup www.youtube.com 8.8.8.8`

![dns nslookup](images/03-dns-nslookup.png)

*nslookup www.youtube.com 8.8.8.8 asks Google's resolver (dns.google) for YouTube's addresses and gets back IPv6 (AAAA) and IPv4 (A) records. "Non-authoritative answer" means it came from the resolver's cache, not from YouTube's own name server.*

![dns wireshark](images/04-dns-wireshark.png)

*Filter: dns && ip.addr == 8.8.8.8. Three query/response pairs: 0x0001 is a PTR (reverse) lookup of 8.8.8.8 that returns dns.google, 0x0002 is an A query for IPv4, and 0x0003 is an AAAA query for IPv6. Each response carries the same transaction ID as its query. The command was run twice, and the second run returned a different set of YouTube addresses.*

## 3. HTTP

HTTP is how browsers and servers exchange web content. Over plain HTTP everything is sent unencrypted, so anyone on the path can read it. Here curl -I sends a HEAD request, which asks for the response headers only, not the page.

Command: `curl -4 -I http://example.com`

![http curl](images/05-http-curl.png)

*nslookup example.com finds the server addresses, then curl -4 -I http://example.com sends the request and prints the response headers: 200 OK, served by Cloudflare.*

![http wireshark](images/06-http-wireshark.png)

*Filter: http && (ip.addr == 172.66.147.243 || ip.addr == 104.20.23.154). Packet 31 is the HEAD request and packet 33 is the 200 OK reply from 104.20.23.154.*

![http request](images/07-http-request.png)

*The request packet in detail: method HEAD, URI /, version HTTP/1.1, Host example.com and User-Agent curl/8.22.0. Wireshark links it to its response in frame 33.*

![http response](images/08-http-response.png)

*The response packet in detail: status code 200 (OK), Server: cloudflare, Content-Type text/html and Connection: keep-alive. Wireshark shows the reply arriving about 18 ms after the request.*

### Login over plain HTTP

When a login form is submitted over plain HTTP, the browser sends the username and password in the body of a POST request with no encryption, so anyone who can capture the traffic can read them. This demo runs only on the local machine (login_demo.py on 127.0.0.1:8080) and uses fake credentials.

Command: `python login_demo.py`, then open `http://127.0.0.1:8080` and log in with fake details

![login page](images/27-login-page.png)

*The demo login page in the browser, served over plain HTTP. The password field shows dots, but that only hides it on screen, not on the network.*

![login wireshark](images/28-login-wireshark.png)

*Filter: http.request.method == POST, captured on the loopback interface (traffic that stays on the PC), so source and destination are both 127.0.0.1. Packet 30 is the POST /login request. The HTML Form URL Encoded section shows username = testuser and password = password1234 in readable text, because nothing encrypts it. Over HTTPS the same request would appear only as encrypted TLS Application Data.*

## 4. TCP

TCP gives HTTP a reliable connection. It opens with a three-way handshake, tracks data with sequence and acknowledgment numbers, and closes with FIN packets. This capture is the same curl request as the HTTP step.

Command: `curl -4 -I http://example.com` (same capture as HTTP)

![tcp wireshark](images/09-tcp-wireshark.png)

*Filter: tcp.port == 80 && ip.addr == 104.20.23.154. Packets 28-30 are the handshake (SYN, SYN-ACK, ACK). Packets 31 and 33 are the HTTP request and response with ACKs in between, and 34-36 close the connection (FIN/ACK from the client, FIN/ACK from the server, final ACK). The client port is 34669 and the server port is 80.*

![tcp syn](images/10-tcp-syn.png)

*The SYN packet: flags 0x002 (SYN), relative sequence number 0 and window size 65535. The options (maximum segment size, window scale, SACK, timestamps) are what the two sides negotiate for the connection.*

![tcp syn ack](images/11-tcp-syn-ack.png)

*The server's SYN-ACK: flags 0x012 (SYN, ACK). Its acknowledgment number is 1, which is the client's sequence number plus one, confirming the server received the SYN.*

![tcp fin ack](images/12-tcp-fin-ack.png)

*The client's FIN, ACK: flags 0x011, sequence 77, acknowledgment 320. The numbers add up: the client sent 76 bytes of request (sequence 1 to 77) and received 319 bytes of response (acknowledgment 320) before closing.*

## 5. TLS

TLS is the encryption layer under HTTPS. In the handshake the client and server agree on a version and cipher (Client Hello and Server Hello) and exchange keys. After that, all data is encrypted. This repeats the same request as the HTTP step, now over HTTPS on port 443.

Command: `curl -4 -vI https://example.com`

![tls curl](images/13-tls-curl.png)

*curl -4 -vI https://example.com repeats the request over HTTPS. The verbose output shows curl connecting to 172.66.147.243 on port 443 and then sending the same HEAD request, now inside the encrypted connection.*

![tls wireshark](images/14-tls-wireshark.png)

*Filter: tls && ip.addr == 172.66.147.243. The Client Hello shows SNI=example.com in plain text, the Server Hello follows, and everything after that is Application Data, which is encrypted. The packets are labelled TLSv1.3.*

![tls client hello](images/15-tls-client-hello.png)

*The Client Hello: the client offers 21 cipher suites, starting with the TLS 1.3 ones (TLS_AES_256_GCM_SHA384, CHACHA20_POLY1305_SHA256, AES_128_GCM_SHA256). The TLS 1.0 and 1.2 version fields are kept for compatibility, and the client also sends a random value and a session ID.*

![tls server hello](images/16-tls-server-hello.png)

*The Server Hello: the server picked TLS_AES_256_GCM_SHA384, and the supported_versions extension confirms TLS 1.3. It also sends its key share (x25519) for the key exchange. The Change Cipher Spec record is a compatibility leftover, and from here the traffic is encrypted.*

## 6. DHCP

DHCP is how a device gets its network settings (IP address, subnet mask, default gateway and DNS servers) when it joins a network. The exchange has four steps, known as DORA: Discover, Offer, Request, Acknowledge.

Command: `ipconfig /release` then `ipconfig /renew` (run as administrator)

![dhcp ipconfig release](images/17-dhcp-ipconfig-release.png)

*ipconfig /release gives up the current lease: the Wi-Fi adapter's IPv4 address is gone from the output. IPv6 addresses and local IPs are redacted.*

![dhcp ipconfig renew](images/18-dhcp-ipconfig-renew.png)

*ipconfig /renew asks the DHCP server for a new lease. The Wi-Fi adapter has an IPv4 address again, a subnet mask of 255.255.255.0 and the router as its default gateway.*

![dhcp wireshark](images/19-dhcp-wireshark.png)

*Filter: dhcp && dhcp.id == 0xa8e26758. The four DORA packets share one transaction ID. The Discover and Request leave from 0.0.0.0 (the client has no address yet) to 255.255.255.255 (broadcast, meaning everyone on the network), and the Offer and ACK come from the router.*

![dhcp discover](images/20-dhcp-discover.png)

*The Discover packet (Boot Request): all the client's IP fields are 0.0.0.0, the Broadcast flag is set, and the client sends its MAC address (redacted) plus options such as its host name and a Parameter Request List of the settings it wants.*

![dhcp offer](images/21-dhcp-offer.png)

*The Offer packet (Boot Reply): "Your (client) IP address" is the address the router is offering. The options carry the DHCP server identifier (the router), the lease time, the subnet mask, the router and the DNS server.*

## 7. ARP

ARP finds the MAC address (the hardware address of a network card) that belongs to an IP address on the local network. Devices on the same network deliver data by MAC address, so before the PC can talk to the router it asks: who has this IP?

Command: `arp -d *` then `ping <router IP>`

![arp clear cache](images/22-arp-clear-cache.png)

*arp -d * clears the ARP cache, the table of IP-to-MAC pairs the PC remembers, so the PC has to ask again.*

![arp ping router](images/23-arp-ping-router.png)

*Pinging the router (192.168.x.1) forces the PC to look up the router's MAC address first. All four replies came back (0% loss) in 3-8 ms with TTL 64.*

![arp wireshark](images/24-arp-wireshark.png)

*Filter: arp. Packet 2515 is the request "Who has 192.168.x.1? Tell 192.168.x.101", sent to Broadcast (everyone). Packet 2516 is the reply from the router, "192.168.x.1 is at" its MAC address, sent only to the client. The ARP Probe packets for 169.254.24.241 were sent while the PC had no DHCP address after the release. MAC addresses are redacted.*

![arp request](images/25-arp-request.png)

*The ARP request in detail: Opcode 1 (request). The sender gives its own MAC and IP and asks about the Target IP (the router). The Target MAC is all zeros because that is the unknown it is asking for.*

![arp reply](images/26-arp-reply.png)

*The ARP reply: Opcode 2 (reply). The router, as the sender, now supplies its own MAC address in answer, and the target is the client that asked.*

## Key takeaways

- Anything sent over plain HTTP, including a login password, is readable by anyone who can capture the traffic. HTTPS (TLS) encrypts it, which is why logins must use HTTPS.
- DHCP gives a device its IP address, subnet mask, gateway and DNS server through the four-step DORA exchange, using broadcasts because the client has no address yet.
- ARP maps an IP address to a MAC address on the local network: a broadcast question ("who has this IP?") and a direct answer ("it's at this MAC").
- ICMP checks reachability and latency, and the TTL shows how many hops a packet has left.
- DNS queries are visible on the network: PTR is a reverse lookup, A returns IPv4 addresses and AAAA returns IPv6 addresses.
- Plain HTTP is fully readable on the wire, while HTTPS hides the content after the TLS handshake.
- TCP opens with SYN, SYN-ACK, ACK and closes with FIN/ACK, and sequence and acknowledgment numbers keep the data in order.
- Even with TLS 1.3, the server name (SNI) in the Client Hello is visible, so an observer can see which site is visited but not what is sent.

## Privacy

Screenshots were redacted before publishing: Windows username, local IP (shown as `192.168.x.x`), MAC addresses and the network interface ID. The raw `.pcapng` captures are not included.

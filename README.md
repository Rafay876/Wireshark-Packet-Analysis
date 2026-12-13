# Packet Analysis Using Wireshark

Lab report capturing and reading five common protocols in Wireshark on a Windows machine, using the command prompt to generate the traffic.

| Step | Protocol | Command | Wireshark filter |
|---|---|---|---|
| 1 | ICMP | `ping -4 8.8.8.8` | `icmp && ip.addr == 8.8.8.8` |
| 2 | DNS | `nslookup www.youtube.com 8.8.8.8` | `dns && ip.addr == 8.8.8.8` |
| 3 | HTTP | `curl -4 -I http://example.com` | `http && (ip.addr == <server IPs>)` |
| 4 | TCP | `curl -4 -I http://example.com` | `tcp.port == 80 && ip.addr == <server IP>` |
| 5 | TLS | `curl -4 -vI https://example.com` | `tls && ip.addr == <server IP>` |

## What the captures show

- ICMP: each echo request has a matching reply. The TTL drops from 128 (sent) to 115 (received).
- DNS: a UDP query to port 53 returns A (IPv4) and AAAA (IPv6) records.
- HTTP: the HEAD request and the 200 OK response are readable in plain text.
- TCP: the connection opens with SYN, SYN-ACK, ACK and closes with FIN/ACK from each side.
- TLS: TLS 1.3 handshake with the SNI visible in the Client Hello. After the hellos, everything is encrypted Application Data.

## Privacy

Screenshots were redacted before publishing: Windows username, local IP (shown as `192.168.x.x`), MAC addresses and the network interface ID. Raw `.pcapng` captures are not included.

## Report

See `Packet Analysis Using Wireshark redacted.docx`.

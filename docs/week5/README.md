# Week 05: Programmable Data Planes

## Wrap Up

### Question 1
**In Step 3 you changed s2's behaviour without recompiling. Name two more things you could change that way, and two that would need a new program.**

Two more things that can be changed without recompiling are adding or deleting table entries and changing the output port of an existing table entry. These changes can be made through the switch CLI while the program is running.

Two things that require recompiling are adding a new header field and changing the parser states to recognise a new packet format. Changing the actions or forwarding logic in the P4 program also requires recompilation.

### Question 2
**Why did the packet in Step 4 reach h3 and not h2 — and why did it still carry the tunnel header?**

The packet reached h3 because the ingress control was still using the IPv4 forwarding table. The destination IP address was 10.98.0.3, which belongs to h3, even though the tunnel destination ID was 2 for h2. The tunnel header was still carried because the deparser was updated to emit the tunnel header after the Ethernet header.

### Question 3
**Why did the tunnelled packet in Step 5 arrive with TTL 64, when the pings' replies had TTL 62?**

The tunnelled packet arrived with TTL 64 because the myTunnel_forward action did not decrease the IPv4 TTL. It only forwarded the packet using the tunnel destination ID. For normal IPv4 packets, the ipv4_forward action decreases the TTL by 1 at each switch. Since the ping packets passed through two switches, their TTL decreased from 64 to 62.

### Question 4
**Across Steps 4–6, which mistakes did the compiler warn you about, and which did it miss? What does that tell you about testing P4 programs?**

In Step 4, the compiler warned that the myTunnel_exact table was unused because the ingress control had not applied it yet. After the tunnel table was added to the ingress control in Step 5, the warning disappeared.

In Step 6, the packet.emit(hdr.myTunnel) line was commented out. However, the compiler did not warn about this because the code was still valid and could be compiled. The packet was not forwarded correctly because the tunnel header was missing when it left the switch.

This shows that the compiler can detect some problems, but it cannot detect every mistake in the program's behaviour. Therefore, testing is important. Checking switch logs and sending packets through the network helps identify problems that the compiler may miss.


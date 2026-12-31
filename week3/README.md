# Week 03: Inside the Forwarding Path

## Understanding

### Question 1
**Why did traffic to h2 and to h3 take different paths, even though both are in 10.NN.32.0/20?**

Traffic to h2 and h3 took different paths because the router used longest-prefix match. The destination of h2 matched both the /24 and /20 routes, so the more specific /24 route was selected through r2. The destination of h3 only matched the /20 route, so the traffic was forwarded through r3.

### Question 2
**What changed when you deleted r1's /24 route, and why did h2 stay reachable?**

When I deleted r1's /24 route, traffic to h2 used the less specific /20 route through r3 instead. H2 stayed reachable because the /20 route was still available as a fallback route.

### Question 3
**Why did hop 3 on the way to h3 show r2's address on the r1–r2 link rather than the r3–r2 link? What does that tell you about the path replies take? In IPv6 (Step 9), hop 3 showed a different address: which one, and which of the two is more useful when you're tracing a path?**

Hop 3 showed 10.98.12.2, which is r2's address on the r1–r2 link, even though the original packet arrived through the r3–r2 link. This happens because r2 chooses the source address for its traceroute reply based on the return route to the sender. It shows that the reply may use a different interface address from the original packet.

In IPv6, hop 3 showed fd00:2598:23::2, which is r2's address on the r2–r3 link. This address is more useful for identifying the link through which the original packet reached r2, while the IPv4 reply shows the address selected for the return path.

### Question 4
**Explain the routing loop: what each router did with the packet, and what eventually stopped it.**

A routing loop happened because r1 forwarded the packet to r2, but r2 forwarded it back to r1 instead of sending it to the destination. The routers continued forwarding the packet between each other. Eventually, the TTL reached zero, so the packet was discarded and the loop stopped.

### Question 5
**A hardware router does this same lookup in a TCAM. Why does longest-prefix match need ternary matching, and what limits how many routes the router can hold?**

Longest-prefix match needs ternary matching because TCAM supports three values: 0, 1 and don't care. The don't-care value allows the router to match different prefix lengths. The number of routes a router can hold is limited by its TCAM capacity, memory size and hardware resources.

### Question 6
**In Week 1, nobody configured the switch, yet every host could reach every other. Here, nothing worked until you added routes. What was the control plane in each lab — and what would it be in a real network of 40 routers?**

In Week 1, the switch automatically learned MAC addresses by observing incoming frames and building its forwarding table. In Week 3, I manually configured the routes, so I acted as the control plane. In a real network of 40 routers, a dynamic routing protocol such as OSPF would be more suitable because it can automatically calculate routes and update them when network links change.

### Question 7
**What did describing the routes as data, and checking them with check_paths(), catch that typing routes by hand didn't? Use your check-loop.txt and check-missing.txt. What could your check still miss?**

Describing routes as data in a YAML file allowed me to check the routing configuration before applying it. The check-loop.txt showed routing loops, such as r1 forwarding to r2 and r2 forwarding back to r1. The check-missing.txt showed missing routes when a router had no route to the destination. These checks helped detect configuration problems before running the network. However, they could still miss real network problems such as a physical link failure, packet loss or congestion.
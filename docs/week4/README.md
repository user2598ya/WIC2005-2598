# Week 04: Control Plane Separation and OpenFlow

## Wrap Up

### Question 1
**Why did the first firewall rule in Step 3 have no effect, and why does blocking h1 → h3 also break h3 → h1?**

The first firewall rule had no effect because it had the same default priority (32768) as the forwarding rule. Therefore, the switch could not guarantee which rule would be applied first. We fixed this by giving the firewall rule a higher priority of 40000. Blocking h1 → h3 also breaks h3 → h1 because the ICMP reply from h1 to h3 matches the same firewall rule and is dropped by the switch.

### Question 2
**In Step 5, why did one conversation survive the controller failure and another didn't?**

An existing conversation can continue because its forwarding rule is already installed in the switch, so it does not need to contact the controller again. However, a new conversation needs the controller to process the packet and install a forwarding rule. When the controller fails, new packets without matching rules are dropped. The existing rules may also expire after their idle timeout.

### Question 3
**Secure or standalone: which would you choose for a campus network, and what does the other one cost you?**

I would choose secure mode for a campus network because it allows the controller to manage network traffic and prevents the switch from forwarding packets without valid flow rules. This provides better centralised control and security. However, the disadvantage is that network communication may stop when the controller fails. Standalone mode provides better availability because the switch can continue forwarding traffic without the controller, but it reduces centralised control and may allow traffic that does not follow the intended network policies.
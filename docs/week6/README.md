# Week 06: Virtualisation, Overlays and Software Forwarding

## Wrap Up

### Question 1
**List the Linux building blocks behind one Mininet host and one Mininet cable.**

A Mininet host is a Linux process that runs inside its own network namespace. The network namespace gives each host its own isolated network environment.

A Mininet cable is created using a virtual Ethernet (veth) pair. The two ends are connected back-to-back, where one end is placed inside the host's namespace and the other end is connected to the switch. The switch uses a Linux bridge to forward packets between the hosts.

Therefore, Mininet uses network namespaces, veth pairs and Linux bridges to build a virtual network.

### Question 2
**Show your MTU and throughput measurements for underlay and overlay, and explain the 50-byte difference header by header. Why does the same tunnel cost 70 bytes over IPv6?**

### Question 3
**Why did small pings keep working during the MTU mismatch while TCP almost stopped?**

Small pings continued working because their packet sizes were below the reduced MTU limit, so they could still pass through the network. However, larger packets exceeded the MTU and were dropped.

TCP was affected because it sends data in multiple segments. When packets were too large and got dropped, TCP experienced packet loss and retransmissions. This caused the transfer speed to decrease significantly.

This problem is called an MTU black hole because small packets can pass through while larger packets are dropped.

### Question 4
**What does a Docker container have that a Mininet host doesn't?**

A Docker container has its own filesystem image and process namespace, in addition to network isolation. For example, the Alpine container used in the lab had its own Alpine Linux filesystem and could only see its own processes.

A Mininet host mainly runs as a process inside its own network namespace. It does not automatically have a separate filesystem image like a Docker container.

### Question 5
**Compare this VXLAN tunnel with your Week 5 P4 tunnel: how many bytes each adds, which devices on the path must understand it, and what stops a packet looping forever.**
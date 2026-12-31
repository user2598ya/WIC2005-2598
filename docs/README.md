# Week 02: Engineering Foundations for Network Programmability

## Wrap Up

### Question 1
**What's the difference between the network's data model and its serialisation? Use your YAML and JSON files as the example.**

The difference between a data model and serialisation is that a data model describes how the network information is structured, while serialisation describes how the information is written and stored in a particular format. In this lab, the data model contains information about hosts, switches, IP addresses and links. YAML in topology.yaml and JSON in topology.json are two different formats used to represent this information. Both formats can represent the same data model even though their syntax is different.

### Question 2
**Why was it better to catch the duplicate addresses in check() than with pingall? And what did IPv6 notice that IPv4 didn't?**

It was better to catch duplicate addresses using check() because it can detect errors in the network configuration before building the network. In my assignment, check() detected duplicate IPv4 and IPv6 addresses, while pingall only tests whether hosts can communicate with each other. IPv6 detected the duplicate address using Duplicate Address Detection (DAD) and marked it as dadfailed. However, IPv4 allowed the duplicate address to be added as a secondary address without automatically rejecting it.

### Question 3
**What does git diff give you that copying files into folders named topology-v2-final doesn't?**

The difference is that git diff shows the exact changes made between file versions, including lines that were added, removed or modified. It helps me review my changes and identify mistakes before committing them. However, copying files into folders named topology-v2-final requires me to compare the files manually, making it harder to track exactly what has changed. Git makes it easier to review and manage different versions of my network configuration.

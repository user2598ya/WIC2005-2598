# Week 08: Model-Driven Programmability: YANG

## 1. Lab Wrap Up

### Question 1
**Why is an interface's type an identityref, not an enumeration? What can IANA do without changing ietf-interfaces?**

The interface `type` uses `identityref` instead of an enumeration because new interface types can be added without modifying the original YANG module.

IANA can define additional interface types in its own module by creating new identities derived from the existing base identity. This allows `ietf-interfaces` to support new interface types without changing its original definition.

### Question 2
**Why is IPv4 added to interfaces by a separate module's augment, rather than written into ietf-interfaces?**

IPv4 is added through a separate module, ietf-ip, using augment because it allows the original ietf-interfaces module to remain independent of IP-specific configuration.

This makes the model more modular and reusable. Other modules can extend the interface model with additional features without modifying the original module.

### Question 3
**interfaces.json is valid as configuration and invalid as a device's full data. What's missing, and who supplies it?**

interfaces.json contains configuration data but is missing operational state information such as oper-status and if-index.

This information is supplied by the network device itself because it represents the actual operational condition of its interfaces. Therefore, the configuration is valid, but it is incomplete as the device's full operational data.

### Question 4
**Which mistakes does pyang --strict find, and which only yanglint? Why can't pyang find the second kind?**

pyang --strict detects problems in the YANG module itself, such as syntax errors, invalid statements, missing required definitions and modelling errors.

On the other hand, yanglint checks whether actual JSON or XML data follows the rules defined in the YANG model, such as invalid values, missing mandatory nodes and violations of constraints.

pyang cannot detect these data validation errors because it checks the YANG schema rather than validating actual configuration data.

### Question 5
**Which breaking change did --check-update-from miss? What would have caught it?**

pyang --check-update-from missed the breaking change when the minimum passphrase length was increased from 8 to 12 characters.

It still reported COMPATIBLE, even though existing configurations with passphrases between 8 and 11 characters would become invalid.

This could have been caught by using yanglint to validate existing configuration data against the updated YANG model. For example, a configuration containing a 9-character passphrase would be rejected.


## G5 - Explain It

### Question 1
**Which rules could you not express in YANG, or only awkwardly? Where should they live instead, and why there? (Try 10.NN.40.5/24 — a prefix with host bits set — against your model, and against the lab API.)**

One rule that is difficult to express in YANG is checking whether an IPv4 prefix has host bits set. For example, 10.98.40.5/24 is not a valid network address because the host bits are not zero.

My YANG model checks whether the address starts with 10.98. and whether the prefix length is at least /16. However, it does not fully check whether the address is a valid network address.

This rule is better handled by the application or API because it can use IP address validation libraries to check the network address properly.

### Question 2
**Your address rule is about your own block. How would one model, shared by the whole class, express "addresses from the owner's block"?**

A shared model could include an additional field to store the owner's assigned IPv4 block. The source and destination addresses could then be checked against that block.

For example, my block is 10.98.0.0/16, while another student may have a different block. This allows the same YANG model to be used by everyone without hardcoding one student's address block.

### Question 3
**In Week 7's lab API, which data would be config false if it had a YANG model? Name three things.**

Three examples are device status, last-seen time and device uptime. These values are generated from the actual device or system rather than configured by the user. Therefore, they should be marked as config false because they represent operational data.

### Question 4
**Week 7's API answered a bad VLAN with a 422. If the API validated against your model, what would that answer tell the client that it can't now?**

If the API validated the configuration against my YANG model, it could identify exactly which rule was violated. For example, it could tell the client that the VLAN ID is outside the allowed range or that the VLAN name contains invalid characters. This would help the client understand the specific reason for the validation failure instead of only receiving a general HTTP 422 response.

### Question 5
**Which change in G4 would break your sync.py, or someone else's client — and why didn't yours?**

Making the location field mandatory would break older clients because they may not provide this field when creating a VLAN. However, my sync.py would not break because the location field is optional in my revised YANG model. Therefore, existing configurations can still be used without providing a location.

### Question 6
**Your network later gains a measured value for each entry, such as the round-trip time to a server. Is it configuration or state? How is that marked in YANG, and which NMDA datastore would you read it from?**

The round-trip time is considered operational state because it is measured by the network rather than configured by the user. In YANG, it is marked using config false. I would read this value from the Operational datastore because it contains the actual state reported by the device.

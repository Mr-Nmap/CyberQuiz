"""
Ergänzt die wichtigsten fehlenden Security+ Begriffe im Glossar
"""

# Die wichtigsten fehlenden Akronyme und Begriffe
new_entries = """

|ASLR|Address Space Layout Randomization - A security technique that randomizes the memory addresses used by system and application processes to make it harder for attackers to predict target addresses for exploits.|
|BYOD|Bring Your Own Device - A security framework and policy that allows employees to use their personal devices (smartphones, tablets, laptops) to access corporate networks and data.|
|CASB|Cloud Access Security Broker - Enterprise management software designed to mediate access to cloud services by users across all types of devices, providing visibility, compliance, data security, and threat protection.|
|CCPA|California Consumer Privacy Act - A state statute intended to enhance privacy rights and consumer protection for residents of California, USA.|
|CCTV|Closed-Circuit Television - A video surveillance system used for security monitoring where signals are transmitted to a specific, limited set of monitors.|
|CHAP|Challenge-Handshake Authentication Protocol - An authentication protocol that uses a three-way handshake to verify the identity of a client to a server.|
|CISO|Chief Information Security Officer - The executive responsible for an organization's information and data security.|
|CRL|Certificate Revocation List - A list of digital certificates that have been revoked by the issuing Certificate Authority before their scheduled expiration date.|
|CSR|Certificate Signing Request - A block of encoded text that is given to a Certificate Authority when applying for an SSL/TLS certificate.|
|CSRF|Cross-Site Request Forgery - A type of attack that forces an end user to execute unwanted actions on a web application in which they're currently authenticated.|
|CVE|Common Vulnerabilities and Exposures - A list of publicly disclosed cybersecurity vulnerabilities and exposures maintained by MITRE Corporation.|
|CVSS|Common Vulnerability Scoring System - A free and open industry standard for assessing the severity of computer system security vulnerabilities.|
|DAST|Dynamic Application Security Testing - A testing methodology that examines an application while it is running to find security vulnerabilities.|
|DHCP|Dynamic Host Configuration Protocol - A network management protocol used to automatically assign IP addresses and other network configuration parameters to devices on a network.|
|DMARC|Domain-based Message Authentication, Reporting, and Conformance - An email authentication protocol that uses SPF and DKIM to determine the authenticity of an email message.|
|DMZ|Demilitarized Zone - A physical or logical subnetwork that contains and exposes an organization's external-facing services to an untrusted network, usually the Internet.|
|DRP|Disaster Recovery Plan - A documented process or set of procedures to recover and protect a business IT infrastructure in the event of a disaster.|
|EDR|Endpoint Detection and Response - A cybersecurity technology that continuously monitors end-user devices to detect and respond to cyber threats like ransomware and malware.|
|FDE|Full Disk Encryption - A security measure that encrypts all data on a hard drive, including the operating system, to protect against unauthorized access.|
|FIM|File Integrity Monitoring - A security process that validates the integrity of operating system and application software files by comparing their current state to a known, good baseline.|
|GDPR|General Data Protection Regulation - A regulation in EU law on data protection and privacy in the European Union and the European Economic Area.|
|HIDS|Host-based Intrusion Detection System - An intrusion detection system that monitors and analyzes the internals of a computing system rather than network traffic.|
|HIPS|Host-based Intrusion Prevention System - A system that monitors a single host for suspicious activity by analyzing events occurring within that host.|
|HIPAA|Health Insurance Portability and Accountability Act - US legislation that provides data privacy and security provisions for safeguarding medical information.|
|IAM|Identity and Access Management - A framework of policies and technologies for ensuring that the right users have appropriate access to technology resources.|
|IDS|Intrusion Detection System - A device or software application that monitors a network or systems for malicious activity or policy violations.|
|IPS|Intrusion Prevention System - A network security tool that continuously monitors network traffic for suspicious activity and takes action to prevent it.|
|IRP|Incident Response Plan - A set of instructions to help IT staff detect, respond to, and recover from network security incidents.|
|LEAP|Lightweight Extensible Authentication Protocol - A Cisco proprietary version of EAP developed to address deficiencies in TKIP.|
|MFA|Multi-Factor Authentication - An authentication method that requires the user to provide two or more verification factors to gain access to a resource.|
|MTBF|Mean Time Between Failures - The predicted elapsed time between inherent failures of a mechanical or electronic system during normal operation.|
|MTTR|Mean Time To Repair - A measure of the average time required to repair a failed component or device.|
|NAC|Network Access Control - An approach to network security that attempts to unify endpoint security technology, user or system authentication, and network security enforcement.|
|NDA|Non-Disclosure Agreement - A legal contract between at least two parties that outlines confidential material, knowledge, or information that the parties wish to share with one another for certain purposes, but wish to restrict access to.|
|NGFW|Next-Generation Firewall - A network security device that provides capabilities beyond a traditional, stateful firewall, including application awareness and control, integrated intrusion prevention, and cloud-delivered threat intelligence.|
|NIPS|Network Intrusion Prevention System - A network security technology that examines network traffic flows to detect and prevent vulnerability exploits.|
|OCSP|Online Certificate Status Protocol - An Internet protocol used for obtaining the revocation status of an X.509 digital certificate.|
|PAM|Privileged Access Management - A cybersecurity strategy comprising people, processes and technology to control, monitor, secure and audit all human and non-human privileged identities and activities across an enterprise IT environment.|
|PCI DSS|Payment Card Industry Data Security Standard - An information security standard for organizations that handle branded credit cards from the major card schemes.|
|PEAP|Protected Extensible Authentication Protocol - A protocol that encapsulates EAP within an encrypted and authenticated TLS tunnel.|
|PII|Personally Identifiable Information - Any data that could potentially identify a specific individual, such as name, social security number, or biometric records.|
|PKI|Public Key Infrastructure - A set of roles, policies, hardware, software and procedures needed to create, manage, distribute, use, store and revoke digital certificates and manage public-key encryption.|
|RADIUS|Remote Authentication Dial-In User Service - A networking protocol that provides centralized Authentication, Authorization, and Accounting management for users who connect and use a network service.|
|RBAC|Role-Based Access Control - An approach to restricting system access to authorized users based on their role within an organization.|
|RDP|Remote Desktop Protocol - A proprietary protocol developed by Microsoft which provides a user with a graphical interface to connect to another computer over a network connection.|
|RPO|Recovery Point Objective - The maximum targeted period in which data might be lost from an IT service due to a major incident.|
|RTO|Recovery Time Objective - The targeted duration of time within which a business process must be restored after a disaster to avoid unacceptable consequences.|
|SAML|Security Assertion Markup Language - An open standard for exchanging authentication and authorization data between parties, particularly between an identity provider and a service provider.|
|SASE|Secure Access Service Edge - A cloud-based security model that bundles software-defined networking with network security functions and delivers them from a single service provider.|
|SCAP|Security Content Automation Protocol - A suite of specifications that standardize the format and nomenclature by which security software products communicate software flaw and security configuration information.|
|SCEP|Simple Certificate Enrollment Protocol - A protocol that makes issuing and revoking digital certificates easier and more scalable.|
|SD-WAN|Software-Defined Wide Area Network - An approach to network connectivity that leverages software-defined networking technology to distribute network traffic across a wide area network.|
|SIEM|Security Information and Event Management - A security solution that provides real-time analysis of security alerts generated by applications and network hardware.|
|SLA|Service Level Agreement - A commitment between a service provider and a client that defines the level of service expected from the service provider.|
|SMTP|Simple Mail Transfer Protocol - An Internet standard communication protocol for electronic mail transmission.|
|SNMP|Simple Network Management Protocol - An Internet Standard protocol for collecting and organizing information about managed devices on IP networks.|
|SOAR|Security Orchestration, Automation and Response - A collection of software solutions and tools that allow organizations to streamline security operations.|
|SOC|Security Operations Center - A centralized unit that deals with security issues on an organizational and technical level.|
|SOW|Statement of Work - A document that defines project-specific activities, deliverables, and timelines for a vendor providing services to a client.|
|SPF|Sender Policy Framework - An email authentication method designed to detect forging sender addresses during the delivery of the email.|
|SQL|Structured Query Language - A domain-specific language used in programming and designed for managing data held in a relational database management system.|
|SSH|Secure Shell - A cryptographic network protocol for operating network services securely over an unsecured network.|
|SSL|Secure Sockets Layer - A standard security technology for establishing an encrypted link between a server and a client (deprecated, replaced by TLS).|
|SSO|Single Sign-On - An authentication scheme that allows a user to log in with a single ID and password to access multiple related, yet independent, software systems.|
|TACACS+|Terminal Access Controller Access-Control System Plus - A protocol developed by Cisco that provides centralized validation of users attempting to gain access to network devices.|
|TLS|Transport Layer Security - A cryptographic protocol designed to provide communications security over a computer network, successor to SSL.|
|TPM|Trusted Platform Module - A specialized chip on an endpoint device that stores RSA encryption keys specific to the host system for hardware authentication.|
|TOTP|Time-based One-Time Password - A computer algorithm that generates a one-time password that uses the current time as a source of uniqueness.|
|UAT|User Acceptance Testing - The last phase of software testing where actual users test the software to ensure it can handle required tasks in real-world scenarios.|
|UPS|Uninterruptible Power Supply - An electrical apparatus that provides emergency power to a load when the input power source fails.|
|URL|Uniform Resource Locator - A reference to a web resource that specifies its location on a computer network and a mechanism for retrieving it.|
|USB|Universal Serial Bus - An industry standard that establishes specifications for cables, connectors and protocols for connection, communication and power supply between computers and devices.|
|VDI|Virtual Desktop Infrastructure - A technology that hosts a desktop operating system on a centralized server in a data center.|
|VLAN|Virtual Local Area Network - A logical group of workstations, servers and network devices that appear to be on the same LAN despite their geographical distribution.|
|VPN|Virtual Private Network - A technology that creates a safe and encrypted connection over a less secure network, such as the Internet.|
|WAF|Web Application Firewall - A specific form of application firewall that filters, monitors, and blocks HTTP traffic to and from a web application.|
|WPA|Wi-Fi Protected Access - A security protocol developed to secure wireless computer networks, successor to WEP.|
|WPA2|Wi-Fi Protected Access 2 - The second generation of WPA security protocol, providing stronger data protection and network access control.|
|WPA3|Wi-Fi Protected Access 3 - The third generation of WPA security protocol, providing enhanced security features over WPA2.|
|XSS|Cross-Site Scripting - A type of security vulnerability typically found in web applications that enables attackers to inject client-side scripts into web pages viewed by other users.|
|ZTNA|Zero Trust Network Access - A security framework that requires all users, whether inside or outside the organization's network, to be authenticated, authorized, and continuously validated.|

"""

# Lese aktuelles Glossar
with open('data/Security+ Glossar.md', 'r', encoding='utf-8') as f:
    current_glossar = f.read()

# Finde die Position wo neue Einträge eingefügt werden sollen
# Füge am Ende vor dem letzten Abschnitt ein
lines = current_glossar.split('\n')

# Finde den letzten Buchstaben-Header
last_header_index = -1
for i in range(len(lines) - 1, -1, -1):
    if lines[i].strip() and len(lines[i].strip()) == 1 and lines[i].strip().isalpha():
        last_header_index = i
        break

# Füge neue Einträge vor dem letzten Header ein
if last_header_index > 0:
    # Füge nach dem vorletzten Abschnitt ein
    insert_position = last_header_index
    new_lines = lines[:insert_position] + new_entries.strip().split('\n') + [''] + lines[insert_position:]
else:
    # Füge am Ende an
    new_lines = lines + [''] + new_entries.strip().split('\n')

# Schreibe aktualisiertes Glossar
with open('data/Security+ Glossar.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(new_lines))

print("✅ Security+ Glossar erfolgreich ergänzt!")
new_terms = [l for l in new_entries.split('\n') if l.strip().startswith('|')]
print(f"📝 {len(new_terms)} neue Begriffe hinzugefügt")
print("\nHinzugefügte Begriffe:")
for line in new_entries.split('\n'):
    if line.strip().startswith('|') and not line.strip().startswith('|---'):
        term = line.split('|')[1] if '|' in line else ''
        if term:
            print(f"  - {term}")

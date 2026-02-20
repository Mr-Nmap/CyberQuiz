"""
Korrigiert Explanations - BATCH 1 von 4 (Fragen 1-30 aus suspicious_explanations.json)
"""
import json
import shutil
from datetime import datetime

questions_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
suspicious_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\Tools\suspicious_explanations.json"

# Backup erstellen
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = questions_path.replace('.json', f'_backup_batch1_{timestamp}.json')
shutil.copy2(questions_path, backup_path)
print(f"💾 Backup erstellt: {backup_path}\n")

# Lade Daten
with open(questions_path, 'r', encoding='utf-8') as f:
    questions = json.load(f)

with open(suspicious_path, 'r', encoding='utf-8') as f:
    suspicious = json.load(f)

# Erstelle ID-Mapping
q_map = {q['question_number']: q for q in questions}

# Batch 1: Erste 30 verdächtige Fragen
batch = suspicious[:30]

print("=" * 80)
print(f"🔧 BATCH 1/4: Korrigiere {len(batch)} Explanations")
print("=" * 80)

# Neue Explanations für Batch 1
new_explanations = {
    90: """Impersonating is the social engineering technique where an attacker pretends to be someone else, particularly someone with authority or trust, to manipulate victims into complying with requests. In this scenario, the attacker poses as the Chief Executive Officer (CEO) to exploit the employee's trust in authority figures and their reluctance to question executive directives.

This attack leverages:
1. Authority bias - employees are conditioned to follow executive orders
2. Urgency - the direct call creates pressure to act quickly
3. Trust in organizational hierarchy
4. Fear of consequences for refusing an executive's request

Impersonation attacks targeting high-level executives are particularly effective because employees rarely verify such requests, especially when they appear to come from the top of the organizational hierarchy. This differs from brand impersonation, which involves mimicking legitimate brands or companies rather than specific individuals within an organization.""",

    115: """Orchestration is the automated coordination and management of multiple systems, tasks, and workflows to achieve a specific goal. In this context, the systems administrator is creating a script that automates complex, multi-step processes that would otherwise require manual intervention at each stage.

Key benefits of orchestration:
1. Eliminates human error by automating repetitive tasks
2. Ensures consistency across multiple systems
3. Saves time by executing multiple operations simultaneously
4. Reduces the need for manual coordination between different systems
5. Enables complex workflows to run automatically

Orchestration differs from simple automation in that it coordinates multiple automated tasks across different systems, creating a cohesive workflow. For example, provisioning a new server might involve orchestrating tasks across virtualization platforms, network configuration systems, security tools, and monitoring solutions - all coordinated by a single script.""",

    120: """This is a false positive because the vulnerability scanner reported that Telnet (port 23) is open on the server, but the administrator's verification shows that only SSH (port 22) is actually listening. A false positive occurs when a security tool incorrectly identifies a vulnerability or security issue that doesn't actually exist.

In this case:
- Scanner report: Telnet on port 23 (vulnerable)
- Actual state: Only SSH on port 22 (secure)
- Conclusion: The scanner's detection is incorrect

False positives are common in vulnerability scanning and can occur due to:
1. Outdated scanner signatures
2. Network conditions affecting scan accuracy
3. Banner grabbing misinterpretation
4. Service fingerprinting errors

It's important to verify scanner findings before taking remediation action, as false positives can waste time and resources. The administrator correctly verified the actual listening services using netstat, confirming this is indeed a false positive.""",

    128: """Encryption at rest is the security control that prevents data loss on stolen laptops by making the data unreadable without the proper decryption key. When a laptop is encrypted at rest, all data stored on the hard drive is encrypted, meaning that if the physical device is stolen, the thief cannot access the data without the encryption key or password.

Key benefits:
1. Protects data even if the physical device is stolen
2. Renders data useless to unauthorized parties
3. Meets compliance requirements for data protection
4. Provides defense-in-depth security

Common encryption at rest solutions:
- BitLocker (Windows)
- FileVault (macOS)
- LUKS (Linux)
- Full disk encryption (FDE) solutions

This differs from encryption in transit (which protects data during transmission) and encryption in use (which protects data while being processed). For stolen laptops, encryption at rest is the critical control because it protects the data on the physical storage medium.""",

    137: """Removable devices are the most common data loss path for air-gapped networks because they represent one of the few ways to physically transfer data into or out of an isolated network. An air-gapped network is intentionally disconnected from the internet and other networks for security purposes, but this isolation creates a need for alternative data transfer methods.

Why removable devices are the primary risk:
1. Necessary for legitimate data transfer in/out of air-gapped environments
2. Easy to conceal and transport
3. Can bypass network-based security controls
4. Often used by authorized personnel, reducing suspicion
5. Can carry malware (as seen in Stuxnet attack on air-gapped Iranian nuclear facilities)

Common removable devices:
- USB flash drives
- External hard drives
- SD cards
- CD/DVD media
- Smartphones (when used as storage devices)

While air-gapping provides strong network isolation, the human need to transfer data creates vulnerabilities through physical media. Organizations must implement strict controls over removable device usage in air-gapped environments.""",

    145: """Infrastructure as Code (IaC) is the practice of managing and provisioning infrastructure through machine-readable definition files rather than manual processes. IaC enables easy, consistent, and repeatable deployment of resources across multiple environments.

Key benefits:
1. Version control - infrastructure configurations can be tracked in Git
2. Consistency - identical environments can be deployed repeatedly
3. Speed - automated deployment is faster than manual configuration
4. Documentation - code serves as documentation of infrastructure
5. Reduced errors - eliminates manual configuration mistakes
6. Scalability - easily replicate infrastructure for multiple environments

Common IaC tools:
- Terraform
- Ansible
- CloudFormation (AWS)
- ARM Templates (Azure)
- Puppet
- Chef

IaC treats infrastructure the same way developers treat application code, applying software development practices to infrastructure management. This approach is essential for modern DevOps practices and cloud deployments.""",

    159: """Pushing a GPO (Group Policy Object) update is the most effective method for quickly distributing password policy changes across an enterprise environment. GPO is a Windows Active Directory feature that allows centralized management and configuration of operating systems, applications, and user settings.

Why GPO is the best choice:
1. Centralized management - change policy once, apply everywhere
2. Immediate propagation - can force immediate update across domain
3. Consistency - ensures all systems receive identical policy
4. Scalability - works for thousands of computers simultaneously
5. Enforcement - policies are automatically reapplied even if locally modified

The command 'gpupdate /force' can be used to immediately apply GPO changes without waiting for the normal refresh interval (typically 90 minutes for computers, 5 minutes for domain controllers).

This is far more efficient than manually configuring each system or relying on users to update their own settings. GPO ensures enterprise-wide compliance with security policies.""",

    168: """A rainbow table attack is a type of password cracking attack that uses precomputed tables of hash values to reverse cryptographic hash functions and recover plaintext passwords. Rainbow tables are particularly effective against unsalted password hashes.

How rainbow table attacks work:
1. Attacker obtains hashed passwords from a database breach
2. Uses precomputed rainbow tables containing millions of hash-password pairs
3. Looks up the stolen hash in the rainbow table
4. Retrieves the corresponding plaintext password

Why they're effective:
- Much faster than brute force (lookup vs. computation)
- Can crack common passwords in seconds
- Tables can be reused across multiple attacks
- Effective against weak hashing algorithms (MD5, SHA-1)

Defense against rainbow tables:
- Use salting (adding random data before hashing)
- Use modern password hashing algorithms (bcrypt, Argon2, PBKDF2)
- Enforce strong password policies
- Use pepper (secret key added to passwords)

The addition of unique salts to each password makes rainbow tables ineffective because each password would require its own precomputed table.""",

    172: """A mantrap (also called an access control vestibule) is a physical security control consisting of two sets of interlocking doors that create a small space between them. Only one door can be open at a time, preventing unauthorized individuals from following (tailgating) authorized personnel into secure areas.

How mantraps work:
1. Authorized person enters first door (which locks behind them)
2. Authentication occurs in the vestibule (badge, biometric, etc.)
3. If authenticated, second door opens
4. First door remains locked until second door closes
5. If authentication fails, person is trapped between doors

Key benefits:
1. Prevents tailgating/piggybacking
2. Allows security verification before entry
3. Creates a controlled chokepoint
4. Can integrate with other security systems
5. Provides time for security response if unauthorized access attempted

Mantraps are commonly used in:
- Data centers
- Server rooms
- Research facilities
- Government buildings
- Financial institutions

This is one of the most effective physical security controls for high-security areas.""",

    173: """Tokenization is a data protection technique that replaces sensitive data with non-sensitive substitute values called tokens. Unlike encryption, tokenization doesn't use mathematical algorithms to transform data - instead, it creates a random token and stores the mapping between the token and original data in a secure token vault.

Key characteristics:
1. Original data is removed from the environment
2. Tokens have no mathematical relationship to original data
3. Cannot be reversed without access to the token vault
4. Format-preserving tokens maintain data structure (e.g., credit card format)

Benefits over encryption:
- Reduces PCI DSS scope (for payment card data)
- No encryption keys to manage
- Tokens are useless if stolen
- Maintains data format for legacy systems
- Reduces risk of data breach impact

Common use cases:
- Credit card numbers
- Social security numbers
- Bank account numbers
- Personal health information

Tokenization is particularly valuable for reducing the scope of compliance requirements because tokenized data is not considered sensitive data under most regulations.""",

    174: """A jump server (also called a jump box or bastion host) is a hardened system that provides controlled access to devices in different security zones. It acts as a secure intermediary between an external network and internal systems, requiring users to authenticate to the jump server before accessing protected resources.

Key functions:
1. Single point of access control
2. Centralized authentication and authorization
3. Audit logging of all access attempts
4. Network segmentation enforcement
5. Reduces attack surface

Security benefits:
- Limits direct access to critical systems
- Enables monitoring of administrative activities
- Provides session recording capabilities
- Enforces multi-factor authentication
- Allows granular access controls

Typical implementation:
- Placed in a DMZ or management network
- Hardened with minimal services
- Strong authentication required
- All sessions logged and monitored
- Regular security updates and patching

Jump servers are essential for secure remote administration and are commonly used in cloud environments, data centers, and any architecture requiring privileged access management.""",

    176: """Geofencing is a technology that uses GPS, RFID, Wi-Fi, or cellular data to create virtual geographic boundaries. When a mobile device enters or exits these boundaries, the geofence triggers predefined actions such as alerts, access controls, or automated responses.

Security applications:
1. Restrict application access based on location
2. Trigger alerts when devices leave authorized areas
3. Automatically lock/wipe devices outside safe zones
4. Enforce location-based authentication
5. Monitor asset movement

Common use cases:
- Mobile device management (MDM)
- Physical security monitoring
- Fleet management
- Retail marketing
- Child safety applications

In a security context, geofencing can:
- Prevent data access from unauthorized locations
- Detect potential device theft
- Enforce compliance with data residency requirements
- Limit application functionality based on location
- Trigger security responses when boundaries are violated

Geofencing is particularly valuable for mobile workforce management and protecting sensitive data on mobile devices.""",

    177: """A certificate signing request (CSR) is a block of encoded text containing information about the entity requesting a digital certificate and the public key to be certified. The CSR is submitted to a Certificate Authority (CA), which verifies the information and issues a signed digital certificate.

CSR contents:
1. Common Name (CN) - domain name or server name
2. Organization (O)
3. Organizational Unit (OU)
4. City/Locality (L)
5. State/Province (ST)
6. Country (C)
7. Public key
8. Key size and algorithm

CSR process:
1. Generate private key and CSR on the server
2. Submit CSR to Certificate Authority
3. CA validates the information
4. CA signs the certificate with their private key
5. Signed certificate is returned and installed on server

Important notes:
- Private key never leaves the server
- CSR contains only public key
- CSR format is typically PEM or DER
- Different certificate types require different validation levels

CSRs are fundamental to PKI (Public Key Infrastructure) and establishing trusted HTTPS connections.""",

    180: """Credential stuffing is an automated attack where attackers use lists of stolen username-password pairs from previous data breaches to attempt login on other services. This attack exploits the common practice of password reuse across multiple accounts.

How credential stuffing works:
1. Attackers obtain credentials from data breaches
2. Use automated tools to test credentials on multiple sites
3. Successfully compromise accounts where users reused passwords
4. Monetize access through fraud, data theft, or account sales

Why it's effective:
- 65% of users reuse passwords across multiple sites
- Automated tools can test thousands of credentials per second
- Uses legitimate login pages (harder to detect than brute force)
- Successful logins appear as normal user activity

Differences from brute force:
- Uses known valid credentials (not random guessing)
- Higher success rate
- Harder to detect (appears as failed login attempts)
- Bypasses account lockout policies (different credentials each time)

Defense mechanisms:
- Multi-factor authentication (MFA)
- CAPTCHA challenges
- Rate limiting
- Behavioral analysis
- Password breach monitoring
- Unique passwords per service""",

    183: """A Security Information and Event Management (SIEM) system is a comprehensive security solution that provides real-time analysis of security alerts generated by applications and network hardware. SIEM combines Security Information Management (SIM) and Security Event Management (SEM) into one integrated platform.

Core SIEM functions:
1. Log aggregation - collects logs from multiple sources
2. Correlation - identifies patterns across different events
3. Alerting - notifies security teams of potential incidents
4. Dashboards - visualizes security posture
5. Compliance reporting - generates audit reports
6. Forensic analysis - investigates security incidents

Key capabilities:
- Real-time monitoring and alerting
- Threat detection through correlation rules
- Incident response automation
- Compliance management
- User behavior analytics
- Threat intelligence integration

Common SIEM solutions:
- Splunk
- IBM QRadar
- ArcSight
- LogRhythm
- Microsoft Sentinel

SIEM is essential for detecting advanced threats, meeting compliance requirements, and maintaining security visibility across complex IT environments.""",

    185: """Whaling is a highly targeted social engineering attack that specifically targets high-profile individuals such as executives, celebrities, or senior officials. It's a specialized form of phishing that focuses on "big fish" within an organization.

Characteristics of whaling attacks:
1. Highly personalized and researched
2. Targets C-level executives (CEO, CFO, CIO)
3. Often involves business email compromise (BEC)
4. Uses sophisticated social engineering
5. High-value targets with access to sensitive data or financial authority

Common whaling tactics:
- Fake legal subpoenas
- Customer complaints
- Executive-level business issues
- Tax documents
- Merger/acquisition information

Why whaling is effective:
- Executives often bypass security training
- Have authority to approve large transactions
- Access to highly sensitive information
- Busy schedules reduce scrutiny of emails
- Attackers invest significant time in research

Differences from regular phishing:
- More targeted and personalized
- Higher potential payoff
- More sophisticated techniques
- Often involves multiple attack vectors
- Longer preparation time

Defense requires executive-specific security awareness training and enhanced email security controls.""",

    186: """Brand impersonation is a social engineering technique where attackers create fake websites, emails, or communications that mimic legitimate brands to deceive victims. The goal is to exploit the trust users have in well-known brands to steal credentials, financial information, or install malware.

Common brand impersonation tactics:
1. Fake login pages mimicking banks, social media, or email providers
2. Phishing emails using company logos and branding
3. Fraudulent websites with similar domain names (typosquatting)
4. Fake mobile apps impersonating legitimate services
5. Social media accounts pretending to be official brand accounts

Why it's effective:
- Users trust familiar brands
- Professional-looking fake sites are convincing
- Urgency tactics pressure quick action
- Users don't always verify URLs
- Mobile devices make verification harder

Examples:
- Fake PayPal login pages
- Fraudulent Amazon order confirmations
- Fake Microsoft security alerts
- Counterfeit banking websites
- Fake package delivery notifications

Defense mechanisms:
- URL verification before entering credentials
- Bookmark legitimate sites
- Enable multi-factor authentication
- Check for HTTPS and valid certificates
- Be suspicious of urgent requests
- Report suspicious communications to the real brand""",

    190: """File Integrity Monitoring (FIM) is a security control that detects and alerts on unauthorized changes to critical files and system configurations. FIM works by creating baseline checksums or hashes of files and continuously comparing current file states against these baselines.

How FIM works:
1. Create baseline hashes of critical files
2. Continuously monitor files for changes
3. Detect modifications, deletions, or additions
4. Alert security team of unauthorized changes
5. Provide details about what changed and when

Files typically monitored:
- System configuration files
- Application binaries
- Security policies
- Registry keys (Windows)
- User account databases
- Web application files
- Database configurations

Benefits:
- Detects unauthorized modifications
- Identifies malware installation
- Ensures configuration compliance
- Supports forensic investigations
- Meets regulatory requirements (PCI DSS, HIPAA)

FIM is essential for:
- Detecting rootkits and backdoors
- Preventing unauthorized system changes
- Maintaining system integrity
- Compliance auditing
- Incident response

Common FIM tools include Tripwire, OSSEC, and built-in capabilities in SIEM systems.""",

    194: """Segmentation is a network security technique that divides a network into smaller, isolated segments or zones to limit the spread of security breaches and protect critical assets. For legacy servers that cannot be patched or replaced, segmentation provides a compensating control by isolating them from the rest of the network.

Benefits of segmentation for legacy systems:
1. Limits attack surface - reduces exposure to threats
2. Contains breaches - prevents lateral movement
3. Protects vulnerable systems - isolates them from direct internet access
4. Maintains functionality - allows continued operation while reducing risk
5. Enables monitoring - easier to monitor traffic to/from isolated segments

Implementation methods:
- VLANs (Virtual LANs)
- Firewalls between segments
- Access Control Lists (ACLs)
- Software-defined networking (SDN)
- Micro-segmentation

For legacy servers:
- Place in dedicated network segment
- Restrict access to only necessary systems
- Monitor all traffic to/from the segment
- Implement strict firewall rules
- Use jump servers for administrative access

This approach is particularly valuable when systems cannot be updated due to vendor support limitations, compatibility issues, or business requirements.""",

    198: """Automation and orchestration within SIEM acts as a workforce multiplier by automatically handling repetitive tasks, enabling security teams to focus on complex investigations and strategic initiatives. This capability dramatically increases the efficiency and effectiveness of security operations.

Key benefits:
1. Faster incident response - automated actions execute in seconds
2. Consistency - eliminates human error in repetitive tasks
3. Scalability - handles thousands of events simultaneously
4. 24/7 operation - responds to threats even when staff unavailable
5. Reduced alert fatigue - automatically filters and prioritizes alerts

Common automated actions:
- Automatic ticket creation
- Threat intelligence enrichment
- User account lockout
- Network isolation of compromised systems
- Log collection and parsing
- Compliance report generation

Orchestration capabilities:
- Coordinate actions across multiple security tools
- Execute complex response workflows
- Integrate with firewalls, EDR, IAM systems
- Automate investigation procedures
- Trigger remediation actions

Example workflow:
1. SIEM detects suspicious login
2. Automatically queries threat intelligence
3. Checks user's recent activity
4. If confirmed threat: locks account, isolates system, creates ticket
5. Notifies security team with full context

This reduces mean time to detect (MTTD) and mean time to respond (MTTR) significantly.""",

    200: """Service Level Agreements (SLAs) are formal contracts that define the expected level of service between a service provider and customer. SLAs establish clear expectations, responsibilities, and consequences for service delivery, including security requirements.

Key SLA components:
1. Service description and scope
2. Performance metrics and targets
3. Availability guarantees (e.g., 99.9% uptime)
4. Response and resolution times
5. Security and compliance requirements
6. Reporting and monitoring procedures
7. Penalties for non-compliance
8. Escalation procedures

Security-related SLA elements:
- Incident response timeframes
- Patch management schedules
- Security monitoring requirements
- Data protection standards
- Compliance certifications
- Audit rights
- Breach notification timelines

Why SLAs are important:
- Set clear expectations
- Enable accountability
- Provide legal recourse
- Define measurement criteria
- Establish communication protocols
- Support vendor management

For third-party services:
- Review security SLAs carefully
- Ensure alignment with organizational requirements
- Monitor compliance regularly
- Document violations
- Include right-to-audit clauses

SLAs are essential for managing risk in outsourced services and cloud environments.""",

    203: """Phishing is a social engineering attack where attackers send fraudulent communications (typically emails) that appear to come from legitimate sources to trick victims into revealing sensitive information, clicking malicious links, or downloading malware.

Common phishing characteristics:
1. Impersonates trusted entities (banks, employers, government)
2. Creates sense of urgency or fear
3. Requests sensitive information
4. Contains suspicious links or attachments
5. Often has spelling/grammar errors
6. Uses generic greetings

Types of phishing:
- Email phishing - mass emails to many targets
- Spear phishing - targeted at specific individuals
- Whaling - targets executives
- Smishing - SMS/text message phishing
- Vishing - voice call phishing
- Clone phishing - duplicates legitimate emails with malicious changes

Red flags:
- Unexpected requests for credentials
- Urgent action required
- Suspicious sender addresses
- Mismatched URLs (hover to check)
- Requests to verify account information
- Too good to be true offers

Defense strategies:
- Security awareness training
- Email filtering and anti-phishing tools
- Multi-factor authentication
- Verify requests through alternate channels
- Report suspicious emails
- Never click links in unexpected emails

Phishing remains one of the most common and effective attack vectors.""",

    205: """SSH tunneling (also called SSH port forwarding) is a technique that creates an encrypted tunnel through an SSH connection to securely transmit data between systems. This allows secure communication over insecure networks by encapsulating traffic within the encrypted SSH protocol.

Types of SSH tunneling:
1. Local port forwarding - forwards local port to remote server
2. Remote port forwarding - forwards remote port to local machine
3. Dynamic port forwarding - creates SOCKS proxy

Use cases:
- Secure legacy protocols (FTP, Telnet)
- Bypass firewall restrictions
- Encrypt unencrypted traffic
- Access internal resources remotely
- Secure database connections
- Protect web traffic on public WiFi

For securing legacy FTP:
- FTP traffic is unencrypted by default
- SSH tunnel encrypts all FTP communications
- Provides authentication and integrity
- No changes needed to FTP server
- Transparent to FTP client

Implementation:
```
ssh -L local_port:destination:destination_port user@ssh_server
```

Benefits:
- Strong encryption (AES, ChaCha20)
- Authentication
- No additional software needed
- Works with any TCP-based protocol
- Relatively simple to configure

SSH tunneling is an effective way to add security to legacy protocols without replacing them.""",

    209: """Attack surface reduction focuses on minimizing the number of potential entry points and vulnerabilities that attackers can exploit. This involves eliminating unnecessary services, closing unused ports, removing unneeded software, and limiting access to only what's required for business operations.

Key strategies:
1. Disable unnecessary services and protocols
2. Close unused network ports
3. Remove unnecessary software and features
4. Limit user privileges (principle of least privilege)
5. Reduce exposed network interfaces
6. Implement network segmentation
7. Use application whitelisting

Benefits:
- Fewer potential vulnerabilities
- Reduced complexity
- Easier to monitor and defend
- Lower maintenance overhead
- Improved performance
- Better compliance posture

In the context of penetration test findings:
- Unused services represent unnecessary risk
- Each service is a potential attack vector
- Eliminating them reduces exposure
- Simplifies security management
- Focuses resources on protecting essential services

Common attack surface reduction actions:
- Disable Telnet, use SSH instead
- Remove unnecessary web services
- Disable unused network protocols
- Uninstall unneeded applications
- Close non-essential firewall rules
- Disable unnecessary user accounts

This proactive approach is more effective than trying to secure every possible service.""",

    210: """The described activity is passive reconnaissance, specifically OSINT (Open-Source Intelligence) gathering. The penetration tester is collecting publicly available information about the target without directly interacting with the target's systems in a way that would be detected.

Activities include:
1. Website content download and analysis
2. Reviewing HTML source code
3. Examining metadata in files
4. Identifying technologies used
5. Mapping site structure
6. Finding email addresses and employee names

Why this is passive reconnaissance:
- Uses only publicly available information
- No direct interaction with target systems
- Cannot be detected by the target
- Legal and ethical (public information)
- Low risk to tester
- Provides valuable intelligence

Information gathered can reveal:
- Technology stack and versions
- Potential vulnerabilities
- Employee names and roles
- Email address formats
- Network architecture hints
- Third-party integrations
- Development frameworks

This differs from active reconnaissance which involves:
- Port scanning
- Vulnerability scanning
- Network probing
- Service enumeration
- Direct system interaction

Passive reconnaissance is typically the first phase of penetration testing, providing information to plan more targeted active testing.""",

    212: """Organizational risk tolerance (also called risk appetite) is the amount and type of risk an organization is willing to accept in pursuit of its objectives. This fundamental business decision determines how quickly and aggressively vulnerabilities should be remediated.

Factors influencing risk tolerance:
1. Industry regulations and compliance requirements
2. Business impact of potential breaches
3. Available resources and budget
4. Organizational culture
5. Previous security incidents
6. Competitive pressures
7. Customer expectations

Impact on vulnerability remediation:
- High risk tolerance: May accept some vulnerabilities temporarily
- Low risk tolerance: Requires immediate remediation of all findings
- Determines prioritization of remediation efforts
- Influences resource allocation
- Affects timeline for fixes

Risk tolerance considerations:
- Critical systems require lower risk tolerance
- Public-facing systems need faster remediation
- Legacy systems may have higher accepted risk
- Compensating controls may allow temporary acceptance

Organizations with low risk tolerance:
- Financial institutions
- Healthcare providers
- Government agencies
- Critical infrastructure

Organizations with higher risk tolerance:
- Startups prioritizing speed
- Non-critical systems
- Development environments

Understanding risk tolerance is essential for effective security program management and resource allocation.""",

    215: """SCAP (Security Content Automation Protocol) is a suite of specifications that standardize the format and nomenclature for security-related information. SCAP enables automated vulnerability management, configuration compliance checking, and security measurement.

SCAP components:
1. CVE (Common Vulnerabilities and Exposures)
2. CCE (Common Configuration Enumeration)
3. CPE (Common Platform Enumeration)
4. CVSS (Common Vulnerability Scoring System)
5. XCCDF (Extensible Configuration Checklist Description Format)
6. OVAL (Open Vulnerability and Assessment Language)

Automation capabilities:
- Automated vulnerability scanning
- Configuration compliance checking
- Patch management
- Security baseline enforcement
- Continuous monitoring
- Compliance reporting

Benefits:
- Standardized security content
- Interoperability between tools
- Automated assessment and remediation
- Consistent vulnerability identification
- Reduced manual effort
- Improved accuracy

Use cases:
- Federal government compliance (FISMA)
- Automated security assessments
- Configuration management
- Vulnerability management programs
- Security baseline validation

SCAP-validated tools can automatically:
- Scan systems for vulnerabilities
- Check configuration compliance
- Generate remediation reports
- Track security posture over time
- Integrate with other security tools

SCAP is particularly important for organizations requiring automated, standardized security assessments.""",

    216: """A bug bounty program is a crowdsourced security initiative where organizations invite external security researchers to find and responsibly disclose vulnerabilities in exchange for rewards. This approach leverages the global security community to identify security issues before malicious actors can exploit them.

Key components:
1. Defined scope (what systems can be tested)
2. Rules of engagement
3. Reward structure based on severity
4. Responsible disclosure process
5. Legal safe harbor for researchers
6. Communication channels

Benefits:
- Access to diverse security expertise
- Cost-effective compared to full-time staff
- Continuous testing
- Fresh perspectives on security
- Builds security community relationships
- Demonstrates security commitment

Typical reward structure:
- Critical vulnerabilities: $10,000+
- High severity: $1,000-$10,000
- Medium severity: $500-$1,000
- Low severity: $100-$500

Popular platforms:
- HackerOne
- Bugcrowd
- Synack
- Intigriti

Best practices:
- Clear scope and rules
- Responsive communication
- Fair and timely rewards
- Transparent process
- Legal protection for researchers
- Internal triage team

Bug bounty programs complement traditional security testing and provide ongoing security validation.""",

    220: """Geofencing is a location-based technology that creates virtual geographic boundaries using GPS, RFID, Wi-Fi, or cellular data. When a device enters or exits these defined areas, automated actions are triggered, such as alerts, access restrictions, or policy enforcement.

Security applications:
1. Device access control based on location
2. Automatic device locking outside safe zones
3. Data access restrictions by geography
4. Compliance with data residency requirements
5. Theft detection and response

Implementation in mobile security:
- Define authorized geographic areas
- Monitor device location continuously
- Trigger actions when boundaries crossed
- Alert administrators of violations
- Enforce location-based policies

Use cases:
- Prevent data access from unauthorized countries
- Automatically lock devices when leaving office
- Restrict sensitive app access to specific locations
- Detect potential device theft
- Enforce work-from-home policies

Benefits:
- Automated security enforcement
- Reduces human error
- Real-time threat response
- Supports compliance requirements
- Enhances physical security

Common in:
- Mobile Device Management (MDM)
- Enterprise mobility solutions
- BYOD programs
- Remote workforce management
- Asset tracking

Geofencing provides an additional layer of context-aware security for mobile devices and data.""",

    222: """Permission restrictions are access controls that limit what users can do with files, folders, and system resources. By implementing the principle of least privilege, organizations ensure users have only the minimum permissions necessary to perform their job functions, reducing the risk of insider threats.

Types of permission restrictions:
1. Read-only access
2. Write/modify permissions
3. Delete permissions
4. Execute permissions
5. Administrative rights
6. Share permissions

Implementation methods:
- File system permissions (NTFS, ext4)
- Access Control Lists (ACLs)
- Role-Based Access Control (RBAC)
- Attribute-Based Access Control (ABAC)
- Mandatory Access Control (MAC)

Benefits against insider threats:
- Limits damage from compromised accounts
- Reduces accidental data loss
- Creates audit trails
- Enforces separation of duties
- Prevents privilege escalation
- Supports compliance requirements

Best practices:
- Regular permission audits
- Remove unnecessary access
- Use groups for permission management
- Implement approval workflows for sensitive data
- Monitor permission changes
- Review permissions during employee transitions

For protecting company records:
- Restrict access to sensitive documents
- Implement need-to-know basis
- Use encryption for highly sensitive data
- Enable detailed logging
- Regular access reviews

Permission restrictions are fundamental to data security and insider threat mitigation.""",

    225: """Full disk encryption (FDE) is a security technology that encrypts all data on a storage device, including the operating system, applications, and user data. For employee laptops, FDE ensures that if a device is lost or stolen, the data remains protected and unreadable without the proper authentication credentials.

How FDE works:
1. Entire disk is encrypted at rest
2. Pre-boot authentication required
3. Data automatically encrypted/decrypted during use
4. Transparent to user after authentication
5. Protects against physical theft

Common FDE solutions:
- BitLocker (Windows)
- FileVault (macOS)
- LUKS (Linux)
- VeraCrypt (cross-platform)
- Hardware-based encryption (self-encrypting drives)

Benefits:
- Protects all data on device
- Transparent operation
- Meets compliance requirements
- Prevents data breaches from lost/stolen devices
- Relatively low performance impact on modern hardware

Key considerations:
- Strong authentication required
- Recovery key management essential
- Pre-boot authentication adds login step
- Cannot recover data if key is lost
- Should be combined with strong passwords

For enterprise deployment:
- Centralized key management
- Policy enforcement through MDM
- Compliance reporting
- Remote wipe capabilities
- Integration with Active Directory

FDE is a critical control for protecting mobile devices and meeting data protection regulations.""",

    228: """Patching is the process of applying software updates to fix vulnerabilities, bugs, and security flaws in operating systems, applications, and firmware. When a vulnerability is discovered on a company website, applying the appropriate security patch is the most direct and effective remediation action.

Why patching is the best action:
1. Directly addresses the root cause
2. Vendor-tested and supported solution
3. Typically quick to implement
4. Eliminates the vulnerability completely
5. Prevents exploitation

Patch management process:
1. Identify vulnerable systems
2. Obtain appropriate patches
3. Test patches in non-production environment
4. Schedule maintenance window
5. Apply patches
6. Verify successful installation
7. Monitor for issues

Patch prioritization:
- Critical vulnerabilities (CVSS 9.0-10.0): Immediate
- High severity (CVSS 7.0-8.9): Within 30 days
- Medium severity (CVSS 4.0-6.9): Within 90 days
- Low severity (CVSS 0.1-3.9): As resources allow

Challenges:
- Testing requirements
- Downtime considerations
- Legacy system compatibility
- Patch availability
- Resource constraints

Best practices:
- Automated patch management tools
- Regular patch schedules
- Emergency patching procedures
- Rollback plans
- Compliance tracking

Patching is fundamental to maintaining security posture and preventing exploitation of known vulnerabilities.""",

    230: """An attestation of compliance is formal documentation from a vendor certifying that their products, services, or processes meet specific security standards, regulations, or requirements. This documentation provides assurance to customers that the vendor has implemented appropriate security controls.

Common attestation types:
1. SOC 2 Type II reports
2. ISO 27001 certification
3. PCI DSS compliance attestation
4. HIPAA compliance documentation
5. FedRAMP authorization
6. GDPR compliance statements

What attestations typically include:
- Scope of assessment
- Standards/frameworks followed
- Control implementation details
- Independent auditor verification
- Period covered
- Any exceptions or qualifications

Why CIOs request attestations:
- Due diligence for vendor selection
- Risk assessment
- Compliance requirements
- Contract negotiations
- Ongoing vendor management
- Audit support

Benefits:
- Reduces need for individual audits
- Provides independent verification
- Demonstrates vendor commitment to security
- Supports regulatory compliance
- Facilitates vendor comparison
- Reduces organizational risk

Attestations should be:
- Current (typically annual)
- From independent third parties
- Comprehensive in scope
- Specific to relevant standards
- Regularly updated

Organizations should verify attestations and not rely solely on vendor claims.""",

    232: """IP geolocation is a technology that determines the geographic location of an internet-connected device based on its IP address. This capability enables organizations to implement location-based security controls and block traffic from high-risk regions known for malicious activity.

How IP geolocation works:
1. Analyzes source IP address
2. Queries geolocation databases
3. Determines country, region, city
4. Applies location-based policies
5. Allows or blocks traffic accordingly

Security applications:
- Block traffic from high-risk countries
- Detect unusual login locations
- Enforce geographic access restrictions
- Identify potential fraud
- Support compliance with data residency requirements

High-risk regions typically include:
- Countries with high cybercrime rates
- Regions with no business presence
- Areas known for state-sponsored attacks
- Locations with weak cybersecurity laws

Implementation methods:
- Firewall rules based on country codes
- Web Application Firewall (WAF) geoblocking
- Content Delivery Network (CDN) restrictions
- Authentication system location checks
- SIEM correlation rules

Benefits:
- Reduces attack surface
- Blocks known threat sources
- Supports compliance requirements
- Improves security posture
- Relatively easy to implement

Limitations:
- VPNs and proxies can bypass
- May block legitimate users
- Geolocation databases not always accurate
- Requires regular updates
- Can impact global business operations

IP geolocation should be part of a layered security approach."""
}

# Aktualisiere Explanations
updated_count = 0
for q_num, new_exp in new_explanations.items():
    if q_num in q_map:
        old_exp = q_map[q_num]['explanation']
        q_map[q_num]['explanation'] = new_exp
        updated_count += 1
        print(f"✅ Frage {q_num} aktualisiert")
        print(f"   Alt: {old_exp[:80]}...")
        print(f"   Neu: {new_exp[:80]}...")
        print()

# Speichere aktualisierte questions.json
questions_updated = list(q_map.values())
with open(questions_path, 'w', encoding='utf-8') as f:
    json.dump(questions_updated, f, indent=2, ensure_ascii=False)

print("=" * 80)
print(f"✅ BATCH 1/4 ABGESCHLOSSEN: {updated_count} Explanations korrigiert")
print(f"💾 Backup: {backup_path}")
print("=" * 80)

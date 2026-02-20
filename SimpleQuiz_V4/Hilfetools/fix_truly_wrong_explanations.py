"""
Korrigiert die 10 WIRKLICH falschen Explanations
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Korrekturen für die 10 wirklich falschen Explanations
corrections = {
    185: "The internal DNS servers were poisoned and were redirecting acmetimekeeping.com to a malicious domain that intercepted the credentials and then passed them through to the real site. DNS poisoning (also called DNS cache poisoning or DNS spoofing) is an attack where an attacker corrupts DNS records to redirect users to malicious websites. In this scenario, employees using kiosks inside the building were affected because the internal DNS servers they relied on had been compromised. When employees accessed the time-keeping website, the poisoned DNS directed them to a fake site that captured their credentials before forwarding them to the legitimate site, making the attack difficult to detect. This explains why only internal kiosk users were compromised while external access remained secure.",
    
    201: "An air gap is the most effective way to protect an application server running unsupported software from network threats. Air-gapping means physically isolating the server from all networks, including the internet and internal networks, creating a complete separation that prevents any network-based attacks. Since the server runs unsupported software that cannot receive security patches, network isolation is the only way to ensure it cannot be compromised remotely. Air-gapped systems can only be accessed through physical means (direct console access), making them immune to network-based exploits, malware propagation, and remote attacks. This is the strongest security control for systems that must remain operational but cannot be secured through traditional means.",
    
    259: "A Data Loss Prevention (DLP) tool is being used by the administrator to identify and protect sensitive data. DLP solutions fingerprint specific data sets (like customer databases, intellectual property, or financial records) and then monitor for that data across the network, endpoints, and cloud services. When DLP detects fingerprinted data being transmitted, stored, or accessed inappropriately, it can block the action, quarantine the data, or alert security teams. In this scenario, the administrator fingerprinted sensitive data to create signatures that the DLP system uses to identify and protect that specific information wherever it appears in the organization's environment.",
    
    268: "A Virtual Private Network (VPN) is the best solution to allow remote employees secure access to company resources without interception concerns. VPNs create encrypted tunnels between remote devices and the corporate network, protecting all data in transit from eavesdropping and man-in-the-middle attacks. VPNs authenticate users, encrypt traffic using protocols like IPSec or SSL/TLS, and can enforce security policies on remote devices. This ensures that even when employees work from untrusted networks (home, coffee shops, hotels), their communications with company resources remain confidential and secure. VPNs are essential for remote work security and protecting sensitive business data.",
    
    297: "Concurrent session usage is the activity described in the table where multiple connection attempts are made on port 445 (SMB services). The pattern shows the same user account (Administrator) establishing multiple simultaneous connections from different source IPs or locations, which indicates concurrent sessions. This could suggest credential compromise, account sharing, or an attacker using stolen credentials while the legitimate user is also logged in. Monitoring for concurrent session usage helps detect unauthorized access, credential theft, and account compromise by identifying when a single account is active from multiple locations or devices simultaneously.",
    
    310: "Proper data sanitization prevents hackers' ability to obtain data from used hard drives. Data sanitization ensures that sensitive data is securely erased from storage devices before disposal, resale, or repurposing, preventing unauthorized data recovery. Without proper sanitization, attackers can use data recovery tools to retrieve sensitive information from discarded drives, even after standard deletion or formatting. Effective sanitization methods include cryptographic erasure (destroying encryption keys), overwriting data multiple times with random patterns, degaussing (for magnetic media), or physical destruction. This is critical for protecting against data breaches from improperly disposed storage devices.",
    
    330: "Input validation ensures that errors are not passed to other systems by verifying that data meets expected formats, types, and ranges before processing. Input validation is a preventive control that checks user input, API calls, and data transfers to ensure they conform to specifications. By rejecting invalid, malformed, or unexpected input, validation prevents errors from propagating through interconnected systems, which could cause cascading failures, data corruption, or security vulnerabilities. Input validation is fundamental to secure coding practices and helps prevent injection attacks, buffer overflows, and system instabilities caused by malformed data.",
    
    418: "Directory traversal attacks can cause a disruption of business operations when attackers access and potentially delete, modify, or corrupt critical system files, configuration files, or application data. While directory traversal is primarily used to gain unauthorized access to files outside the intended directory structure, successful exploitation can lead to system instability, application crashes, or complete service outages if attackers manipulate or delete essential files. The business impact includes downtime, data loss, compromised system integrity, and the need for emergency recovery procedures. This makes directory traversal a serious threat requiring immediate remediation through input validation and access controls.",
    
    419: "Containers are the technology being described where applications are packaged with their dependencies and can be deployed consistently across different environments. Containers provide lightweight virtualization by sharing the host OS kernel while maintaining isolated user spaces for each application. This enables rapid deployment, scaling, and portability across development, testing, and production environments. Container platforms like Docker and Kubernetes have become fundamental to modern DevOps practices, microservices architectures, and cloud-native applications. Containers improve resource efficiency compared to virtual machines while providing application isolation and consistent runtime environments.",
    
    707: "An Intrusion Prevention System (IPS) is the most effective addition when an organization already has a firewall but continues to face repeated external attacks. While firewalls control traffic based on IP addresses, ports, and protocols, IPS provides deeper inspection of packet contents and can detect and block sophisticated attacks like exploits, malware, and application-layer attacks. IPS uses signatures, anomaly detection, and behavioral analysis to identify malicious traffic patterns and automatically blocks or prevents attacks in real-time. Adding IPS to existing firewall infrastructure provides defense-in-depth by catching threats that bypass basic firewall rules, significantly improving the organization's security posture against persistent attackers.",
}

updated_count = 0
for qid, explanation in corrections.items():
    if qid in questions_dict:
        questions_dict[qid]['explanation'] = explanation
        updated_count += 1
        print(f"✅ Frage {qid}: Explanation korrigiert")

updated_questions = list(questions_dict.values())
updated_questions.sort(key=lambda x: x['id'])

with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(updated_questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ Alle {updated_count} WIRKLICH falschen Explanations korrigiert!")
print(f"📝 Gesamt korrigiert: {28 + updated_count} Explanations")
print(f"\n🎉 EXPLANATION-KORREKTUR ABGESCHLOSSEN!")

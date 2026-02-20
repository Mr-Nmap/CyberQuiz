"""
Aktualisiert Explanations für geänderte Fragen
"""
import json
import shutil
from datetime import datetime

# Neue Explanations für die 9 geänderten Fragen
new_explanations = {
    226: """Daily full backups stored on-premises in magnetic offline media provide the best recovery capability for an organization's Recovery Point Objectives (RPOs). According to CompTIA Security+ SY0-701, full backups capture the complete state of all data at the time of backup, ensuring minimal data loss. Storing backups on magnetic offline media (such as tape) provides air-gapped protection against ransomware and cyberattacks, as the media is physically disconnected from the network. Daily frequency ensures RPOs are met with at most 24 hours of potential data loss. On-premises storage ensures the organization maintains direct control and can quickly restore data without relying on third-party providers or internet connectivity. This combination of full backups, daily frequency, offline storage, and on-premises control makes B the most reliable option for meeting strict RPOs.""",
    
    282: """On-premises infrastructure is the best choice when an organization needs to keep data in specific geographic regions for compliance and regulatory reasons. According to CompTIA Security+ SY0-701, on-premises solutions provide complete control over data location, ensuring that sensitive information remains within the required jurisdictions and complies with data sovereignty laws such as GDPR, which mandate that certain data must be stored within specific countries or regions. Cloud-based solutions (A) may store data across multiple geographic locations, making compliance difficult. Peer-to-peer (B) lacks centralized control over data location. Hybrid (D) may still involve cloud components that introduce geographic uncertainty. Because on-premises infrastructure ensures data remains physically located where the organization chooses, the correct answer is C: On-premises.""",
    
    293: """When a company's online shopping website becomes unusable shortly after midnight on January 1st, and a recently terminated Database Administrator (DBA) is suspected, the first step is to check for recently terminated DBAs. According to CompTIA Security+ SY0-701, insider threats from disgruntled employees, especially those with privileged access like DBAs, are a significant security concern. DBAs have extensive access to databases and can execute destructive actions such as deleting data, corrupting databases, or deploying logic bombs timed to activate after their departure. The timing (midnight on January 1st) suggests a pre-scheduled attack, which is consistent with insider threat behavior. Checking for recently terminated DBAs helps identify potential suspects and correlate the incident with personnel changes. This is the most logical first step before investigating technical logs or scanning for malware. Because identifying the insider threat source is critical to understanding the attack, the correct answer is A: Check for recently terminated DBAs.""",
    
    532: """Certification is the process that ensures data handling practices comply with regulatory requirements and industry standards. According to CompTIA Security+ SY0-701, certification involves formal verification and documentation that an organization's data management practices, including retention and disposal, meet specific legal and regulatory obligations such as those required by banks and financial institutions. In the context of long-term cold storage services, certification provides assurance to clients that their data is being handled according to required standards and retention schedules. Encryption (A) protects data confidentiality but doesn't ensure compliance. Classification (B) categorizes data but doesn't verify regulatory adherence. Procurement (D) relates to acquiring services, not compliance verification. Because certification formally validates that data handling meets regulatory requirements, the correct answer is C: Certification.""",
    
    557: """Terminating the social media account is the best way to remove personal data from a social media platform. According to CompTIA Security+ SY0-701, account termination triggers the platform's data deletion processes, which typically include removing profile information, posts, photos, and associated metadata from active databases. While exercising the right to be forgotten (A) is a legal mechanism under regulations like GDPR, it requires formal requests and may not be available in all jurisdictions. Uninstalling the application (B) only removes it from the device but doesn't delete data from the platform's servers. Performing a factory reset (C) affects only the local device. Because terminating the account directly initiates the platform's data removal procedures and is universally available, the correct answer is D: Terminate the social media account.""",
    
    563: """A firewall is the best device to review logs from when investigating an IoT device attack vector. According to CompTIA Security+ SY0-701, firewalls monitor and log all traffic entering and leaving the network, including connections from IoT devices. Firewall logs capture source/destination IP addresses, ports, protocols, and timestamps, which are essential for identifying when an IoT device first connected to the network and what external communications it established. This information helps trace the attack vector and identify command-and-control (C2) communications. While wireless access points (A) log device connections, they don't provide the same depth of traffic analysis. Switches (B) focus on internal network traffic. NAC (D) controls access but may not log detailed traffic patterns. Because firewalls provide comprehensive visibility into IoT device network activity and external communications, the correct answer is C: Firewall.""",
    
    566: """A Certificate Revocation List (CRL) is a technology that assists in passively verifying the expired status of a digital certificate. According to CompTIA Security+ SY0-701, a CRL is a list published by a Certificate Authority (CA) that contains serial numbers of certificates that have been revoked or expired. Clients can download and cache CRLs to passively check certificate status without making real-time queries. This passive approach allows offline verification and reduces dependency on network connectivity. OCSP (A) is an active, real-time protocol that requires querying a responder server, making it non-passive. TPM (C) is a hardware security module, not a certificate verification technology. CSR (D) is a Certificate Signing Request used to obtain certificates, not verify them. Because CRL enables passive certificate status verification through downloadable lists, the correct answer is B: CRL.""",
    
    592: """A race condition describes a situation where a user is authorized before being authenticated. According to CompTIA Security+ SY0-701, a race condition occurs when the timing or sequence of operations allows an attacker to exploit a window between authorization checks and authentication completion. For example, if a system grants access (authorization) before fully verifying identity (authentication), an attacker can exploit this timing gap to gain unauthorized access. This vulnerability arises from improper synchronization of security checks. Privilege escalation (A) involves gaining higher permissions after authentication. Tailgating (C) is physical unauthorized access. Impersonation (D) involves pretending to be someone else but doesn't specifically describe the timing vulnerability between authorization and authentication. Because race conditions exploit timing gaps in security processes, the correct answer is B: Race condition.""",
    
    630: """A honeytoken is a decoy data element designed to detect unauthorized access or malicious activity. According to CompTIA Security+ SY0-701, honeytokens are fake credentials, database records, or user accounts that appear legitimate but serve no real business purpose. When accessed or used, they trigger alerts indicating a security breach. Creating a user account as a trap to detect suspicious transactions fits the definition of a honeytoken, as it's a specific piece of fake data (the account credentials) designed to lure and detect attackers. Honeynet (B) is a network of honeypots. Honeypot (C) is a broader decoy system or network service. Honeyfile (D) is a decoy file. Because the trap is a specific user account (a data element), the correct answer is A: Honeytoken."""
}

def update_questions_with_new_explanations(questions_path, explanations_dict):
    """Aktualisiert questions.json mit neuen Explanations"""
    
    # Backup erstellen
    backup_path = questions_path.replace('.json', f'_backup_before_explanation_update_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
    print(f"💾 Erstelle Backup: {backup_path}")
    shutil.copy2(questions_path, backup_path)
    
    # Lade Fragen
    print(f"📖 Lade questions.json...")
    with open(questions_path, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    
    # Aktualisiere Explanations
    updated_count = 0
    for question in questions:
        q_id = question.get('id')
        if q_id in explanations_dict:
            old_explanation = question.get('explanation', '')[:100]
            question['explanation'] = explanations_dict[q_id]
            updated_count += 1
            print(f"✅ Frage {question.get('question_number')} (ID {q_id}) - Explanation aktualisiert")
            print(f"   Vorher: {old_explanation}...")
            print(f"   Nachher: {explanations_dict[q_id][:100]}...")
            print()
    
    # Speichere aktualisierte Fragen
    print(f"💾 Speichere aktualisierte questions.json...")
    with open(questions_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ {updated_count} Explanations erfolgreich aktualisiert!")
    return updated_count

if __name__ == "__main__":
    questions_path = r"C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json"
    
    print("🔄 Starte Explanation-Update...\n")
    
    updated = update_questions_with_new_explanations(questions_path, new_explanations)
    
    print(f"\n📊 ZUSAMMENFASSUNG:")
    print(f"   Aktualisierte Fragen: {updated}")
    print(f"\n✨ Fertig!")

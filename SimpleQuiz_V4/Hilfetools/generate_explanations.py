"""
Script zur Generierung neuer, korrekter Explanations für verdächtige Fragen
Verwendet regelbasierte Logik zur Erstellung passender Erklärungen
"""
import json
import re

def load_json(filepath):
    """Lade JSON-Datei"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(filepath, data):
    """Speichere JSON-Datei"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def extract_key_terms(text):
    """Extrahiere Schlüsselbegriffe aus Text"""
    # Entferne Stoppwörter und extrahiere wichtige Begriffe
    words = re.findall(r'\b[A-Z][A-Za-z0-9-]+\b', text)
    return words

def generate_explanation(question, correct_answer_texts, all_options):
    """
    Generiert eine neue Explanation basierend auf der Frage und korrekten Antwort
    """
    q_text = question.get('question_text', '')
    
    # Bestimme den Kontext der Frage
    q_lower = q_text.lower()
    
    # Extrahiere Schlüsselbegriffe aus der korrekten Antwort
    correct_text = correct_answer_texts[0] if correct_answer_texts else ""
    
    # Generiere kontextbasierte Explanation
    explanation_parts = []
    
    # Teil 1: Bestätige die korrekte Antwort
    if len(correct_answer_texts) == 1:
        explanation_parts.append(f"{correct_text} is the correct answer.")
    else:
        explanation_parts.append(f"{', '.join(correct_answer_texts[:-1])} and {correct_answer_texts[-1]} are the correct answers.")
    
    # Teil 2: Erkläre WARUM diese Antwort korrekt ist
    # Basierend auf häufigen Security+ Themen
    
    # Authentifizierung & Zugriffskontrolle
    if any(term in correct_text.lower() for term in ['mfa', 'multi-factor', 'authentication', '2fa', 'totp', 'biometric']):
        explanation_parts.append(f"{correct_text} provides enhanced security by requiring multiple forms of verification, making it significantly harder for attackers to gain unauthorized access even if one factor is compromised.")
    
    elif any(term in correct_text.lower() for term in ['rbac', 'role-based', 'least privilege', 'access control']):
        explanation_parts.append(f"{correct_text} implements the principle of least privilege by granting users only the permissions necessary for their specific role, reducing the attack surface and limiting potential damage from compromised accounts.")
    
    elif any(term in correct_text.lower() for term in ['sso', 'single sign-on', 'federation']):
        explanation_parts.append(f"{correct_text} reduces password fatigue and improves security by allowing users to authenticate once and access multiple systems, while centralizing authentication management and reducing the number of credentials that could be compromised.")
    
    # Verschlüsselung & Kryptographie
    elif any(term in correct_text.lower() for term in ['encryption', 'aes', 'tls', 'ssl', 'ipsec', 'vpn']):
        explanation_parts.append(f"{correct_text} protects data confidentiality and integrity by encrypting information in transit or at rest, ensuring that even if intercepted, the data cannot be read without the proper decryption keys.")
    
    elif any(term in correct_text.lower() for term in ['hashing', 'hash', 'sha', 'md5', 'integrity']):
        explanation_parts.append(f"{correct_text} ensures data integrity by creating a unique fingerprint of the data that changes if the data is modified, allowing verification that information has not been tampered with.")
    
    # Netzwerksicherheit
    elif any(term in correct_text.lower() for term in ['firewall', 'ids', 'ips', 'waf', 'ngfw']):
        explanation_parts.append(f"{correct_text} provides network security by monitoring and controlling traffic based on predetermined security rules, helping to prevent unauthorized access and detect malicious activities.")
    
    elif any(term in correct_text.lower() for term in ['segmentation', 'vlan', 'dmz', 'isolation']):
        explanation_parts.append(f"{correct_text} improves security by dividing the network into separate segments, limiting lateral movement of attackers and containing potential breaches to specific network zones.")
    
    # Incident Response & Monitoring
    elif any(term in correct_text.lower() for term in ['siem', 'log', 'monitoring', 'alert']):
        explanation_parts.append(f"{correct_text} enables security teams to detect, analyze, and respond to security incidents by collecting and correlating security events from multiple sources in real-time.")
    
    elif any(term in correct_text.lower() for term in ['backup', 'recovery', 'restore', 'rto', 'rpo']):
        explanation_parts.append(f"{correct_text} ensures business continuity by providing the ability to restore systems and data after an incident, minimizing downtime and data loss.")
    
    # Vulnerability Management
    elif any(term in correct_text.lower() for term in ['patch', 'update', 'vulnerability scan']):
        explanation_parts.append(f"{correct_text} addresses known vulnerabilities by applying security fixes and updates, reducing the attack surface and protecting against exploitation of known weaknesses.")
    
    # Cloud & Virtualization
    elif any(term in correct_text.lower() for term in ['cloud', 'saas', 'iaas', 'paas', 'casb', 'sase']):
        explanation_parts.append(f"{correct_text} provides cloud security capabilities that protect data and applications in cloud environments, addressing unique challenges of distributed and shared infrastructure.")
    
    # Physical Security
    elif any(term in correct_text.lower() for term in ['badge', 'biometric', 'camera', 'surveillance', 'guard']):
        explanation_parts.append(f"{correct_text} implements physical security controls to prevent unauthorized physical access to facilities and equipment, which is essential for protecting against insider threats and physical attacks.")
    
    # Policies & Compliance
    elif any(term in correct_text.lower() for term in ['policy', 'compliance', 'audit', 'gdpr', 'hipaa', 'pci']):
        explanation_parts.append(f"{correct_text} ensures organizational compliance with regulatory requirements and security standards, helping to avoid legal penalties and maintain customer trust.")
    
    # Social Engineering & Awareness
    elif any(term in correct_text.lower() for term in ['training', 'awareness', 'phishing', 'education']):
        explanation_parts.append(f"{correct_text} addresses the human element of security by educating users about threats and proper security practices, reducing the likelihood of successful social engineering attacks.")
    
    # Default: Generic explanation
    else:
        explanation_parts.append(f"{correct_text} directly addresses the security requirement described in the question and provides the most appropriate solution for the given scenario.")
    
    # Teil 3: Erkläre warum andere Optionen NICHT korrekt sind (optional)
    incorrect_options = [opt['text'] for opt in all_options if opt['id'] not in question.get('correct_answers', [])]
    
    if len(incorrect_options) <= 3 and incorrect_options:
        # Nur bei wenigen Optionen
        pass  # Wir lassen das weg, um die Explanation nicht zu lang zu machen
    
    return ' '.join(explanation_parts)

def fix_all_explanations(questions_file, suspicious_file, output_file):
    """
    Korrigiert alle verdächtigen Explanations
    """
    print("Lade Daten...")
    questions = load_json(questions_file)
    suspicious = load_json(suspicious_file)
    
    print(f"✓ {len(questions)} Fragen geladen")
    print(f"✓ {len(suspicious)} verdächtige Fragen identifiziert\n")
    
    # Erstelle Set von IDs, die korrigiert werden müssen
    suspicious_ids = {item['id'] for item in suspicious}
    
    fixed_count = 0
    print("Generiere neue Explanations...")
    
    for q in questions:
        q_id = q.get('id')
        if q_id in suspicious_ids:
            # Finde die korrekten Antwort-Texte
            correct_texts = []
            for opt in q.get('options', []):
                if opt['id'] in q.get('correct_answers', []):
                    correct_texts.append(opt['text'])
            
            if correct_texts:
                # Generiere neue Explanation
                old_explanation = q.get('explanation', '')
                new_explanation = generate_explanation(q, correct_texts, q.get('options', []))
                
                # Aktualisiere die Explanation
                q['explanation'] = new_explanation
                fixed_count += 1
                
                if fixed_count <= 5:  # Zeige erste 5 Beispiele
                    print(f"\n{'='*80}")
                    print(f"Frage #{q.get('question_number')} (ID: {q_id})")
                    print(f"Korrekte Antwort: {', '.join(correct_texts)}")
                    print(f"\nALT: {old_explanation[:150]}...")
                    print(f"\nNEU: {new_explanation[:150]}...")
    
    print(f"\n{'='*80}")
    print(f"✓ {fixed_count} Explanations korrigiert")
    
    # Speichere korrigierte questions.json
    print(f"\nSpeichere korrigierte Datei: {output_file}")
    save_json(output_file, questions)
    print("✓ Fertig!")
    
    return fixed_count

def main():
    questions_file = r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions.json'
    suspicious_file = r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\suspicious_explanations.json'
    output_file = r'C:\Users\Alexa\CascadeProjects\Protondrive\My files\SimpleQuiz_Development_v2.0\SimpleQuiz_V4\data\questions_corrected.json'
    
    fixed_count = fix_all_explanations(questions_file, suspicious_file, output_file)
    
    print(f"\n{'='*80}")
    print("ZUSAMMENFASSUNG:")
    print(f"  - {fixed_count} Explanations wurden korrigiert")
    print(f"  - Neue Datei: questions_corrected.json")
    print(f"\n⚠️ WICHTIG: Bitte überprüfe die Datei und benenne sie um:")
    print(f"  1. Prüfe einige Beispiele in questions_corrected.json")
    print(f"  2. Wenn OK: Ersetze questions.json durch questions_corrected.json")
    print(f"{'='*80}")

if __name__ == '__main__':
    main()

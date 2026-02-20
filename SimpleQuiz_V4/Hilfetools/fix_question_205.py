import json

# Lade questions.json
with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

# Finde Frage 205
for q in questions:
    if q.get('question_number') == 205:
        print(f"Frage 205 gefunden (ID: {q['id']})")
        print(f"Korrekte Antwort: {q['correct_answers']}")
        
        # Die korrekte Antwort ist B: "The company's SIP server security settings are weak."
        # Die Frage handelt von unsolicited phone calls (Vishing/Toll Fraud)
        
        new_explanation = (
            "The company's SIP server security settings are weak. is the correct answer. "
            "When cadets speaking a foreign language make unsolicited calls using company phone numbers, "
            "this indicates a SIP (Session Initiation Protocol) server compromise or misconfiguration. "
            "Weak SIP server security allows attackers to exploit VoIP systems for toll fraud, where unauthorized "
            "parties make calls through the company's phone system, often to international numbers. "
            "Common SIP vulnerabilities include weak authentication, default credentials, lack of encryption, "
            "and improper access controls. This type of attack can result in significant financial losses from "
            "fraudulent call charges and potential legal issues. Organizations should implement strong SIP security "
            "including authentication mechanisms, encryption (TLS/SRTP), IP whitelisting, rate limiting, and regular "
            "security audits of VoIP infrastructure."
        )
        
        print(f"\nAlte Explanation:\n{q['explanation'][:200]}...\n")
        print(f"Neue Explanation:\n{new_explanation[:200]}...\n")
        
        # Aktualisiere die Explanation
        q['explanation'] = new_explanation
        break

# Speichere die aktualisierte Datei
with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(questions, f, indent=2, ensure_ascii=False)

print("✓ Frage 205 wurde erfolgreich korrigiert!")

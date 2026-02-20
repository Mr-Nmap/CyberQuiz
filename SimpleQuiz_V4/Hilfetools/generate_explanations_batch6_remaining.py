"""
Batch 6: Generiert die letzten 18 verbleibenden Explanations (IDs 481-499)
"""
import json

with open('data/questions.json', 'r', encoding='utf-8') as f:
    questions = json.load(f)

questions_dict = {q['id']: q for q in questions}

# Die letzten 18 fehlenden Explanations
explanations = {
    481: "Reputational damage is the most likely consequence from customers when retailers are non-compliant with PCI DSS. When customers learn retailers failed to protect payment card data, they lose trust and may take business elsewhere. News of non-compliance, especially after breaches, spreads quickly through media and social networks, damaging brand reputation and customer loyalty. Long-term reputational impact often exceeds direct financial penalties from payment card brands or contractual penalties from payment processors.",
    
    482: "Phishing campaigns are implemented alongside posters and online training in security awareness programs. Simulated phishing sends fake phishing emails to test employee recognition and reporting abilities. These campaigns provide practical, hands-on training reinforcing concepts from other materials. When employees click simulated phishing links or provide credentials, they receive immediate feedback and additional training. Regular simulations measure program effectiveness, identify users needing additional training, and track improvement over time.",
    
    483: "Cold sites are best when cost must be minimized and funding for additional internet connections is unavailable. Cold sites provide basic infrastructure (space, power, cooling) but not pre-configured equipment, active internet connections, or current data. This makes them the least expensive disaster recovery option for ongoing costs. While recovery time is longer because equipment must be installed and data restored from backups, minimal upfront and maintenance costs suit organizations with limited budgets and tolerance for longer recovery periods.",
    
    484: "Annual Loss Expectancy (ALE) is calculated by multiplying Single Loss Expectancy (SLE) by Annualized Rate of Occurrence (ARO). In this scenario: SLE = $15,000 (financial impact per breach), ARO = 2 occurrences / 3 years = 0.667 per year. Therefore, ALE = $15,000 × 0.667 = $10,000 per year. ALE represents expected monetary loss for an asset due to specific risk over one year, helping organizations prioritize security investments by comparing control costs against expected annual losses from risks.",
    
    485: "Enabling threat prevention features on firewalls is the most appropriate compensating control for high-risk website access. Compensating controls are alternative security measures when primary controls (blocking websites) cannot be applied due to business requirements. Threat prevention features like intrusion prevention systems (IPS), web filtering, malware scanning, and application control detect and block malicious content from high-risk websites while allowing legitimate access. This balances security needs with business requirements by providing protection without completely restricting access.",
    
    487: "Open-source intelligence (OSINT) is best for risk assessments without using proprietary information. OSINT collects and analyzes publicly available information from websites, social media, public records, news articles, and technical documentation. This allows gathering threat, vulnerability, and industry trend information without exposing sensitive internal data. OSINT reveals publicly accessible organizational information, identifies potential attack vectors, and provides context for risk assessments while maintaining confidentiality of proprietary information.",
    
    488: "Load balancers distribute incoming network traffic across multiple servers to increase performance and availability. They prevent single servers from becoming overwhelmed, improving performance by ensuring requests go to available servers with capacity. Load balancers increase availability through redundancy - if one server fails, traffic redirects to remaining healthy servers. They perform health checks, session persistence, and SSL offloading, making them essential for scalable, highly available applications in cloud and on-premises environments.",
    
    489: "Permission restrictions are the best way to secure company records against malicious insiders. Permission restrictions implement the principle of least privilege, ensuring users only have access to data and functions necessary for their job roles. By restricting the marketing team's permissions to prevent unauthorized record alterations and fund transfers, organizations can prevent insider threats. Permission restrictions should be combined with separation of duties, requiring multiple approvals for sensitive transactions, and regular access reviews to ensure permissions remain appropriate.",
    
    490: "Automation and orchestration within SIEM acts as a workforce multiplier. By automating repetitive tasks like alert triage, log collection, threat enrichment, and initial response actions, security teams can handle significantly more security events with the same number of staff. Orchestration coordinates multiple security tools and processes, enabling automated incident response workflows. This allows security analysts to focus on complex investigations and strategic activities rather than manual, time-consuming tasks, effectively multiplying the team's productivity and improving response times.",
    
    491: "IPSec is the protocol most likely implemented for remote access VPN with endpoint agents establishing encrypted tunnels. IPSec provides robust encryption, authentication, and integrity protection for VPN connections. It operates at the network layer, creating secure tunnels between endpoints and VPN gateways. IPSec VPN clients (agents) installed on endpoints establish encrypted connections to corporate networks, protecting all traffic between the remote user and the network. IPSec supports various encryption algorithms and authentication methods, making it ideal for enterprise remote access solutions.",
    
    492: "Segmentation is the best solution to protect legacy servers that cannot be replaced. Network segmentation isolates legacy systems from general network traffic, limiting potential attack vectors and containing security breaches. By placing legacy servers in separate network segments with strict firewall rules controlling access, organizations reduce the risk of compromise from other network areas. Segmentation also limits lateral movement if attackers gain access to other systems, protecting critical legacy infrastructure while allowing necessary business operations to continue.",
    
    493: "Whaling is the social engineering attack targeting high-profile individuals like executives and celebrities by impersonating trusted entities. Whaling is a specialized form of phishing that focuses on high-value targets who have access to sensitive information or financial authority. Attackers research targets extensively to create convincing, personalized messages that appear to come from trusted colleagues, business partners, or service providers. Successful whaling attacks can result in large financial losses, data breaches, or compromised executive credentials.",
    
    494: "SIEM (Security Information and Event Management) is the tool that provides alerting and monitoring capabilities by collecting and analyzing security events. SIEM systems aggregate log data from multiple sources including firewalls, servers, applications, and security tools, correlating events to detect security incidents. SIEM provides real-time monitoring, automated alerting on suspicious activities, compliance reporting, and forensic analysis capabilities. By centralizing security event data, SIEM enables security teams to detect complex attacks that might not be visible from individual log sources.",
    
    495: "File Integrity Monitoring (FIM) is the method to secure data by detecting changes to critical files. FIM continuously monitors files and directories, creating cryptographic hashes of file contents and comparing them against baseline values. When files are modified, added, or deleted, FIM generates alerts allowing security teams to investigate unauthorized changes. FIM is crucial for detecting malware infections, unauthorized configuration changes, insider threats, and compliance violations. It's particularly important for protecting system files, configuration files, and sensitive data repositories.",
    
    496: "Service Level Agreements (SLA) define expectations and responsibilities between service providers and customers. SLAs specify performance metrics like uptime percentages, response times, resolution times, and availability guarantees. They establish accountability by defining what services will be provided, at what quality level, and what remedies are available if service levels aren't met. SLAs are essential for managed services, cloud services, and outsourced IT operations, ensuring both parties have clear understanding of service expectations and consequences of non-performance.",
    
    497: "Segmentation is the best solution for protecting legacy servers that cannot be replaced. Network segmentation isolates vulnerable legacy systems from the rest of the network infrastructure, creating security boundaries that limit exposure to threats. By implementing VLANs, firewalls, or access control lists, organizations can restrict which systems can communicate with legacy servers, reducing attack surface. Segmentation also contains potential breaches, preventing attackers from using compromised legacy systems as pivot points to access other network resources.",
    
    498: "Brand impersonation is the social engineering technique where attackers create fake websites, emails, or communications that mimic legitimate brands to deceive victims. Attackers impersonate well-known companies, financial institutions, or trusted services to trick users into providing credentials, personal information, or financial data. Brand impersonation often involves registering similar domain names, copying logos and branding, and creating convincing fake login pages. This technique exploits user trust in established brands to bypass skepticism and increase attack success rates.",
    
    499: "Phishing is the attack type where employees receive fraudulent emails appearing to be from payment websites requesting credential updates. Phishing emails use social engineering to trick recipients into clicking malicious links, opening malicious attachments, or providing sensitive information. The fake payment website link directs users to attacker-controlled sites designed to steal login credentials. After entering credentials on the fake site, users receive error messages while attackers capture the credentials for unauthorized access to real accounts.",
}

updated_count = 0
for qid, explanation in explanations.items():
    if qid in questions_dict:
        questions_dict[qid]['explanation'] = explanation
        updated_count += 1

updated_questions = list(questions_dict.values())
updated_questions.sort(key=lambda x: x['id'])

with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(updated_questions, f, indent=2, ensure_ascii=False)

print(f"\n✅ {updated_count} Explanations hinzugefügt!")
print(f"📝 Batch 6 FINAL abgeschlossen")
print(f"\n🎉 ALLE 124 FEHLENDEN EXPLANATIONS VOLLSTÄNDIG HINZUGEFÜGT!")

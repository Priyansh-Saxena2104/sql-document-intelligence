import os
import json

DOCS_DIR = "data/documents"

def generate_docs():
    os.makedirs(DOCS_DIR, exist_ok=True)
    
    docs_metadata = [
        {
            "filename": "Database_Security_Policy.txt",
            "title": "Database Security Policy",
            "department": "Security",
            "type": "Policy",
            "access_level": "internal",
            "publication_date": "2025-06-15",
            "author": "Security Team",
            "version": "1.0",
            "tags": ["database", "security", "policy"]
        },
        {
            "filename": "Employee_Access_Control_Policy.txt",
            "title": "Employee Access Control Policy",
            "department": "HR",
            "type": "Policy",
            "access_level": "internal",
            "publication_date": "2025-03-20",
            "author": "HR Department",
            "version": "1.2",
            "tags": ["hr", "access", "policy"]
        },
        {
            "filename": "Cloud_Security_Guidelines.txt",
            "title": "Cloud Security Guidelines",
            "department": "IT",
            "type": "Guidelines",
            "access_level": "confidential",
            "publication_date": "2025-08-01",
            "author": "Cloud Ops",
            "version": "2.0",
            "tags": ["cloud", "security", "guidelines"]
        },
        {
            "filename": "Data_Retention_Policy.txt",
            "title": "Data Retention Policy",
            "department": "Legal",
            "type": "Policy",
            "access_level": "public",
            "publication_date": "2025-01-10",
            "author": "Legal Team",
            "version": "1.0",
            "tags": ["data", "retention", "policy"]
        },
        {
            "filename": "Software_Development_Standards.txt",
            "title": "Software Development Standards",
            "department": "Engineering",
            "type": "Standards",
            "access_level": "internal",
            "publication_date": "2025-07-22",
            "author": "Engineering Lead",
            "version": "3.1",
            "tags": ["engineering", "standards", "sdlc"]
        },
        {
            "filename": "Network_Security_Policy.txt",
            "title": "Network Security Policy",
            "department": "Security",
            "type": "Policy",
            "access_level": "confidential",
            "publication_date": "2025-05-18",
            "author": "Network Team",
            "version": "1.1",
            "tags": ["network", "security", "policy"]
        },
        {
            "filename": "Incident_Response_Procedure.txt",
            "title": "Incident Response Procedure",
            "department": "Security",
            "type": "Procedure",
            "access_level": "restricted",
            "publication_date": "2025-09-05",
            "author": "IR Team",
            "version": "1.5",
            "tags": ["incident", "response", "procedure"]
        },
        {
            "filename": "Authentication_Guidelines.txt",
            "title": "Authentication Guidelines",
            "department": "Security",
            "type": "Guidelines",
            "access_level": "internal",
            "publication_date": "2025-04-12",
            "author": "Identity Team",
            "version": "2.2",
            "tags": ["authentication", "security", "guidelines"]
        },
        {
            "filename": "Privacy_Policy.txt",
            "title": "Privacy Policy",
            "department": "Legal",
            "type": "Policy",
            "access_level": "public",
            "publication_date": "2025-02-28",
            "author": "Privacy Office",
            "version": "4.0",
            "tags": ["privacy", "policy", "legal"]
        },
        {
            "filename": "Backup_Recovery_Policy.txt",
            "title": "Backup and Recovery Policy",
            "department": "IT",
            "type": "Policy",
            "access_level": "internal",
            "publication_date": "2025-11-15",
            "author": "IT Ops",
            "version": "1.3",
            "tags": ["backup", "recovery", "policy"]
        }
    ]

    for doc in docs_metadata:
        file_path = os.path.join(DOCS_DIR, doc["filename"])
        content = f"[SYNTHETIC DEMO DOCUMENT - For Academic Demonstration Only]\n\n"
        content += f"# {doc['title']}\n\n"
        
        sections = {
            "Database_Security_Policy.txt": ["Introduction", "Scope", "Database Access Controls", "Authentication Requirements", "Encryption Standards", "Audit Logging", "Incident Response", "Compliance"],
            "Employee_Access_Control_Policy.txt": ["Purpose", "Access Request Process", "Role-Based Access", "Privileged Access", "Access Review", "Termination Procedures"],
            "Cloud_Security_Guidelines.txt": ["Cloud Provider Selection", "Data Classification", "Encryption in Transit/Rest", "IAM Policies", "Network Security", "Monitoring"],
            "Data_Retention_Policy.txt": ["Retention Periods", "Data Categories", "Archival Process", "Deletion Procedures", "Legal Holds", "Compliance"],
            "Software_Development_Standards.txt": ["Coding Standards", "Code Review", "Testing Requirements", "CI/CD", "Security in SDLC", "Documentation"],
            "Network_Security_Policy.txt": ["Network Architecture", "Firewall Rules", "VPN", "IDS/IPS", "Segmentation", "Wireless Security"],
            "Incident_Response_Procedure.txt": ["Incident Classification", "Detection", "Containment", "Eradication", "Recovery", "Lessons Learned", "Communication"],
            "Authentication_Guidelines.txt": ["Password Policy", "MFA", "SSO", "Session Management", "API Authentication", "Biometric Options"],
            "Privacy_Policy.txt": ["Data Collection", "User Rights", "Consent", "Third-Party Sharing", "Data Transfers", "Breach Notification"],
            "Backup_Recovery_Policy.txt": ["Backup Schedule", "Recovery Objectives (RTO/RPO)", "Testing", "Off-site Storage", "Disaster Recovery"]
        }
        
        for section in sections[doc["filename"]]:
            content += f"## {section}\n\n"
            content += f"This section covers the {section.lower()} for {doc['title'].lower()}. It provides detailed guidelines, requirements, and procedures to ensure compliance and robust security posture. " * 10 + "\n\n"
            content += f"Furthermore, specific attention must be paid to the intricacies of {section.lower()}, ensuring that all stakeholders are aligned. " * 5 + "\n\n"
            
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
    with open(os.path.join(DOCS_DIR, "metadata.json"), 'w', encoding='utf-8') as f:
        json.dump(docs_metadata, f, indent=4)
        
    print(f"Generated {len(docs_metadata)} demo documents in {DOCS_DIR}")

if __name__ == "__main__":
    generate_docs()

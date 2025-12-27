# Browser-Forensic-Analysis-Tool
A Python-based digital forensics tool designed to extract, analyze, and correlate browser artifacts for investigative and incident response purposes. The tool assists in reconstructing user activity by parsing browser data in a forensically sound manner.

🚀 Features

Extracts browser artifacts including browsing history, cookies, cache, and download records

Supports analysis of Chromium-based and Firefox-based browsers

Performs timeline-based activity reconstruction

Ensures read-only artifact handling to preserve evidence integrity

Automates artifact parsing and structured output generation

Useful for DFIR investigations, malware analysis, and user behavior analysis

🧰 Tech Stack

Language: Python

Databases: SQLite

Domains: Digital Forensics, Incident Response

Artifacts: History, Cookies, Cache, Downloads

📂 Supported Browsers

Google Chrome

Mozilla Firefox

Microsoft Edge (Chromium-based)

⚙️ Installation
git clone https://github.com/ghost0244/browser-forensic-tool.git
cd browser-forensic-tool
pip install -r requirements.txt

▶️ Usage
python browser_forensics.py


⚠️ Run the tool with appropriate permissions to access browser artifact directories.

📊 Output

Parsed artifact reports in structured format (CSV / TXT / JSON)

Timeline view of user browsing activity

Organized outputs suitable for forensic reporting and analysis

🔐 Forensic Considerations

Operates in read-only mode wherever possible

Does not modify original browser data

Suitable for academic, research, and controlled investigation environments

🎯 Use Cases

Digital Forensics & Incident Response (DFIR)

Malware infection investigations

Insider threat analysis

Academic and research-based forensic studies

📌 Future Enhancements

Hash-based integrity validation (SHA-256)

GUI-based interface

Extended artifact support (password stores, session data)

Automated PDF forensic report generation

📜 Disclaimer

This tool is intended strictly for educational, research, and authorized forensic investigations. Unauthorized use on systems without proper consent is prohibited.

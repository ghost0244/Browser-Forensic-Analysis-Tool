"""
HTML reporter for browser forensics results using Jinja2 templates.
"""

import logging
from pathlib import Path
from typing import List
from datetime import datetime

try:
    from jinja2 import Environment, FileSystemLoader, Template
except ImportError:
    logger = logging.getLogger(__name__)
    logger.error("Jinja2 not installed. HTML reporting unavailable.")
    Template = None

from ..utils.schema import BrowserArtifacts

logger = logging.getLogger(__name__)


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Browser Forensics Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        header p {
            opacity: 0.9;
            font-size: 1.1em;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .stat-card h3 {
            color: #667eea;
            font-size: 2em;
            margin-bottom: 5px;
        }
        .stat-card p {
            color: #666;
            font-size: 0.9em;
        }
        .content {
            padding: 30px;
        }
        .section {
            margin-bottom: 40px;
        }
        .history-comparison {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-top: 30px;
        }
        .history-column {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
        }
        .history-column h4 {
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        @media (max-width: 1200px) {
            .history-comparison {
                grid-template-columns: 1fr;
            }
        }
        .section h2 {
            color: #667eea;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        .profile-section {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .profile-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .profile-header h3 {
            color: #333;
            font-size: 1.3em;
        }
        .badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }
        .badge-chrome {
            background: #4285f4;
            color: white;
        }
        .badge-edge {
            background: #0078d4;
            color: white;
        }
        .badge-firefox {
            background: #ff7139;
            color: white;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            background: white;
            border-radius: 8px;
            overflow: hidden;
        }
        thead {
            background: #667eea;
            color: white;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.85em;
            letter-spacing: 0.5px;
        }
        tbody tr:hover {
            background: #f8f9fa;
        }
        .url {
            max-width: 400px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        .url a {
            color: #667eea;
            text-decoration: none;
        }
        .url a:hover {
            text-decoration: underline;
        }
        .timestamp {
            color: #666;
            font-size: 0.9em;
        }
        .no-data {
            text-align: center;
            padding: 40px;
            color: #999;
            font-style: italic;
        }
        .browser-row {
            margin-bottom: 40px;
            background: #f8f9fa;
            padding: 25px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        .browser-row.chrome {
            border-left-color: #4285f4;
        }
        .browser-row.edge {
            border-left-color: #0078d4;
        }
        .browser-row.firefox {
            border-left-color: #ff7139;
        }
        .browser-row h3 {
            color: #667eea;
            font-size: 1.8em;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        .browser-row.chrome h3 {
            color: #4285f4;
            border-bottom-color: #4285f4;
        }
        .browser-row.edge h3 {
            color: #0078d4;
            border-bottom-color: #0078d4;
        }
        .browser-row.firefox h3 {
            color: #ff7139;
            border-bottom-color: #ff7139;
        }
        .show-more-btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 0.9em;
            margin-top: 15px;
            transition: background 0.3s;
        }
        .show-more-btn:hover {
            background: #5568d3;
        }
        .show-more-btn.chrome-btn {
            background: #4285f4;
        }
        .show-more-btn.chrome-btn:hover {
            background: #357ae8;
        }
        .show-more-btn.edge-btn {
            background: #0078d4;
        }
        .show-more-btn.edge-btn:hover {
            background: #006cbe;
        }
        .show-more-btn.firefox-btn {
            background: #ff7139;
        }
        .show-more-btn.firefox-btn:hover {
            background: #e55a2a;
        }
        .hidden-row {
            display: none;
        }
        .entry-count {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 15px;
        }
        footer {
            text-align: center;
            padding: 20px;
            color: #666;
            border-top: 1px solid #ddd;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔍 Browser Forensics Report</h1>
            <p>Generated on {{ report_date }}</p>
        </header>
        
        <div class="stats">
            <div class="stat-card">
                <h3>{{ total_profiles }}</h3>
                <p>Browser Profiles</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_history }}</h3>
                <p>History Entries</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_cookies }}</h3>
                <p>Cookies</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_logins }}</h3>
                <p>Saved Logins</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_downloads }}</h3>
                <p>Downloads</p>
            </div>
            <div class="stat-card">
                <h3>{{ total_extensions }}</h3>
                <p>Extensions</p>
            </div>
        </div>
        
        <div class="content">
            {# Display Chrome and Edge in separate rows with all entries #}
            {% if chrome_history %}
            <div class="browser-row chrome">
                <h3>🌐 Chrome Browser History ({{ chrome_history|length }} entries)</h3>
                <div class="entry-count">Total entries: {{ chrome_history|length }}</div>
                <table>
                    <thead>
                        <tr>
                            <th>URL</th>
                            <th>Title</th>
                            <th>Visits</th>
                            <th>Last Visit</th>
                        </tr>
                    </thead>
                    <tbody id="chrome-history-body">
                        {% for entry in chrome_history %}
                        <tr {% if loop.index > 100 %}class="hidden-row chrome-hidden"{% endif %}>
                            <td class="url"><a href="{{ entry.url }}" target="_blank">{{ entry.url }}</a></td>
                            <td>{{ entry.title or 'N/A' }}</td>
                            <td>{{ entry.visit_count }}</td>
                            <td class="timestamp">{{ entry.last_visit_time or 'N/A' }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                {% if chrome_history|length > 100 %}
                <button class="show-more-btn chrome-btn" onclick="toggleHiddenRows('chrome-hidden', this)">
                    Show All {{ chrome_history|length }} Entries
                </button>
                {% endif %}
            </div>
            {% endif %}
            
            {% if edge_history %}
            <div class="browser-row edge">
                <h3>🌐 Edge Browser History ({{ edge_history|length }} entries)</h3>
                <div class="entry-count">Total entries: {{ edge_history|length }}</div>
                <table>
                    <thead>
                        <tr>
                            <th>URL</th>
                            <th>Title</th>
                            <th>Visits</th>
                            <th>Last Visit</th>
                        </tr>
                    </thead>
                    <tbody id="edge-history-body">
                        {% for entry in edge_history %}
                        <tr {% if loop.index > 100 %}class="hidden-row edge-hidden"{% endif %}>
                            <td class="url"><a href="{{ entry.url }}" target="_blank">{{ entry.url }}</a></td>
                            <td>{{ entry.title or 'N/A' }}</td>
                            <td>{{ entry.visit_count }}</td>
                            <td class="timestamp">{{ entry.last_visit_time or 'N/A' }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                {% if edge_history|length > 100 %}
                <button class="show-more-btn edge-btn" onclick="toggleHiddenRows('edge-hidden', this)">
                    Show All {{ edge_history|length }} Entries
                </button>
                {% endif %}
            </div>
            {% endif %}
            
            {% if firefox_history %}
            <div class="browser-row firefox">
                <h3>🦊 Firefox Browser History ({{ firefox_history|length }} entries)</h3>
                <div class="entry-count">Total entries: {{ firefox_history|length }}</div>
                <table>
                    <thead>
                        <tr>
                            <th>URL</th>
                            <th>Title</th>
                            <th>Visits</th>
                            <th>Last Visit</th>
                        </tr>
                    </thead>
                    <tbody id="firefox-history-body">
                        {% for entry in firefox_history %}
                        <tr {% if loop.index > 100 %}class="hidden-row firefox-hidden"{% endif %}>
                            <td class="url"><a href="{{ entry.url }}" target="_blank">{{ entry.url }}</a></td>
                            <td>{{ entry.title or 'N/A' }}</td>
                            <td>{{ entry.visit_count }}</td>
                            <td class="timestamp">{{ entry.last_visit_time or 'N/A' }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
                {% if firefox_history|length > 100 %}
                <button class="show-more-btn firefox-btn" onclick="toggleHiddenRows('firefox-hidden', this)">
                    Show All {{ firefox_history|length }} Entries
                </button>
                {% endif %}
            </div>
            {% endif %}
            
            {# Other artifacts displayed per profile #}
            {% for artifact in artifacts %}
            <div class="section">
                <div class="profile-section">
                    <div class="profile-header">
                        <h3>{{ artifact.browser|title }} - {{ artifact.profile }}</h3>
                        <span class="badge badge-{{ artifact.browser }}">{{ artifact.browser|upper }}</span>
                    </div>
                    
                    {% if artifact.cookies %}
                    <h4 style="margin-top: 30px; color: #555;">Cookies ({{ artifact.cookies|length }})</h4>
                    <table>
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>Domain</th>
                                <th>Path</th>
                                <th>Value</th>
                                <th>Expires</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for cookie in artifact.cookies[:100] %}
                            <tr>
                                <td><strong>{{ cookie.name }}</strong></td>
                                <td>{{ cookie.domain }}</td>
                                <td>{{ cookie.path }}</td>
                                <td style="max-width: 200px; overflow: hidden; text-overflow: ellipsis;">{{ cookie.value }}</td>
                                <td class="timestamp">{{ cookie.expires or 'Session' }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                    {% if artifact.cookies|length > 100 %}
                    <p style="margin-top: 10px; color: #666; font-size: 0.9em;">
                        Showing first 100 of {{ artifact.cookies|length }} entries
                    </p>
                    {% endif %}
                    {% else %}
                    <div class="no-data">No cookie data available</div>
                    {% endif %}
                    
                    {% if artifact.logins %}
                    <h4 style="margin-top: 30px; color: #555;">Saved Logins ({{ artifact.logins|length }})</h4>
                    <table>
                        <thead>
                            <tr>
                                <th>URL</th>
                                <th>Username</th>
                                <th>Password (Decrypted)</th>
                                <th>Password (Encrypted)</th>
                                <th>Created</th>
                                <th>Last Used</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for login in artifact.logins %}
                            <tr>
                                <td class="url"><a href="{{ login.origin_url }}" target="_blank">{{ login.origin_url }}</a></td>
                                <td>{{ login.username }}</td>
                                <td>{{ login.password or 'N/A (not decrypted)' }}</td>
                                <td style="font-family: monospace; font-size: 0.85em; max-width: 300px; overflow: hidden; text-overflow: ellipsis;" title="{{ login.password_encrypted }}">
                                    {{ login.password_encrypted or 'N/A' }}
                                </td>
                                <td class="timestamp">{{ login.date_created or 'N/A' }}</td>
                                <td class="timestamp">{{ login.date_last_used or 'N/A' }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                    {% else %}
                    <div class="no-data">No login data available</div>
                    {% endif %}
                    
                    {% if artifact.downloads %}
                    <h4 style="margin-top: 30px; color: #555;">Downloads ({{ artifact.downloads|length }})</h4>
                    <table>
                        <thead>
                            <tr>
                                <th>URL</th>
                                <th>File Name</th>
                                <th>Size</th>
                                <th>State</th>
                                <th>Start Time</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for download in artifact.downloads %}
                            <tr>
                                <td class="url"><a href="{{ download.url }}" target="_blank">{{ download.url }}</a></td>
                                <td>{{ download.file_name or 'N/A' }}</td>
                                <td>
                                    {% if download.total_bytes %}
                                    {{ "%.2f"|format(download.total_bytes / 1024 / 1024) }} MB
                                    {% else %}
                                    N/A
                                    {% endif %}
                                </td>
                                <td>{{ download.state or 'N/A' }}</td>
                                <td class="timestamp">{{ download.start_time or 'N/A' }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                    {% else %}
                    <div class="no-data">No download data available</div>
                    {% endif %}
                    
                    {% if artifact.extensions %}
                    <h4 style="margin-top: 30px; color: #555;">Extensions ({{ artifact.extensions|length }})</h4>
                    <table>
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>ID</th>
                                <th>Version</th>
                                <th>Enabled</th>
                                <th>Installed</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for ext in artifact.extensions %}
                            <tr>
                                <td><strong>{{ ext.name }}</strong></td>
                                <td style="font-family: monospace; font-size: 0.9em;">{{ ext.id }}</td>
                                <td>{{ ext.version or 'N/A' }}</td>
                                <td>{{ 'Yes' if ext.enabled else 'No' }}</td>
                                <td class="timestamp">{{ ext.install_date or 'N/A' }}</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                    {% else %}
                    <div class="no-data">No extension data available</div>
                    {% endif %}
                </div>
            </div>
            {% endfor %}
        </div>
        
        <footer>
            <p>Browser Forensics Automation Tool v1.0.0</p>
        </footer>
    </div>
    
    <script>
        function toggleHiddenRows(className, button) {
            const rows = document.querySelectorAll('.' + className);
            if (rows.length === 0) return;
            
            const isHidden = rows[0].classList.contains('hidden-row') && 
                            (rows[0].style.display === 'none' || window.getComputedStyle(rows[0]).display === 'none');
            
            rows.forEach(row => {
                if (isHidden) {
                    row.style.display = '';
                    row.classList.remove('hidden-row');
                } else {
                    row.style.display = 'none';
                    row.classList.add('hidden-row');
                }
            });
            
            if (isHidden) {
                button.textContent = 'Show First 100 Entries';
            } else {
                const total = rows.length + 100;
                button.textContent = 'Show All ' + total + ' Entries';
            }
        }
    </script>
</body>
</html>
"""


def export_html(artifacts: List[BrowserArtifacts], output_path: Path) -> bool:
    """
    Export artifacts to HTML file using Jinja2 template.
    
    Args:
        artifacts: List of BrowserArtifacts objects
        output_path: Path to output HTML file
        
    Returns:
        True if successful, False otherwise
    """
    if Template is None:
        logger.error("Jinja2 not available. Cannot generate HTML report.")
        return False
    
    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Calculate statistics
        total_profiles = len(artifacts)
        total_history = sum(len(a.history) for a in artifacts)
        total_cookies = sum(len(a.cookies) for a in artifacts)
        total_logins = sum(len(a.logins) for a in artifacts)
        total_downloads = sum(len(a.downloads) for a in artifacts)
        total_extensions = sum(len(a.extensions) for a in artifacts)
        
        # Separate Chrome, Edge, and Firefox histories for comparison view
        chrome_history_list = []
        edge_history_list = []
        firefox_history_list = []
        for artifact in artifacts:
            if artifact.browser == "chrome":
                chrome_history_list.extend(artifact.history)
            elif artifact.browser == "edge":
                edge_history_list.extend(artifact.history)
            elif artifact.browser == "firefox":
                firefox_history_list.extend(artifact.history)
        
        # Convert to dictionaries for template (using to_dict from BrowserArtifacts)
        # Create temporary artifacts just for history conversion
        def serialize_datetime(dt):
            return dt.isoformat() if dt else None
        
        chrome_history_dict = [
            {
                "url": h.url,
                "title": h.title,
                "visit_count": h.visit_count,
                "last_visit_time": serialize_datetime(h.last_visit_time),
            }
            for h in chrome_history_list
        ]
        edge_history_dict = [
            {
                "url": h.url,
                "title": h.title,
                "visit_count": h.visit_count,
                "last_visit_time": serialize_datetime(h.last_visit_time),
            }
            for h in edge_history_list
        ]
        firefox_history_dict = [
            {
                "url": h.url,
                "title": h.title,
                "visit_count": h.visit_count,
                "last_visit_time": serialize_datetime(h.last_visit_time),
            }
            for h in firefox_history_list
        ]
        
        # Convert artifacts to dictionaries
        artifacts_dict = [a.to_dict() for a in artifacts]
        
        # Render template
        template = Template(HTML_TEMPLATE)
        html_content = template.render(
            report_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_profiles=total_profiles,
            total_history=total_history,
            total_cookies=total_cookies,
            total_logins=total_logins,
            total_downloads=total_downloads,
            total_extensions=total_extensions,
            artifacts=artifacts_dict,
            chrome_history=chrome_history_dict,
            edge_history=edge_history_dict,
            firefox_history=firefox_history_dict
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Exported HTML report to {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error exporting HTML report: {e}")
        return False


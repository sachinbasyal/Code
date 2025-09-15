import json
import datetime
from html import escape

# Load JSON report
with open("accessibility_report.json", "r", encoding="utf-8") as f:
    report = json.load(f)

# Impact level to emoji mapping
impact_emojis = {
    "critical": "❗",
    "serious": "⚠️",
    "moderate": "ℹ️",
    "minor": "✅"
}

# CSS with double curly braces escaped
CSS = """
body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    margin: 40px;
    background-color: #f4f6f9;
    color: #333;
}}
h1 {{
    text-align: center;
    color: #2c3e50;
    margin-bottom: 30px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 20px;
    box-shadow: 0 2px 3px rgba(0,0,0,0.1);
}}
th, td {{
    border: 1px solid #ddd;
    padding: 12px;
    text-align: left;
}}
th {{
    background-color: #34495e;
    color: white;
    font-weight: bold;
}}
tr.critical {{ background-color: #f8d7da; }}
tr.serious  {{ background-color: #fff3cd; }}
tr.moderate {{ background-color: #d1ecf1; }}
tr.minor    {{ background-color: #d4edda; }}
pre {{
    white-space: pre-wrap;
    margin: 0;
    font-family: inherit;
    background: rgba(0,0,0,0.03);
    padding: 8px;
    border-radius: 4px;
}}
code {{
    background: #eee;
    padding: 2px 4px;
    border-radius: 3px;
    font-family: monospace;
}}
.footer {{
    margin-top: 40px;
    text-align: center;
    color: #777;
    font-size: 0.9em;
}}
"""

HTML_TEMPLATE = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>AI Accessibility Report</title>
    <style type="text/css">
    {CSS}
    </style>
</head>
<body>
    <h1>🛠️ AI-Powered Accessibility Report</h1>
    <table>
        <thead>
            <tr>
                <th>Issue</th>
                <th>Impact</th>
                <th>Description</th>
                <th>Affected Elements</th>
                <th>AI Suggestions</th>
            </tr>
        </thead>
        <tbody>
            {{rows}}
        </tbody>
    </table>
    <div class="footer">
        Generated on {{date}} using LLaMA2 and axe-core
    </div>
</body>
</html>
"""

# Generate table rows
rows = []
for item in report:
    impact = item.get("Impact", "minor").lower()
    emoji = impact_emojis.get(impact, "🔹")
    ai_suggestion = item.get("AI_Suggestion") or item.get("AI Suggestion", "No AI suggestion provided")
    
    rows.append(f"""
    <tr class="{impact}">
        <td>{escape(str(item.get('Issue', '')))}</td>
        <td>{emoji} {impact.capitalize()}</td>
        <td>{escape(str(item.get('Description', '')))}</td>
        <td>{'<br>'.join(f'<code>{escape(str(e))}</code>' for e in item.get("Elements", []))}</td>
        <td><pre>{escape(str(ai_suggestion))}</pre></td>
    </tr>
    """)

# Insert rows and date
final_html = HTML_TEMPLATE.format(
    rows="\n".join(rows),
    date=datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
)

# Save report
with open("accessibility_report.html", "w", encoding="utf-8") as f:
    f.write(final_html)

print("✅ Styled report generated: accessibility_report.html")
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import os
import shutil

print("WELCOME BACK ROOT... SYSTEM READY")
print("=== WEBSCANNER v1 - Crawler + Header + Learning + Injection ===\n")

target = input("Enter target URL (e.g https://example.com): ")
r = None

# 1. CRAWLER - Find all links
print(f"\n[+] Crawling {target}...")
try:
    r = requests.get(target, timeout=15)
    soup = BeautifulSoup(r.text, 'html.parser')
    links = set()
    for a in soup.find_all('a', href=True):
        full = urljoin(target, a['href'])
        if target.replace("https://","").replace("http://","").split("/")[0] in full:
            links.add(full)
    
    print(f"[+] Found {len(links)} pages:")
    for link in links:
        print(f"  - {link}")
except Exception as e:
    print(f"[-] Crawl failed: {e}")
    print("[-] Check internet or try https:// instead of http://")
    exit()

# 2. HEADER CHECK - A02 Misconfiguration
print(f"\n[+] Checking Security Headers for {target}...")
good_headers = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options"
]

headers = r.headers
for h in good_headers:
    if h in headers:
        print(f"  [OK] {h} : PRESENT")
    else:
        print(f"  [VULN] {h} : MISSING - A02 Security Misconfiguration")

# 3. NEW ATTACK SURFACE - Learn & Compare
print(f"\n[+] Checking for NEW Attack Surface...")

if os.path.exists("old_baseline.txt"):
    with open("old_baseline.txt") as f:
        old = set(f.read().splitlines())
    new_pages = links - old
    if new_pages:
        print(f"  [!] ALERT: Found {len(new_pages)} NEW pages - NEW ATTACK SURFACE!")
        for p in new_pages:
            print(f"  [NEW] {p} <- SCAN THIS FIRST")
    else:
        print("  [OK] No new pages. Site unchanged.")
else:
    print("  [INFO] First scan - Baseline saved. Next scan will detect new pages.")

with open("baseline.txt", "w") as f:
    for link in links:
        f.write(link + "\n")
shutil.copy("baseline.txt", "old_baseline.txt")

# 4. PHASE 2 - Injection Probe
print(f"\n[+] Phase 2: Testing Injection...")

# Test 1: SQLi - use a parameter, not broken URL
test_url = target
try:
    r2 = requests.get(test_url, params={"id": "'"}, timeout=15)
    db_errors = ["sql syntax", "mysql", "sqlite", "ORA-", "PostgreSQL", "Warning:", "database"]
    found = [e for e in db_errors if e.lower() in r2.text.lower()]
    if found:
        print(f"  [VULN] Possible SQLi - DB error leaked: {found}")
    else:
        print(f"  [OK] No SQL error leaked")
except Exception as e:
    print(f"  [-] SQLi test failed: {e}")

# Test 2: XSS
xss_payload = "<script>alert(1)</script>"
try:
    r3 = requests.get(target, params={"q": xss_payload}, timeout=15)
    if xss_payload in r3.text:
        print(f"  [VULN] Possible Reflected XSS - input reflected back")
    else:
        print(f"  [OK] No XSS reflection")
except Exception as e:
    print(f"  [-] XSS test failed: {e}")

# 5. PHASE 3 - Save Report
print(f"\n[+] Phase 3: Saving Report...")
report_file = "report.txt"
with open(report_file, "w") as rep:
    rep.write(f"WEBSCANNER v1 - REPORT\n")
    rep.write(f"Target: {target}\n")
    rep.write(f"Pages Found: {len(links)}\n")
    rep.write(f"Pages:\n")
    for link in links:
        rep.write(f"  - {link}\n")
    rep.write(f"\nHeaders Check:\n")
    for h in good_headers:
        status = "PRESENT" if h in headers else "MISSING - A02"
        rep.write(f"  {h} : {status}\n")
    rep.write(f"\nInjection Probe:\n")
    rep.write(f"  SQLi test completed\n")
    rep.write(f"  XSS test completed\n")
    rep.write(f"\nScan Done. ROOT OUT.\n")

print(f"  [OK] Report saved to {report_file}")

# 6. PHASE 4 - AI Audit
print(f"\n[+] Phase 4: AI Audit...")
audit_lines = []
for h in good_headers:
    if h not in headers:
        if h == "Strict-Transport-Security":
            audit_lines.append(f"{h}: HIGH - Site can be downgraded to HTTP, attacker can steal cookies. FIX: Add HSTS header with max-age=31536000")
        elif h == "Content-Security-Policy":
            audit_lines.append(f"{h}: HIGH - No protection against XSS / clickjacking. FIX: Add CSP header e.g. default-src 'self'")
        elif h == "X-Frame-Options":
            audit_lines.append(f"{h}: MEDIUM - Site can be framed, clickjacking possible. FIX: Add X-Frame-Options: DENY")
        elif h == "X-Content-Type-Options":
            audit_lines.append(f"{h}: LOW - Browser can guess file type, MIME-sniffing. FIX: Add X-Content-Type-Options: nosniff")

if audit_lines:
    print("  [!] AI Audit Findings:")
    for line in audit_lines:
        print(f"  - {line}")
else:
    print("  [OK] No header issues found.")

# Save AI prompt for Meta AI / ChatGPT
with open("ai_prompt.txt", "w") as ap:
    ap.write(f"Audit this website security scan and explain to a student:\n")
    ap.write(f"Target: {target}\n")
    ap.write(f"Findings:\n")
    for line in audit_lines:
        ap.write(f"- {line}\n")
    ap.write(f"\nExplain each finding, its risk, and how to fix it in simple steps.\n")

print(f"  [OK] AI prompt saved to ai_prompt.txt - paste it into Meta AI")

print("\n[+] Scan Done. ROOT OUT.")

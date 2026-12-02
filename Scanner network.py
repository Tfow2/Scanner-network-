import nmap
import socket
import sys
import requests
import io
import base64
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import ipywidgets as widgets
from IPython.display import display, HTML
import matplotlib.pyplot as plt

# --- CYBERPUNK HUD GRAPHICAL CONFIGURATION (CSS) ---
STYLE_CYBER = """
<style>
    .cyber-panel {
        background-color: #0d0f12 !important;
        border: 2px solid #00f3ff !important;
        border-radius: 8px !important;
        padding: 25px !important;
        box-shadow: 0 0 20px rgba(0, 243, 255, 0.25) !important;
        font-family: 'Courier New', Courier, monospace !important;
    }
    .cyber-title {
        color: #00f3ff !important;
        text-shadow: 0 0 10px #00f3ff;
        font-weight: bold;
        letter-spacing: 2px;
        text-align: center;
        margin-bottom: 20px;
    }
    .cyber-text {
        color: #00ff66 !important;
        font-size: 13px !important;
        line-height: 1.6 !important;
    }
    .cyber-warn {
        color: #ffaa00 !important;
        text-shadow: 0 0 5px #ffaa00;
        font-weight: bold;
    }
    .cyber-crit {
        color: #ff0055 !important;
        text-shadow: 0 0 8px #ff0055;
        font-weight: bold;
    }
</style>
"""
display(HTML(STYLE_CYBER))

def extraire_domaine_propre(url):
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    netloc = urlparse(url).netloc
    domaine_racine = netloc[4:] if netloc.startswith('www.') else netloc
    return netloc, domaine_racine

def generer_graphe_score(score):
    """Generates the standalone Cyberpunk neon circular resistance graph."""
    plt.figure(figsize=(3.5, 3.5), facecolor='#0d0f12')
    ax = plt.subplot(projection='polar')

    valeur_angle = (score / 100) * 2 * 3.14159
    couleur_charge = '#00ff66' if score > 75 else ('#ffaa00' if score > 45 else '#ff0055')

    # Drawing arcs
    ax.barh(0, valeur_angle, color=couleur_charge, height=0.2, edgecolor=couleur_charge, linewidth=2)
    ax.barh(0, 2 * 3.14159, color='#1a1f26', height=0.2, zorder=0)

    ax.set_ylim(-0.5, 0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines['polar'].set_visible(False)

    # Data labels inlay
    plt.text(0, -0.1, f"{int(score)}%", color='#00f3ff', fontsize=22,
             weight='bold', ha='center', va='center', fontfamily='monospace',
             bbox=dict(facecolor='#0d0f12', edgecolor='none', pad=10))
    plt.text(0, -0.4, "RESISTANCE", color='#ffffff', fontsize=8, ha='center', va='center', fontfamily='monospace')

    # Base64 encoding for direct HTML insertion
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', facecolor='#0d0f12', dpi=100)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close()
    return f"""<img src=\"data:image/png;base64,{img_base64}\" style=\"display:block; margin:auto; border:1px solid #1a1f26; border-radius:50%; box-shadow:0 0 10px rgba(0,243,255,0.1);\">"""

def handle_request_error(e, context_message):
    if isinstance(e, requests.exceptions.Timeout):
        display(HTML(f"    <span class='cyber-warn'>[WARNING] Timeout exceeded for {context_message}. Target might be slow or protected.</span>"))
    elif isinstance(e, requests.exceptions.ConnectionError):
        display(HTML(f"    <span class='cyber-crit'>[ERROR] Network connection impossible for {context_message}. Check URL or connectivity.</span>"))
    else:
        display(HTML(f"    <span class='cyber-crit'>[ERROR] An unexpected error occurred for {context_message}: {e}</span>"))

def executer_framework_global(url_initiale, out_widget):
    with out_widget:
        out_widget.clear_output()
        if not url_initiale:
            display(HTML("<span class='cyber-crit'>[!] ERROR: Missing target URL.</span>"))
            return

        # Resistance score calculation algorithm
        score_total = 100.0

        domaine_complet, domaine_racine = extraire_domaine_propre(url_initiale)
        display(HTML(f"<div class='cyber-title'>⚡ UNIFIED SECURITY AUDIT ENGAGEMENT: {domaine_complet} ⚡</div>"))

        try:
            ip_principale = socket.gethostbyname(domaine_complet)
            print(f"[+] DNS Resolution validated. Physical IP Node: {ip_principale}\n")
        except socket.gaierror:
            display(HTML("<span class='cyber-crit'>[!] CRITICAL ERROR: DNS Resolution impossible on this target.</span>"))
            return

        # --- SEQUENCE 01: Spectral Scan (Stealth Nmap & CVE) ---
        display(HTML("<span class='cyber-text'><b>[*] SEQUENCE 01: Software vulnerability scan (Nmap / CVE)...</b></span>"))
        nm = nmap.PortScanner()
        try:
            nm.scan(ip_principale, arguments='-p 80,443 -sV -f -T3 --script=vuln,exploit')
            if ip_principale in nm.all_hosts():
                for protocole in nm[ip_principale].all_protocols():
                    for port in sorted(nm[ip_principale][protocole].keys()):
                        info = nm[ip_principale][protocole][port]
                        print(f"    -> Port {port} ({info['name']}) | Software: {info['product']} v{info['version']}")
                        if 'script' in info:
                            for script_name, output in info['script'].items():
                                display(HTML(f"    <span class='cyber-crit'>[VULNERABILITY] Detected via {script_name}</span>"))
                                print(f"    {output}")
                                score_total -= 25.0
            else:
                print("    [-] Direct spectral requests blocked (Firewall / Active protection).")
        except nmap.PortScannerError as e:
            display(HTML(f"    <span class='cyber-warn'>[!] Nmap malfunction alert: Scan error - {e}</span>"))
        except socket.error as e:
            display(HTML(f"    <span class='cyber-crit'>[!] Nmap malfunction alert: Underlying network error - {e}</span>"))
        except Exception as e: # Catch any other unexpected errors
            display(HTML(f"    <span class='cyber-crit'>[!] Nmap malfunction alert: Unexpected error - {e}</span>"))

        # --- SEQUENCE 02: Sensitive File Hunting ---
        display(HTML("<br><span class='cyber-text'><b>[*] SEQUENCE 02: Searching for data leaks and critical folders...</b></span>"))
        fichiers_tests = ['.env', 'config.php', 'wp-config.php', '.git/HEAD', 'backup.sql', 'db.sql', 'admin/', 'login.php']
        url_base_propre = url_initiale.rstrip('/')

        for fichier in fichiers_tests:
            url_test = f"{url_base_propre}/{fichier}"
            try:
                reponse = requests.head(url_test, timeout=4, allow_redirects=False)
                if reponse.status_code == 200:
                    display(HTML(f"    <span class='cyber-crit'>[CRITICAL] Unprotected segment detected: /{fichier} (Leak)</span>"))
                    score_total -= 20.0
                elif reponse.status_code == 403:
                    print(f"    [+] Secured: /{fichier} (Controlled access refusal)")
            except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
                handle_request_error(e, f"accessing the file {fichier}")
            except Exception as e: # Catch any other unexpected errors
                display(HTML(f"    <span class='cyber-crit'>[ERROR] An unexpected error occurred when testing {fichier}: {e}</span>"))

        # --- SEQUENCE 03: HTTP Shield Analysis ---
        display(HTML("<br><span class='cyber-text'><b>[*] SEQUENCE 03: Security HTTP Headers Evaluation...</b></b></span>"))
        try:
            reponse = requests.get(url_initiale, timeout=4)
            headers = reponse.headers
            en_tetes = {
                'Content-Security-Policy': 'XSS Vulnerabilities (Injections)',
                'X-Frame-Options': 'Clickjacking (Click thefts)',
                'X-Content-Type-Options': 'MIME-sniffing/Hidden code executions',
                'Strict-Transport-Security': 'Enforce SSL/TLS encryption flow'
            }
            csp_present = False
            for header, description in en_tetes.items():
                if header == 'Content-Security-Policy':
                    if header in headers:
                        csp_present = True
                        csp_value = headers[header].lower() # Convert to lower case for case-insensitive check
                        display(HTML(f"    [OK] Active component: <span class='cyber-text'>{header}</span>"))
                        display(HTML(f"    <span class='cyber-text'>    -> CSP Value: <i>{headers[header]}</i></span>")) # Display original case

                        csp_issues = set() # Use a set to store unique issues and avoid duplicate penalties
                        directives = [d.strip() for d in csp_value.split(';') if d.strip()]
                        csp_directives_map = {}
                        for d in directives:
                            parts = d.split(' ', 1)
                            if len(parts) > 1:
                                csp_directives_map[parts[0]] = parts[1]
                            else:
                                csp_directives_map[parts[0]] = ''

                        # Check for overly permissive 'default-src' or 'script-src'
                        default_src = csp_directives_map.get('default-src', '')
                        script_src = csp_directives_map.get('script-src', '')

                        if 'none' in default_src or 'none' in script_src:
                            # 'none' is generally good, but if combined with others might still be vulnerable.
                            # For this basic check, assume 'none' is good unless other specific issues found.
                            pass
                        else:
                            if '*' in default_src:
                                csp_issues.add("default-src * (CSP too permissive, allows everything by default).")
                                score_total -= 25.0
                            if '*' in script_src:
                                csp_issues.add("script-src * (CSP too permissive for scripts).")
                                score_total -= 25.0

                        # Check for unsafe keywords in script-src or default-src
                        for directive_name in ['script-src', 'default-src']:
                            directive_content = csp_directives_map.get(directive_name, '')
                            if "'unsafe-inline'" in directive_content:
                                csp_issues.add(f"'{directive_name}' contains 'unsafe-inline' (inline scripts XSS vulnerability).")
                                score_total -= 15.0
                            if "'unsafe-eval'" in directive_content:
                                csp_issues.add(f"'{directive_name}' contains 'unsafe-eval' (eval() XSS vulnerability).")
                                score_total -= 15.0
                            if "data:" in directive_content:
                                csp_issues.add(f"'{directive_name}' contains 'data:' URI (potential XSS bypass).")
                                score_total -= 10.0

                        # Check for missing critical directives (simpler check, if not already caught by permissive *)
                        if not script_src and not default_src: # If neither script-src nor default-src is defined
                            csp_issues.add("'script-src' or 'default-src' missing in CSP (weak XSS protection).")
                            score_total -= 10.0
                        elif not script_src and 'none' not in default_src: # If script-src missing and default-src isn't strict
                            csp_issues.add("'script-src' missing in CSP (weak XSS protection, default-src is not 'none').")
                            score_total -= 10.0

                        if not csp_issues:
                            display(HTML(f"    <span class='cyber-text'>    -> CSP seems well configured and robust.</span>"))
                        else:
                            display(HTML(f"    <span class='cyber-crit'>[CSP ALERT]:</span>"))
                            for issue in csp_issues:
                                display(HTML(f"    <span class='cyber-crit'>    - {issue}</span>"))

                    else: # CSP header not found at all
                        display(HTML(f"    <span class='cyber-warn'>[POTENTIAL VULNERABILITY] Shield absent: {header} ({description})</span>"))
                        score_total -= 10.0
                else: # For other headers
                    if header in headers:
                        display(HTML(f"    [OK] Active component: <span class='cyber-text'>{header}</span>"))
                    else:
                        display(HTML(f"    <span class='cyber-warn'>[POTENTIAL VULNERABILITY] Shield absent: {header} ({description})</span>"))
                        score_total -= 10.0
        except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
            handle_request_error(e, "the HTTP shields evaluation")
        except Exception as e:
            display(HTML(f"    <span class='cyber-crit'>[ERROR] An unexpected error occurred during HTTP shields evaluation: {e}</span>"))

        # --- SEQUENCE 04: Form Structure ---
        display(HTML("<br><span class='cyber-text'><b>[*] SEQUENCE 04: Mapping of input fields and forms...</b></span>"))
        try:
            headers_bot = {'User-Agent': 'Mozilla/5.0 Cybersecurity-Audit-Bot'}
            reponse = requests.get(url_initiale, headers=headers_bot, timeout=5)
            soup = BeautifulSoup(reponse.text, 'html.parser')
            formulaires = soup.find_all('form')
            print(f"    [+] {len(formulaires)} form(s) identified on the target node.")
            for i, form in enumerate(formulaires, 1):
                action = form.attrs.get('action', '')
                methode = form.attrs.get('method', 'get').upper()
                inputs = [inp.attrs.get('name') for inp in form.find_all('input') if inp.attrs.get('name')]
                print(f"       -> Form #{i} | Action: '{action}' | Method: {methode} | Inputs: {inputs}")
                if action.startswith('http://'):
                    display(HTML("       <span class='cyber-crit'>[DANGER] Form transaction over unencrypted HTTP!</span>"))
                    score_total -= 15.0
        except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
            handle_request_error(e, "the forms mapping")
        except Exception as e:
            display(HTML(f"    <span class='cyber-crit'>[ERROR] An unexpected error occurred during forms mapping: {e}</span>"))

        # --- SEQUENCE 05: OSINT & Global Grid ---
        display(HTML("<br><span class='cyber-text'><b>[*] SEQUENCE 05: Extracting network tree via worldwide certificates registry...</b></b></span>"))
        url_api = f"https://crt.sh/?q=%25.{domaine_racine}&output=json" # Fixed URL for crt.sh query
        try:
            reponse = requests.get(url_api, timeout=15)
            if reponse.status_code == 200:
                sous_domaines = set(nom for item in reponse.json() for nom in item['name_value'].split('\n') if nom.endswith(domaine_racine) and not nom.startswith('*'))
                display(HTML(f"    [+] {len(sous_domaines)} branches mapped. Live spectral evaluation:"))
                for sd in sorted(sous_domaines):
                    try:
                        ip = socket.gethostbyname(sd)
                        display(HTML(f"       -> <span class='cyber-warn'>[ACTIVE SERVER]</span> {sd} ({ip})\n"))
                    except socket.gaierror:
                        display(HTML(f"       <span class='cyber-warn'>[!] DNS Resolution impossible for subdomain: {sd}</span>"))
                    except Exception as e:
                        display(HTML(f"       <span class='cyber-crit'>[ERROR] An unexpected error occurred for subdomain {sd}: {e}</span>"))
            else:
                display(HTML(f"    <span class='cyber-warn'>[!] Global Grid database unavailable or unexpected response ({reponse.status_code}).</span>"))
        except (requests.exceptions.RequestException, requests.exceptions.Timeout) as e:
            handle_request_error(e, "the OSINT extraction (worldwide certificates registry)")
        except Exception as e:
            display(HTML(f"    <span class='cyber-crit'>[ERROR] An unexpected error occurred during OSINT extraction: {e}</span>"))

        # Final score normalization
        score_final = max(0.0, min(100.0, score_total))

        # --- CIRCULAR GAUGE DISPLAY AREA ---
        display(HTML("<br><br>"))
        display(HTML(generer_graphe_score(score_final)))

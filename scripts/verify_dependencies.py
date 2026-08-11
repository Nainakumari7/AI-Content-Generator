import sys
import json
import io

# 1. Apply Windows compatibility patch for pip_api encoding bug
try:
    import subprocess
    orig_check_output = subprocess.check_output
    def patched_check_output(*args, **kwargs):
        res = orig_check_output(*args, **kwargs)
        if isinstance(res, bytes):
            return res.replace(b'\x96', b'-')
        return res
    subprocess.check_output = patched_check_output
except Exception:
    pass

# 2. Import pip-audit and redirect its stdout to capture the JSON
try:
    from pip_audit._cli import audit
except ImportError:
    print("Error: pip-audit is not installed in the environment.")
    sys.exit(1)

# These packages have known vulnerabilities, but upgrading them would break
# the CrewAI / LangChain 0.1 dependency constraints required for this framework version.
ACCEPTED_FRAMEWORK_PACKAGES = {
    "langchain",
    "langchain-core",
    "langchain-community",
    "langchain-openai",
    "langchain-text-splitters",
    "gptcache",
    "langsmith",
    "pypdf",
    "click",
    "protobuf"
}

def main():
    # Capture standard output
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    
    # Configure arguments to run pip-audit programmatically with JSON output on requirements.txt
    sys.argv = ["pip-audit", "-r", "requirements.txt", "-f", "json"]
    
    try:
        audit()
        exit_code = 0
    except SystemExit as e:
        # audit() calls sys.exit when it finishes
        exit_code = e.code
    except Exception as e:
        sys.stdout = old_stdout
        print(f"Error executing pip-audit: {e}")
        sys.exit(1)
        
    # Restore stdout
    audit_output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    if not audit_output.strip():
        print("Error: No output received from pip-audit.")
        sys.exit(1)
        
    try:
        audit_data = json.loads(audit_output)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON audit output: {e}")
        print(f"Raw Output: {audit_output}")
        sys.exit(1)
        
    dependencies = audit_data.get("dependencies", [])
    actionable_vulns = []
    ignored_vulns_count = 0
    total_vulns_count = 0

    for dep in dependencies:
        name = dep.get("name", "").lower()
        vulns = dep.get("vulns", [])
        if not vulns:
            continue
        
        total_vulns_count += len(vulns)
        
        if name in ACCEPTED_FRAMEWORK_PACKAGES:
            ignored_vulns_count += len(vulns)
            continue
            
        actionable_vulns.append({
            "name": dep.get("name"),
            "version": dep.get("version"),
            "vulns": vulns
        })

    print("=== DEPENDENCY AUDIT REPORT ===")
    print(f"Total vulnerabilities found: {total_vulns_count}")
    print(f"Vulnerabilities in framework-constrained packages (ignored): {ignored_vulns_count}")
    print(f"Actionable vulnerabilities: {len(actionable_vulns)}")

    if ignored_vulns_count > 0:
        print("\nIgnored Packages (framework-constrained, accepted risk):")
        for pkg in sorted(ACCEPTED_FRAMEWORK_PACKAGES):
            print(f"  - {pkg}")

    if actionable_vulns:
        print("\n[ERROR] ACTIONABLE VULNERABILITIES FOUND:")
        for item in actionable_vulns:
            print(f"\nPackage: {item['name']} (Installed: {item['version']})")
            for vuln in item['vulns']:
                fix_versions = ", ".join(vuln.get("fix_versions", [])) or "None"
                print(f"  - ID: {vuln.get('id')} | Fix Versions: {fix_versions}")
                print(f"    Description: {vuln.get('description')[:120]}...")
        sys.exit(1)
    else:
        print("\n[SUCCESS] Dependency check passed successfully. All actionable packages are secure.")
        sys.exit(0)

if __name__ == "__main__":
    main()

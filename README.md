# Secure GenAI Content Generator – Security Enhancement

An advanced, secure-by-design multi-agent content generation system built with **Python**, **CrewAI**, **LangChain**, and **Google Gemini API**. 

This project began as a standard multi-agent content creation notebook and was refactored and hardened into a production-ready application. It incorporates robust application security, AI/LLM security configurations, threat modeling, and a DevSecOps CI pipeline.

---

## 1. Architecture Overview

The system uses three conceptual agents that run sequentially to generate content. Untrusted user parameters are strictly separated, validated, and monitored throughout the execution lifecycle.

### Execution Flow
```
User Input (Topic)
       │
       ▼
┌────────────────────────────────┐
│ 1. Input Security Validator    │ ── (Reject empty, control chars, injections, oversize)
└────────────────┬───────────────┘
                 │ (Sanitized & Delimited)
                 ▼
┌────────────────────────────────┐
│ 2. CrewAI Multi-Agent Execution│
│    ├─ Content Planner          │ ── (Tool-less, delegation=False)
│    ├─ Content Writer           │ ── (Tool-less, delegation=False)
│    └─ Editor                   │ ── (Tool-less, delegation=False)
└────────────────┬───────────────┘
                 │ (Raw Output Markdown)
                 ▼
┌────────────────────────────────┐
│ 3. Output Security Validator   │ ── (Check bounds, redact credentials/Bearer/PEM keys)
└────────────────┬───────────────┘
                 │ (Verified Content)
                 ▼
          Safe Output & JSON Audit Logs
```

---

## 2. Implemented Security Controls

We have implemented a defense-in-depth model aligned with the **OWASP GenAI Top 10** risks:

1. **Input Security Validation** ([validators.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/validators.py)): Centralized screening for size limits, control characters/null bytes, repeated terms, and instruction overrides.
2. **Prompt Separation** ([security.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/security.py)): Strips XML/HTML injections and encapsulates inputs within strict delimiter tags `[USER TOPIC START] ... [USER TOPIC END]` to prevent the model from misinterpreting user input as developer instructions.
3. **Least Privilege Agent Permissions** ([agents.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/agents.py)): Disables agent delegation (`allow_delegation=False`) and strips all execution tools (`tools=[]`) to eliminate excessive agency threats.
4. **Output Security Screening** ([validators.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/validators.py)): Inspects LLM outputs to detect and block private keys (PEM format), Bearer tokens, Gemini API keys, or instruction leak patterns.
5. **Secure Configuration & Environment-based Secrets** ([config.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/config.py)): Zero hardcoded credentials. Configuration is validated at startup, and missing API keys trigger clean, non-leaking errors.
6. **Structured Audit Logging & Redaction** ([audit_logger.py](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/app/audit_logger.py)): Writes logs as JSON Lines to `logs/audit.log`. Sensitive parameters are automatically redacted, and payload parameters are truncated to prevent secondary data exposure.

For detailed mappings of controls to code locations and tests, see [docs/security-controls.md](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/docs/security-controls.md).

---

## 3. Threat Modeling & Vulnerabilities

- **OWASP Threat Model**: Detailed threat rating, attack scenarios, existing controls, and residual risks are documented in [docs/threat-model.md](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/docs/threat-model.md).
- **Vulnerability Findings**: Real vulnerabilities identified in the legacy codebase (e.g. credentials exposed in Jupyter Notebook code cells, unvalidated execution) and their status are captured in [docs/security-findings.md](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/docs/security-findings.md).
- **Remediation Compare**: Before-vs-After code mappings are documented in [docs/remediation.md](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/docs/remediation.md).

---

## 4. DevSecOps Security Pipeline

We integrate automated checks into our CI/CD workflow defined in [.github/workflows/security.yml](file:///e:/Secure%20GenAI%20Content%20Generator%20–%20Security%20Enhancement/.github/workflows/security.yml):

- **Gitleaks**: Scans git history and commits to prevent secret exposure.
- **Semgrep**: Static analysis checking for Python vulnerabilities.
- **Dependency Scanning**: Runs `pip-audit` to detect vulnerable packages.
- **Pytest**: Automated execution of our unit and security test suites.

---

## 5. Local Setup & Execution

### Prerequisites
- Python 3.10 or 3.11
- A Google Gemini API Key (Get one from [Google AI Studio](https://aistudio.google.com/))

### Installation
1. Clone the repository and navigate into the workspace:
   ```bash
   git clone https://github.com/Nainakumari7/AI-Content-Generator.git
   cd AI-Content-Generator
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure your environment variables:
   ```bash
   cp .env.example .env
   ```
   Open the newly created `.env` file and insert your Gemini credentials:
   ```env
   GEMINI_API_KEY=AIzaSyYourGeminiKeyHere
   GEMINI_MODEL=gemini-1.5-flash
   ```

### Running the Application
Execute content generation via the secure entry point:
```bash
python -m app.main "Artificial Intelligence in Cybersecurity"
```

### Running Tests
Execute the pytest suite to verify validation logic, secret configurations, and boundary controls:
```bash
python -m pytest
```
All 21 test assertions should pass successfully.

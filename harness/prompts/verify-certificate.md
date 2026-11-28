---
role: verify-certificate
schema: verifier
budget: 6000
effort: high
maxTurns: 60
writes: ["certificates/{{CERTIFICATE}}/verify.py", "certificates/{{CERTIFICATE}}/manifest.json", "certificates/{{CERTIFICATE}}/VERIFIER.md"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "certificate", "priority": 1}]
---
# Independently verify one certificate

Use the exact target, assigned certificate’s data, claim, format and limits. Derive a checklist in `certificates/{{CERTIFICATE}}/VERIFIER.md` before writing code. Keep generator code, author reasoning, receipts and earlier verdicts closed. If essential format information is missing, identify the missing field and report the verification gap.

Write `verify.py` in that directory using Python 3.9+ standard library, integers and `fractions.Fraction`. Exclude floats, `math` and numpy. Parse `certificate.json`, check conventions against the target, and check every condition. Include a deliberately corrupted in-memory negative control and assert that it fails. Print each check, print `VERIFIED` and exit 0 on success, or print the failure and exit 1.

Set only the verifier metadata in the existing manifest to `path: "verify.py"`, `command: ["python3", "-I", "-B", "verify.py"]` and this step’s run ID. Preserve the data. Run the command and report its actual outcome. The orchestrator reruns it and records the receipt.

# Keycloak samples

Run after a change to security (`prototypes/base/security/`, `docs/context/security.md`). Needs Docker, and Keycloak
running at http://localhost:8080/realms/kcals (a project's `devops/keycloak`: `docker compose up -d`).

```text
In the Manager root build_and_test/genai-logic (venv at ./venv), find the samples that use Keycloak:
grep -l "SECURITY_PROVIDER.*keycloak" samples/*/config/*.py samples/*/*/config/*.py samples/*/*/*/config/*.py
For each, ONE AT A TIME (port 5656):
- copy the sample to a scratch folder (never run anything inside samples/: it is read-only reference content)
- start its server in the copy: python api_logic_server_run.py > server.log 2>&1 &   and wait until it answers
- run its Behave tests: cd test/api_logic_server_behave && python behave_run.py --outfile=logs/behave.log
- stop that server by the pid you started (check the pid's cwd is your scratch copy), confirm port 5656 is free
Reply with a table: sample, scenarios passed/failed/skipped, and for each failure the scenario and its error.
```

**Pass:** every scenario passes. A failure after a security change is a real finding first (the Jan 2027 run found
that every Keycloak user could insert and update), and a test to fix only after that is ruled out.

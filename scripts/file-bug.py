#!/usr/bin/env python3
"""File a Jira bug for the first failed Playwright test in the JSON report."""
import base64, json, os, sys, urllib.parse, urllib.request, urllib.error

REPORT = os.environ.get("PLAYWRIGHT_JSON", "test-results/results.json")
SITE = os.environ["JIRA_SITE"]          # e.g. yourteam.atlassian.net
BASE = os.environ.get("JIRA_BASE_URL") or f"https://{SITE}"
EMAIL = os.environ["JIRA_EMAIL"]
TOKEN = os.environ["JIRA_TOKEN"]        # from GitHub secrets, never printed
PROJECT = os.environ.get("JIRA_PROJECT", "PP")
RUN_URL = os.environ.get("RUN_URL", "")


def failures(node, out):
    for spec in node.get("specs", []):
        for test in spec.get("tests", []):
            for result in test.get("results", []):
                if result.get("status") in ("failed", "timedOut"):
                    out.append({
                        "title": " > ".join(filter(None, [spec.get("title")])) or node.get("title", ""),
                        "error": (result.get("error") or {}).get("message", "no message"),
                        "file": node.get("file", ""),
                    })
    for child in node.get("suites", []):
        failures(child, out)
    return out


def auth_header():
    raw = f"{EMAIL}:{TOKEN}".encode()
    return "Basic " + base64.b64encode(raw).decode()


def api(method, path, body=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", auth_header())
    req.add_header("Accept", "application/json")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def existing(summary):
    jql = f'project = {PROJECT} AND statusCategory != Done AND text ~ "{summary}"'
    try:
        found = api("GET", f"/rest/api/3/search/jql?maxResults=1&fields=key&jql={urllib.parse.quote(jql)}")
    except urllib.error.HTTPError:
        return None
    issues = found.get("issues", [])
    return issues[0]["key"] if issues else None


def comment(key, text):
    body = {"body": {"type": "doc", "version": 1, "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": text}]}]}}
    api("POST", f"/rest/api/3/issue/{key}/comment", body)
    return key


def create(summary, text):
    body = {"fields": {
        "project": {"key": PROJECT},
        "summary": summary[:250],
        "issuetype": {"name": "Bug"},
        "description": {"type": "doc", "version": 1, "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": text}]}]},
    }}
    return api("POST", "/rest/api/3/issue", body)["key"]


def main():
    report = json.load(open(REPORT))
    failed = failures(report, [])
    if not failed:
        print("no failed tests in the report, nothing to file")
        return 0
    first = failed[0]
    summary = f"[ci] {first['title']} fails"
    text = (f"{first['error']}\n\nFile: {first['file']}\n"
            f"Run: {RUN_URL or 'local run'}\nFailed tests in this run: {len(failed)}")
    key = existing(first['title'])
    if key:
        comment(key, f"Failed again.\nRun: {RUN_URL or 'local run'}\n{first['error']}")
        print(f"commented on {key}")
        return 0
    key = create(summary, text)
    print(f"filed {key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

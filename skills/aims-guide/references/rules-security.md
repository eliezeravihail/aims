# Security: rules to check

These rules cover secure design and secure code, so that weaknesses are found and fixed. They ask who may do what, what crosses a trust boundary, where secrets travel, what happens when a check fails, and which outside text can reach a place where it does harm. Memory safety in C and C++, network and cloud configuration, and known holes in library versions are left to dedicated tools.

## Before the rules

Write these down first, from the document or the code. If one cannot be found, say so in the report and do not guess.

1. **Assets.** What would hurt if read, changed or lost: money, personal data, secrets, the right to publish or deploy.
2. **People and programs.** Each kind of user, service, operator, agent and outsider, and what each is allowed to do.
3. **Entry points.** Every place text or files come in: requests, messages, uploads, web pages, repository files, tool results, other services.
4. **Trust boundaries.** Each line where data or a request passes from someone less trusted to something more trusted.
5. **What an attacker starts with.** Name the person, what they can already do, and what they would gain. No gain means no finding.

Based on [OWASP Cheat Sheet, Threat Modeling](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Threat_Modeling_Cheat_Sheet.md), [Anderson, Security Engineering, chapter 27 (Secure Systems Development)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch27.pdf), 27.3.5, and [Trail of Bits, triage brocards](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/vulnerability-triage-brocards/skills/vulnerability-triage-brocards/SKILL.md).

## When a finding counts

**In code**, a finding names three things: the *source* (text an outsider controls), the *sink* (the call where it does harm) and the *missing defence* between them. Follow the value back to where it enters. If the path cannot be shown, write it under "needs checking", not as a violation.

**In a design**, a finding quotes the step or link, names who gains what they should not have, and says which check is absent. A design that says nothing about a check is a question to the author. It becomes a violation when the design shows the operation running without the check.

**Not controlled by an outsider**, unless the page shows otherwise: constants, deployment settings, environment variables, command-line flags given by the operator, values signed and verified by the system.
**Controlled by an outsider**: request fields, headers and unsigned cookies, file names and contents, branch names, issue and mail text, records other users wrote, answers of other companies' services, and the output of a language model that read any of these.

**Never report**: tests and examples, dead code, a general lack of hardening, a missing log line as such, a rule already enforced by the framework in use, or an attack that first needs the power it would give.

Based on [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md), [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), [Trail of Bits, fp-check](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/fp-check/skills/fp-check/SKILL.md) and [Trail of Bits, triage brocards](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/vulnerability-triage-brocards/skills/vulnerability-triage-brocards/SKILL.md).

## Systems that run only on one person's computer

The owner and the programs they start are one party. Something that needs code already running as that user is not a finding ([stablyai/orca security policy](https://raw.githubusercontent.com/stablyai/orca/HEAD/.github/SECURITY.md)). What still crosses a boundary there is *content from elsewhere*: a cloned repository, a downloaded file, a web page, a mail, a package, a tool result. A web page open in the browser can also call a server that listens on the same machine.

| Still holds | Why |
|---|---|
| X7, X8, X9 | A check that opens on failure is as useless here as anywhere. |
| X13, X14, X19 | Files are pushed and shared, logs are pasted, networks are public. |
| X21 to X25, X34 | A repository, download or message can carry the name or content that does harm. A desktop program built on a web page can be hit by X24 as well. |
| X26, X27 | Only for a tool that fetches given addresses, or that opens a local port. |
| X29, X30 | Installing is running someone else's code as the owner. |
| X31 to X35 | An agent acts with all the owner's rights on text it did not write. |
| X4, X5 | Only where an agent is one party and the owner the other: the agent must not approve itself. |

Usually does not hold: X1, X2, X6, X11, X12, X15, X16, X20 and X28, because there is no second user. The rest (X3, X10, X17, X18) hold only for the links to other services. They come back once the tool listens on a network, stores other people's data, or the machine has several accounts.

## Who may do what

### X1 Missing authorization
**Rule.** Every operation that reads private data or changes something checks, on the trusted side and on every call, that this caller may do it. What is not explicitly allowed is refused.
**Violation.** A route, command, message handler or job that acts without a permission check, while a sibling operation has one. A check that exists only in the screen or client. A check at the first step of a flow and none at the later steps, which can be called directly. In a design: an operation with no named role or permission.
**Not a violation.** A deliberately public operation, such as a login page, health check or public catalogue. A check done by middleware, a gateway or a base class that covers this route: look for it first. Missing checks in browser code, when the server checks. Knowing the caller's identity is not enough: that is authentication, and this rule still applies.
**Fix.** Deny by default in one shared place, and declare the needed permission on each operation (complete mediation).
**Example.**
```python
# bad
@route("POST", "/orders/{id}/refund")
def refund(id): payments.refund(id)
# good
@route("POST", "/orders/{id}/refund", requires="orders.refund")
def refund(id): payments.refund(id)
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP ASVS 5.0, V8 Authorization](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x17-V8-Authorization.md), 8.2.1 and 8.3.1. [OWASP Top 10 2025, A01 Broken Access Control](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A01_2025-Broken_Access_Control.md). [OWASP Cheat Sheet, Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Authorization_Cheat_Sheet.md), "Deny by Default" and "Validate the Permissions on Every Request". [OWASP Developer Guide, Security Principles](https://raw.githubusercontent.com/OWASP/DevGuide/HEAD/docs/en/02-foundations/03-security-principles.md), "Complete Mediation".

### X2 Object-level authorization (IDOR, BOLA)
**Rule.** When the caller names a record, check that this caller may use this record, not only that they may use the operation. In a system with several customers, the customer comes from the verified login, never from the request.
**Violation.** *Source:* an id, file name or customer number from the request. *Sink:* a lookup, change or delete by that id. *Missing:* a filter by owner or customer, or a check after loading. In a design: "get order by id" with no word on whose order.
**Not a violation.** Records everyone may read. Staff roles that may see all records, if the design says so. A query already limited by row-level rules in the database or by a scoped data layer. Long random ids make guessing hard but are not a check: report, at a lower severity.
**Fix.** Look up inside the caller's own set, or check ownership right after loading. Return the same "not found" for both cases.
**Example.**
```python
# bad
order = db.orders.get(request.params["id"])
# good
order = db.orders.get(id=request.params["id"], customer_id=session.customer_id)
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP API Security 2023, API1 Broken Object Level Authorization](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xa1-broken-object-level-authorization.md). [OWASP ASVS 5.0, V8 Authorization](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x17-V8-Authorization.md), 8.2.2 and 8.4.1. [OWASP Cheat Sheet, IDOR Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md). [OWASP Cheat Sheet, Multi-Tenant Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.md).

### X3 Least privilege
**Rule.** Give each person, service, token and job only the rights its task needs, for only as long as it needs them.
**Violation.** A wildcard or administrator right (`*`, `admin`, owner, root) on something with a narrow job. One shared account or key used by several services. A read-only task with write access. An open-ended command interface given where a few named operations would do. Count the rights granted against the operations described, and name the extra ones.
**Not a violation.** Installers and maintenance tools that truly need broad rights, if limited in time and recorded. An emergency path that is restricted, monitored and tested. The owner's own tools on their own computer. A broad right that the platform cannot split, when the text says so.
**Fix.** Split the role, scope the token to named resources, use one identity per service, and prefer temporary access. Replace an open interface with small operations.
**Example.**
```yaml
# bad
report-job: {database: "*", rights: [read, write, admin]}
# good
report-job: {database: orders, rights: [read], expires: 1h}
```
**Applies to.** both
**Severity.** medium; high when the holder also reads outside content or faces the internet
**Source.** [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html), "Least Privilege", "Small Functional APIs" and "Temporary Access". [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.4. [OWASP ASVS 5.0, V13 Configuration](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md), 13.2.2. [OWASP Cheat Sheet, Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Authorization_Cheat_Sheet.md), "Enforce Least Privileges".

### X4 Self-approval (separation of duties)
**Rule.** Where an action needs approval, the one who asks must not be able to approve it, directly or by a second route.
**Violation.** An approval step that never compares requester and approver. An approver chosen by the requester with no limit. A requester who may edit the approver list, the threshold or the rule. Splitting one amount into parts to stay under the limit. A program or agent that both proposes a sensitive action and confirms it.
**Not a violation.** Actions that need no approval at all. A one-person team, if the text says so and the action is recorded. An automatic approval of low-risk cases by a fixed rule that the requester cannot change. An emergency path that is reviewed afterwards.
**Fix.** Refuse when approver equals requester, check it on the trusted side at the moment of execution, and keep the policy where requesters cannot write (multi-party authorization).
**Example.**
```python
# bad
def approve(expense, user): expense.status = "approved"
# good
def approve(expense, user):
    if user.id == expense.requested_by: raise NotAllowed("own request")
    require(user, "expenses.approve")
    expense.status = "approved"
```
**Applies to.** both
**Severity.** high
**Source.** [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html), "Multi-Party Authorization". [Google, Building Secure and Reliable Systems, chapter 14 (Deploying Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch14.html), "Require Code Reviews" and "Verify Artifacts, Not Just People". [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.2.1. [OWASP ASVS 5.0, V2 Validation and Business Logic](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), 2.3.5. [OWASP Developer Guide, Security Principles](https://raw.githubusercontent.com/OWASP/DevGuide/HEAD/docs/en/02-foundations/03-security-principles.md), "Separation of Duties".

### X5 Approval that is not tied to the action
**Rule.** An approval names the exact action: who, what, on which target, with which values. It is valid once, for a short time, and is checked again just before the action runs.
**Violation.** A stored `approved = true` that survives a later change of amount, target or content. An approval screen that shows a summary while the real values differ or are hidden. A confirmation flag sent by the party that wants the action. "Approve all" that covers actions not yet known.
**Not a violation.** A standing permission granted on purpose, narrow and revocable. Approval of a fixed version, such as one commit or one file hash. A summary shown together with the full details.
**Fix.** Bind the approval to a hash or a copy of the action, expire it, use it up in one atomic step, and ask again after any change.
**Example.**
```python
# bad
if transfer.approved: bank.send(transfer)
# good
approval = approvals.take_once(transfer.id)
if approval.digest != digest(transfer) or approval.expired(): raise NotApproved()
bank.send(transfer)
```
**Applies to.** both
**Severity.** high for money, publishing, deletion or rights; otherwise medium
**Source.** [OWASP Cheat Sheet, Transaction Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Transaction_Authorization_Cheat_Sheet.md), 1.1, 1.5, 2.6 and 2.8. [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "High-Impact Action Integrity Controls". [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html), "Potential Pitfalls".

### X6 Confused deputy
**Rule.** A service that acts for someone uses that person's rights, not its own larger ones.
**Violation.** A service with broad rights takes a target from a caller (a file, record, account or address) and acts on it without asking whether *that caller* may. An internal service that trusts any call from another internal service to be right about the user. A plug-in or tool server that uses one shared account for all users.
**Not a violation.** A service acting on its own behalf, such as a nightly clean-up. A service account whose reach is no larger than what every caller may do. A call that carries the user's verified identity and is checked at the far end.
**Fix.** Pass the original user's verified identity along and check it at the resource, or act with a token limited to that user.
**Example.**
```python
# bad: the export service can read every folder
def export(path): return storage_as_service.read(path)
# good
def export(path, user):
    require(user, "read", path)
    return storage_as_service.read(path)
```
**Applies to.** both
**Severity.** high
**Source.** [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.3. [OWASP ASVS 5.0, V8 Authorization](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x17-V8-Authorization.md), 8.3.3. [Google, Building Secure and Reliable Systems, chapter 6 (Design for Understandability)](https://google.github.io/building-secure-and-reliable-systems/raw/ch06.html), on trusted computing bases and end-user context tickets. [OWASP Cheat Sheet, MCP Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/MCP_Security_Cheat_Sheet.md), "Confused Deputy Problem".

## When things fail

### X7 Fail open
**Rule.** When a security check cannot finish (error, timeout, missing setting, unknown case), the answer is no.
**Violation.** A catch around a permission, signature or policy check that goes on, or returns true. A default branch that allows. A check that is skipped when its key, list or service is missing. A guard or hook whose crash or timeout lets the action through. A transaction carried on after its validation raised an error. In a design: a check with no stated result for "could not check".
**Not a violation.** Failing open in something that is not a security check, such as recommendations or a cache. An advisory tool that says it only informs. A written decision to put availability first, with the risk named. A fallback to a stricter check.
**Fix.** Deny on error, stop at start-up when the setting is missing, roll back the whole transaction, and test the failure path (fail-safe defaults).
**Example.**
```python
# bad
try:
    allowed = policy.check(user, action)
except Timeout:
    allowed = True
# good
try:
    allowed = policy.check(user, action)
except Timeout:
    allowed = False
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP ASVS 5.0, V16 Logging and Error Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), 16.5.3. [OWASP Top 10 2025, A10 Mishandling of Exceptional Conditions](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A10_2025-Mishandling_of_Exceptional_Conditions.md). [Google, Building Secure and Reliable Systems, chapter 8 (Design for Resilience)](https://google.github.io/building-secure-and-reliable-systems/raw/ch08.html), on failing open and failing closed. [OWASP Cheat Sheet, Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Authorization_Cheat_Sheet.md), "Exit Safely when Authorization Checks Fail". [Trail of Bits, fail-open switches](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/insecure-defaults/references/fail-open-security.md).

### X8 Insecure default
**Rule.** A system that nobody configured is in its safe state. Turning protection off takes a deliberate, visible step.
**Violation.** A switch whose unset value disables a protection. A fallback literal for a key or password (`get("SECRET", "dev-secret")`). A shipped default account. Debug mode, a public bucket, or world-writable file rights as the starting value. `0`, `-1` or empty meaning "no limit" without saying so. The test: does it *run* with the unsafe value, or stop?
**Not a violation.** A default that is safe, whatever the flag is called. A random value made at each start. Values in test fixtures. A development-only file that production cannot load. A server bound to the local machine only.
**Fix.** Require the setting and refuse to start without it. Make the safe value the default and name the unsafe option plainly.
**Example.**
```python
# bad
SIGNING_KEY = os.environ.get("SIGNING_KEY", "dev-key")
REQUIRE_LOGIN = os.environ.get("REQUIRE_LOGIN", "false") == "true"
# good
SIGNING_KEY = os.environ["SIGNING_KEY"]
REQUIRE_LOGIN = os.environ.get("REQUIRE_LOGIN", "true") != "false"
```
**Applies to.** both
**Severity.** high for a known key or no login; medium otherwise
**Source.** [Trail of Bits, fallback secrets](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/insecure-defaults/references/fallback-secrets.md) and [Trail of Bits, fail-open switches](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/insecure-defaults/references/fail-open-security.md). [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.4 on safe defaults. [OWASP ASVS 5.0, V6 Authentication](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x15-V6-Authentication.md), 6.3.2. [OWASP Top 10 2025, A02 Security Misconfiguration](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A02_2025-Security_Misconfiguration.md). [Trail of Bits, sharp-edges](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/sharp-edges/skills/sharp-edges/SKILL.md), "Dangerous Defaults".

## What crosses a boundary

### X9 Trust given by position
**Rule.** Data and requests that cross a trust boundary are checked on the trusted side. Being inside the network, on the same machine or from a known partner is not proof of anything.
**Violation.** The server relies on a check made in the browser or app. A price, role, user id or "is admin" value is taken from the request. An internal service accepts calls with no authentication "because it is internal". A header set by the caller decides identity or address. In a design: an arrow from an outside party into a trusted part with no check named on it.
**Not a violation.** Client checks for convenience, repeated on the server. Calls inside one process. Values signed by the server and verified on return. A proxy header, when only the proxy can reach the service and it overwrites that header. Missing format checks on fields that reach no sink.
**Fix.** Move the decision to the trusted side, read security facts from the session or database, and authenticate service-to-service calls.
**Example.**
```python
# bad
total = request.json["total"]
# good
total = price_list.total_of(request.json["items"])
```
**Applies to.** both
**Severity.** high when identity, rights or money depend on it; otherwise low
**Source.** [OWASP ASVS 5.0, V2 Validation and Business Logic](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), 2.2.2. [OWASP ASVS 5.0, V13 Configuration](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md), 13.2.1. [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html), "Zero Trust Networking". [Google, Building Secure and Reliable Systems, chapter 6 (Design for Understandability)](https://google.github.io/building-secure-and-reliable-systems/raw/ch06.html), on trust boundaries. [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.5. [OWASP API Security 2023, API10 Unsafe Consumption of APIs](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xaa-unsafe-consumption-of-apis.md).

### X10 Unverified or replayable message
**Rule.** A message that causes an action proves who sent it and that it was not altered, and the same message cannot cause the action twice.
**Violation.** A webhook, queue consumer or callback that acts on the body with no signature check. A check that is skipped when the signature is absent. A signature that does not cover the fields acted on. Comparing signatures with ordinary `==`. A signed payment, unlock or order message with no unique id or time limit.
**Not a violation.** Messages that only trigger a fresh read from the trusted source. Repeats that change nothing (an idempotent action). A queue that only authenticated services can write to. Replays of public data.
**Fix.** Verify a keyed signature over the raw body, the id and the time. Compare in constant time. Refuse old times and ids already seen.
**Example.**
```python
# bad
def on_payment(req): orders.mark_paid(req.json["order_id"])
# good
def on_payment(req):
    event = verify_signature(req.raw_body, req.headers, key=WEBHOOK_KEY, max_age=300)
    if seen.add(event.id): orders.mark_paid(event.order_id)
```
**Applies to.** both
**Severity.** high when it moves money, goods or rights; otherwise medium
**Source.** [OWASP Cheat Sheet, Webhook Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Webhook_Security_Cheat_Sheet.md). [Anderson, Security Engineering, chapter 4 (Protocols)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch04.pdf), 4.3 and 4.4. [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G409.

### X11 No trace of a sensitive action
**Rule.** A design says which sensitive actions are recorded, with who, what, when and the result, in a place that the actor cannot change.
**Violation.** A design or module that grants rights, approves, moves money, deletes in bulk, reads others' private data or uses an emergency path, and keeps no record. A record that the same actor can edit or delete. A shared account that hides which person acted.
**Not a violation.** Ordinary actions with no record. Code reviewed alone, when recording may live elsewhere: ask instead. Log text that contains a user's words, unless a program reads the log and trusts it. Single-user tools.
**Fix.** Write an audit entry in the same step as the action, append-only or on another system. Give each person and service its own identity.
**Example.**
```text
# bad
Support staff may open any customer's file.
# good
Support staff may open a customer's file for a named case. Each opening is
recorded with staff id, customer, case and time, in a log staff cannot edit.
```
**Applies to.** design
**Severity.** medium
**Source.** [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html), "Auditing". [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.2.3. [OWASP ASVS 5.0, V16 Logging and Error Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), 16.2.1, 16.3 and 16.4. [OWASP Top 10 2025, A09 Security Logging and Alerting Failures](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A09_2025-Security_Logging_and_Alerting_Failures.md). Reviewers of code changes exclude this: see "Where the sources disagree".

### X12 No limit on guessing or on paid work
**Rule.** Limit how often a secret can be guessed, and how much an unknown caller can make the system spend.
**Violation.** A login, reset code, one-time code or coupon check with no limit on attempts. An open operation that sends messages, calls a paid service or starts heavy work with no quota. An agent loop with no limit on steps, time or cost. In a design: such an operation with no limit named.
**Not a violation.** A missing rate limit on ordinary operations: do not report it. A limit held by the gateway, provider or login service. Codes too long to guess (128 bits). Internal tools with known users. Slow code that no outsider can trigger.
**Fix.** Count attempts per account and per source, expire codes, set quotas and a hard spending cap, and bound every loop.
**Example.**
```python
# bad
def check_code(user, code): return user.reset_code == code   # six digits, no limit
# good
def check_code(user, code):
    limiter.hit(f"reset:{user.id}", max_tries=5, per=timedelta(minutes=10))
    return hmac.compare_digest(user.reset_code, code)
```
**Applies to.** both
**Severity.** high for guessing a login or reset code; medium for cost
**Source.** [OWASP ASVS 5.0, V6 Authentication](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x15-V6-Authentication.md), 6.3.1 and 6.6.3. [OWASP ASVS 5.0, V2 Validation and Business Logic](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), 2.4.1. [OWASP Cheat Sheet, Transaction Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Transaction_Authorization_Cheat_Sheet.md), 2.4. [OWASP LLM Top 10 2026, LLM06 Unbounded Consumption](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM06_UnboundedConsumption.md). [Semgrep, agent-unbounded-loop](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/agent-unbounded-loop/agent-unbounded-loop.yaml). Several reviewers exclude the general case: see "Where the sources disagree".

## Secrets and private data

### X13 Secret in the code
**Rule.** No password, key or token stands in source, in a committed configuration file, in an image, or in code sent to the user's device.
**Violation.** A literal with the look of a real secret, assigned to a name such as password, token, key or secret, or used in a connection string or authorization header. A private key block. A secret inside a mobile app or browser bundle. A secret deleted from the file but still in use.
**Not a violation.** Placeholders (`changeme`, `<token>`, `xxxx`), empty values and examples. Fake secrets in tests. Names of secrets, such as a variable name or a vault path. Public keys and identifiers meant to be public. Encrypted secrets whose key is elsewhere. Reading a secret from the environment, or from a file limited to its owner.
**Fix.** Move it to a secret store or the environment, and **replace the secret**: deleting the line does not undo the exposure.
**Example.**
```python
# bad
client = Mail(key="live_9f3b0c77d1e24a")
# good
client = Mail(key=os.environ["MAIL_KEY"])
```
**Applies to.** both
**Severity.** high
**Source.** [Sonar S6418](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S6418.html). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G101. [Google, Building Secure and Reliable Systems, chapter 14 (Deploying Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch14.html), "Don't Check In Secrets!". [OWASP Cheat Sheet, Secrets Management](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Secrets_Management_Cheat_Sheet.md). [orca-code-scanner](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/skills/orca-code-scanner/SKILL.md), on moving and replacing a secret.

### X14 Secret or private data in a place many can read
**Rule.** Keep secrets and private data out of logs, addresses, error answers, caches, command lines and prompts.
**Violation.** *Source:* a password, token, key, card number, or personal data. *Sink:* a log call, a URL query, an error sent to the caller, an analytics or tracking service, a commit, a model prompt or an agent's memory. Dumping the whole environment, request or headers. A stack trace or database message returned to outsiders. In a design: a secret handed to a part that only needs the result.
**Not a violation.** Logging that is masked, or only the last characters. Logging ids, addresses without secrets, counts and file names. Full traces in a log that only operators read, without secrets in them. Detailed errors in a local tool shown to its own user. Personal data sent to a provider the design names for that purpose.
**Fix.** Redact at one shared point before data leaves, return a general message with a reference number, and let a trusted part use the secret so that others never hold it.
**Example.**
```python
# bad
log.info("login %s", request.json)
prompt = f"Use the key {API_KEY} to fetch the invoice."
# good
log.info("login user=%s", user.id)
prompt = "Call fetch_invoice(number)."     # the tool holds the key
```
**Applies to.** both
**Severity.** high for live secrets; medium for personal data and traces
**Source.** [OWASP Cheat Sheet, Logging](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Logging_Cheat_Sheet.md), "Data to exclude". [OWASP ASVS 5.0, V16 Logging and Error Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), 16.2.5 and 16.5.1. [OWASP ASVS 5.0, V14 Data Protection](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x23-V14-Data-Protection.md), 14.2.1. [OWASP LLM Top 10 2026, LLM08 Hidden Context Exposure](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM08_HiddenContextExposure.md), "Do Not Put Sensitive Data in Hidden Context". [CodeQL, clear-text logging](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-312/CleartextLogging.qhelp). [orca-skills, redact.py](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/plugins/security-engineer/skills/run/redact.py).

### X15 More fields than needed (excessive exposure, mass assignment)
**Rule.** Name the fields that may leave and the fields that may be changed. Do not send or bind whole records.
**Violation.** *Out:* a stored record turned whole into an answer (`return user.to_dict()`), when it holds fields this caller should not see. *In:* a request body copied straight into a record (`User(**request.json)`, `update(body)`), when the record has fields such as role, owner, balance or status. Name the harmful field. In a design: an answer described as "the customer" with private fields in it.
**Not a violation.** A record with only harmless fields. A framework form or schema that lists its fields. An operation for administrators who may see and set everything. A type made for this answer.
**Fix.** Use a separate input and output type with an explicit list of fields.
**Example.**
```python
# bad
user.update(**request.json)              # body may hold role="admin"
# good
user.update(name=request.json["name"], phone=request.json["phone"])
```
**Applies to.** both
**Severity.** high when a right or a secret is exposed or settable; otherwise medium
**Source.** [OWASP API Security 2023, API3 Broken Object Property Level Authorization](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xa3-broken-object-property-level-authorization.md). [OWASP ASVS 5.0, V15 Secure Coding and Architecture](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), 15.3.1 and 15.3.3. [OWASP Cheat Sheet, Mass Assignment](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Mass_Assignment_Cheat_Sheet.md).

## Identity and cryptography

### X16 Weak password storage
**Rule.** Store passwords only through a slow password-hashing function with its own salt.
**Violation.** Passwords in plain text, encrypted, or hashed with a fast function (MD5, SHA-1, SHA-256), salted or not. Settings below the OWASP minimum: Argon2id with 19 MiB of memory, 2 rounds and 1 lane; scrypt with cost 2^17, block size 8; bcrypt with work factor 10.
**Not a violation.** Fast hashes for file checks, cache keys, or long random tokens. A password for *another* system, which must be read back: that belongs in a secret store. Login handled by an outside provider. An old hash that is replaced at the next login.
**Fix.** Argon2id, or bcrypt or scrypt where it is missing, from a maintained library.
**Example.**
```python
# bad
user.password = sha256(password.encode()).hexdigest()
# good
user.password = argon2.PasswordHasher().hash(password)
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP Cheat Sheet, Password Storage](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Password_Storage_Cheat_Sheet.md). [OWASP ASVS 5.0, V11 Cryptography](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x20-V11-Cryptography.md), 11.4.2. [Sonar S4790](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S4790.html).

### X17 Predictable secret value
**Rule.** Tokens, reset codes, session ids and keys come from the system's secure random source, with at least 128 bits, unless they are short-lived codes with a limit on attempts.
**Violation.** `random`, `Math.random`, a clock, a counter, a user id or a hash of these used to make a value whose secrecy protects something.
**Not a violation.** Ordinary random numbers for games, samples, test data, colours, retries or load spreading. Ids that are not secret. Fully random UUIDs (version 4): the sources differ, so note it at most. Time-based ones used as a secret are a violation.
**Fix.** Use `secrets`, `crypto.randomBytes`, `SecureRandom` or `crypto/rand`.
**Example.**
```python
# bad
token = str(random.randint(0, 10**9))
# good
token = secrets.token_urlsafe(32)
```
**Applies to.** code
**Severity.** high
**Source.** [OWASP ASVS 5.0, V11 Cryptography](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x20-V11-Cryptography.md), 11.5.1. [Sonar S2245](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2245.html). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G404. [OWASP ASVS 5.0, V7 Session Management](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x16-V7-Session-Management.md), 7.2.3. [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md), "Check Context First".

### X18 Broken or home-made cryptography
**Rule.** Use a maintained library, with a current authenticated cipher. Do not design your own.
**Violation.** DES, RC4, ECB mode, or MD5 or SHA-1 where security depends on it. Encryption without protection against change. A fixed or repeated nonce or initial value. A hand-written cipher, signature or key exchange. Encoding (Base64) or a fixed XOR described as encryption.
**Not a violation.** MD5 or SHA-1 for checksums, cache keys and non-security ids. An old algorithm that an outside standard demands, if the text says so. Reading old data in order to move it. SHA-256 for integrity.
**Fix.** AES-GCM or ChaCha20-Poly1305 through a high-level library that makes the nonce itself.
**Example.**
```python
# bad
cipher = AES.new(key, AES.MODE_ECB)
# good
box = AESGCM(key); nonce = os.urandom(12)
data = nonce + box.encrypt(nonce, text, None)
```
**Applies to.** both
**Severity.** high when it guards a secret, money or identity; otherwise medium
**Source.** [OWASP ASVS 5.0, V11 Cryptography](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x20-V11-Cryptography.md), 11.2.1 and 11.3. [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G401, G405 and G407. [Anderson, Security Engineering, chapter 4 (Protocols)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch04.pdf), 4.9. [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md), "Check Context First".

### X19 Unprotected connection
**Rule.** Traffic that leaves the machine is encrypted, and the other side's certificate or key is checked.
**Violation.** `verify=False`, `InsecureSkipVerify`, an empty trust manager, or accepting any SSH host key. Plain `http://`, `ftp://` or an unencrypted database link that carries secrets, logins or private data, or fetches code to run. In a design: such a link between machines with no word on protection.
**Not a violation.** Links to the same machine. Tests. Encryption ended at a load balancer or service mesh that the design names. `http://` in a namespace name, comment or redirect to HTTPS. A private certificate authority that is configured on purpose.
**Fix.** Turn checking back on, and add the private authority's certificate to the trust list when needed.
**Example.**
```python
# bad
requests.post("https://bank.example/pay", json=body, verify=False)
# good
requests.post("https://bank.example/pay", json=body, timeout=10)
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP ASVS 5.0, V12 Secure Communication](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x21-V12-Secure-Communication.md), 12.2.1, 12.3.1 and 12.3.2. [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G402 and G106. [Bandit, requests without certificate validation](https://raw.githubusercontent.com/PyCQA/bandit/main/bandit/plugins/crypto_request_no_cert_validation.py).

### X20 Token or session accepted too easily
**Rule.** Before trusting a login token, check its signature, allowed algorithm, expiry and intended receiver. A session gets a new id at login, and ends at logout, on a password change and when the account is closed.
**Violation.** A token decoded without verification and then used. The algorithm taken from the token itself, or `none` allowed. Expiry checking switched off. A token accepted without checking which service it was made for, where one issuer serves several. A session id kept across login, or placed in a URL. In a design: no way to withdraw access.
**Not a violation.** Decoding without verification only to show, log or route, with a verified check before use. A framework or gateway that checks all of this. Short-lived tokens with a named way to cut them off. Session times that differ from your taste.
**Fix.** One shared verify function with a fixed list of algorithms and the expected receiver. Renew the session id when rights change.
**Example.**
```python
# bad
claims = jwt.decode(token, options={"verify_signature": False})
# good
claims = jwt.decode(token, KEY, algorithms=["RS256"], audience="orders")
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP ASVS 5.0, V9 Self-contained Tokens](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x18-V9-Self-contained-Tokens.md), 9.1.1 to 9.2.4. [OWASP ASVS 5.0, V7 Session Management](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x16-V7-Session-Management.md), 7.2.4 and 7.4. [OWASP Cheat Sheet, Session Management](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Session_Management_Cheat_Sheet.md), "Renew the Session ID". [Sonar S5659](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S5659.html).

## Outside text that becomes an instruction

### X21 Query injection
**Rule.** Outside values reach a database only as bound parameters, never as part of the query text.
**Violation.** *Source:* an outside value. *Sink:* a query built by joining, formatting or a template string. *Missing:* parameters, or a fixed list for names of tables and columns. The same holds for search, directory and document databases that accept operators inside the value.
**Not a violation.** Placeholders with values passed separately. An object-relational mapper's normal calls. Joined text made only of constants. A column name picked from a fixed list. A number already converted to a number. A migration run by its author.
**Fix.** Parameterised query. For a sort column, a lookup in a fixed table. Better still, a query type that accepts only constants.
**Example.**
```python
# bad
db.execute(f"SELECT * FROM books WHERE title = '{title}'")
# good
db.execute("SELECT * FROM books WHERE title = %s", (title,))
```
**Applies to.** code
**Severity.** high
**Source.** [OWASP ASVS 5.0, V1 Encoding](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md), 1.2.4. [Google, Building Secure and Reliable Systems, chapter 12 (Writing Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch12.html), "SQL Injection Vulnerabilities: TrustedSqlString". [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.2. [OWASP Cheat Sheet, SQL Injection Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.md). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G201, G202 and G701.

### X22 Command and argument injection
**Rule.** Start programs with a list of arguments and no shell, and do not let an outside value be read as an option.
**Violation.** *Source:* an outside value, including file and branch names. *Sink:* `os.system`, `shell=True`, `exec`, back-ticks, `eval` in a shell script, or a workflow step that pastes the value into a script. *Missing:* an argument list. Also a list whose value may begin with `-` and be taken as an option.
**Not a violation.** A shell call with a constant string. Values only the operator sets. A shell script run by its own author with their own arguments. An argument list with a value after `--`, or checked against a fixed pattern.
**Fix.** Use a library function in place of the program. Otherwise pass a list, put `--` before the value where the program supports it, and check the value.
**Example.**
```python
# bad
subprocess.run(f"git log {branch}", shell=True)
# good
if not SAFE_BRANCH.fullmatch(branch): raise ValueError(branch)   # no leading "-"
subprocess.run(["git", "log", branch, "--"])
```
**Applies to.** code
**Severity.** high
**Source.** [OWASP Cheat Sheet, OS Command Injection Defense](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.md). [OWASP ASVS 5.0, V1 Encoding](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md), 1.2.5. [CodeQL, unsafe shell command construction](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-078/UnsafeShellCommandConstruction.qhelp). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G204 and G702. [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), on shell scripts and trusted values.

### X23 Path traversal
**Rule.** An outside name must not choose a place outside the intended folder. Resolve the full path first, then check that it is inside, then use the checked path.
**Violation.** *Source:* a file name, path, archive entry or link from outside. *Sink:* open, write, delete, serve or unpack. *Missing:* a containment check on the resolved path. Weak checks count as missing: removing `../`, or a plain prefix test that also accepts `/srv/uploads-old`.
**Not a violation.** A path from settings or the operator. A file argument the user gives to their own command-line tool. A server-made name, with the outside name kept only as a label. A library or operation that already refuses to leave the folder.
**Fix.** Use an id that maps to a stored path. Otherwise resolve and compare whole path parts, links included. For archives, use the safe extraction mode.
**Example.**
```python
# bad
open(f"/srv/uploads/{name}")
# good
base = Path("/srv/uploads").resolve(); target = (base / name).resolve()
if not target.is_relative_to(base): raise NotAllowed(name)
target.open()
```
**Applies to.** code
**Severity.** high
**Source.** [OWASP Cheat Sheet, Path Traversal Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.md). [OWASP ASVS 5.0, V5 File Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x14-V5-File-Handling.md), 5.3.2 and 5.3.3. [CodeQL, archive extraction](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-022/TarSlip.qhelp). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G304 and G305.

### X24 Cross-site scripting
**Rule.** Outside text is shown in a page only through the framework's escaping, or through a maintained HTML cleaner when markup is wanted.
**Violation.** *Source:* text from a request, another user or a model. *Sink:* `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, `|safe`, `mark_safe`, `document.write`, a template with escaping off, or HTML built by joining strings. Also an outside address used as a link without checking its scheme.
**Not a violation.** Normal `{value}` or `{{ value }}` output in frameworks that escape. Constant HTML. Output cleaned just before. Answers sent as JSON with the right content type. Text shown in a terminal: see X34.
**Fix.** Remove the escape hatch, or clean the HTML at the point of use. Allow only `https`, `http` and `mailto` links.
**Example.**
```javascript
// bad
box.innerHTML = review.text;
// good
box.textContent = review.text;
```
**Applies to.** code
**Severity.** high when stored and shown to others; otherwise medium
**Source.** [OWASP Cheat Sheet, Cross Site Scripting Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.md). [OWASP ASVS 5.0, V3 Web Frontend](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md), 3.2.2. [OWASP ASVS 5.0, V1 Encoding](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md), 1.2.1 and 1.2.2. [Google, Building Secure and Reliable Systems, chapter 12 (Writing Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch12.html), "Preventing XSS: SafeHtml". [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), on frameworks that escape.

### X25 Data parsed as code
**Rule.** Outside data is read with a format that can hold only data. It never goes to a loader or evaluator that can run code or open other files.
**Violation.** *Source:* a request, upload, download, cache or repository file others can write. *Sink:* `eval`, `exec`, `pickle`, `yaml.load` with an unsafe loader, native object reading in Java or PHP, a template compiled from outside text, or an XML parser with outside entities on. *Missing:* a data-only format or safe mode.
**Not a violation.** JSON. `yaml.safe_load`. Files the program itself wrote in a place only it can write. XML parsers that have outside entities off by default. Outside values passed *into* a fixed template. A plug-in system whose stated job is to run code the owner installs.
**Fix.** JSON with a schema, the safe loader, a sandbox for real scripting, and document types switched off for XML.
**Example.**
```python
# bad
settings = yaml.load(upload.read(), Loader=yaml.Loader)
# good
settings = Settings.model_validate(yaml.safe_load(upload.read()))
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP Cheat Sheet, Deserialization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Deserialization_Cheat_Sheet.md). [OWASP Cheat Sheet, XML External Entity Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.md). [CodeQL, XML external entities](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-611/Xxe.qhelp). [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md), "Always Flag". [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md), G708 and G709.

### X26 Server-side request forgery
**Rule.** When an outsider supplies an address that the server fetches, limit where it can go.
**Violation.** *Source:* a full address or host from outside: webhook target, image link, import link, tool argument. *Sink:* a fetch from a machine that can reach something the outsider cannot. *Missing:* a list of allowed hosts or, for free addresses, a refusal of private and local ranges, checked on the resolved address and after each redirect.
**Not a violation.** A host from settings with an outside value only in the path or query, when that value is encoded and cannot change the host. Fetches made by the user's own browser. A tool on the user's own machine fetching what the user typed. A fetch from an isolated network with nothing to reach.
**Fix.** A fixed list of hosts. Otherwise a fetcher in its own network, `https` only, no automatic redirects, private ranges refused at connect time.
**Example.**
```python
# bad
image = http.get(request.json["avatar_url"])
# good
image = outbound.get(request.json["avatar_url"], schemes={"https"},
                     allow_private=False, follow_redirects=False)
```
**Applies to.** both
**Severity.** high when internal services or cloud credentials are reachable; otherwise medium
**Source.** [OWASP Cheat Sheet, SSRF Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.md). [OWASP Cheat Sheet, Webhook Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Webhook_Security_Cheat_Sheet.md), on addresses given by subscribers. [OWASP ASVS 5.0, V15 Secure Coding and Architecture](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), 15.3.2. [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), on control of the host. [CodeQL, partial request forgery](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-918/PartialServerSideRequestForgery.qhelp).

### X27 Request from a foreign site (CSRF, open CORS)
**Rule.** A change made with a login that the browser sends by itself needs proof that the request came from your own pages, and only named sites may read private answers. The same goes for a server on the user's own machine.
**Violation.** A cookie login, a changing operation and no token, origin check or header check. The framework's protection switched off for such a route. A change made by GET. An answer that repeats any `Origin` and also allows credentials. A local server that acts on requests and checks neither origin nor a token.
**Not a violation.** Interfaces that need a token in a header the browser does not add itself. Login-free public data with `*`. Framework protection that is on. Webhooks from servers: those need X10. Read-only GET.
**Fix.** Turn on the framework's protection, set `SameSite` cookies as a second layer, and keep a fixed list of origins. For a local server: bind to the local address, check `Origin`, and require a token made at start-up.
**Example.**
```python
# bad
@csrf_exempt
def change_email(request): ...
# good
def change_email(request): ...     # protected by the framework
```
**Applies to.** both
**Severity.** medium; high for account, money or a local server that runs commands
**Source.** [OWASP Cheat Sheet, CSRF Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md). [OWASP ASVS 5.0, V3 Web Frontend](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md), 3.4.2 and 3.5.1 to 3.5.3. [Sonar S5122](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S5122.html). [OWASP Cheat Sheet, MCP Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/MCP_Security_Cheat_Sheet.md), on binding to localhost and checking `Origin`.

### X28 Check and use come apart (race condition)
**Rule.** A check and the action that depends on it happen as one step.
**Violation.** Read, compare, then write, on something another request or user can change in between: balance, stock, seats, one-time codes, coupons, approvals. A file checked and then opened by name in a folder others can write. A predictable temporary file name in a shared folder. Name the second actor and what they gain.
**Not a violation.** A single thread or a single user with nothing to gain. A database constraint, lock or transaction that already prevents it. A gap that only leads to an error message. A race with no shown second actor: a correctness matter, not a security one.
**Fix.** A conditional update, a unique constraint, a lock, or an atomic "take once". For files, open first and check the open file, and use the standard temporary-file functions.
**Example.**
```python
# bad
if not coupon.used:
    coupon.used = True; coupon.save(); order.discount(coupon)
# good
if db.update("coupons SET used=true WHERE id=%s AND used=false", coupon.id) == 1:
    order.discount(coupon)
```
**Applies to.** both
**Severity.** high for money, goods or rights; otherwise low
**Source.** [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf), 6.4.2. [OWASP ASVS 5.0, V15 Secure Coding and Architecture](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), 15.4.2. [OWASP ASVS 5.0, V2 Validation and Business Logic](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), 2.3.4. [CodeQL, insecure temporary file](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-377/InsecureTemporaryFile.qhelp). [Trail of Bits, fp-check bug classes](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/fp-check/skills/fp-check/references/bug-class-verification.md), "Race Conditions".

## Code that comes from others

### X29 Unverified third-party code
**Rule.** Code from outside is fixed to an exact version, comes from its official source, and is checked before it runs.
**Violation.** A script downloaded and piped straight into a shell. A build or workflow that uses a movable tag or branch of someone else's action. No lock file for an application's packages. A program that updates itself without checking a signature. A plug-in, skill or tool server installed from a place that can change after review. A package name that differs slightly from the known one.
**Not a violation.** Version ranges in a *library's* manifest. An official installer shown in documentation for a person to run. Actions from the same organisation. An old version as such: a dependency scanner reports known holes, not this rule.
**Fix.** Lock files with hashes, actions fixed to a full commit id, a signature or checksum check before running, a named official source.
**Example.**
```yaml
# bad
- uses: someone/deploy-action@v2
# good
- uses: someone/deploy-action@<full 40-character commit id>   # v2.3.1
```
**Applies to.** both
**Severity.** high when it runs with secrets or on users' machines; otherwise medium
**Source.** [OWASP Top 10 2025, A03 Software Supply Chain Failures](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A03_2025-Software_Supply_Chain_Failures.md). [CodeQL, unpinned action](https://raw.githubusercontent.com/github/codeql/main/actions/ql/src/Security/CWE-829/UnpinnedActionsTag.md). [OWASP Cheat Sheet, GitHub Actions Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/GitHub_Actions_Security_Cheat_Sheet.md). [Google, Building Secure and Reliable Systems, chapter 14 (Deploying Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch14.html), on provenance and third-party code. [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "Third-Party Agent Skills".

### X30 Outsiders' code run with your secrets
**Rule.** An automatic build that an outsider can trigger gets no secrets and no write access while it runs their content.
**Violation.** A workflow started by an outside contribution or comment (`pull_request_target`, `workflow_run`, `issue_comment`) that checks out or runs the contributor's code, or pastes their title, branch name or text into a script, and that holds secrets or a writing token. The whole path must be visible: outside trigger, outside content, privilege.
**Not a violation.** Ordinary `pull_request` runs without secrets. A privileged trigger that only labels or comments and never uses the contributor's content. A job that starts only after a maintainer approves that exact commit. Triggers only members can start.
**Fix.** Split it: build outside code without rights, and pass only checked results to a second job that has them. Hand over text through a variable, never inside the script. Give the token read rights by default.
**Example.**
```yaml
# bad
run: echo "Building ${{ github.event.pull_request.title }}"
# good
env: {TITLE: "${{ github.event.pull_request.title }}"}
run: echo "Building $TITLE"
```
**Applies to.** both
**Severity.** high
**Source.** [CodeQL, untrusted checkout](https://raw.githubusercontent.com/github/codeql/main/actions/ql/src/Security/CWE-829/UntrustedCheckoutCritical.md). [OWASP Cheat Sheet, GitHub Actions Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/GitHub_Actions_Security_Cheat_Sheet.md). [Trail of Bits, agentic-actions-auditor](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/references/foundations.md). [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), which asks for a very specific attack path here.

## Software that runs AI agents

### X31 Outside text that steers an agent (prompt injection)
**Rule.** Text the operator did not write is data. It is kept apart from the instructions, marked with its origin, and no step that matters depends on the model ignoring what it says.
**Violation.** Outside text (web page, mail, issue, file, tool result, tool description) placed in the system instructions, or joined to them without a marked border. A design that treats tool results as orders. An agent that, in one run, (A) reads untrusted text, (B) can reach secrets or private data, and (C) can change things or send data out, with no human approval per action. Show the path: who writes the text, how it arrives, which tool does the harm.
**Not a violation.** Outside text in a prompt as such: that is what these systems are for. An agent without tools, secrets or outside sending: the harm ends in a bad answer. A user steering their own agent. Reaching only two of A, B and C, if the remaining risk is written down.
**Fix.** Take away one of A, B and C, or require approval at that point. Fence the text with an unguessable marker, bound its length, and state its status first. The fence lowers the risk but is not the defence: rights are.
**Example.**
```python
# bad
system = RULES + "\n" + issue.body
# good
system = RULES                                   # fixed text
user = fence(issue.body, origin="public issue")  # and this run has no write tools
```
**Applies to.** both
**Severity.** high when A, B and C meet; medium with two; none with one
**Source.** [OWASP LLM Top 10 2026, LLM01 Prompt Injection](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM01_PromptInjection.md), prevention 4, 6, 7 and 8. [CodeQL, system prompt injection](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-1427/SystemPromptInjection.qhelp). [OWASP Cheat Sheet, LLM Prompt Injection Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.md). [orca-skills, untrusted.py](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/plugins/security-engineer/skills/run/untrusted.py). [Trail of Bits, agentic-actions-auditor](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/references/foundations.md).

### X32 Excessive agency
**Rule.** An agent gets only the tools, rights and freedom its task needs. Actions that cannot be undone or are seen by others wait for a person or a fixed policy.
**Violation.** A general shell, any-address fetch or full-account token where a narrow tool would do. Write or delete rights for a reading task. Sending, paying, publishing, deleting in bulk or deploying with no approval, or with an approval the agent itself can give. All agents of a system sharing one powerful set of tools.
**Not a violation.** A coding agent with a shell inside a sandbox that holds no secrets and has limited network. Undoable work, such as a branch, a draft or a local copy. An owner who chose full access on their own machine, after a warning: note it, do not report it as a flaw.
**Fix.** Fewer and narrower tools, read-only by default, the user's own rights and not a service account, and a real approval step (X5) enforced by the tool.
**Example.**
```python
# bad
agent = Agent(tools=[shell, mailbox_full_access])          # task: summarise mail
# good
agent = Agent(tools=[read_mail])
```
**Applies to.** both
**Severity.** high when outside text reaches it; otherwise medium
**Source.** [OWASP LLM Top 10 2026, LLM03 Excessive Agency](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM03_ExcessiveAgency.md), prevention 1 to 7. [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "Tool Security & Least Privilege" and "Human-in-the-Loop Controls". [OWASP Cheat Sheet, MCP Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/MCP_Security_Cheat_Sheet.md). [stablyai/orca bot security page](https://raw.githubusercontent.com/stablyai/orca/HEAD/docs/site/content/docs/bots/security.mdx).

### X33 The guard is within the agent's reach
**Rule.** Limits on an agent are enforced by code outside it, and stored where neither the agent nor the content it works on can change them.
**Violation.** A permission that exists only as a sentence in the prompt ("never delete files"). An agent that can write its own settings, allow list, hooks or approval records. Settings from an opened repository that widen rights before the owner trusts it. A model that decides whether an action is allowed. A command filter that matches text and can be passed by rewording. A hook that lets the action through when it crashes: X7.
**Not a violation.** Prompt rules that repeat a limit which code enforces, or that shape style and work order. Project settings that only narrow rights. A model that *adds* a warning while code decides. Advice hooks that say they never block.
**Fix.** Check in the tool or in a hook that fails closed. Keep the policy in user or administrator settings, and refuse the agent's writes there. Remove a tool instead of forbidding its use.
**Example.**
```python
# bad
system = "You may only read. Never call delete_order."      # tool is still attached
# good
tools = [read_order]                                        # delete is not there
```
**Applies to.** both
**Severity.** high
**Source.** [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "Tool Security & Least Privilege" and "Pre-Execution Hooks". [OWASP LLM Top 10 2026, LLM03 Excessive Agency](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM03_ExcessiveAgency.md), "Complete mediation". [OWASP LLM Top 10 2026, LLM08 Hidden Context Exposure](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM08_HiddenContextExposure.md), "Enforce Authorization and Access Control Independently from the LLM". [Semgrep, settings that auto-enable tool servers](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/claude-settings-auto-enable-mcp/claude-settings-auto-enable-mcp.yaml). [stablyai/orca bot security page](https://raw.githubusercontent.com/stablyai/orca/HEAD/docs/site/content/docs/bots/security.mdx), which lists what is enforced apart from what the bot is only told.

### X34 Model output used without a check
**Rule.** What a model writes is outside text. Before it reaches an interpreter, a file path, a page, a terminal or another system, it passes the same checks as a stranger's input.
**Violation.** *Source:* model output. *Sink:* `eval`, a shell, a query, a file path, raw HTML, a terminal that obeys control characters, or a page that loads pictures from addresses in the text, which can carry private data out. *Missing:* a schema, a fixed list, escaping or a sandbox. In a design: "the model returns the command and we run it".
**Not a violation.** Output shown as plain text. Output checked against a schema *and* a list of allowed values, in code. Code run in a sandbox with nothing to steal or break. A command a person sees in full and approves. Wrong facts in an answer: that is quality.
**Fix.** Let the model choose among named operations with typed arguments, check them in code, and apply X21 to X26 at the sink. Load no remote pictures from model text.
**Example.**
```python
# bad
db.execute(model.ask("Write SQL for: " + question))
# good
choice = Report.model_validate_json(model.ask(...))   # name from a fixed list, typed dates
REPORTS[choice.name](choice.start, choice.end)
```
**Applies to.** both
**Severity.** high when the model has read outside text; otherwise medium
**Source.** [OWASP LLM Top 10 2026, LLM10 Improper Output Handling](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM10_ImproperOutputHandling.md). [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "Output Validation & Guardrails". [Semgrep, llm-output-to-exec](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/llm-output-to-exec/llm-output-to-exec-python.yaml). [OWASP LLM Top 10 2026, LLM01 Prompt Injection](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM01_PromptInjection.md), prevention 2.

### X35 Poisoned memory
**Rule.** Outside text does not become a lasting instruction. What an agent saves for later is limited, separated by user, and checked before it is trusted again.
**Violation.** An agent that saves page, mail or chat content straight to memory, notes, a shared knowledge store or its instruction file, and later loads it as trusted text. Memory shared between users with no owner check. In a design: a "learns from every conversation" store with no word on who may write to it or how an entry is removed.
**Not a violation.** History kept inside one conversation. Memory only the user writes. Notes the owner reviews, or that are versioned and reviewed before use. Saved facts that are loaded as marked data, with their origin.
**Fix.** Treat a write to memory as a privileged action: ask or review before saving instructions, record the origin, separate by user, set an expiry, and allow deletion.
**Example.**
```python
# bad
memory.save(page.text)
# good
memory.propose(note, origin=page.url, owner=user.id)   # saved after the owner agrees
```
**Applies to.** both
**Severity.** medium; high when shared between users
**Source.** [OWASP LLM Top 10 2026, LLM01 Prompt Injection](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM01_PromptInjection.md), prevention 9. [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), "Memory & Context Security". [stablyai/orca bot security page](https://raw.githubusercontent.com/stablyai/orca/HEAD/docs/site/content/docs/bots/security.mdx).

## Where the sources disagree

- **Outside text in a prompt.** [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md) excludes it outright. [CodeQL](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-1427/SystemPromptInjection.qhelp) reports it when it reaches system instructions or tool descriptions, and OWASP ranks prompt injection first. Side taken: report only with a path to a harmful tool or to private data (X31).
- **Rate limits and overload.** [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md) excludes them, and [Trail of Bits, fp-check](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/fp-check/skills/fp-check/SKILL.md) asks for real impact. [CodeQL, missing rate limiting](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-770/MissingRateLimiting.qhelp) and OWASP API and LLM lists include them. Side taken: only guessing of secrets and paid work (X12).
- **Missing audit records.** Not a weakness for [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), a category of its own for [OWASP Top 10 2025, A09 Security Logging and Alerting Failures](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A09_2025-Security_Logging_and_Alerting_Failures.md). Side taken: ask it of designs, not of code (X11).
- **Old library versions.** A category for OWASP, excluded by [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), a scanner's job for [orca-code-scanner](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/skills/orca-code-scanner/SKILL.md). Side taken: left to tools (X29).
- **Address with an outside path only.** [CodeQL](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-1427/SystemPromptInjection.qhelp) has a query for partial control. [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md) counts only control of host or protocol. Side taken: the host (X26).
- **Random UUIDs as secrets.** [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md) accepts them as unguessable. [OWASP ASVS 5.0, V11 Cryptography](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x20-V11-Cryptography.md), 11.5.1, says they do not meet its 128-bit demand. Side taken: do not report the fully random kind, prefer a real token, and never let either replace a permission check (X2, X17).
- **Fail open or closed.** [Google, Building Secure and Reliable Systems, chapter 8 (Design for Resilience)](https://google.github.io/building-secure-and-reliable-systems/raw/ch08.html) calls it a true conflict between reliability and security, and says security-critical operations should not fail open. Side taken: closed for security checks, with a written exception allowed (X7).
- **Any doubt: report or drop?** [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md) drops what is under 80 percent sure. [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md) lists medium cases apart. [auto-review-fix (April 2026 version)](https://raw.githubusercontent.com/stablyai/orca/357d2c31c56163353f3eb0de66d53e006316476d/.agents/skills/auto-review-fix/SKILL.md) tells its checker to fix when in doubt. Side taken: list apart as "needs checking".
- **Approval by a person.** OWASP recommends it, and also cites studies in which people approve most of what they are shown. Side taken: few approvals, for actions that matter, with narrow rights first (X5, X32).
- **Hiding the design.** [OWASP Developer Guide, Security Principles](https://raw.githubusercontent.com/OWASP/DevGuide/HEAD/docs/en/02-foundations/03-security-principles.md) lists open design: safety must not rest on keeping the design secret. [OWASP LLM Top 10 2026, LLM08 Hidden Context Exposure](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM08_HiddenContextExposure.md) says to assume hidden context can be found out. So an exposed structure or prompt is no finding by itself, but a secret in it is (X14).

## Sources

**Books read, by chapter**
- Ross Anderson, *Security Engineering*, third edition, author's own site: [Anderson, Security Engineering, chapter 1 (What Is Security Engineering?)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch01.pdf) (1.1 and part of 1.2); [Anderson, Security Engineering, chapter 4 (Protocols)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch04.pdf) (parts of 4.3 to 4.8); [Anderson, Security Engineering, chapter 6 (Access Control)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch06.pdf) (parts of 6.2 and 6.4); [Anderson, Security Engineering, chapter 27 (Secure Systems Development)](https://www.cl.cam.ac.uk/~rja14/Papers/SEv3-ch27.pdf) (27.3.5).
- Google, *Building Secure and Reliable Systems*, publisher-approved free copy: [Google, Building Secure and Reliable Systems, chapter 5 (Design for Least Privilege)](https://google.github.io/building-secure-and-reliable-systems/raw/ch05.html) (most of it); and the parts on the topics cited here in [Google, Building Secure and Reliable Systems, chapter 6 (Design for Understandability)](https://google.github.io/building-secure-and-reliable-systems/raw/ch06.html), [Google, Building Secure and Reliable Systems, chapter 8 (Design for Resilience)](https://google.github.io/building-secure-and-reliable-systems/raw/ch08.html), [Google, Building Secure and Reliable Systems, chapter 12 (Writing Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch12.html) and [Google, Building Secure and Reliable Systems, chapter 14 (Deploying Code)](https://google.github.io/building-secure-and-reliable-systems/raw/ch14.html).
- OWASP Developer Guide: [OWASP Developer Guide, Security Principles](https://raw.githubusercontent.com/OWASP/DevGuide/HEAD/docs/en/02-foundations/03-security-principles.md).

**Standards and guides opened**
- OWASP ASVS 5.0: [OWASP ASVS 5.0, V1 Encoding](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x10-V1-Encoding-and-Sanitization.md), [OWASP ASVS 5.0, V2 Validation and Business Logic](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x11-V2-Validation-and-Business-Logic.md), [OWASP ASVS 5.0, V3 Web Frontend](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x12-V3-Web-Frontend-Security.md), [OWASP ASVS 5.0, V5 File Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x14-V5-File-Handling.md), [OWASP ASVS 5.0, V6 Authentication](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x15-V6-Authentication.md), [OWASP ASVS 5.0, V7 Session Management](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x16-V7-Session-Management.md), [OWASP ASVS 5.0, V8 Authorization](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x17-V8-Authorization.md), [OWASP ASVS 5.0, V9 Self-contained Tokens](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x18-V9-Self-contained-Tokens.md), [OWASP ASVS 5.0, V11 Cryptography](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x20-V11-Cryptography.md), [OWASP ASVS 5.0, V12 Secure Communication](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x21-V12-Secure-Communication.md), [OWASP ASVS 5.0, V13 Configuration](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x22-V13-Configuration.md), [OWASP ASVS 5.0, V14 Data Protection](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x23-V14-Data-Protection.md), [OWASP ASVS 5.0, V15 Secure Coding and Architecture](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x24-V15-Secure-Coding-and-Architecture.md), [OWASP ASVS 5.0, V16 Logging and Error Handling](https://raw.githubusercontent.com/OWASP/ASVS/master/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md).
- OWASP Top 10, 2025: [OWASP Top 10 2025, A10 Mishandling of Exceptional Conditions](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A10_2025-Mishandling_of_Exceptional_Conditions.md). Description and prevention lists only: [OWASP Top 10 2025, A01 Broken Access Control](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A01_2025-Broken_Access_Control.md), [OWASP Top 10 2025, A02 Security Misconfiguration](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A02_2025-Security_Misconfiguration.md), [OWASP Top 10 2025, A03 Software Supply Chain Failures](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A03_2025-Software_Supply_Chain_Failures.md), [OWASP Top 10 2025, A09 Security Logging and Alerting Failures](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A09_2025-Security_Logging_and_Alerting_Failures.md). Part of [OWASP Top 10 2025, A06 Insecure Design](https://raw.githubusercontent.com/OWASP/Top10/master/2025/docs/en/A06_2025-Insecure_Design.md).
- OWASP API Security Top 10, 2023: [OWASP API Security 2023, API1 Broken Object Level Authorization](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xa1-broken-object-level-authorization.md), [OWASP API Security 2023, API3 Broken Object Property Level Authorization](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xa3-broken-object-property-level-authorization.md), [OWASP API Security 2023, API10 Unsafe Consumption of APIs](https://raw.githubusercontent.com/OWASP/API-Security/master/editions/2023/en/0xaa-unsafe-consumption-of-apis.md).
- OWASP Top 10 for LLM applications, 2026: [OWASP LLM Top 10 2026, LLM01 Prompt Injection](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM01_PromptInjection.md), [OWASP LLM Top 10 2026, LLM03 Excessive Agency](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM03_ExcessiveAgency.md), [OWASP LLM Top 10 2026, LLM06 Unbounded Consumption](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM06_UnboundedConsumption.md) (headings), [OWASP LLM Top 10 2026, LLM08 Hidden Context Exposure](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM08_HiddenContextExposure.md), [OWASP LLM Top 10 2026, LLM10 Improper Output Handling](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/HEAD/2026/final/LLM10_ImproperOutputHandling.md).
- OWASP Cheat Sheets: [OWASP Cheat Sheet, Threat Modeling](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Threat_Modeling_Cheat_Sheet.md), [OWASP Cheat Sheet, Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Authorization_Cheat_Sheet.md), [OWASP Cheat Sheet, IDOR Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, Multi-Tenant Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.md), [OWASP Cheat Sheet, Transaction Authorization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Transaction_Authorization_Cheat_Sheet.md), [OWASP Cheat Sheet, Webhook Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Webhook_Security_Cheat_Sheet.md), [OWASP Cheat Sheet, Logging](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Logging_Cheat_Sheet.md), [OWASP Cheat Sheet, Secrets Management](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Secrets_Management_Cheat_Sheet.md), [OWASP Cheat Sheet, Mass Assignment](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Mass_Assignment_Cheat_Sheet.md), [OWASP Cheat Sheet, Password Storage](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Password_Storage_Cheat_Sheet.md), [OWASP Cheat Sheet, Session Management](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Session_Management_Cheat_Sheet.md), [OWASP Cheat Sheet, OS Command Injection Defense](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.md), [OWASP Cheat Sheet, Path Traversal Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, Cross Site Scripting Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, Deserialization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Deserialization_Cheat_Sheet.md), [OWASP Cheat Sheet, XML External Entity Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, SSRF Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, CSRF Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md), [OWASP Cheat Sheet, GitHub Actions Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/GitHub_Actions_Security_Cheat_Sheet.md), [OWASP Cheat Sheet, AI Agent Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/AI_Agent_Security_Cheat_Sheet.md), [OWASP Cheat Sheet, MCP Security](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/MCP_Security_Cheat_Sheet.md), [OWASP Cheat Sheet, LLM Prompt Injection Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.md). Opening part and headings only: [OWASP Cheat Sheet, SQL Injection Prevention](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.md).

**Tools opened**
- [CodeQL, clear-text logging](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-312/CleartextLogging.qhelp), [CodeQL, unsafe shell command construction](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-078/UnsafeShellCommandConstruction.qhelp), [CodeQL, archive extraction](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-022/TarSlip.qhelp), [CodeQL, XML external entities](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-611/Xxe.qhelp), [CodeQL, partial request forgery](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-918/PartialServerSideRequestForgery.qhelp), [CodeQL, insecure temporary file](https://raw.githubusercontent.com/github/codeql/main/python/ql/src/Security/CWE-377/InsecureTemporaryFile.qhelp), [CodeQL, unpinned action](https://raw.githubusercontent.com/github/codeql/main/actions/ql/src/Security/CWE-829/UnpinnedActionsTag.md), [CodeQL, untrusted checkout](https://raw.githubusercontent.com/github/codeql/main/actions/ql/src/Security/CWE-829/UntrustedCheckoutCritical.md), [CodeQL, system prompt injection](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-1427/SystemPromptInjection.qhelp), [CodeQL, missing rate limiting](https://raw.githubusercontent.com/github/codeql/main/javascript/ql/src/Security/CWE-770/MissingRateLimiting.qhelp). [Sonar S6418](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S6418.html), [Sonar S4790](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S4790.html), [Sonar S2245](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S2245.html), [Sonar S5659](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S5659.html), [Sonar S5122](https://raw.githubusercontent.com/SonarSource/sonar-python/master/python-checks/src/main/resources/org/sonar/l10n/py/rules/python/S5122.html). [gosec rule list](https://raw.githubusercontent.com/securego/gosec/master/RULES.md). [Bandit, requests without certificate validation](https://raw.githubusercontent.com/PyCQA/bandit/main/bandit/plugins/crypto_request_no_cert_validation.py). [Semgrep, agent-unbounded-loop](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/agent-unbounded-loop/agent-unbounded-loop.yaml), [Semgrep, settings that auto-enable tool servers](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/claude-settings-auto-enable-mcp/claude-settings-auto-enable-mcp.yaml), [Semgrep, llm-output-to-exec](https://raw.githubusercontent.com/semgrep/semgrep-rules/develop/ai/ai-best-practices/llm-output-to-exec/llm-output-to-exec-python.yaml).

**Existing reviewers opened**
- [auto-review-fix (April 2026 version)](https://raw.githubusercontent.com/stablyai/orca/357d2c31c56163353f3eb0de66d53e006316476d/.agents/skills/auto-review-fix/SKILL.md), [stablyai/orca security policy](https://raw.githubusercontent.com/stablyai/orca/HEAD/.github/SECURITY.md), [stablyai/orca bot security page](https://raw.githubusercontent.com/stablyai/orca/HEAD/docs/site/content/docs/bots/security.mdx), [orca-code-scanner](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/skills/orca-code-scanner/SKILL.md), [security-engineer harness](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/plugins/security-engineer/HARNESS.md), [orca-skills, untrusted.py](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/plugins/security-engineer/skills/run/untrusted.py), [orca-skills, redact.py](https://raw.githubusercontent.com/orcasecurity/orca-skills/HEAD/plugins/security-engineer/skills/run/redact.py), [claude-code-security-review](https://raw.githubusercontent.com/anthropics/claude-code-security-review/main/.claude/commands/security-review.md), [Sentry security-review skill](https://raw.githubusercontent.com/getsentry/skills/HEAD/skills/security-review/SKILL.md), [Trail of Bits, fp-check](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/fp-check/skills/fp-check/SKILL.md), [Trail of Bits, fp-check bug classes](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/fp-check/skills/fp-check/references/bug-class-verification.md), [Trail of Bits, triage brocards](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/vulnerability-triage-brocards/skills/vulnerability-triage-brocards/SKILL.md), [Trail of Bits, sharp-edges](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/sharp-edges/skills/sharp-edges/SKILL.md), [Trail of Bits, fail-open switches](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/insecure-defaults/references/fail-open-security.md), [Trail of Bits, fallback secrets](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/insecure-defaults/references/fallback-secrets.md), [Trail of Bits, agentic-actions-auditor](https://raw.githubusercontent.com/trailofbits/skills/HEAD/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/references/foundations.md), [semgrep/skills, code-security](https://raw.githubusercontent.com/semgrep/skills/HEAD/skills/code-security/SKILL.md).

**Known but not opened**
- Saltzer and Schroeder, "The Protection of Information in Computer Systems", 1975 (`web.mit.edu/Saltzer/www/publications/protection/`). Blocked. The principles are taken from [OWASP Developer Guide, Security Principles](https://raw.githubusercontent.com/OWASP/DevGuide/HEAD/docs/en/02-foundations/03-security-principles.md) and search summaries.
- CWE Top 25, 2025 (`cwe.mitre.org/top25/`). Blocked. Search results give the order cross-site scripting, SQL injection, CSRF, missing authorization.
- NIST SP 800-218, SSDF 1.1 (`doi.org/10.6028/NIST.SP.800-218`). Seen in search results only.
- OWASP Top 10 for Agentic Applications, 2026 (`genai.owasp.org`). The public repository copy opened was an empty template, so its content is not used here.
- OWASP Code Review Guide 2.0 and Web Security Testing Guide. Available, not read.
- Swiderski and Snyder, *Threat Modeling*. Not free; known through Anderson 27.3.5.

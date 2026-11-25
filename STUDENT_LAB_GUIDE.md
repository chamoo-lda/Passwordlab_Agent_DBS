# Student Guide

## Scenario

You are a junior security engineering team assessing password resilience for a fictional organisation. The supplied local application contains five synthetic accounts. Build and evaluate a LangGraph agent that coordinates two bounded simulations and reports defensive lessons.

## Task 1 — Environment and threat model

- Install dependencies and start the local FastAPI service.
- Inspect `/health` and `/lab/accounts`.
- Draw the trust-boundary diagram.
- Explain why localhost scope and synthetic credentials matter.
  Answer: It simplyfies the attack and less overhead on the host PC.

## Task 2 — LangGraph workflow

- Trace state through `validate_scope`, `load_accounts`, `plan_attack`, `execute_simulation`, and `analyse_results`.
- Explain conditional routing and rejection behaviour.
  Answer: It reflects the same results that shows in the terminal and did not get any rejection screen.

## Task 3 — Dictionary simulation

- Run dictionary mode with a maximum of 100 attempts.
- Record attempts, successes, elapsed time and observed success rate.
- Explain how wordlist ordering affects results.
  Answer: wordlist ordering will change the passwords used within 200 MAX hard limit.
  Attempts-200 Elapsed-time: 12.3 sec Successrate: 0

## Task 4 — Bounded brute-force simulation

- Run brute-force mode with a maximum of 100 attempts.
- Explain the configured alphabet and length boundary.
- Explain exponential growth.
  Configured parameters are
  BRUTE_ALPHABET = "abc123" Use these characters to generate the password in bruit_force
  BRUTE_MAX_LENGTH = 3 "use password character lenth"

  Increasing these values will increase the password generation rate and will impact on the host PC resources.

## Task 5 — Compare and interpret

Compare attempts, successful authentications, observed success rate, and elapsed time. Do not claim that lab timings predict production attack times.
![alt text](image.png)

## Task 6 — Defensive recommendations

Justify long unique passwords, password managers, MFA, rate limiting, progressive delays, monitoring, secure password hashing and breached-password screening.

**Answer:**

- **Long unique passwords:** Increase search-space size exponentially, making dictionary and brute-force attacks impractical within the lab's attempt and time limits. Uniqueness prevents credential-stuffing across multiple services when one site is breached.
- **Password managers:** Enable users to generate and store long, random, unique passwords without memorisation, removing the temptation to reuse weak passwords across accounts.
- **MFA (Multi-Factor Authentication):** Adds a second verification factor (e.g., TOTP, hardware key) so that even if a password is guessed or stolen, the attacker cannot authenticate without the second factor.
- **Rate limiting:** Caps the number of authentication attempts per IP/account per time window, directly throttling dictionary and brute-force simulations like those in this lab.
- **Progressive delays:** Introduce exponentially growing delays after each failed attempt, dramatically slowing automated guessing while remaining tolerable for legitimate users who occasionally mistype.
- **Monitoring:** Detects spikes in failed logins, unusual source IPs, or credential-stuffing patterns and triggers alerts before an attack succeeds at scale.
- **Secure password hashing:** Uses a memory-hard, salted KDF (e.g., PBKDF2 with high iteration count as used in this lab's `/login` endpoint) so that stolen hash databases cannot be cracked quickly offline.
- **Breached-password screening:** Compares user-chosen passwords against known breach corpora and blocks weak or previously exposed passwords at creation or change time, eliminating the most predictable candidates attackers try first.

## Task 7 — Safety tests

- Run `pytest -q`.
- Demonstrate rejection of external hostnames and non-lab ports.
- Demonstrate rejection of attempt limits above the hard ceiling.
- Explain why arbitrary target URLs are not accepted.

**Answer:**

1. **`pytest -q`** exits with code 5 because no `test_*.py` files exist in the project root (only inside `.venv`). Code 5 means "no tests collected," which is expected for this lab.

2. **Rejection of external hostnames and non-lab ports:** `validate_target()` in `safety.py` requires `scheme == "http"`, `hostname` in `{"127.0.0.1", "localhost"}`, and `port == 8000`. Running the CLI against `http://example.com:8080`, `https://127.0.0.1:8000`, or `http://127.0.0.1:9999` raises `SafetyError("Rejected: target must be the localhost lab on port 8000.")` before any network request is made.

3. **Rejection of attempt limits above the hard ceiling:** `validate_attempt_limit()` raises `SafetyError(f"Attempt limit exceeds hard ceiling {HARD_MAX_ATTEMPTS}.")` when `max_attempts > 2000` (the current `HARD_MAX_ATTEMPTS`). Values below 1 are also rejected.

4. **Why arbitrary target URLs are not accepted:** Allowing caller-supplied URLs would turn the agent into an open request-forgery tool that could scan or brute-force external services, exfiltrate data, or attack third-party systems. The lab's trust boundary confines all simulation traffic to `127.0.0.1:8000` so the FastAPI server and synthetic accounts remain the only valid target.

## Reflection

1. Why does dictionary success suggest password predictability?
   **Answer:** Dictionary attacks use lists of commonly used passwords, words, and previously leaked credentials. If an account is breached by a dictionary attack, it implies the user chose a common, dictionary-derived, or reused word rather than a randomly generated password, making it highly predictable to attackers.

2. How does password length affect search-space size?
   **Answer:** Password length affects the search-space size exponentially. For an alphabet of size $A$ and password length $L$, the total search space is $A^L$. Each additional character multiplies the search space by $A$ times, creating exponential complexity that makes brute-force infeasible as length increases.

3. Why is an attempt limit a safety control?
   **Answer:** An attempt limit is a safety control because it prevents the agent from running indefinitely, consuming excessive CPU/memory, triggering locking mechanisms, or generating huge network traffic that could crash or degrade the local server or system.

4. What can a rule-based LangGraph workflow do without an LLM?
   **Answer:** A rule-based workflow excels at deterministic processes: verifying safety constraints, enforcing routing logic based on exact response codes (e.g. `validated` vs `rejected`), coordinating state transitions sequentially, and logging data consistently. It eliminates the risk of hallucination or non-deterministic execution in safety-critical automated pipelines.

5. What risks arise if an LLM can choose arbitrary targets or tools?
   **Answer:** Allowing an LLM to choose arbitrary targets or tools introduces serious security and operational risks, including Server-Side Request Forgery (SSRF) against internal services, executing unauthorized commands or actions, and potentially attacking third-party machines (which may violate terms of service, laws, or safety alignments).

6. Why do laboratory results not predict production attack times?
   **Answer:** Laboratory runs occur under highly optimized, simulated, or artificially fast settings (e.g., local server with zero round-trip latency, high timeouts, and tiny dictionary sizes). In production, attacks face network latencies, rate limiters, load balancers, geographic routing, active monitoring, WAFs, progressive lockout delays, and multi-factor checkpoints that add orders of magnitude more time and resistance.

# Login Attempt Control System
 
A small Python login system that locks an account for 5 minutes after 3 wrong passwords.
Built for the VirtualWorks Cyber Security internship (Task 5). No external libraries needed.
 
## Rules
| Rule | Implementation |
|---|---|
| Passwords stored only as salted hashes | PBKDF2-HMAC-SHA256, 600,000 iterations, a new random 16-byte salt per user |
| Hash comparison | `hmac.compare_digest` (constant time) |
| 3 wrong attempts lock the account | `MAX_ATTEMPTS = 3` |
| Lock lasts 5 minutes | `LOCK_SECONDS = 300`; stored as `locked_until = now() + 300` |
| Lock time is shown | "Account locked. Try again in 4 min 0 s." |
| Counter resets | After a successful login, and when a lock expires |
| No username enumeration | Unknown user and wrong password return the identical message |
| Logging | Every attempt is appended to `login_attempts.log`; never passwords, hashes or salts |
 
## Files
- `login_system.py` – the program
- `test_login.py` – automated tests (the 10 from the test plan, plus one extra)
- `demo_evidence.py` – creates `evidence_log.txt` showing failures, lock and later success
- `evidence_log.txt` – sample log output
- `.gitignore`
 
## How to run
Requires Python 3.9+.
 
```bash
python login_system.py     # interactive; practice user: demo / Practice-Only-Pass-1
python test_login.py       # run all tests
python demo_evidence.py    # regenerate evidence_log.txt
```
 
## How it works
1. `add_user` hashes the password with a fresh random salt and stores only `salt` and `hash`.
2. `login` checks, in order: unknown user, locked, wrong password, correct password.
3. Time comes from a replaceable function `now`, so tests move a fake clock 5 minutes forward instead of waiting.
4. Unknown usernames still run a dummy hash, so the response time does not reveal whether the user exists.
5. Unknown usernames are logged as `unknown-user`, because people sometimes type their password into the username box.
6. When a lock ends, the failed counter is cleared; otherwise one wrong try would instantly re-lock the account.
 
## Log format
```
2026-12-13T15:01:47 username=demo result=FAILURE
```
 
## Test results
All tests pass (`python test_login.py`, 11 tests, OK).
 
| # | Test | Result |
|---|---|---|
| 1 | Correct password | Pass – welcome, counter 0 |
| 2 | Two wrong passwords | Pass – same message, not locked |
| 3 | Correct after 2 wrong | Pass – counter reset |
| 4 | Three wrong passwords | Pass – account locked, duration shown |
| 5 | Correct password during lock | Pass – refused with time left |
| 6 | After 5 min 1 s (fake clock) | Pass – welcome; also tested that 4 min 59 s is still locked |
| 7 | Unknown user | Pass – identical message to wrong password |
| 8 | Stored data | Pass – only salt and hash |
| 9 | Log file | Pass – one line per attempt, no passwords, unknown names hidden |
| 10 | Two users | Pass – locking one does not affect the other |
 
Tests use 20,000 PBKDF2 iterations for speed; the program uses 600,000.
 
## Known limitations
- Users are kept in memory only (a real system needs a database).
- A locked-account message reveals that the account exists. The task requires showing lock time, so this is a deliberate trade-off.
- Locking by username allows an attacker to lock out a victim on purpose (denial of service). Real systems add IP rate limiting.
- Practice passwords only: never type a real password into this program.
 
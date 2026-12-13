"""Creates evidence_log.txt: 3 failures, the lock, a refused correct password, and a later success."""
import os
import login_system as ls

ls.LOG_FILE = "evidence_log.txt"
if os.path.exists(ls.LOG_FILE):
    os.remove(ls.LOG_FILE)
clock = [1000.0]
ls.now = lambda: clock[0]
ls.add_user("demo", "Practice-Only-Pass-1")

steps = [("wrong x3", [("demo", "bad1"), ("demo", "bad2"), ("demo", "bad3")]),
         ("correct password during lock", [("demo", "Practice-Only-Pass-1")])]
for title, attempts in steps:
    print(f"== {title}")
    for u, p in attempts:
        print(ls.login(u, p))
clock[0] += 5 * 60 + 1
print("== 5 minutes 1 second later")
print(ls.login("demo", "Practice-Only-Pass-1"))
print("== unknown user")
print(ls.login("ghost", "whatever"))

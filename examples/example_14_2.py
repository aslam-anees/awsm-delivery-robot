from awsm.skills import TaskLedger

ledger = TaskLedger()
ledger.record("t-0012", "tote_held", "ev-0012-pick")
# ... the edge computer reboots here ...
print(ledger.resume_point("t-0012"))
print(ledger.resume_point("t-0013"))

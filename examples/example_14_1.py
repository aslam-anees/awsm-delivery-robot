from awsm.skills import validate_plan

plans = [["observe", "read_label", "pick_tote", "navigate", "place_tote"],
         ["observe", "pick_tote", "navigate", "place_tote"],
         ["observe", "unlock_all"]]
for plan in plans:
    print(validate_plan(plan))

from awsm.control import advance

print(advance("pick", {"load_cell_delta_ok": True}))
print(advance("place", {"tote_at_destination": False}))
print(advance("dance", {}))

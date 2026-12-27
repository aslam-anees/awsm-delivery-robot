from awsm.ble import update_zone

state = "outside"
for reading in (-64, -61, -68, -70, -74):
    state = update_zone(state, reading)
    print(reading, state)

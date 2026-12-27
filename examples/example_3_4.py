from awsm.cadence import Frame, LatestFrameSlot

slot = LatestFrameSlot()
for seq in range(1, 6):                 # camera keeps publishing at 30 fps
    slot.publish(Frame(seq, captured_ms=seq * 33))
print("replaced while the model was busy:", slot.replaced)
print(slot.take_after(last_sequence=0, now_ms=180, max_age_ms=100))
print(slot.take_after(last_sequence=5, now_ms=190, max_age_ms=100))
print(slot.take_after(last_sequence=0, now_ms=400, max_age_ms=100))

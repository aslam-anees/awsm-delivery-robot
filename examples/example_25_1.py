trips = 200
shift_minutes = 8 * 60
travel_minutes = trips * 1.2
handling_minutes = trips * 0.3
waiting_minutes = shift_minutes - travel_minutes - handling_minutes

travel_wh = 60 * travel_minutes / 60
handling_wh = 36 * handling_minutes / 60
waiting_wh = 18 * waiting_minutes / 60
shift_wh = travel_wh + handling_wh + waiting_wh
usable_wh = 24 * 20 * 0.80

print(f"shift={shift_wh:.0f} Wh; usable={usable_wh:.0f} Wh; "
      f"margin={usable_wh - shift_wh:.0f} Wh")

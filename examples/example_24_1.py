from awsm.economics import cost_per_useful_delivery

monthly = {"hardware": 12_000, "support": 4_000, "energy": 500, "repairs": 1_500}
print(cost_per_useful_delivery(monthly, 3_600, assist_minutes=0,
                               labor_per_minute=0.75))
print(cost_per_useful_delivery(monthly, 3_600, assist_minutes=720,
                               labor_per_minute=0.75))

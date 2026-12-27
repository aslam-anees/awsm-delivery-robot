from awsm.exposure import rate_report

# an illustrative robotaxi report, and the awsm pilot's own numbers
print(rate_report(0, 1_900_000, "miles", 1_000_000,
                  period="one quarter", source="hypothetical operator report"))
print(rate_report(16, 194, "deliveries", 1_000,
                  period="sim shift, seed 7", source="run_shift.py"))

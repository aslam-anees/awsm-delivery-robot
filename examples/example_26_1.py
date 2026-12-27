from collections import Counter

ages_ms = [12, 13, 11, 14, 15, 16, 312, 313, 14, 12, 311, 15]
buckets = Counter()
for age_ms in ages_ms:
    if age_ms <= 50:
        buckets["<=50"] += 1
    elif age_ms <= 100:
        buckets["51-100"] += 1
    else:
        buckets[">100"] += 1

print(f"samples: {len(ages_ms)}")
print(f"age buckets: <=50 ms={buckets['<=50']}, "
      f"51-100 ms={buckets['51-100']}, >100 ms={buckets['>100']}")
print(f"maximum message age: {max(ages_ms)} ms")

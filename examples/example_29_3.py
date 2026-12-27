minimum, maximum = -1.5, 2.5
qmin, qmax = -128, 127
scale = (maximum - minimum) / (qmax - qmin)
zero_point = round(qmin - minimum / scale)

def quantize(value):
    raw = round(value / scale) + zero_point
    return max(qmin, min(qmax, raw))

print(f"scale: {scale:.9f}")
print(f"zero_point: {zero_point}")
for value in (minimum, 0.0, 1.0, maximum):
    print(f"{value:4.1f} -> {quantize(value)}")

from awsm.labels import LabelContext, route_label


def reader(text):              # stand-in for an OCR or vision-language model
    cleaned = text.upper().replace(" ", "-")
    return cleaned if cleaned.count("-") == 3 else None


ctx = LabelContext(approved_bays=frozenset({"N1", "N2", "N3", "N4"}),
                   task_tote="0042")
for text in ["BAY-N2-TOTE-0042", "bay n2-tote-0042", "BAY-N2",
             "BAY-N2-TOTE-0043", "BAY-N7-TOTE-0042"]:
    print(f"{text:18s} {route_label(text, ctx, reader)}")

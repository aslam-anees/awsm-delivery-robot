from awsm.compute import result_is_usable

current = 10
for source in (9, 8, 3, 11):
    print(f"result from frame {source:2d} at frame {current}:",
          result_is_usable(source, current))

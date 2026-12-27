from awsm.edge import ModelArtifact, BoardBudget, arena_gate

budget = BoardBudget("arm_mcu_rev_b", 262144)
candidate = ModelArtifact("detector-int8", "arm_mcu_rev_b",
                          ("CONV_2D", "MAX_POOL_2D", "SOFTMAX"),
                          196608, "int8_per_axis_weights", 24.0)
oversized = ModelArtifact("detector-next", "arm_mcu_rev_b",
                          candidate.operator_set, 270336,
                          candidate.quantization, 22.0)
print(candidate.name, arena_gate(candidate, budget))
print(oversized.name, arena_gate(oversized, budget))

from awsm.episodes import Label, current_label

history = [Label("ep-9", 1, "grasp_failed", reviewer="annotator-2"),
           Label("ep-9", 2, "grasp_succeeded", reviewer="sam", supersedes=1)]
for label in history:
    print(label)
print("current:", current_label(history, "ep-9").value)

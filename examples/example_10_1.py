from awsm.episodes import group_split

episodes = [{"id": "ep-1", "night": "11-02"}, {"id": "ep-2", "night": "11-02"},
            {"id": "ep-3", "night": "11-03"}, {"id": "ep-4", "night": "11-04"},
            {"id": "ep-5", "night": "11-04"}]
train, test = group_split(episodes, key="night", held_out={"11-04"})
print("train", train)
print("test ", test)

FROM python:3.11-slim
WORKDIR /probe
COPY awsm/__init__.py awsm/fleet.py awsm/trace.py ./awsm/
COPY rollout/__main__.py rollout/t-0057.jsonl ./rollout/
USER 10001:10001
ENTRYPOINT ["python", "-B", "-m", "rollout"]

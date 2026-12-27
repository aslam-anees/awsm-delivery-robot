"""Chapter 17: trace an awsm planner call with OpenTelemetry (needs opentelemetry-api)."""

from opentelemetry import trace
from time import monotonic

tracer = trace.get_tracer("awsm.planner")

def request_plan(client, request):
    with tracer.start_as_current_span("planner.request") as span:
        age_ms = (monotonic() - request.observed_at) * 1000
        span.set_attribute("episode.id", request.episode_id)
        span.set_attribute("robot.id", request.robot_id)
        span.set_attribute("state.version", request.state_version)
        span.set_attribute("request.age_ms", age_ms)
        if age_ms > request.max_age_ms:
            span.set_attribute("fallback", "edge")
            return request.edge_planner.plan(request)
        try:
            result = client.plan(request, timeout=request.deadline_s)
            span.add_event("planner.response_received")
            return result
        except TimeoutError:
            span.set_attribute("error.type", "timeout")
            return request.edge_planner.plan(request)

// Chapter 15: fleet-server endpoint for awsm planning requests (sketch).

func (s *Server) Plan(w http.ResponseWriter, r *http.Request) {
    robot := r.PathValue("robot") // e.g. "awsm-03"
    if !s.planner.Healthy() {
        http.Error(w, "planner degraded", http.StatusServiceUnavailable)
        return
    }
    lease, err := s.leases.Current(r.Context(), robot)
    if err != nil || !lease.ValidAt(time.Now()) {
        http.Error(w, "lease expired", http.StatusConflict)
        return
    }
    request := decodePlanRequest(r)
    if request.RobotID != robot || request.StateVersion == "" {
        http.Error(w, "invalid state", http.StatusBadRequest)
        return
    }
    result, err := s.planner.Plan(r.Context(), request)
    if err != nil {
        http.Error(w, "planner unavailable", http.StatusServiceUnavailable)
        return
    }
    writeJSON(w, result.WithExpiry(lease.ExpiresAt))
}

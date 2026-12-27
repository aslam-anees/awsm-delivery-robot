// Compiled with the original handler in a temporary directory.
package fleet

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

type Server struct {
	planner *planner
	leases  leaseStore
}
type planner struct {
	healthy bool
	calls   int
}
type leaseStore struct{ expires time.Time }
type lease struct{ ExpiresAt time.Time }
type request struct{ RobotID, StateVersion string }

func (p *planner) Healthy() bool                                    { return p.healthy }
func (s leaseStore) Current(context.Context, string) (lease, error) { return lease{s.expires}, nil }
func (l lease) ValidAt(now time.Time) bool                          { return now.Before(l.ExpiresAt) }
func decodePlanRequest(r *http.Request) request {
	return request{r.Header.Get("Robot"), r.Header.Get("State")}
}
func (p *planner) Plan(ctx context.Context, req request) (lease, error) {
	p.calls++
	return lease{}, ctx.Err()
}
func (lease) WithExpiry(t time.Time) lease     { return lease{t} }
func writeJSON(w http.ResponseWriter, l lease) { w.WriteHeader(http.StatusOK) }

func TestPlan(t *testing.T) {
	for _, c := range []struct {
		healthy, expired, canceled bool
		robot, state               string
		status, calls              int
	}{
		{false, false, false, "awsm-03", "v1", 503, 0},
		{true, true, false, "awsm-03", "v1", 409, 0},
		{true, false, false, "awsm-04", "v1", 400, 0},
		{true, false, false, "awsm-03", "", 400, 0},
		{true, false, true, "awsm-03", "v1", 503, 1},
		{true, false, false, "awsm-03", "v1", 200, 1},
	} {
		p := &planner{healthy: c.healthy}
		expiry := time.Now().Add(time.Hour)
		if c.expired {
			expiry = time.Time{}
		}
		s := Server{p, leaseStore{expiry}}
		r := httptest.NewRequest(http.MethodPost, "/plan/awsm-03", nil)
		r.SetPathValue("robot", "awsm-03")
		r.Header.Set("Robot", c.robot)
		r.Header.Set("State", c.state)
		if c.canceled {
			ctx, cancel := context.WithCancel(r.Context())
			cancel()
			r = r.WithContext(ctx)
		}
		w := httptest.NewRecorder()
		s.Plan(w, r)
		if w.Code != c.status || p.calls != c.calls {
			t.Fatalf("%+v: status %d, calls %d", c, w.Code, p.calls)
		}
	}
}

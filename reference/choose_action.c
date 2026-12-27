/* Example 15-6. The caller owns the clock and the actuator interlock. */
#include <stdbool.h>
#include <math.h>

typedef enum { HOLD, CHECK_LOCALLY, USE_RULE } Decision;

Decision choose_action(bool fresh, bool runtime_ok, float score) {
    if (!fresh) return HOLD;
    if (!runtime_ok || !isfinite(score) || score < 0 || score > 1)
        return USE_RULE;
    return score >= 0.9f ? CHECK_LOCALLY : HOLD;
}

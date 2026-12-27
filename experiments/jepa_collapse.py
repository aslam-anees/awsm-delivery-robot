"""A linear teaching model of representation collapse in Chapter 7."""
import numpy as np

D, K, N = 16, 4, 64
MIX = np.random.default_rng(3).normal(size=(2, D))


def batch(rng, n=N):
    state = rng.normal(size=(n, 2))
    signal = state @ MIX
    return (state, signal + rng.normal(0, .5, signal.shape),
            signal + rng.normal(0, .5, signal.shape))


def probe(W, rng):
    def sample():
        state, x, _ = batch(rng, 1024)
        z = x @ W + rng.normal(0, 1e-3, (len(x), K))
        return np.c_[z, np.ones(len(x))], state

    fit, y_fit = sample()
    coef = np.linalg.lstsq(fit, y_fit, rcond=None)[0]
    test, y = sample()
    return 1 - ((test @ coef - y)**2).sum() / ((y - y.mean(0))**2).sum()


def train(ema, penalty, steps=1200, lr=.05):
    rng = np.random.default_rng(7)  # same weights and batches per run
    W = rng.normal(0, .1, (D, K))
    T, P = W.copy(), np.eye(K)
    for _ in range(steps):
        _, x, y = batch(rng)
        z = x @ W
        err = z @ P - y @ T
        grad = 2 * err / err.size
        std = np.sqrt(z.var(0) + 1e-12)
        spread = 2 * (std - 1) * (z - z.mean(0)) / (N * K * std)
        dW = x.T @ (grad @ P.T + penalty * spread)
        if not ema:
            dW -= y.T @ grad
        P -= lr * z.T @ grad
        W -= lr * dW
        T = .99 * T + .01 * W if ema else W

    _, x, y = batch(rng)
    z = x @ W
    mse = ((z @ P - y @ T)**2).mean()
    s = np.linalg.svd(z - z.mean(0), compute_uv=False)
    return mse, z.std(0).mean(), s[1], probe(W, rng)


if __name__ == "__main__":
    for label, ema, penalty in [("Shared", False, 0),
                                ("EMA target", True, 0),
                                ("Spread penalty", False, 1)]:
        loss, std, s2, r2 = train(ema, penalty)
        print(f"{label:14}  MSE {loss:.4f}  SD {std:.3f} "
              f" s2 {s2:.3f}  test R2 {r2:.2f}")

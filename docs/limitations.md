# Research limitations

- The separate 26-section master specification mentioned in the supplied brief was not available. Requirements defined only in that document cannot yet be audited or verified.
- The implementation supports only flat 1+1D Minkowski spacetime and a finite Alexandrov interval.
- The causal test is strict timelike rather than causal including null; for continuous Poisson sprinklings the difference is a probability-zero boundary, but this is not true for hand-entered coordinates.
- A single-sprinkling Myrheim–Meyer estimate has finite-sample variation and does not provide an uncertainty interval. Monte Carlo summaries report intervals only across their independent simulated trials.
- Longest-chain API lengths count elements; link counts are one less. Longest-chain elements provide a discrete order-theoretic analogue and are not asserted to be continuum geodesics.
- Thickness uses the known continuum embedding to measure radial distance from `x=0`; it is not an intrinsic causal-set-only observable. It implements the cited paper's all-longest-maximal-chain definition in bounded 1+1D experiments. The optional middle-third statistic and ensemble uncertainty are exploratory, not a reproduction of the paper's 2D–4D numerical study.
- The scaling route is bounded to a small range of expected counts and trials; event counts are Poisson rather than fixed as in the paper. Its log-log fit and paired bootstrap interval are exploratory and should not be interpreted as a precision estimate or a reproduction of published results.
- Statistical confidence intervals assume independent trials and use a Student-t/normal approximation. Their coverage is not guaranteed for small, skewed or undefined-value-selected samples; ensemble means omit trials without a thickness value and are therefore conditional.
- Dense relation/Hasse matrices use quadratic storage and cubic transitive-reduction time; the backend caps event counts accordingly and is not designed for the million-element simulations in the cited paper.
- Machine-learning prediction is unavailable because no validated model or dataset is supplied.
- These algorithms are a research prototype and do not claim reproduction, endorsement, supervision, or collaboration.
- Public endpoints have conservative input bounds but do not implement user authentication or a distributed rate limiter; CORS is not abuse protection.

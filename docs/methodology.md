# MVP scientific methodology

## Scope

The implementation covers finite sprinklings into a flat 1+1-dimensional Alexandrov interval with endpoints `(0,0)` and `(T,0)`. Curved spacetime and higher dimensions are out of scope. The separate 26-section scientific master specification mentioned in the supplied brief was not available.

## Poisson sprinkling

In null coordinates `u=t+x`, `v=t-x`, the interval is the square `[0,T] × [0,T]`. Since `|∂(t,x)/∂(u,v)|=1/2`, its spacetime volume is `T²/2`. The backend draws the number of interior events from a Poisson distribution with mean `expected_points` and then samples that many independent uniform locations in the square. This is a Poisson point process of intensity `ρ=expected_points/(T²/2)`; conditional on its count, its points are iid with respect to the spacetime volume measure. The locations map back via `t=(u+v)/2`, `x=(u-v)/2`. A NumPy generator initialized with the request seed makes each result reproducible. Realized event count therefore varies between seeds and is returned separately from its expectation. For chain and thickness calculations, the two deterministic continuum endpoints are added as distinguished boundary elements after sprinkling; they are not included in the Poisson count or Myrheim–Meyer relation fraction. This corresponds to fixing the interval endpoints while sprinkling its interior. This construction is restricted to the flat interval and does not implement curved-spacetime sprinkling.

## Causal order and Hasse diagram

With metric signature `(-,+)` and units `c=1`, a future-directed pair satisfies `Δt>0` and `Δt²≥Δx²`. The implementation uses strict timelike precedence, `t_j-t_i > |x_j-x_i|`, rather than including null-related pairs. Null pairs have probability zero for independent continuous sprinkling, so the two conventions agree almost surely for these random samples; they are not identical for arbitrary hand-specified coordinates. The relation matrix is reduced by removing a relation whenever an intermediate event lies between its endpoints. The result is the transitive reduction (Hasse diagram) of the finite causal order. Its dense matrix implementation uses `O(N²)` memory and `O(N³)` transitive-reduction work, so routes deliberately enforce small event-count limits.

## Longest chains

The paper's link-distance recurrence is `d(s)=0` and `d(x)=1+max_{y≺x} d(y)` for `x≠s`. The implementation stores element counts instead: forward count `F(s)=1`, `F(x)=1+max F(y)` over predecessors, with the analogous backward count `B`. If `L=F(t)`, an element lies on some longest chain iff `F(x)+B(x)-1=L`; a Hasse edge `(u,v)` lies on one iff `F(u)+B(v)=L`. This yields the set-union of every element and link on every source-to-target longest maximal chain, without enumerating paths, and is equivalent to the criterion in Ibrahim & Bombelli (2026), Section 3, Eqs. (3)–(4). The API's `length` counts chain elements/events (and `length - 1` counts links), while that paper defines its distance/chain length in links. These structures describe the finite poset and are not asserted to be continuum geodesics. The dynamic programming is exact for the bounded DAG; current dense relation and Hasse matrix construction, not the path recurrence, dominates complexity.

## Myrheim–Meyer estimate

For `N` elements, compute the fraction `r / choose(N,2)`, where `r` is the number of related unordered pairs, represented by one directed matrix entry per comparable pair. This is the probability that a uniformly selected pair is causally related. Some sources normalize `r` by `N²` instead; their large-`N` ratio is half the ordering fraction used here. The expected ordering fraction in `d`-dimensional flat Minkowski spacetime is

`f(d) = Γ(d+1) Γ(d/2) / (2 Γ(3d/2))`

and is inverted on `1 ≤ d ≤ 10` using log-gamma and bisection. Here `d` is spacetime dimension (so this app's 1+1D model has `d=2`), not spatial dimension. The formula gives `f(1)=1`, `f(2)=1/2`, `f(3)=8/35`, and `f(4)=1/10`; tests check these reference values. The result from one sprinkling is a finite-sample plug-in estimate, not a confidence interval and not a guarantee of an unbiased finite-sample dimension. If the measured fraction is outside the invertible range, or there are fewer than two elements, the API returns `null` with an explanation rather than NaN or infinity.

## Geodesic thickness

For the supported flat 1+1D interval, the thickness observable follows Ibrahim & Bombelli (2026), Section 3.1. For a sprinkling `s`, let `U_s` be the set-union of elements appearing on any longest maximal chain between the fixed interval endpoints. Excluding those endpoints, the single-sprinkling value is `δ_s = (1/|U_s \setminus {source,target}|) Σ_{i∈U_s \setminus {source,target}} |x_i|`, measured from the known continuum geodesic `x=0`; it is undefined if that set is empty. If requested, restrict the set to `T/3 ≤ t_i ≤ 2T/3`. The paper's thickness is the ensemble average `⟨δ⟩ = E_s[δ_s]`; the API estimates this by averaging defined, independently seeded trials and reports the undefined-trial count. This uses the known continuum embedding and is not an intrinsic causal-set-only observable. The finite 1+1D implementation is bounded and does not reproduce the paper's 2D–4D numerical study.

## Scaling analysis

The bounded scaling endpoint repeats independent thickness measurements at three to six increasing expected event counts between 10 and 100. At each size it fits `log(<δ>/H)` against the log of mean realized event count among trials with defined thickness, by ordinary least squares, where `H` is the common interval duration in that request. The reported `β` is the negative fitted slope in `<δ>/H ∝ N^-β`. At least three distinct realized-count means with positive thickness means are required; otherwise the fit is undefined. Its 95% percentile interval uses 2,000 nonparametric bootstrap replicates, resampling whole sprinklings (keeping each realized count paired with its thickness) independently within each size and refitting. Undefined-thickness trials are excluded from both means used by the fit but remain reported in trial summaries; they are not imputed. The API reports both requested and successful bootstrap replicate counts; degenerate resamples are omitted rather than assigned a value. Since this prototype uses Poisson counts and very small ensembles rather than the paper's fixed-N, roughly 100-sprinkling samples, it is exploratory low-cardinality analysis, not a reproduction or a verified asymptotic result.

## Statistical summaries

For `n` defined independent trial values, summaries calculate `mean = Σx_i/n`, sample standard deviation `s = sqrt(Σ(x_i-mean)²/(n-1))`, and standard error `SE=s/sqrt(n)`. The reported 95% interval is `mean ± c·SE`, with the two-sided Student-t critical value at `n-1` degrees of freedom for `2≤n<30` and `c=1.96` for `n≥30`; no interval is reported for fewer than two defined values. These are conventional independent-sample intervals for the mean, not paper-specific results; their coverage depends on the sampling distribution and is not guaranteed for small, skewed or selectively defined thickness samples. Undefined trials are counted and omitted, so reported ensemble means are conditional on a measurement being defined.

## Validation boundary

Automated tests cover deterministic seeds, Poisson count and null-coordinate sampling statistics, Alexandrov interval volume and interval bounds, strict causal order, Hasse closure, exhaustive longest-chain comparison on a branching example, the `d=1` through `d=4` ordering fractions, a known-exponent log-log fit, paired scaling means with undefined trials, scale-normalized seeded scaling fits, confidence-interval critical values, a hand-checkable thickness case, input validation, CORS behavior, and API responses. These tests establish implementation invariants; they do not establish convergence rates or reproduce literature results.

## References

- Bombelli, Lee, Meyer & Sorkin, “Space-Time as a Causal Set,” *Physical Review Letters* 59, 521 (1987), [doi:10.1103/PhysRevLett.59.521](https://doi.org/10.1103/PhysRevLett.59.521).
- Myrheim, “Statistical Geometry,” CERN-TH-2538 (1978), [CERN record 293594](https://cds.cern.ch/record/293594).
- Meyer, *The Dimension of Causal Sets*, Ph.D. thesis, MIT (1989), [MIT handle 1721.1/14328](https://hdl.handle.net/1721.1/14328).
- Brightwell & Gregory, “Structure of random discrete spacetime,” *Physical Review Letters* 66, 260 (1991), [doi:10.1103/PhysRevLett.66.260](https://doi.org/10.1103/PhysRevLett.66.260).
- Ibrahim & Bombelli, “The Weyl Tensor for Gravitational-Wave Causal Sets: Thickness of Geodesic Analogs and Geodesic Deviation,” arXiv:2611.09056v1 (2026), [arXiv](https://arxiv.org/abs/2611.09056).

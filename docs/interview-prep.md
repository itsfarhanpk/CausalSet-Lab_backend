# Interview preparation notes

## Explain the prototype in one minute

“CausalSet Lab is an independent, reproducible computational prototype. It draws a Poisson-distributed number of events in a flat 1+1D Minkowski Alexandrov interval, derives the causal partial order, computes its Hasse diagram and longest-chain structure, and estimates dimension from the Myrheim–Meyer relation fraction. It also implements the cited paper's operational thickness definition for bounded 1+1D ensembles and exploratory scaling analysis. Python performs the calculations behind an OpenAPI-documented FastAPI service; a separate Next.js frontend visualizes backend-produced results. Thickness/scaling are not reproductions of the paper's 2D–4D numerical study, and ML predictions remain unavailable without a validated model.”

## Be ready to describe

- **Why null coordinates?** The Alexandrov diamond becomes a square in `u=t+x`, `v=t-x`; independent uniform samples map to a uniform sprinkling in spacetime volume.
- **What is the causal test?** Strict timelike precedence uses `dt > |dx|`. For continuous random samples, exact null-separated pairs have probability zero.
- **What is the Hasse graph?** It is the transitive reduction of the causal partial order: an edge remains only when there is no intermediate event between its endpoints.
- **What does the longest chain mean?** It is a property of the sampled finite poset. It is not presented as an exact continuum geodesic.
- **How is dimension estimated?** The observed relation fraction is inverted numerically against the flat Alexandrov-interval expectation using log-gamma and bisection. A single sprinkling does not establish an uncertainty interval.
- **What makes results reproducible?** Each request includes a seed; the backend uses NumPy's seeded generator. The frontend submits the parameters instead of embedding scientific output.

## Limitations to state clearly

The MVP is restricted to flat 1+1D spacetime, conservative input sizes, and bounded ensembles. It does not establish continuum convergence or reproduce published figures. The separate 26-section master specification was not present, so requirements exclusive to that document remain unaudited. It makes no claim of collaboration, supervision, or endorsement by any cited researcher.

## References to discuss

- Bombelli, Lee, Meyer & Sorkin (1987), “Space-Time as a Causal Set,” *Physical Review Letters* 59, 521. https://doi.org/10.1103/PhysRevLett.59.521
- Ibrahim & Bombelli, “The Weyl Tensor for Gravitational-Wave Causal Sets: Thickness of Geodesic Analogs and Geodesic Deviation,” cited by the supplied brief. https://arxiv.org/abs/2611.09056

Check definitions, assumptions, and validation examples in the full papers before describing any result as a reproduction.

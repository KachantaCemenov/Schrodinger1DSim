# Appendix C. Energy and Norm conservation

This document describes any relationship I noticed between the maximum norm drift and maximum energy drift to the change of number of grid points $N$ or the size of the time step $\Delta t$. The data come from `2nd Big run` and `3rd Big run` in Appendix B.

**Important:** These results are not particularly useful, because the values involved are too small their change may have come from the numerical implementation (including numerical round-offs) and not the methods. In particular, accross both solvers in both runs, the maximum norm drift ranged from $4.44\times10^{-16}$ to $1.76\times10^{-10}$ and the maximum energy drift ranged from $1.50\times10^{-36}J$ to $2.91\times10^{-21}J$.

## 1. Summary of findings
| Value | Solver | Decreasing $\Delta t$| Increasing $N$ |
|---|---|---|---|
| Norm drift | CN | Generally increases | No clear relation 
| Norm drift | SSF | Approximately proportional to $\frac{1}{\Delta t}$ | No clear relation
| Energy drift | CN | No clear relation, insensitive in eigen state and plane-wave problems | Generally increase
| Energy drift| SSF | Decreases, strongly decreases in harmonic problems | Almost independent of $N$

## 2. Maximum norm drift

### 2.1 SSF - Decreasing $\Delta t$ increases norm drift
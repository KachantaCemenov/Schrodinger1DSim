# Appendix C. Energy and Norm conservation

This document describes any relationship I noticed between the maximum norm drift and maximum energy drift to the change of number of grid points $N$ or the size of the time step $\Delta t$. The data come from `2nd Big run` and `3rd Big run` in Appendix B.

**Important:** These results are not particularly useful, because the values involved are too small their change may have come from the numerical implementation (including numerical round-offs) and not the methods. In particular, accross both solvers in both runs, the maximum norm drift ranged from $4.44\times10^{-16}$ to $1.76\times10^{-10}$ and the maximum energy drift ranged from $1.50\times10^{-36}J$ to $2.91\times10^{-21}J$.

## 1. Summary of findings
| Value | Solver | Decreasing $\Delta t$| Increasing $N$ |
|---|---|---|---|
| Norm drift | CN | Generally increases, but inconsistently | No clear relation 
| Norm drift | SSF | Approximately proportional to $\frac{1}{\Delta t}$ | No clear relation
| Energy drift | CN | No clear relation, insensitive in eigen state and plane-wave problems | Generally increase
| Energy drift| SSF | Decreases, strongly decreases in harmonic problems | Almost independent of $N$

## 2. Maximum norm drift

### 2.1 SSF - Decreasing $\Delta t$ increases norm drift

When fixing $N$ and decreasing $\Delta t$, maximum norm drift produced by SSF increased with a slope approximately 1. It appears as -1 in the graph due to the arrangement of increasing $\Delta t$ from left to right.

An observable relation is therefore

$$
D_{\text{norm}}^{\text{SSF}} \propto \frac{1}{\Delta t}
$$

with $D_{\text{norm}}^{\text{SSF}}$ being the norm drift produced by SSF. I do not yet have a theory for this relation. I do note the similarity in that form and the number of steps, which is given by $\frac{T_{\text{final}}}{\Delta t}$. This relation is less clear in the plane wave problem. 

Below are selected graphs supporting the observation. All graphs are available at the folder [AppendixC_material](AppendixC_material).

![G_H_TempCon_32000_MaxNormDrift](AppendixC_material/Norm/G_H_TempCon_32000_MaxNormDrift.png)
<p align="center"><em>Figure 1. Temporal convergence of maximum norm drift for the Gaussian packet in harmonic potential at N = 32000.</em></p>

![HO_G_TempCon_8000_MaxNormDrift](AppendixC_material/Norm/HO_G_TempCon_8000_MaxNormDrift.png)
<p align="center"><em>Figure 2. Temporal convergence of maximum norm drift for the harmonic oscillator ground state at N = 8000.</em></p>


![HO_N2_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/HO_N2_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 3. Temporal convergence of maximum norm drift for the harmonic oscillator excited state, n = 2, at N = 16000.</em></p>


![PW_F_TempCon_32000_MaxNormDrift](AppendixC_material/Norm/PW_F_TempCon_32000_MaxNormDrift.png)
<p align="center"><em>Figure 4. Temporal convergence of maximum norm drift for the plane wave in free space at N = 32000.</em></p>

### 2.2 SSF - Increasing N has no consistent effect on norm drift

I did not notice any consistent relation between changing $N$ and maximum norm drift produced by the SSF solver. Below are some graphs illustrating this observation. All graphs are available at [AppendixC_material](AppendixC_material).

![G_H_SpaCon_4e-17_MaxNormDrift](AppendixC_material/Norm/G_H_SpaCon_4e-17_MaxNormDrift.png)
<div align="center"><em>

Figure 5. Spatial convergence of maximum norm drift for the Gaussian packet in harmonic potential at $\Delta t = 4 \times 10^{-17}$.</em></div>
<!-- One space to get the LaTex to render -->

![HO_G_SpaCon_3e-18_MaxNormDrift](AppendixC_material/Norm/HO_G_SpaCon_3e-18_MaxNormDrift.png)
<div align="center">

<em>Figure 6. Spatial convergence of maximum norm drift for the harmonic oscillator ground state at $\Delta t = 3 \times 10^{-18}$.</em></div>

![PW_F_SpaCon_6e-18_MaxNormDrift](AppendixC_material/Norm/PW_F_SpaCon_6e-18_MaxNormDrift.png)
<div align="center">

<em>Figure 7. Spatial convergence of maximum norm drift for the plane wave in free space at $\Delta t = 6 \times 10^{-18}$.</em></div>

### 2.3 CN - Decreasing $\Delta t$ generally increases norm drift, but inconsistently

I observed that decreasing $\Delta t$ often increases norm drift. It does that without any clear slope or relation, and is more irregular than the case of SSF. Below are some graphs illustrating this observation. All graphs are available at [AppendixC_material](AppendixC_material).

![G_H_TempCon_2000_MaxNormDrift](AppendixC_material/Norm/G_H_TempCon_2000_MaxNormDrift.png)
<p align="center"><em>Figure 8. Temporal convergence of maximum norm drift for the Gaussian packet in harmonic potential at N = 2000.</em></p>

![HO_G_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/HO_G_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 9. Temporal convergence of maximum norm drift for the harmonic oscillator ground state at N = 16000.</em></p>


![PW_F_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/PW_F_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 10. Temporal convergence of maximum norm drift for the plane wave in free space at N = 16000.</em></p>

### 2.4 CN - 
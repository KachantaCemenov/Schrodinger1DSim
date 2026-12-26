# Appendix C. Energy and Norm conservation

This document describes any relationship I noticed between the maximum norm drift and maximum energy drift to the change of number of grid points $N$ or the size of the time step $\Delta t$. The data come from `2nd Big run` and `3rd Big run` in Appendix B.

Each observations will be supported by selected graphs. All relevant graphs are available at the folder [AppendixC_material](AppendixC_material).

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

Below are selected graphs supporting the observation. 

![G_H_TempCon_32000_MaxNormDrift](AppendixC_material/Norm/G_H_TempCon_32000_MaxNormDrift.png)
<p align="center"><em>Figure 1. Temporal convergence of maximum norm drift for the Gaussian packet in harmonic potential at N = 32000.</em></p>

![HO_G_TempCon_8000_MaxNormDrift](AppendixC_material/Norm/HO_G_TempCon_8000_MaxNormDrift.png)
<p align="center"><em>Figure 2. Temporal convergence of maximum norm drift for the harmonic oscillator ground state at N = 8000.</em></p>


![HO_N2_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/HO_N2_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 3. Temporal convergence of maximum norm drift for the harmonic oscillator excited state, n = 2, at N = 16000.</em></p>


![PW_F_TempCon_32000_MaxNormDrift](AppendixC_material/Norm/PW_F_TempCon_32000_MaxNormDrift.png)
<p align="center"><em>Figure 4. Temporal convergence of maximum norm drift for the plane wave in free space at N = 32000.</em></p>

### 2.2 SSF - Increasing N has no consistent effect on norm drift

I did not notice any consistent relation between changing $N$ and maximum norm drift produced by the SSF solver. Below are some graphs illustrating this observation. 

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

I observed that decreasing $\Delta t$ often increases norm drift. It does that without any clear slope or relation, and is more irregular than the case of SSF. Below are some graphs illustrating this observation. 

![G_H_TempCon_2000_MaxNormDrift](AppendixC_material/Norm/G_H_TempCon_2000_MaxNormDrift.png)
<p align="center"><em>Figure 8. Temporal convergence of maximum norm drift for the Gaussian packet in harmonic potential at N = 2000.</em></p>

![HO_G_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/HO_G_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 9. Temporal convergence of maximum norm drift for the harmonic oscillator ground state at N = 16000.</em></p>


![PW_F_TempCon_16000_MaxNormDrift](AppendixC_material/Norm/PW_F_TempCon_16000_MaxNormDrift.png)
<p align="center"><em>Figure 10. Temporal convergence of maximum norm drift for the plane wave in free space at N = 16000.</em></p>

### 2.4 CN - No clear relation with $N$, but interesting observation

I observed no clear relation between the maximum norm drift and the increment of $N$. However, I noticed that comparing the norm drift value at $N = 500$ and $N = 32000$ in problems `HO_Ground` and `HO_Excited_n2` produced a consistent relation with $\Delta t$ across both runs:

| Time step range | $N = 32000$ to $N = 500$ | Occurrences |
|---|---|---:|
| $\Delta t\leq 3\times10^{-18}\,\mathrm{s}$ | Smaller norm drift | 20/20 |
| $\Delta t\geq 6\times10^{-18}\,\mathrm{s}$ | Greater norm drift | 20/20 |

This is just a comparison between the first and the last data point and a conclusion between norm drift and increasing $N$ cannot be made. However, this consistency is noteworthy and I will perform further tests on harmonic oscillator problems to investigate this behavior.

Below are some graphs supporting the observation. 


![HO_G_SpaCon_2e-17_MaxNormDrift](AppendixC_material/Norm/HO_G_SpaCon_2e-17_MaxNormDrift.png)
<div align="center">

<em>Figure 11. Spatial convergence of maximum norm drift for the harmonic oscillator ground state at $\Delta t = 2 \times 10^{-17}$.</em></div>

![HO_G_SpaCon_4e-19_MaxNormDrift](AppendixC_material/Norm/HO_G_SpaCon_4e-19_MaxNormDrift.png)
<div align="center">

<em>Figure 12. Spatial convergence of maximum norm drift for the harmonic oscillator ground state at $\Delta t = 4 \times 10^{-19}$.</em></div>

## 3. Maximum energy drift

### 3.1 SSF - Decreases exponentially with $\Delta t$

In `Gaussian_Harmonic`, across seven spatial resolutions and both run, the temporal slope of maximum energy drift produced by SSF indicated an approximately quadratic relationship with $\Delta t$

$$
D_{\text{E}}^{\text{SSF}} \propto \Delta t^2
$$


![G_H_TempCon_500_MaxEnergyDrift](AppendixC_material/Energy/G_H_TempCon_500_MaxEnergyDrift.png)
<p align="center"><em>Figure 13. Temporal convergence of maximum energy drift for the Gaussian packet in harmonic potential at N = 500.</em></p>


![G_H_TempCon_500_MaxEnergyDrift](AppendixC_material/Energy/G_H_TempCon_500_MaxEnergyDrift.png)
<p align="center"><em>Figure 14. Temporal convergence of maximum energy drift for the Gaussian packet in harmonic potential at N = 16000.</em></p>

Meanwhile, in the harmonic oscillator eigenstate there appeared to be a fourth-power relationship

$$
D_{\text{E}}^{\text{SSF}} \propto \Delta t^4
$$

over the range of $10^{-18} \leq \Delta t \leq 8 \times 10^{-17}$ (or 1 as to 80 as on the graphs). The relationship weakens at the last three smallest timesteps.


![HO_G_TempCon_32000_MaxEnergyDrift](AppendixC_material/Energy/HO_G_TempCon_32000_MaxEnergyDrift.png)
<p align="center"><em>Figure 15. Temporal convergence of maximum energy drift for the harmonic oscillator ground state at N = 32000.</em></p>


![HO_N2_TempCon_32000_MaxEnergyDrift](AppendixC_material/Energy/HO_N2_TempCon_32000_MaxEnergyDrift.png)
<p align="center"><em>Figure 15. Temporal convergence of maximum energy drift for the harmonic oscillator excited state, n = 2, at N = 32000.</em></p>

### 3.2 SSF - Preserve energy in `PlaneWave_Free`

At every fixed $\Delta t$, changing $N$ did not change SSF's maximum energy drift if $N$ was between $4000$ to $32000$.
And at every fixed $N$, changing $\Delta t$ produced exactly the same maximum energy drift. The errors produced by SSF in this problem was relatively small, staying at the order of $10^{-36}$.


![PW_F_TempCon_32000_MaxEnergyDrift](AppendixC_material/Energy/PW_F_TempCon_32000_MaxEnergyDrift.png)
<p align="center"><em>Figure 16. Temporal convergence of maximum energy drift for the plane wave in free space at N = 32000.</em></p>

![PW_F_SpaCon_2e-19_MaxEnergyDrift](AppendixC_material/Energy/PW_F_SpaCon_2e-19_MaxEnergyDrift.png)
<div align="center">

<em>Figure 17. Spatial convergence of maximum norm drift for the plane wave in free space at $\Delta t = 2 \times 10^{-19}$.</em></div>

### 3.3 CN - Energy drift increases with N

I observed that CN's energy drift generally increases with N, with the maximum energy drift at $N = 32000$ exceeds that at $N=500$ at every fixed $\Delta t$ in all problems. This relationship is especially consistent in `HO_Ground` and `HO_Excited_n2`.

![G_H_SpaCon_2e-19_MaxEnergyDrift](AppendixC_material/Energy/G_H_SpaCon_2e-19_MaxEnergyDrift.png)
<div align="center">

<em>Figure 18. Spatial convergence of maximum norm drift for the Gaussian packet in harmonic potential at $\Delta t = 2 \times 10^{-19}$.</em></div>

![HO_G_SpaCon_1e-18_MaxEnergyDrift](AppendixC_material/Energy/HO_G_SpaCon_1e-18_MaxEnergyDrift.png)
<div align="center">

<em>Figure 19. Spatial convergence of maximum norm drift for the harmonic oscillator ground state at $\Delta t = 1 \times 10^{-18}$.</em></div>

![HO_N2_SpaCon_1e-18_MaxEnergyDrift](AppendixC_material/Energy/HO_N2_SpaCon_1e-18_MaxEnergyDrift.png)
<div align="center">

<em>Figure 20. Spatial convergence of maximum norm drift for the harmonic oscillator excited state, n = 2, at $\Delta t = 1 \times 10^{-18}$.</em></div>

![PW_F_SpaCon_1e-18_MaxEnergyDrift](AppendixC_material/Energy/PW_F_SpaCon_1e-18_MaxEnergyDrift.png)
<div align="center">

<em>Figure 21. Spatial convergence of maximum norm drift for the plane wave in free space at $\Delta t = 1 \times 10^{-18}$.</em></div>

### 3.4 CN - Energy drift appeared insensitive to $\Delta t$ in three problems


In `HO_Ground`, `HO_Excited_n2`, and `PlaneWave_Free`, changing $\Delta t$ produces relatively little variation in CN energy drift at fixed $N$.

For `Gaussian_Harmonic`, its CN energy drift fluctates more as $\Delta t$ changes. However, I could not see any clear relationship between them.


![HO_G_TempCon_32000_MaxEnergyDrift](AppendixC_material/Energy/HO_G_TempCon_32000_MaxEnergyDrift.png)
<p align="center"><em>Figure 22. Temporal convergence of maximum energy drift for the harmonic oscillator ground state at N = 32000.</em></p>

![HO_G_TempCon_4000_MaxEnergyDrift](AppendixC_material/Energy/HO_G_TempCon_4000_MaxEnergyDrift.png)
<p align="center"><em>Figure 23. Temporal convergence of maximum energy drift for the harmonic oscillator excited state, n = 2, at N = 4000.</em></p>

![PW_F_TempCon_32000_MaxEnergyDrift](AppendixC_material/Energy/PW_F_TempCon_32000_MaxEnergyDrift.png)
<p align="center"><em>Figure 24. Temporal convergence of maximum energy drift for the plane wave in free space at N = 32000.</em></p>


![G_H_TempCon_500_MaxEnergyDrift](AppendixC_material/Energy/G_H_TempCon_500_MaxEnergyDrift.png)
<p align="center"><em>Figure 25. Temporal convergence of maximum energy drift for the Gaussian packet in harmonic potential at N = 500.</em></p>

## 4. Which solver preserved energy better?


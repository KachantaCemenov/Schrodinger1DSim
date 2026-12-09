# First report on the performance of solvers
Date: 11/30/2026

## Abstract
This report compares the Crank–Nicolson (CN) and Split-Step Fourier (SSF) solvers using results from the two benchmark run performed with Schrodinger1DSim (name subjected to change) v1.0.1.
Both runs use identical run configuration. There are four benchmark problems with two being variants of same problem; all tested across same list of N and dt values.

Across the tested cases, SSF was faster in most comparisons and often had a smaller $L^2$ error both raw and phase-aligned. Crank-Nicolson performed more accurately in some scenarios and seemed to be more affected by an accumulating phase error. The behaviors of the two solvers appeared problem-dependent, with Crank-Nicolson having slightly better conservation of norm and energy.

## 1. Introduction

Schrodinger1DSim implements two methods for propagating a one-dimensional wavefunction: the Crank–Nicolson method and the Split-Step Fourier method. CN uses a finite-difference Hamiltonian, while SSF uses Fourier transforms and Strang splitting.

A run consists of several periodic benchmark problems tested on varying numerical configurations. Its purpose is for comparing solver runtime, error, and norm behavior produced by the solver respective to each problem and configuration. The compared values are specific to problems used in the runs, and the runtime data is specific to my machine (see appendix for my machine information).

## 2. Benchmark runs

### 2.1 The configuration

Both runs used the same configuration, whose details are in the table below:

| Setting | 2nd Big run | 3rd Big run |
|---|---|---|
| Status | Completed | Completed |
| Completed configurations | 280 | 280 |
| Problems | 4 | 4 |
| Grid sizes, $N$ | $500, 1000, 2000, 4000, 8000, 16000, 32000$ | Same |
| Time steps, $\Delta t$ (s) | $8\times10^{-17}, 4\times10^{-17}, 2\times10^{-17}, 10^{-17}, 6\times10^{-18}, 3\times10^{-18}, 10^{-18}, 8\times10^{-19}, 4\times10^{-19}, 2\times10^{-19}$ | Same |
| Final time, $T_{\mathrm{final}}$ | $9.6\times10^{-14}$ s (96 fs) | Same |
| Boundary condition | Periodic | Periodic |
| Mass, $m$ | $9.1093837139\times10^{-31}$ kg | Same |
| Reduced Planck constant, $\hbar$ | $1.0545718176461565\times10^{-34}$ J·s | Same |
<p align="center"><em>Table 1. Run configurations.</em></p>

And the problems used in bothruns are summarized in the table below:

| Problem | Initial wavefunction | Potential | Spatial domain |
|---|---|---|---|
| `Gaussian_Harmonic` | Gaussian packet: $x_0=-2\times10^{-9}\,\mathrm{m}$, $\sigma=2.4059056087457926\times10^{-10}\,\mathrm{m}$, $k_0=2\times10^9\,\mathrm{m}^{-1}$ | Harmonic oscillator, $\omega=10^{15}\,\mathrm{rad\,s}^{-1}$ | $[-5\times10^{-9},\,5\times10^{-9}]\,\mathrm{m}$ |
| `HO_Ground` | Harmonic-oscillator eigenstate: $n=0$, $\omega=10^{15}$ rad/s | Harmonic oscillator, $\omega=10^{15}$ rad/s | $[-10^{-8},\,10^{-8}]$ m |
| `HO_Excited_n2` | Harmonic-oscillator eigenstate: $n=2$, $\omega=10^{15}$ rad/s | Harmonic oscillator, $\omega=10^{15}$ rad/s | $[-10^{-8},\,10^{-8}]$ m |
| `PlaneWave_Free` | Plane wave: $n=4$ | Free particle | $[-10^{-8},\,10^{-8}]$ m |
<p align="center"><em>Table 2. Benchmark problems.</em></p>

### 2.2 The compared quantities

The comparisons use the maximum recorded value for a problem from its initial state to its state at $T_{\mathrm{final}}=96$ fs. This was done on my thought that the quality of the problem is as good as its biggest error. The feature to use the final quantity of the run is available in the code, but not used in this report.

The raw $L^2$ error measures the difference between the numerical wavefunction returned by the implemented solver and analytical solution to that wavefunction. The phase-aligned $L^2$ error measures that difference after removing the phase difference between them. Comparing these two quantities helps illustrate the role of phase errors in the propagation.

Norm and energy are conservation properties of the wavefunction. Norm drift and energy drift are then the deviation from the initial norm and energy respectively. CN uses its finite-difference Hamiltonian to calculate energy, while SSF uses the Fourier-based calculation (see [Benchmarking](benchmarking.md) for more details). 

Runtime is measured in a separate propagation process. It includes the time required to advance the wavefunction through all time steps, but excludes solver initialization, diagnostic calculations, file writing, and plotting. In the current implementation, it is one pass only and thus lack statistical rigour. The data is dependent on my computer hardware details.

## 3. Results

### 3.1 Overall comparison of wavefunction errors

SSF produced the smaller maximum raw $L^2$ error in 530 of the 560 configurations across the two runs, or approximately 94.6%. CN produced the smaller error in the remaining 30 configurations, all belonging to `HO_Ground`.

After phase alignment, SSF produced the smaller maximum error in 466 configurations, or approximately 83.2%, while CN produced the smaller error in 94 configurations. 

| Problem | Smaller raw $L^2$: CN | Smaller raw $L^2$: SSF | Smaller phase-aligned $L^2$: CN | Smaller phase-aligned $L^2$: SSF |
|---|---:|---:|---:|---:|
| `Gaussian_Harmonic` | 0 | 140 | 0 | 140 |
| `HO_Ground` | 30 | 110 | 42 | 98 |
| `HO_Excited_n2` | 0 | 140 | 34 | 106 |
| `PlaneWave_Free` | 0 | 140 | 18 | 122 |
| **Total** | **30** | **530** | **94** | **466** |
<p align="center"><em>Table 3. Overall comparison of wavefunction errors.</em></p>

These counts use strict numerical comparisons, with zero tolerance range. Thus the counts may have been subjected to numerical round-offs that make two equal values appear uneuqal.

### 3.2 Temporal and spatial convergence

For each specific problem, the maximum error was plotted against the time step $\Delta t$ or grid size $N$ while keeping other parameters fixed to illustrate the convergence behavior of the two solvers. The maximum error could be any of the quantities described in section 2.2. In this section, the error discussed is the maximum raw $L^2$ error.

In each problem, I will focus on showing and discussing the configuration with biggest $N$ or smallest $\Delta t$. Based on my preliminary observations, the convergence behavior is best illustrated with large grid size or small time step. I cannot guarantee that observation consistently yet. I will work on making the plots for every configuration and include them in the appensix of this report at a later date.

Each plot below will have two sections: The upper section plots the convergence of the maximum $L^2$ error of CN and SSF in a certain configuration. The lower section plots the slope between adjacent points in the upper section and a reference line representing the a slope of 2, which is the expected convergence rate for both solvers.

Both runs are used to generate the plots. However, the error values of both solvers in both runs are virtually in perfect agreement. Therefore there will be no need to differentiate the two runs in the discussion below.

#### 3.2.1 Gaussian packet in harmonic potential
In this configuration, the maximum error of CN was higher than that of SSF for all time steps. 

When $N$ was fixed at 32000, SSF showed a perfect second-order convergence rate through the whole array of $\Delta t$ values. Meanwhile, CN stayed at small slope for the first five $\Delta t$ values, then started approaching a slope of 2 at the sixth $\Delta t$ value, $3e-18 (s)$. CN displayed near second-order convergence during the range $3e-18(s), 1e-18(s), 8e-19(s)$ and, $4e-19(s)$ - which are the sixth, seventh, eighth, and ninth $\Delta t$ values. Between the ninth and tenth $\Delta t$ values, CN's slope dropped to about 1.5. 

This CN behavior may suggest a temporal convergence floor similar to HO ground state problem (to be discussed) or a general diversion from second-order convergence expection. Further tests with smaller $\Delta t$ are needed to confirm this


![G_H_TempCon_32000](figures/G_H_TempCon_32000.png)
<p align="center"><em>Figure 1. Temporal convergence of maximum $L^2$ error for the Gaussian packet in harmonic potential.</em></p>

When $\Delta t$ was fixed at $2e-19 (s)$, SSF displayed spectral accuracy with the maximum $L^2$ error line being a straight line with slope of 0 on the log-log plot. Its error drops faster than the power increment of $N$.

Meanwhile, CN displayed a near second-order convergence rate between $N = 1000$ and $N = 16000$ (the second and fifth $N$ values), before falling off the expected convergence rate. Further tests with larger $N$ may be needed to observe its bahvior past $N = 32000$.

![G_H_SpaCon_2e-19](figures/G_H_SpaCon_2e-19.png)
<p align="center"><em>Figure 2. Spatial convergence of maximum $L^2$ error for the Gaussian packet in harmonic potential.</em></p>

#### 3.2.2 Harmonic oscillator ground state

# First report on the performance of solvers
Date: 11/30/2026

## Abstract
This report compares the Crank–Nicolson (CN) and Split-Step Fourier (SSF) solvers using results from the two benchmark run performed with Schrodinger1DSim (name subjected to change) v1.0.1.
Both runs use identical run configuration. There are four benchmark problems with two being variants of same problem; all tested across same list of N and dt values.

Across the tested cases, SSF was faster in most comparisons and often had a smaller $L^2$ error both raw and phase-aligned. Crank-Nicolson performed more accurately in some scenarios and seemed to be more affected by an accumulating phase error. The behaviors of the two solvers appeared problem-dependent, with Crank-Nicolson excels in configurations in Harmonious Oscillator problems, while Split-Step Fourier excels in all others and especially in plane wave with free protential.

## 1. Introduction

Schrodinger1DSim implements two methods for propagating a one-dimensional wavefunction: the Crank–Nicolson method and the Split-Step Fourier method. CN uses a finite-difference Hamiltonian, while SSF uses Fourier transforms and Strang splitting.

A run consists of several periodic benchmark problems tested on varying numerical configurations. Its purpose is for comparing solver runtime, error, and norm behavior produced by the solver respective to each problem and configuration. The compared values are specific to problems used in the runs, and the runtime data is specific to my machine (see appendix for my machine information).

## 2. Benchmark runs

### 2.1 Second Big run

The second Big run contained 210 completed configurations: three periodic benchmark problems, seven spatial grid sizes from $N=500$ to $N=32{,}000$, and ten time steps. The common final time was $96\,\mathrm{fs}$.

For the harmonic-oscillator ground state at $N=32{,}000$ and $\Delta t=2\times10^{-19}$, the maximum raw $L^2$ errors were approximately $8.0\times10^{-8}$ for SSF and $1.0\times10^{-5}$ for CN. At the largest tested time step, the errors were approximately $1.3\times10^{-2}$ for SSF and $6.4\times10^{-3}$ for CN. Thus, the solver with the smaller error changed with the time step.

### 2.2 Third Big run

The third Big run focused on smaller grid sizes and a narrower time-step range. It tested three problems with $N=500$, $1000$, $2000$, and $4000$, and time steps of $4\times10^{-17}$, $2\times10^{-17}$, $10^{-17}$, $5\times10^{-18}$, and $2.5\times10^{-18}$. This gives 60 configurations.

This run made it easier to examine CN’s spatial-error trend and SSF’s temporal-error trend in selected cases.



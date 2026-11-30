# First report on the performance of solvers
Date: 11/30/2026

## Abstract
This report compares the Crank–Nicolson (CN) and Split-Step Fourier (SSF) solvers using results from the two benchmark run performed with Schrodinger1DSim (name subjected to change) v1.0.1.
Both runs use identical run configuration. There are four benchmark problems with two being variants of same problem; all tested across same list of N and dt values.

Across the tested cases, SSF was faster in most comparisons and often had a smaller raw $L^2$ error. The results also show that solver accuracy depends on the problem and numerical configuration. 
<!-- Talk a bit about error convergence and norm/ energy here -->

## 1. Introduction

Schrodinger1DSim implements two methods for propagating a one-dimensional wavefunction: the Crank–Nicolson method and the Split-Step Fourier method. CN uses a finite-difference Hamiltonian, while SSF uses Fourier transforms and Strang splitting.

A run consists of several periodic benchmark problems tested on varying numerical configurations. Its purpose is for comparing solver runtime, error, and norm behavior produced by the solver respective to each problem and configuration. The compared values are specific to problems used in the runs, and the runtime data is specific to my machine (see appendix for my machine information).

## 2. Benchmark runs

### 2.1 


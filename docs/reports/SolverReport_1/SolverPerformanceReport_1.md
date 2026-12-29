# First report on the performance of solvers
Date: 12/09/2026

Editted (and added Appendix C): 12/29/2026

## Abstract
This report compares the Crank–Nicolson (CN) and Split-Step Fourier (SSF) solvers using results from the two benchmark runs performed with Schrodinger1DSim (name subject to change) v1.0.1.
Both runs use identical run configurations. There are four benchmark problems with two being variants of the same problem, all tested across same list of N and dt values.

Across the tested cases, SSF was faster in most comparisons and often had a smaller $L^2$ error both raw and phase-aligned. Crank-Nicolson performed more accurately in some scenarios and seemed to be more affected by an accumulating phase error. The behaviors of the two solvers appeared problem-dependent, with Crank-Nicolson achieving smaller maximum norm and energy drifts in more configurations overall.

## 1. Introduction

Schrodinger1DSim [[6]](#ref-project) implements two methods for propagating a one-dimensional wavefunction: the Crank–Nicolson method and the Split-Step Fourier method. CN uses a finite-difference Hamiltonian [[1]](#ref-khan)[[7]](#ref-cn-doc), while SSF uses Fourier transforms and Strang splitting [[2]](#ref-chong)[[8]](#ref-ssf-doc).

Additional background and inspiration for this project came from the numerical method comparison studies by Gharibnejad et al. [[3]](#ref-gharibnejad) and Farag et al. [[4]](#ref-farag), and Suárez's tutorial on implementing the Split-Step Fourier method [[5]](#ref-suarez). These materials informed the development of the project. 

A run consists of several periodic benchmark problems tested on varying numerical configurations. Its purpose is for comparing solver runtime, error, and norm behavior produced by each solver for each problem and configuration. The compared values are specific to problems used in the runs, and the runtime data is specific to my machine (see appendix for my machine information).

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

And the problems used in both runs are summarized in the table below:

| Problem | Initial wavefunction | Potential | Spatial domain |
|---|---|---|---|
| `Gaussian_Harmonic` | Gaussian packet: $x_0=-2\times10^{-9}\ \mathrm{m}$, $\sigma=2.4059056087457926\times10^{-10}\ \mathrm{m}$, $k_0=2\times10^9$ $m^{-1}$ | Harmonic oscillator, $\omega=10^{15}$ rad/s | $[-5\times10^{-9},5\times10^{-9}]\ \mathrm{m}$ |
| `HO_Ground` | Harmonic-oscillator eigenstate: $n=0$, $\omega=10^{15}$ rad/s | Harmonic oscillator, $\omega=10^{15}$ rad/s | $[-10^{-8},10^{-8}] \mathrm{m}$ |
| `HO_Excited_n2` | Harmonic-oscillator eigenstate: $n=2$, $\omega=10^{15}$ rad/s | Harmonic oscillator, $\omega=10^{15}$ rad/s | $[-10^{-8},10^{-8}] \mathrm{m}$ |
| `PlaneWave_Free` | Plane wave: $n=4$ | Free particle | $[-10^{-8},10^{-8}] \mathrm{m}$ |
<p align="center"><em>Table 2. Benchmark problems.</em></p>

### 2.2 The compared quantities

The comparisons use the maximum recorded value for a problem from its initial state to its state at $T_{\mathrm{final}}=96$ fs. This was done based on my thought that the quality of the problem is as good as its biggest error. The feature to use the final quantity of the run is available in the code, but not used in this report.

The raw $L^2$ error measures the difference between the numerical wavefunction returned by the implemented solver and the analytical solution to that wavefunction. The phase-aligned $L^2$ error measures that difference after removing the global phase difference between them. Phase-aligned $L^2$ error thus retains the difference in amplitude, normalization, and spatial shape. Comparing these two quantities helps illustrate the role of phase errors in the propagation.

Norm and energy are conservation properties of the wavefunction. Norm drift and energy drift are then the deviations from the initial norm and energy respectively. It is important to note that the two solvers use different method to calculate energy. CN uses its finite-difference Hamiltonian to calculate energy, while SSF uses the Fourier-based calculation [[7]](#ref-cn-doc)[[8]](#ref-ssf-doc)[[9]](#ref-benchmarking).

Runtime is measured in a separate propagation process. It includes the time required to advance the wavefunction through all time steps, but excludes solver initialization, diagnostic calculations, file writing, and plotting. In the current implementation, it is one pass only and thus lacks statistical rigour. The data is dependent on my computer hardware details.

For the mathematical details on the calculation of these quantities, please refer to my Benchmarking document [[9]](#ref-benchmarking).

## 3. Results

### 3.1 Overall comparison of wavefunction errors

The tables and figures in this section were generated from the two benchmark datasets provided in [Appendix B](#appendix-b-benchmark-data).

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

These counts use strict numerical comparisons, with a zero tolerance range. Thus the counts may have been subjected to numerical round-offs that make two virtually equal values appear unequal.

### 3.2 Temporal and spatial convergence 

For each specific problem, the maximum error was plotted against the time step $\Delta t$ or grid size $N$ while keeping other parameters fixed to illustrate the convergence behavior of the two solvers. The maximum error could be any of the quantities described in section 2.2. In this section, the error discussed is the maximum raw $L^2$ error.

In each problem, I will focus on showing and discussing the configuration with the biggest $N$ or smallest $\Delta t$. Based on my preliminary observations, the convergence behavior is best illustrated with a large grid size or a small time step. I cannot guarantee that observation consistently yet. I will work on making the plots for every configuration and include them in the appendix of this report at a later date.

For sufficiently smooth solutions, the implemented finite-difference CN method has expected second-order accuracy in both time and space [[1]](#ref-khan)[[7]](#ref-cn-doc). The symmetric SSF method has expected second-order temporal accuracy [[2]](#ref-chong)[[8]](#ref-ssf-doc). Its spatial approximation is Fourier spectral, so a second-order spatial reference line will describe the expected finite-difference behavior of CN [[7]](#ref-cn-doc)[[8]](#ref-ssf-doc).

Each plot below will have two panels: The upper-panel plots the convergence of the maximum $L^2$ error of CN and SSF in chosen configurations. The lower-panel plots the slope between adjacent points in the upper-panel and a reference line representing a slope of 2. In spatial plots, the display order of 2 corresponds to the upper-panel's slope of -2 against $N$ (error becomes lower as $N$ increase).

Both runs are used to generate the plots. However, the error values of both solvers in both runs are virtually in perfect agreement. The error lines from both runs overlap completely in the graphs I shall show below. Therefore there will be no need to differentiate the two runs in the discussion.

#### 3.2.1 Gaussian packet in harmonic potential

In this configuration, the maximum error of CN was higher than that of SSF for all time steps. 

When $N$ was fixed at 32000, SSF showed an agreement with the second-order convergence rate through the whole array of $\Delta t$ values. Meanwhile, CN stayed at a small slope for the first five $\Delta t$ values, then started approaching a slope of 2 at the sixth and seventh $\Delta t$ value, $3\times10^{-18}\,\mathrm{s}$ and $1\times10^{-18}\,\mathrm{s}$. CN displayed near second-order convergence during the range $3\times10^{-18}\,\mathrm{s}, 1\times10^{-18}\,\mathrm{s}, 8\times10^{-19}\,\mathrm{s}$ and $4\times10^{-19}\,\mathrm{s}$ - which are the sixth to ninth $\Delta t$ values. Between the ninth and tenth $\Delta t$ values, CN's slope dropped to about 1.5. 

This CN behavior may suggest a temporal convergence floor (or a region of disminishing return) similar to the HO ground state problem (to be discussed) or a general diversion from second-order convergence expectation. Further tests with smaller $\Delta t$ are needed to confirm this.


![G_H_TempCon_32000](Figures/G_H_TempCon_32000.png)
<!--These centered captions are in HTML, look up their syntax for the math -->
<p align="center"><em>Figure 1. Temporal convergence of maximum L<sup>2</sup> error for the Gaussian packet in harmonic potential.</em></p>

When $\Delta t$ was fixed at $2\times10^{-19}\,\mathrm{s}$, SSF's error changed little accross the tested grid sizes, being a straight line with slop of 0. This suggests that spatial error was already smaller than another contributor to the total error, such as the time-step error.

Meanwhile, CN displayed an agreement with second-order convergence rate between $N = 2000$ and $N = 8000$ (the second and fifth $N$ values), before falling off the expected convergence rate. Further tests with larger $N$ may be needed to observe its behavior past $N = 32000$.

![G_H_SpaCon_2e-19](Figures/G_H_SpaCon_2e-19.png)
<p align="center"><em>Figure 2. Spatial convergence of maximum L<sup>2</sup> error for the Gaussian packet in harmonic potential.</em></p>

#### 3.2.2 Harmonic oscillator ground state

In this problem, when $N$ was fixed at 32000, SSF also displayed an agreement with second-order convergence rate through the whole array of $\Delta t$ values. CN, interestingly, displayed agreement with the second-order slope for the first two $\Delta t$ values ($8\times10^{-17}\,\mathrm{s}$ and $4\times10^{-17}\,\mathrm{s}$) before gradually dropping to a slope of 0 at the last $\Delta t$ value. This behavior suggests a temporal convergence floor for CN in this problem - meaning that the maximum error of CN will not decrease further with smaller $\Delta t$ values - or a region of diminishing return where the decrease in error is very small.

![HO_G_TempCon_32000](Figures/HO_G_TempCon_32000.png)
<p align="center"><em>Figure 3. Temporal convergence of maximum L<sup>2</sup> error for the harmonic oscillator ground state.</em></p>

When $\Delta t$ was fixed at $2\times10^{-19}\,\mathrm{s}$, SSF once again displayed little change in its error with grid size, staying at slope of 0 for every $N$ value. On the other hand, CN displayed an agreement with the second-order slope for every $N$ value. This behavior may continue to larger $N$ values, depended on future tests.

![HO_G_SpaCon_2e-19](Figures/HO_G_SpaCon_2e-19.png)
<p align="center"><em>Figure 4. Spatial convergence of maximum L<sup>2</sup> error for the harmonic oscillator ground state.</em></p>

#### 3.2.3 Harmonic oscillator excited state, n = 2

SSF convergence behavior in this problem is identical to its behavior in the harmonic oscillator ground state.

Meanwhile, temporally CN displayed a near second-order convergence rate between the first and sixth $\Delta t$ values ($8\times10^{-17}\,\mathrm{s}$ and $3\times10^{-18}\,\mathrm{s}$), before dropping to what seems to be a temporal convergence floor, but the slope of 0 was not reached. CN stayed near second-order convergence for longer in this excited state than in the ground state. Further tests with smaller $\Delta t$ will confirm whether or not there is a temporal convergence floor, and tests with different excited states may suggest some behavioral pattern of CN in this problem.

![HO_N2_TempCon_32000](Figures/HO_N2_TempCon_32000.png)
<p align="center"><em>Figure 5. Temporal convergence of maximum L<sup>2</sup> error for the harmonic oscillator excited state, n = 2.</em></p>

Spatially, CN displayed agreement with the second-order slope before slightly diverging from it at the last $N$ value. SSF stayed on a straight line similar to that in the ground state. Tests with larger $N$ will be needed to see if CN actually diverges from the second-order slope.

![HO_N2_SpaCon_2e-19](Figures/HO_N2_SpaCon_2e-19.png)
<p align="center"><em>Figure 6. Spatial convergence of maximum L<sup>2</sup> error for the harmonic oscillator excited state, n = 2.</em></p>

#### 3.2.4 Plane wave in free space

This problem is different from the previous three in that it is a plane wave problem in free potential. Since it is a single plane wave in a periodic domain, the probability density is expected to be constant on the spatial domain and shows as a straightline. The Simulation tab of my program can be used to demonstrate it.

Since there was no potential in this problem, it was expected to favor SSF over CN in terms of accuracy. That is because there would be no error when splitting the kinetic and potential operators in SSF [[2]](#ref-chong)[[8]](#ref-ssf-doc). Floating-point errors and error accumulation can still occur, so it does not mean the results will be completely error-free.

In the subsequent plots, notice that SSF's errors are orders of magnitude smaller than its errors in the previous three problems.

Temporally, SSF's $L^2$ error changed slightly at every successive time step. The increase became significant at the last two $\Delta t$ values ($4\times10^{-19}\,\mathrm{s}$ and $2\times10^{-19}\,\mathrm{s}$), but it still stayed relatively low. Meanwhile CN displayed near second-order convergence for only the first two $\Delta t$ values ($8\times10^{-17}\,\mathrm{s}$ and $4\times10^{-17}\,\mathrm{s}$) before gradually approaching a temporal convergence floor similar to that in the harmonic oscillator problems.

![PW_F_TempCon_32000](Figures/PW_F_TempCon_32000.png)
<p align="center"><em>Figure 7. Temporal convergence of maximum L<sup>2</sup> error for the plane wave in free space.</em></p>

Spatially, SSF's $L^2$ error decreased at every successive time step and its slope was approaching 0. Longer tests in this configuration will be needed to reach a better conclusion on SSF's behavior in this problem. 

On the other hand, while CN's error was significantly larger than SSF's, it displayed an agreement with the second-order slope for all $N$ values.

![PW_F_SpaCon_2e-19](Figures/PW_F_SpaCon_2e-19.png)
<p align="center"><em>Figure 8. Spatial convergence of maximum L<sup>2</sup> error for the plane wave in free space.</em></p>

### 3.3 Norm drift and energy drift

To observe how each solver performed regarding norm and energy drift, I counted the number of times a solver achieved a smaller maximum norm (or energy) drift compared to the other solver on the same problem. The comparison was done without implementing a tolerance range, so numerical round-offs in my program may have made two virtually equal numbers different from each other. I did not know what the tolerance range ought to be, which is why for this first report I am using absolute comparison. In the future I may add an appendix addressing this problem.

For deviation from initial norm, CN achieved smaller maximum norm drift in more configurations for the three harmonic problems. While SSF achived that in the free potential problem.

| Run | Problem | Comparisons | CN smaller | SSF smaller | Tie | 
|---|---|---:|---:|---:|---:|
| Both runs | **Total** | **560** | **332** | **228** | **0** |
| Both runs | Gaussian_Harmonic | 140 | 102 | 38 | 0 | 
| Both runs | HO_Excited_n2 | 140 | 111 | 29 | 0 | 
| Both runs | HO_Ground | 140 | 101 | 39 | 0 | 
| Both runs | PlaneWave_Free | 140 | 18 | 122 | 0 | 
| 2nd Big run | **Total** | **280** | **166** | **114** | **0** | 
| 2nd Big run | Gaussian_Harmonic | 70 | 51 | 19 | 0 |
| 2nd Big run | HO_Excited_n2 | 70 | 56 | 14 | 0 | 
| 2nd Big run | HO_Ground | 70 | 50 | 20 | 0 | 
| 2nd Big run | PlaneWave_Free | 70 | 9 | 61 | 0 | 
| 3rd Big run | **Total** | **280** | **166** | **114** | **0** | 
| 3rd Big run | Gaussian_Harmonic | 70 | 51 | 19 | 0 |
| 3rd Big run | HO_Excited_n2 | 70 | 55 | 15 | 0 | 
| 3rd Big run | HO_Ground | 70 | 51 | 19 | 0 | 
| 3rd Big run | PlaneWave_Free | 70 | 9 | 61 | 0 | 
<p align="center"><em>Table 4. Counting the times a solver achieved the smaller maximum norm drift in each problem.</em></p>

Almost similar behavior was seen in the two solvers' performance in preserving the initial energy. CN has more configurations where it achieved smaller maximum energy drift compared to SSF in the three harmonic problems. While the opposite is true for SSF in the free potential problem.

| Run | Problem | Comparisons | CN smaller | SSF smaller | Tie | 
|---|---|---:|---:|---:|---:|
| Both runs | **Total** | **560** | **322** | **238** | **0** |
| Both runs | Gaussian_Harmonic | 140 | 140 | 0 | 0 | 
| Both runs | HO_Excited_n2 | 140 | 95 | 45 | 0 | 
| Both runs | HO_Ground | 140 | 87 | 53 | 0 | 
| Both runs | PlaneWave_Free | 140 | 0 | 140 | 0 |
| 2nd Big run | **Total** | **280** | **162** | **118** | **0** |
| 2nd Big run | Gaussian_Harmonic | 70 | 70 | 0 | 0 | 
| 2nd Big run | HO_Excited_n2 | 70 | 48 | 22 | 0 | 
| 2nd Big run | HO_Ground | 70 | 44 | 26 | 0 |
| 2nd Big run | PlaneWave_Free | 70 | 0 | 70 | 0 | 
| 3rd Big run | **Total** | **280** | **160** | **120** | **0** | 
| 3rd Big run | Gaussian_Harmonic | 70 | 70 | 0 | 0 | 
| 3rd Big run | HO_Excited_n2 | 70 | 47 | 23 | 0 | 
| 3rd Big run | HO_Ground | 70 | 43 | 27 | 0 | 
| 3rd Big run | PlaneWave_Free | 70 | 0 | 70 | 0 | 
<p align="center"><em>Table 5. Counting the times a solver achieved the smaller maximum energy drift in each problem.</em></p>

With the current four benchmark problems (with two being variants of the same problem), it seems that CN preserves norm and energy better than SSF in the harmonic problems while SSF does that better in free potential. However, I would like to observe their behaviors in more problems - including problems with barriers or the infinite well - before I would endorse a conclusion on the performance here.

It must be noted that in the maximum norm and energy drifts across all problems with both solvers, their actual values are very small, varying on the order of $10^{-36}$ to $10^{-21}$ for energy drift, and $10^{-16}$ to $10^{-10}$ for norm drift. This raises a serious concern on the usefulness of this comparison, and whether the difference may have come from the numerical implementation or numerical round-offs.

<!-- The relationship between norm or energy drift and the change of $\Delta t$ or $N$ is something I have not, at the time of writing this, investigated yet. More work on graphing their relationship across different problems at different fixed $\Delta t$ or $N$ is needed. -->

Further investigation into the relationship between maximum norm drift, maximum energy drift, and changes in $\Delta t$ or $N$ is provided in [Appendix C](#appendix-c-energy-and-norm-conservation).

In particular, I observed that SSF's maximum norm drift appeared approximately inversely proportional to $\Delta t$ in the harmonic problems. Meanwhile, its maximum energy drift decreased approximately as $\Delta t^2$ in `Gaussian_Harmonic` and as $\Delta t^4$ in the harmonic oscillator eigenstate problems over part of the tested range. CN's maximum energy drift generally increased with $N$.

### 3.4 Runtime

In my current implementation, the run time is the time counted for a solver to propagate the wavefunction through all time steps. It does not include the time taken to initialize the solver, calculate diagnostics and write files. Each runtime is only a single pass through the problem, so it is not statistically rigorous. The runtime data presented here is also specific to my machine; computer and software information is provided in [Appendix A](#appendix-a-computer-and-software-environment).
<!-- Get an appendix on lap info -->

| Run | Problem | Comparisons | CN smaller | SSF smaller | Tie |
|---|---|---:|---:|---:|---:|
| Both runs | **Total** | **560** | **31** | **529** | **0** |
| Both runs | Gaussian_Harmonic | 140 | 11 | 129 | 0 |
| Both runs | HO_Excited_n2 | 140 | 5 | 135 | 0 |
| Both runs | HO_Ground | 140 | 7 | 133 | 0 |
| Both runs | PlaneWave_Free | 140 | 8 | 132 | 0 |
| 2nd Big run | **Total** | **280** | **14** | **266** | **0** |
| 2nd Big run | Gaussian_Harmonic | 70 | 5 | 65 | 0 |
| 2nd Big run | HO_Excited_n2 | 70 | 3 | 67 | 0 |
| 2nd Big run | HO_Ground | 70 | 4 | 66 | 0 |
| 2nd Big run | PlaneWave_Free | 70 | 2 | 68 | 0 |
| 3rd Big run | **Total** | **280** | **17** | **263** | **0** |
| 3rd Big run | Gaussian_Harmonic | 70 | 6 | 64 | 0 |
| 3rd Big run | HO_Excited_n2 | 70 | 2 | 68 | 0 |
| 3rd Big run | HO_Ground | 70 | 3 | 67 | 0 |
| 3rd Big run | PlaneWave_Free | 70 | 6 | 64 | 0 |

<p align="center"><em>Table 6. Counting the times a solver achieved the smaller propagation runtime in each problem.</em></p>

These counts use strict comparisons of the recorded computation time, without implementing any tolerance range. 

SSF appears dominating in the runtime comparison, being the faster solver in 529 of 560 configurations (about 94.5%).

Below are graphs of maximum $L^2$ error plotted against run time in each problem across both runs. The Pareto frontiers were calculated seperately within each run, considering both solvers together In each graph, the black lines (using circles for the 2nd run and squares for the 3rd run) draw the Pareto frontier of the data points. 
Data points on a Pareto front represent optimal, non-dominating solutions among the tested configuration in each run. This means no other data points achieve lower error without taking more runtime, or less runtime without taking more error.

![G_H_RTL2](Figures/G_H_RTL2.png)
<p align="center"><em>Figure 9. Maximum L<sup>2</sup> error against propagation runtime for the Gaussian in harmonic potential.</em></p>

![HO_G_RTL2](Figures/HO_G_RTL2.png)
<p align="center"><em>Figure 10. Maximum L<sup>2</sup> error against propagation runtime for the harmonic oscillator ground state.</em></p>

![HO_N2_RTL2](Figures/HO_N2_RTL2.png)
<p align="center"><em>Figure 11. Maximum L<sup>2</sup> error against propagation runtime for the harmonic oscillator excited state (n=2).</em></p>

![PW_F_RTL2](Figures/PW_F_RTL2.png)
<p align="center"><em>Figure 12. Maximum L<sup>2</sup> error against propagation runtime for plane wave in free space.</em></p>

It seems clear that SSF is the dominating solver when optimizing runtime and $L^2$ error. The Pareto frontiers in all graphs has a flat tail at about 13 to 15 seconds of runtime. This tail coresspond to reaching to the smallest sampled timestep with sufficient spatial resolution (grid size). The data here do not establish an inerent disminishing return or a threshold yet.

In the plane wave problem, the accumulation of error seems to make SSF have increasing $L^2$ error the longer the propagation time. Meanwhile CN seems to have less error the longer the propagation time. A longer problem might reveal if CN ever becomes more accurate than SSF in this problem.

## 4. Discussion and future work

Following the results presented above, I have noted these future works that would implement my current understanding of the behaviors of the solvers:

- Improvement on the numerical comparing method. The error values in this report were strictly compared, leaving no room for possible floating points effects. Importantly, this will improve the comparison of maximum norm and energy drifts between the two solvers, since the values involved in those comparisons are very small. 
- Repeating the benchmark problems in this report with arrays of grid points and time step sizes including larger $N$ and smaller $\Delta t$. Results from these longer tests may reveal whether or not CN's convergence in the Gaussian harmonic and harmonic oscillator problems actually reaches an error floor, as well as how SSF's error in plane wave problem is increasing and by how much. In configurations without a CN error floor, it may also reveal whether CN would become more accurate than SSF at certain $N$ or $\Delta t$.
- Implement more rigorous runtime measurement. I am considering reporting the runtime as an average of values collected over a number of repeated calculations. 
<!-- Study the relation (if there is) between energy or norm drift and changes in $\Delta t$ or $N$. This will not necessarily involve the calculation of $L^2$ error and therefore problems without an implemented analytical solution can be studied. They include problems with a barrier, or an infinite square well (Dirichlet boundary). In case of Dirichlet boundary, the study will be CN-only, due to limitation of the current SSF implementation [[7]](#ref-cn-doc)[[8]](#ref-ssf-doc). -->
- Further investigate the relationships observed in
  [Appendix C](#appendix-c-energy-and-norm-conservation)
  and determine their possible causes. This will not necessarily
  involve the calculation of $L^2$ error and therefore problems
  without an implemented analytical solution can be studied.
  They include problems with a barrier, or an infinite square well
  (Dirichlet boundary). In the case of Dirichlet boundaries, the
  study will be CN-only, due to limitations of the current SSF
  implementation [[7]](#ref-cn-doc)[[8]](#ref-ssf-doc).
- The Harmonic oscilator eigenstate problems were the best one at illustrating the second-order spatial convergence of CN and the second-order temporal convergence of SSF. I observed that CN stayed on the second-order slope for more data points in the second excited state than in the ground state. Further tests with different energy levels might reveal a relation in this problem.

Overall, the data shows that small norm drift alone does not guarantee an accurate wavefunction. CN preserves initial norm and energy well, but is affected by an accumulating phase error. CN displays a temporal error floor in harmonic oscillator problem, and is suspected to have a possible temporal and spatial error floor in the Gaussian harmonic problem. CN displays a region of diminishing return at smaller $\Delta t$ for harmonic oscillator problem, and is suspected to display it at both smaller $\Delta t$ and larger $N$ in the Gaussian harmonic problem. Improvements will have to be made before concluding that it does approach a temporal or spatial error floor. SSF's error was unaffected by change in grid size in all problems except plane wave. SSF also dominates CN regarding maximum $L^2$ error and run time in most configurations.

## 5. Conclusion

I tested two solvers using Split-step Fourier method and Crank-Nicolson methods on four periodic problems using varying grid sizes from $N = 500$ to $N = 32000$ and time step size from $\Delta t = 8\times10^{-17}\,\mathrm{s}$ to $\Delta t = 2\times10^{-19}\,\mathrm{s}$. Each problem uses the same spatial domain across both runs, and the same final time $T_{final} = 9.6\times10^{-14}\,\mathrm{s}$. The runs (tests) have identical settings. Each run contained 70 combinations for each problem, totalling 280 configurations and together they make 560 results. I recorded and compared the maximum norm drift, energy drift, difference from reference solutions ($L^2$ error) and that difference after removing global phase shift (phase-aligned $L^2$ error) in each result.

So far, the answer to the question of the best solver remains specific to the problem, configuration, and the error quantity involved. SSF is generally faster and more accurate in the tested benchmarks. Both are great at preserving norm and energy, with CN slightly better at them in problems with harmonic potential.

Further observations at larger $N$ and smaller $\Delta t$ and in more problems are needed to conclude the behavior of CN and SSF in different problems and potential types. Furthermore, many improvements are in order to improve the substance of the comparison between these two solvers in this project.

## 6. References

<a name="ref-khan"></a>
[1] Khan, A., Ahsan, M., Bonyah, E., Jan, R., Nisar, M., Abdel-Aty, A.-H., and Yahia, I. S. (2022). [Numerical Solution of Schrödinger Equation by Crank–Nicolson Method](https://doi.org/10.1155/2022/6991067). *Mathematical Problems in Engineering*, 2022, Article 6991067.

<a name="ref-chong"></a>
[2] Chong, Y. D. [11.3: The Split-Step Fourier Method](https://phys.libretexts.org/Bookshelves/Mathematical_Physics_and_Pedagogy/Computational_Physics_%28Chong%29/11%3A_Discrete_Fourier_Transforms/11.03%3A_The_Split-Step_Fourier_Method). In *Computational Physics*. Physics LibreTexts. Accessed December 11, 2026.

<a name="ref-gharibnejad"></a>
[3] Gharibnejad, H., Schneider, B. I., Leadingham, M., and Schmale, H. J. (2020). [A comparison of numerical approaches to the solution of the time-dependent Schrödinger equation in one dimension](https://doi.org/10.1016/j.cpc.2019.05.019). *Computer Physics Communications*, 252, Article 106808.

<a name="ref-farag"></a>
[4] Farag, N. G. A., Eltanboly, A. H., El-Azab, M. S., and Obayya, S. S. A. (2021). [On the Analytical and Numerical Solutions of the One-Dimensional Nonlinear Schrodinger Equation](https://doi.org/10.1155/2021/3094011). *Mathematical Problems in Engineering*, 2021, Article 3094011.

<a name="ref-suarez"></a>
[5] Suárez, P. U. (2013). [An introduction to the Split Step Fourier Method using MATLAB](https://www.researchgate.net/publication/281441538_An_introduction_to_the_Split_Step_Fourier_Method_using_MATLAB). Tutorial manuscript dated January 18, 2013; uploaded to ResearchGate in September 2015. DOI: 10.13140/RG.2.1.1394.0965.

<a name="ref-project"></a>
[6] KachantaCemenov. [Schrodinger1DSim](https://github.com/KachantaCemenov/Schrodinger1DSim). Computer software and project source code. GitHub.

<a name="ref-cn-doc"></a>
[7] KachantaCemenov. [Crank–Nicolson method](../../solvers/Crank-Nicolson.md). Schrodinger1DSim project documentation.

<a name="ref-ssf-doc"></a>
[8] KachantaCemenov. [Split-Step Fourier method](../../solvers/Split-Step-Fourier.md). Schrodinger1DSim project documentation.

<a name="ref-benchmarking"></a>
[9] KachantaCemenov. [Benchmarking](../../benchmarking.md). Schrodinger1DSim project documentation.




## Appendix A. Computer and software environment

Computer specifications and installed software versions at the time of excuting the two runs are provided in
[Computer and software environment](ComputerEnvironment_Appendix.md).

The information was collected on December 11, 2026.

## Appendix B. Benchmark data

The two benchmark datasets used in this report are available
as a compressed ZIP archive on Google Drive.

Uploaded to Google Drive on December 11, 2026. [Schrodinger1DSim benchmark results:
2nd and 3rd Big runs](https://drive.google.com/file/d/1l3KgBwbVhcDytvrH3yAgUoP51M9fc4kK/view?usp=sharing). 

| Dataset | Problems | Completed configurations |
|---|---:|---:|
| 2nd Big run | 4 | 280 |
| 3rd Big run | 4 | 280 |

Each run folder contains its configuration manifest (`run.json`).
The calculated results (`comparison_data.csv`) and the recorded
solver runtimes (`runtime_data.txt`) are in each configuration folder.

After extracting the archive, each run folder can be opened
using the Read Benchmark tab in program Schrodinger1DSim [[6]](#ref-project).

## Appendix C. Energy and norm conservation

Further investigation into the relationship between maximum norm drift,
maximum energy drift, time-step size $\Delta t$, and number of grid
points $N$ is provided in the document
[Energy and norm conservation](EnergyAndNormConservation_Appendix.md).

The investigation uses the same benchmark datasets provided in
[Appendix B](#appendix-b-benchmark-data).
# Documentation

This folder contains more details about the math and implementation behind the solvers in Schrodinger1DSim. The README gives a general overview of the program, while these pages explain how each solver works.

This page will be updated as more documents are written.

## Reports
- [First report on Solvers' performance](reports/SolverReport_1/SolverPerformanceReport_1.md) is the first report on performance of SSF and CN. Data compiled on December 11, 2026.

## The solvers

- [Crank–Nicolson method](solvers/Crank-Nicolson.md) discusses the Crank-Nicolson propagation method.
- [Split-Step Fourier method](solvers/Split-Step-Fourier.md) discusses the Slit-Step Fourier propagation method.

## Benchmarking

- [Benchmarking](benchmarking.md) discusses valuees used in benchmark comparison.

Both pages connect the mathematical steps to the implementation in the `Solvers` folder. They also describe the limitations and accuracy of each method.

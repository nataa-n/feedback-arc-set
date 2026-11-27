# Feedback Arc Set

This is a solution to the SAT project for Propositional and Predicate Logic (NAIL062). The provided Python code encodes, solves, and decodes the feedback arc set problem via reduction to SAT (i.e. propositional logic formula).

The SAT solver used is [Glucose](https://www.labri.fr/perso/lsimon/research/glucose/), more specifically [Glucose 4.2.1](https://github.com/audemard/glucose/releases/tag/4.2.1). The source code is compiled using

```
cmake .
make
```

With CMake 4.0 or newer, use `cmake -DCMAKE_POLICY_VERSION_MINIMUM=3.5 .` instead of `cmake .`.

This repository contains the compiled UNIX binary `glucose-syrup`. The solver, as well as the Python scripts, are assumed to work on UNIX-based systems.

Note that the feedback arc set is an optimization problem (i.e. delete as few edges as possible), however, SAT is a decision problem, therefore, we transfer it into a decision problem for a specific number of edges (i.e. can the graph be made acyclic by deleting at most $k$ edges?). To find the minimum number of edges, one has to solve a sequence of decision problems with different values of $k$.

# Documentation

## Problem description

We are given a directed graph $G = (V, E)$ and a number $k$. A *feedback arc set* is a set of edges $F \subseteq E$ such that after removing $F$ from the graph, the remaining graph $(V, E \setminus F)$ has no directed cycle. The question is: is there a feedback arc set $F$ with $|F| \le k$? More information about the problem may be found [online](https://en.wikipedia.org/wiki/Feedback_arc_set).

A directed graph has no cycle if and only if its vertices can be ordered in a line so that every edge goes from an earlier vertex to a later one (a topological order.) We use this fact in the encoding.

An example of a valid input format is:

```
1
3
0 1
1 2
2 0
```

where the first line is $k$, the maximum number of edges that may be deleted. The second line is the number of vertices $n$; the vertices are numbered $0, \dots, n-1$. Each of the remaining lines is one directed edge `u v`, meaning an edge from $u$ to $v$. The example above is a cycle of length 3, so deleting any one edge makes it acyclic.

## Encoding

The problem is encoded using three sets of variables. Let the edges be numbered $e = 0, \dots, m-1$ in the order of the input file.

- Variables $Deleted(e)$ represent that edge $e$ is deleted.
- Variables $Order(u,v)$ represent that vertex $u$ comes before vertex $v$ in the order of vertices.
- Variables $s(i,j)$ represent that at least $j$ of the edges $0, \dots, i$ are deleted (for $j = 1, \dots, k$). These are helper variables for counting the deleted edges (the sequential counter by Sinz).

To represent the decision problem if the graph can be made acyclic by deleting at most $k$ edges, we use the following constraints:

- Every edge is deleted or points forward in the order

    $Deleted(e) \vee Order(u,v)$ for each edge $e = (u,v)$

    A loop $u \to u$ is a cycle by itself, so for a loop we use the clause $Deleted(e)$.

- Two vertices can not be before each other at the same time

    $\neg Order(u,v) \vee \neg Order(v,u)$ for each $u < v$

- The order is transitive, i.e. if $u$ is before $v$ and $v$ is before $w$, then $u$ is before $w$

    $\neg Order(u,v) \vee \neg Order(v,w) \vee Order(u,w)$ for each distinct $u$, $v$, $w$

- At most $k$ edges are deleted (sequential counter)

    $\neg Deleted(i) \vee s(i,1)$ for each $i$

    $\neg s(i-1,j) \vee s(i,j)$ for each $i > 0$ and $j$

    $\neg Deleted(i) \vee \neg s(i-1,j-1) \vee s(i,j)$ for each $i > 0$ and $j > 1$

    $\neg Deleted(i) \vee \neg s(i-1,k)$ for each $i > 0$

    If $k = 0$, we do not need the counter and use the clause $\neg Deleted(e)$ for each $e$ instead.

If the formula is satisfiable, the deleted edges are the edges $e$ with $Deleted(e)$ true. The remaining edges all point forward in the order, so the remaining graph has no cycle.

The formula has $m + n^2 + m \cdot k$ variables (some of the $Order(u,u)$ variables are never used, which keeps the numbering simple) and about $n^3 + 2mk$ clauses.

Possible alternatives:

- Use the variables $Order(u,v)$ only for $u < v$ and read $Order(v,u)$ as $\neg Order(u,v)$. This halves the number of order variables and the clauses "not before each other" are not needed.
- Encode "at most $k$" naively: for every set of $k+1$ edges, at least one of them is not deleted. This needs $\binom{m}{k+1}$ clauses, which is far too many for larger graphs.
- Forbid every cycle directly (for each cycle, at least one of its edges is deleted.) A graph can have exponentially many cycles, so this is not practical.

## User documentation

Basic usage:
```
feedback_arc_set.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}]
```

Command-line options:

* `-h`, `--help` : Show a help message and exit.
* `-i INPUT`, `--input INPUT` : The instance file. Default: "input.in".
* `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula). Default: "formula.cnf".
* `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used. Default: "glucose-syrup".
* `-v {0,1}`, `--verb {0,1}` : Verbosity of the SAT solver used.

The script prints the whole output of the SAT solver and then the result. If the graph can be made acyclic by deleting at most $k$ edges, it prints the deleted edges and an order of the vertices in which all remaining edges go from left to right. Otherwise, it prints a message that there is no solution.

Random instances can be created with `generate_instance.py`:
```
generate_instance.py -n VERTICES -m EDGES -k K [-s SEED]
```
It prints a random directed graph with the given number of vertices and edges (without loops and repeated edges) in the input format above. The same seed always gives the same graph. Example: `python3 generate_instance.py -n 35 -m 140 -k 28 > instances/input-random-hard.in`.
## Example instances

* `input-triangle.in`: A cycle of length 3 with $k = 1$, solvable by deleting one edge.
* `input-triangle-unsat.in`: The same cycle with $k = 0$, unsolvable.
* `input-two-cycles.in`: Two cycles of length 2 ($0 \leftrightarrow 1$ and $1 \leftrightarrow 2$) with $k = 2$, solvable by deleting one edge from each cycle.
* `input-two-cycles-unsat.in`: The same graph with $k = 1$, unsolvable.
* `input-random-hard.in`: A random graph with 35 vertices and 140 edges with $k = 28$, created with `python3 generate_instance.py -n 35 -m 140 -k 28`. It is solvable and takes approximately 15 to 90 seconds on my machine (the time differs between runs because `glucose-syrup` uses several threads).

## Experiments

Experiments were run on Intel Core i7-1065G7 CPU (1.3 GHz) and 16 GB RAM on Fedora Linux 44. Time was measured with the script `run_experiments.py`.

We focus on the graph from `input-random-hard.in` (35 vertices, 140 edges) and modulate $k$. Each value was measured only once and the solver uses several threads, so consider this only a toy experiment.

| *max deleted edges k* | *time (s)* | *solvable?* |
|---------------------:|:-----------|:-----------:|
  4 | 0.32  | N
  8 | 0.32  | N
 12 | 0.39  | N
 16 | 0.64  | N
 20 | 1.76  | N
 22 | 3.61  | N
 24 | 10.58 | N
 26 | 38.14 | N
 27 | 80.02 | N
 28 | 60.48 | Y
 30 | 1.27  | Y
 32 | 0.6   | Y
 36 | 0.42  | Y

![A plot of the results](plot.jpg)

The minimum feedback arc set of this graph has exactly 28 edges ($k = 27$ is unsolvable, $k = 28$ is solvable.) The instances far from this value are solved quickly. The closer $k$ is to the minimum, the longer the solver takes, and the hardest instance is $k = 27$, where the solver has to show that no solution exists.

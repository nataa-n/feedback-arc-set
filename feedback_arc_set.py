import subprocess
from argparse import ArgumentParser

def load_instance(input_file_name):
    # read the input instance
    #the instance is the number of edges k that may be removed, the number of vertices, and the edges of the directed graph
    # vertices are numbered from 0
    global K, NR_VERTICES, NR_EDGES
    edges = []
    with open(input_file_name, "r") as file:
        K = int(next(file)) #first line is k
        NR_VERTICES = int(next(file)) # second line is the number of vertices
        for line in file:
            line = line.split()
            if line:
                u, v = [int(i) for i in line]
                edges.append((u, v)) #directed edge u->v

    NR_EDGES = len(edges)
    return edges

def encode(instance):
    # given the instance, create a cnf formula, i.e. a list of lists of integers
    # also return the total number of variables used
    ...

def edge_to_deletedID(e):
    return e + 1

def order_to_ID(u, v):
    return NR_EDGES + u*NR_VERTICES + v + 1 # order variables are indexed after deleted variables

def counter_to_ID(i, j):
    return NR_EDGES + NR_VERTICES*NR_VERTICES + i*K + j # counter variables are indexed after order variables, j goes from 1 to K


def call_solver(cnf, nr_vars, output_name, solver_name, verbosity):
    # print CNF into formula.cnf in DIMACS format

    # call the solver and return the output
    ...

def print_result(result):
    # check the returned result

    # parse the model from the output of the solver
    # the model starts with 'v'

    # decode the meaning of the assignment
    ...

if __name__ == "__main__":

    parser = ArgumentParser()

    parser.add_argument(
        "-i",
        "--input",
        default="input.in",
        type=str,
        help=(
            "The instance file."
        ),
    )
    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help=(
            "Output file for the DIMACS format (i.e. the CNF formula)."
        ),
    )
    parser.add_argument(
        "-s",
        "--solver",
        default="glucose-syrup",
        type=str,
        help=(
            "The SAT solver to be used."
        ),
    )
    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0,2),
        help=(
            "Verbosity of the SAT solver used."
        ),
    )
    args = parser.parse_args()

    # get the input instance
    instance = load_instance(args.input)

    # encode the problem to create CNF formula
    cnf, nr_vars = encode(instance)

    # call the SAT solver and get the result
    result = call_solver(cnf, nr_vars, args.output, args.solver, args.verb)

    # interpret the result and print it in a human-readable format
    print_result(result)

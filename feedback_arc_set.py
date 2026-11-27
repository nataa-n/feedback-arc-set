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

    # variables Deleted(e) encode that edge e is removed from the graph
    # variables Order(u,v) encode that vertex u comes before vertex v in the order of vertices
    # variables s(i,j) encode that at least j of the edges 0..i are deleted (sequential counter)
    # each variable is represented by an integer, variables are numbered from 1
    # since we know min and max values for e, u, v, i, j, it is easy to calculate the corresponding variable number

    cnf = []
    edges = instance
    nr_vars = NR_EDGES + NR_VERTICES*NR_VERTICES + NR_EDGES*K # deleted vars + order vars + counter vars

    # every edge is deleted or points forward in the order
    # a loop u->u is a cycle by itself, so it has to be deleted
    for e in range(NR_EDGES):
        u, v = edges[e]
        if u == v:
            cnf.append([edge_to_deletedID(e), 0])
        else:
            cnf.append([edge_to_deletedID(e), order_to_ID(u, v), 0])

    #two vertices can not be before each other at the same time
    for u in range(NR_VERTICES):
        for v in range(u+1, NR_VERTICES):
            cnf.append([-order_to_ID(u, v), -order_to_ID(v, u), 0])

    # the order is transitive, i.e. if u is before v and v is before w, then u is before w
    for u in range(NR_VERTICES):
        for v in range(NR_VERTICES):
            for w in range(NR_VERTICES):
                if u != v and v != w and u != w:
                    cnf.append([-order_to_ID(u, v), -order_to_ID(v, w), order_to_ID(u, w), 0])

    # at most K edges are deleted
    if K == 0:
        #no edge can be deleted
        for e in range(NR_EDGES):
            cnf.append([-edge_to_deletedID(e), 0])
    else:
        # sequential counter
        for i in range(NR_EDGES):
            # if edge i is deleted, at least 1 of the edges 0..i is deleted
            cnf.append([-edge_to_deletedID(i), counter_to_ID(i, 1), 0])
            if i > 0:
                # the count never goes down
                for j in range(1, K+1):
                    cnf.append([-counter_to_ID(i-1, j), counter_to_ID(i, j), 0])
                # if edge i is deleted and at least j-1 of the edges 0..i-1 are deleted, at least j of the edges 0..i are deleted
                for j in range(2, K+1):
                    cnf.append([-edge_to_deletedID(i), -counter_to_ID(i-1, j-1), counter_to_ID(i, j), 0])
                #if K of the edges 0..i-1 are already deleted, edge i can not be deleted
                cnf.append([-edge_to_deletedID(i), -counter_to_ID(i-1, K), 0])

    return (cnf, nr_vars)

def edge_to_deletedID(e):
    return e + 1

def order_to_ID(u, v):
    return NR_EDGES + u*NR_VERTICES + v + 1 # order variables are indexed after deleted variables

def counter_to_ID(i, j):
    return NR_EDGES + NR_VERTICES*NR_VERTICES + i*K + j # counter variables are indexed after order variables, j goes from 1 to K


def call_solver(cnf, nr_vars, output_name, solver_name, verbosity):
    # print CNF into formula.cnf in DIMACS format
    with open(output_name, "w") as file:
        file.write("p cnf " + str(nr_vars) + " " + str(len(cnf)) + '\n')
        for clause in cnf:
            file.write(' '.join(str(lit) for lit in clause) + '\n')

    # call the solver and return the output
    return subprocess.run(['./' + solver_name, '-model', '-verb=' + str(verbosity) , output_name], stdout=subprocess.PIPE)

def print_result(result, edges):
    for line in result.stdout.decode('utf-8').split('\n'):
        print(line)                 # print the whole output of the SAT solver to stdout, so you can see the raw output for yourself

    # check the returned result
    if (result.returncode == 20):       # returncode for SAT is 10, for UNSAT is 20
        print()
        print("No solution: the graph can not be made acyclic by deleting at most " + str(K) + " edges.")
        return

    # parse the model from the output of the solver
    # the model starts with 'v'
    model = []
    for line in result.stdout.decode('utf-8').split('\n'):
        if line.startswith("v"):    # there might be more lines of the model, each starting with 'v'
            vars = line.split(" ")
            vars.remove("v")
            model.extend(int(v) for v in vars)
    model.remove(0) # 0 is the end of the model, just ignore it

    print()
    print("##################################################################")
    print("########[ Human readable result of the feedback arc set ]#########")
    print("##################################################################")
    print()

    # decode the meaning of the assignment
    # edge e is deleted if the variable Deleted(e) is true
    deleted = []
    for e in range(NR_EDGES):
        if model[edge_to_deletedID(e) - 1] > 0:
            deleted.append(edges[e])

    print("Deleting these " + str(len(deleted)) + " edges (at most " + str(K) + " allowed) makes the graph acyclic:")
    for u, v in deleted:
        print(str(u) + " -> " + str(v))

    # decode the order of the vertices
    print()
    print("Order of the vertices:")
    for position in range(NR_VERTICES):
        for v in range(NR_VERTICES):
            nr_before = 0
            for u in range(NR_VERTICES):
                if u != v and model[order_to_ID(u, v) -1] > 0:
                    nr_before += 1
            if nr_before == position:
                print(v, end=" ")
    print()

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
    print_result(result, instance)

import random
from argparse import ArgumentParser

def generate_instance(nr_vertices, nr_edges, k, seed):
    # create a random directed graph with the given number of vertices and edges
    # there are no loops u->u and no repeated edges
    # the instance is printed to stdout in the input format of feedback_arc_set.py
    random.seed(seed)
    all_edges = [(u, v) for u in range(nr_vertices) for v in range(nr_vertices) if u != v]
    edges = random.sample(all_edges, nr_edges)

    print(k)
    print(nr_vertices)
    for u, v in edges:
        print(u, v)

if __name__ == "__main__":

    parser = ArgumentParser()

    parser.add_argument(
        "-n",
        "--vertices",
        type=int,
        required=True,
        help=(
            "The number of vertices."
        ),
    )
    parser.add_argument(
        "-m",
        "--edges",
        type=int,
        required=True,
        help=(
            "The number of edges."
        ),
    )
    parser.add_argument(
        "-k",
        type=int,
        required=True,
        help=(
            "The maximum number of edges that may be deleted."
        ),
    )
    parser.add_argument(
        "-s",
        "--seed",
        default=1,
        type=int,
        help=(
            "The seed of the random generator, the same seed gives the same graph."
        ),
    )
    args = parser.parse_args()

    generate_instance(args.vertices, args.edges, args.k, args.seed)

import subprocess
import time
import matplotlib.pyplot as plt

# we solve the hard instance (35 vertices, 140 edges) with different values of k
#and measure how long it takes for each k
k_values = [4, 8, 12, 16, 20, 22, 24, 26, 27, 28, 30, 32, 36]
times = []

for k in k_values:
    # create the instance with this k
    file = open("experiment.in", "w")
    subprocess.run(["python3", "generate_instance.py", "-n", "35", "-m", "140", "-k", str(k)], stdout=file)
    file.close()

    # run our script and measure the time
    start = time.time()
    result = subprocess.run(["python3", "feedback_arc_set.py", "-i", "experiment.in", "-v", "0"], stdout=subprocess.PIPE)
    end = time.time()
    times.append(end - start)

    # print one row of the table
    if "s SATISFIABLE" in result.stdout.decode('utf-8'):
        print(k, "|", round(end - start, 2), "| Y")
    else:
        print(k, "|", round(end - start, 2), "| N")
# plot the results
plt.plot(k_values, times, marker="o")
plt.xlabel("k")
plt.ylabel("time (s)")
plt.savefig("plot.jpg")

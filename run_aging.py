from simulator import simulate_aging, compare_once, confidence_interval, theory_wait, generate_jobs, simulate_spt, simulate_fifo, compute_metrics, run_once
import random
import pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict

n, n_reps, p, mean_duration = 2000, 25, 0.9, 4
rows = []
limit = [0, 60, 100, 200, 400, float("inf")]
for lim in limit:
    for seed in range(n_reps):
        dt = {}
        job = generate_jobs(n, p / mean_duration, mean_duration, seed)
        simul_aging = simulate_aging(job, lim, 1)
        metrics = compute_metrics(simul_aging, 1)
        dt["limit"] = lim
        dt["seed"] = seed
        dt["avg_wait"] = metrics["avg_wait"]
        dt["max_wait"] = metrics["max_wait"]
        rows.append(dt)


df = pd.DataFrame(rows)
df.to_csv("aging_result.csv", index=False)

summary = df.groupby("limit")[["avg_wait", "max_wait"]].mean().round(2)
print(summary)

fig, ax = plt.subplots()
ax.plot(summary["max_wait"], summary["avg_wait"], marker="o")
for limit, row in summary.iterrows():
    ax.annotate(f"limit={limit}", (row["max_wait"], row["avg_wait"]))
ax.set_xlabel("Max wait (min)")
ax.set_ylabel("Average wait (min)")
ax.set_title("Aging rule trade-off (rho = 0.9)")
fig.savefig("tradeoff.png", dpi=150)
plt.show()


fig, ax = plt.subplots()
ax.plot(summary["max_wait"], summary["avg_wait"], marker="o")
for limit, row in summary.iterrows():
    ax.annotate(f"limit={limit}", (row["max_wait"], row["avg_wait"]))
ax.set_xlabel("Max wait (min)")
ax.set_ylabel("Average wait (min)")
ax.set_title("Aging rule trade-off (rho = 0.9)")
fig.savefig("tradeoff.png", dpi=150)

mean_duration = 4
p_lst = [0.3, 0.5, 0.8, 0.9]
n = 2000
n_reps = 25
rows_fifo = []
for p in p_lst:
    for seed in range(n_reps):
        dt = {}
        job = generate_jobs(n, p / mean_duration, mean_duration, seed)
        simul_fifo = simulate_fifo(job, 1)
        metrics = compute_metrics(simul_fifo, 1)
        dt["p"] = p
        dt["seed"] = seed
        dt["avg_wait"] = metrics["avg_wait"]
        rows_fifo.append(dt)


rows_spt = []
for p in p_lst:
    for seed in range(n_reps):
        dt = {}
        job = generate_jobs(n, p / mean_duration, mean_duration, seed)
        simul_spt = simulate_spt(job, 1)
        metrics = compute_metrics(simul_fifo, 1)
        dt["p"] = p
        dt["seed"] = seed
        dt["avg_wait"] = metrics["avg_wait"]
        rows_spt.append(dt)





from simulator import compare_once, confidence_interval, theory_wait, generate_jobs, simulate_fifo, compute_metrics, run_once


mean_duration = 4
p_lst = [0.3, 0.5, 0.8, 0.9]


"""for i in [10000, 200000]:
    for p in p_lst:
        arrival_rate = p / mean_duration
        job_1 = generate_jobs(i, arrival_rate, mean_duration, 42)
        theory_wt = theory_wait(arrival_rate, mean_duration)
        simul_fifo = simulate_fifo(job_1, n_machines = 1)
        metrics = compute_metrics(simul_fifo, n_machines = 1)
        simulation_wt = metrics["avg_wait"]
        util = metrics["utilization"]
        error = 100*(simulation_wt - theory_wt)/theory_wt
        print(f"{p} | {theory_wt:.2f} | {simulation_wt} | {error:.2f} | {util}")
"""        

"""count = 0
for n in range(100):
    avg_wait_lst = []
    for i in range(25):
        avg_wait_lst.append(run_once(n * 25 + i))
    low, high = confidence_interval(avg_wait_lst)
    if low <= 16 <= high:
        count += 1
    print([round(low, 2), round(high, 2)])

print(count)
"""

n = 2000
n_reps = 25
# Output columns: p | avg_fifo_avg | avg_spt_avg | confidence_interval(diff_lst) | avg_fifo_max | avg_spt_max
print("p | avg_fifo_avg | avg_spt_avg | confidence_interval(diff_lst) | avg_fifo_max | avg_spt_max")
for p in p_lst:
    diff_lst = []
    sum_fifo_avg = 0
    sum_fifo_max = 0
    sum_spt_avg = 0
    sum_spt_max = 0
    for seed in range(25):
        compare = compare_once(p, n, seed = seed)
        diff_lst.append(compare["fifo"]["avg_wait"] - compare["spt"]["avg_wait"])
        sum_fifo_avg += compare["fifo"]["avg_wait"]
        sum_fifo_max += compare["fifo"]["max_wait"]
        sum_spt_avg += compare["spt"]["avg_wait"]
        sum_spt_max += compare["spt"]["max_wait"]
    avg_fifo_avg = sum_fifo_avg / n_reps
    avg_fifo_max = sum_fifo_max / n_reps
    avg_spt_avg = sum_spt_avg / n_reps
    avg_spt_max = sum_spt_max / n_reps
    low, high = confidence_interval(diff_lst)
    print(f"{p} | {avg_fifo_avg:.2f} | {avg_spt_avg:.2f} | [{low:.2f}, {high:.2f}] | {avg_fifo_max:.2f} | {avg_spt_max:.2f}")

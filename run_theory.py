from simulator import simulate_aging, compare_once, confidence_interval, theory_wait, generate_jobs, simulate_spt, simulate_fifo, compute_metrics, run_once

mean_duration = 4
p_lst = [0.3, 0.5, 0.8, 0.9]


for i in [10000, 200000]:
    print("p | theory_wt | simulation_wt | error | util")
    for p in p_lst:
        arrival_rate = p / mean_duration
        job_1 = generate_jobs(i, arrival_rate, mean_duration, 42)
        theory_wt = theory_wait(arrival_rate, mean_duration)
        simul_spt = simulate_fifo(job_1, n_machines = 1)
        metrics = compute_metrics(simul_spt, n_machines = 1)
        simulation_wt = metrics["avg_wait"]
        util = metrics["utilization"]
        error = 100*(simulation_wt - theory_wt)/theory_wt
        print(f"{p} | {theory_wt:.2f} | {simulation_wt} | {error:.2f} | {util}")







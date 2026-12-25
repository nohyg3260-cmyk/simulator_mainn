import statistics
from simulator import compare_once, confidence_interval

n_jobs = 2000
n_reps = 25

print("rho | FIFO 평균 | SPT 평균 | 차이의 95% 신뢰구간 | FIFO 최대 | SPT 최대")
for rho in [0.3, 0.5, 0.8, 0.9]:
    results = [compare_once(rho, n_jobs, seed) for seed in range(n_reps)]
    fifo_avg = [r["fifo"]["avg_wait"] for r in results]
    spt_avg = [r["spt"]["avg_wait"] for r in results]
    fifo_max = [r["fifo"]["max_wait"] for r in results]
    spt_max = [r["spt"]["max_wait"] for r in results]

    diffs = [f - s for f, s in zip(fifo_avg, spt_avg)]
    low, high = confidence_interval(diffs)

    print(f"{rho} | {statistics.mean(fifo_avg):.2f} | {statistics.mean(spt_avg):.2f} | "
          f"[{low:.2f}, {high:.2f}] | {statistics.mean(fifo_max):.2f} | {statistics.mean(spt_max):.2f}")
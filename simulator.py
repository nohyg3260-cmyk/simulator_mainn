from collections import deque
from models import Job, Machine
import random, statistics

def load_jobs(path):
    jobs = []
    try:
        with open(path, "r", encoding = "utf-8") as f:
            next(f)  # Skip the header line
            for line in f:
                try:
                    job_id, arrival, duration = [field.strip() for field in line.strip().split(",")]
                    arrival = int(arrival)
                    duration = int(duration)
                except ValueError:
                    continue  # Handle invalid duration values
                if duration > 0:
                    jobs.append(Job(job_id, arrival, duration))
    except FileNotFoundError:
        return []  # Return an empty list if the file is not found
    return jobs


def simulate_fifo(jobs, n_machines = 1):
    machines = [Machine("M"+str(i+1)) for i in range(n_machines)]
    lst = []
    if not machines:
        return jobs  # Return the original jobs if there are no machines
    jobs = sorted(jobs, key=lambda job: job.arrival)
    for job in jobs:
        available = [machine for machine in machines if machine.free_at <= job.arrival]
        machine = available[0] if available else min(machines, key=lambda m: m.free_at)
        job.start = max(machine.free_at, job.arrival)
        job.end = job.start + job.duration
        job.wait = job.start - job.arrival
        machine.free_at = job.end
        job.machine = machine.machine_id
    return jobs 


def simulate_spt(jobs, n_machines = 1):
    machines = [Machine("M"+str(i+1)) for i in range(n_machines)]
    if not machines:
        return jobs  # Return the original jobs if there are no machines
    lst = []
    wait_lst = []
    jobs_que = deque(sorted(jobs, key=lambda job: (job.arrival, job.duration)))
    while wait_lst or jobs_que:
        t = min([machine.free_at for machine in machines])
        while jobs_que and jobs_que[0].arrival <= t:
            wait_lst.append(jobs_que.popleft())
        if not wait_lst:
            t = jobs_que[0].arrival
            while jobs_que and jobs_que[0].arrival <= t:
                wait_lst.append(jobs_que.popleft())
        if wait_lst:
            available = [machine for machine in machines if machine.free_at <= t]
            machine = available[0]
            job = min(wait_lst, key=lambda job: (job.duration, job.arrival))
            wait_lst.remove(job)
            job.start = t
            job.end = job.start + job.duration
            job.wait = job.start - job.arrival
            job.machine = machine.machine_id
            machine.free_at = job.end
            lst.append(job)
    return lst


def compute_metrics(jobs, n_machines):
    metrics = {}
    metrics["avg_wait"] = round(sum(job.wait for job in jobs) / len(jobs) if jobs else 0, 2)
    metrics["max_wait"] = round(max(job.wait for job in jobs) if jobs else 0, 2)
    metrics["utilization"] = round(sum(job.duration for job in jobs) / (n_machines * max(job.end for job in jobs)) if jobs else 0, 2)
    return metrics


def save_report(rows, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("rule,machines,avg_wait,max_wait,utilization\n")
        for row in rows:
            f.write(f"{row['rule']},{row['machines']},{row['avg_wait']},{row['max_wait']},{row['utilization']}\n")


def save_detail(rows, path):
    with open(path, "w", encoding = "utf-8") as f:
        f.write("job_id,machine,start,end,wait\n")
        for row in rows:
            f.write(f"{row.job_id}, {row.machine},{row.start},{row.end},{row.wait}\n")


def generate_jobs(n, arrival_rate, mean_duration, seed):
    random.seed(seed)
    lst = []
    t= 0
    for i in range(1, n+1):
        t += random.expovariate(arrival_rate)
        duration = random.expovariate(1/mean_duration)
        lst.append(Job(f"J{i}", t, duration))
    return lst


def theory_wait(arrival_rate, mean_duration):
    p = arrival_rate * mean_duration
    if p >= 1:
        raise ValueError("정확하지 않은 이용률입니다")
    return mean_duration*p/(1-p)


def run_once(seed, rho = 0.8, n = 2000, mean_duration = 4):
    jobs = generate_jobs(n, rho / mean_duration, mean_duration, seed)
    simul_fifo = simulate_fifo(jobs, 1)
    metrics = compute_metrics(simul_fifo, 1)
    return metrics["avg_wait"]


def confidence_interval(values):
    mean = statistics.mean(values)
    stdev = statistics.stdev(values)
    return [mean - 2 * stdev / (len(values) ** 0.5), mean + 2 * stdev / (len(values) ** 0.5)]


def compare_once(rho, n, seed, mean_duration = 4):
    arrival_rate = rho / mean_duration
    jobs_fifo = generate_jobs(n, arrival_rate, mean_duration, seed)
    simul_fifo = simulate_fifo(jobs_fifo, 1)
    jobs_spt = generate_jobs(n, arrival_rate, mean_duration, seed)
    simul_spt = simulate_spt(jobs_spt, 1)
    metrics_fifo = compute_metrics(simul_fifo, 1)
    metrics_spt = compute_metrics(simul_spt, 1)
    return {"fifo": metrics_fifo, "spt": metrics_spt}


def simulate_aging(jobs, limit, n_machines = 1):
    machines = [Machine("M"+str(i+1)) for i in range(n_machines)]
    if not machines:
        return jobs  # Return the original jobs if there are no machines
    lst = []
    wait_lst = []
    jobs_que = deque(sorted(jobs, key=lambda job: (job.arrival, job.duration)))
    while wait_lst or jobs_que:
        t = min([machine.free_at for machine in machines])
        while jobs_que and jobs_que[0].arrival <= t:
            wait_lst.append(jobs_que.popleft())
        if not wait_lst:
            t = jobs_que[0].arrival
            while jobs_que and jobs_que[0].arrival <= t:
                wait_lst.append(jobs_que.popleft()) 
        limit_wait_lst = [j for j in wait_lst if t - j.arrival >= limit]
        available = [machine for machine in machines if machine.free_at <= t]
        machine = available[0]
        if limit_wait_lst:
            job = min(wait_lst, key=lambda job: (job.arrival, job.duration))     
        else:
            job = min(wait_lst, key=lambda job: (job.duration, job.arrival))
        wait_lst.remove(job)
        job.start = t
        job.end = job.start + job.duration
        job.wait = job.start - job.arrival
        job.machine = machine.machine_id
        machine.free_at = job.end
        lst.append(job)
    return lst
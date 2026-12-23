from models import Job, Machine
from simulator import simulate_aging, compare_once, confidence_interval, run_once, compute_metrics, load_jobs, save_report, simulate_fifo, simulate_spt, generate_jobs, theory_wait
from collections import defaultdict, Counter


def sample_jobs():
    return [
        Job("J1", 0, 4),
        Job("J2", 1, 3),
        Job("J4", 3, 1),
        Job("J5", 5, 2),
    ]


def test_load_jobs():
    path = "test.csv"

    with open(path, "w", encoding="utf-8") as file:
            file.write(
                "job_id,arrival,duration\n"
                "J1,-1,1\n"
                "J2,0,0\n"
                "J3,1,-1\n"
                "J4,2,x\n"
                "J5,3,2,extra\n"
            )
    jobs = load_jobs(path)
    assert [(job.job_id, job.arrival, job.duration) for job in jobs] == [
            ("J1", -1, 1)
        ]
    with open(path, "w", encoding="utf-8") as file:
            file.write("job_id,arrival,duration\n")
    assert load_jobs(path) == []
    assert load_jobs("missing_jobs.csv") == []




def test_fifo():
    assert simulate_fifo([]) == []
    fifo_1 = simulate_fifo(sample_jobs(), 1)
    assert [(job.start, job.end, job.wait) for job in fifo_1] == [(0, 4, 0), (4, 7, 3), (7, 8, 4), (8, 10, 3)]
    fifo_2 = simulate_fifo(sample_jobs(), 2)
    assert [(job.start, job.end, job.wait) for job in fifo_2] == [(0, 4, 0), (1, 4, 0), (4, 5, 1), (5, 7, 0)]
    idle_gap = simulate_fifo([Job("J1", 0, 2), Job("J2", 5, 1)], 1)
    assert [(job.start, job.end, job.wait) for job in idle_gap] == [(0, 2, 0), (5, 6, 0)]


def test_spt():
    assert simulate_spt([]) == []
    jobs = simulate_spt(sample_jobs(), 1)
    assert [(job.job_id, job.machine, job.start, job.end, job.wait) for job in jobs] == [
        ("J1", "M1", 0, 4, 0), ("J4", "M1", 4, 5, 1),
        ("J5", "M1", 5, 7, 0), ("J2", "M1", 7, 10, 6)
    ]
    jobs = simulate_spt(sample_jobs(), 2)
    assert [(job.job_id, job.machine, job.start, job.end, job.wait) for job in jobs] == [
        ("J1", "M1", 0, 4, 0), ("J2", "M2", 1, 4, 0),
        ("J4", "M1", 4, 5, 1), ("J5", "M1", 5, 7, 0)
    ]
    jobs = [Job("J1", 1, 2), Job("J2", 1, 2), Job("J3", 4, 2), Job("J4", 6, 2)]
    assert [(j.job_id, j.machine, j.start, j.end, j.wait) for j in simulate_fifo(jobs)] == [(j.job_id, j.machine, j.start, j.end, j.wait) for j in simulate_spt(jobs)]


def test_metrics():
    assert compute_metrics([], 1) == {"avg_wait": 0.0, "max_wait": 0.0, "utilization": 0.0}
    fifo_1 = simulate_fifo(sample_jobs(), 1)
    assert compute_metrics(fifo_1, 1) == {
        "avg_wait": 2.5, "max_wait": 4, "utilization": 1.0
    }
    fifo_2 = simulate_fifo(sample_jobs(), 2)
    assert compute_metrics(fifo_2, 2) == {
        "avg_wait": 0.25, "max_wait": 1, "utilization": 0.71
    }
    spt_1 = simulate_spt(sample_jobs(), 1)
    assert compute_metrics(spt_1, 1) == {
        "avg_wait": 1.75, "max_wait": 6, "utilization": 1.0
    }
    spt_2 = simulate_spt(sample_jobs(), 2)
    assert compute_metrics(spt_2, 2) == {
        "avg_wait": 0.25, "max_wait": 1, "utilization": 0.71
    }


def test_save_report():
    path = "test_output.csv"
    header = "rule,machines,avg_wait,max_wait,utilization\n"
    save_report([], path)
    with open(path, encoding="utf-8") as file:
        assert file.readlines() == [header]
    rows = [{"rule": "FIFO", "machines": 1, "avg_wait": 0, "max_wait": 0, "utilization": 1}]
    save_report(rows, path)
    with open(path, encoding="utf-8") as file:
        assert file.readlines()[-1] == "FIFO,1,0,0,1\n"
    save_report([], path)
    with open(path, encoding="utf-8") as file:
        assert file.readlines() == [header]


def test_generate_jobs():
    jobs = generate_jobs(10000, 0.2, 4, seed = 42)
    avg_duration = sum(j.duration for j in jobs) / len(jobs)
    assert abs(avg_duration - 4) < 0.2
    s = 0
    for a, b in zip(jobs, jobs[1:]):
        s += b.arrival - a.arrival
    avg_arrival_interval = s / (len(jobs) - 1)
    assert abs(avg_arrival_interval - 5) < 0.2
    jobs_new = generate_jobs(10000, 0.2, 4, seed = 42)
    assert [j.duration for j in jobs] == [i.duration for i in jobs_new]
    assert [j.arrival for j in jobs] == [i.arrival for i in jobs_new]
    assert [j.arrival for j in jobs] == sorted([j.arrival for j in jobs])
    jobs_other = generate_jobs(10000, 0.2, 4, seed=7)
    assert [j.duration for j in jobs] != [j.duration for j in jobs_other]
    assert [j.arrival for j in jobs] != [j.arrival for j in jobs_other]
    #section = defaultdict(list)
    #cnt = Counter([int(j.arrival // 60) for j in jobs])
    #cnt_other = Counter([j for j in cnt.values()])
    #print(cnt_other)

def test_thoery_wait():
    assert abs(theory_wait(0.2, 4) - 16) <0.1
    try:
        theory_wait(0.25, 4)
        assert False, "에러가 나야 하는데 안 났음"
    except ValueError:
        pass


def test_theory_wait_matches_simulation():
    mean_duration = 4
    utilization = 0.5
    arrival_rate = utilization / mean_duration
    jobs = generate_jobs(200000, arrival_rate, mean_duration, seed=42)
    simulated_jobs = simulate_fifo(jobs, n_machines=1)
    simulation_wt = compute_metrics(simulated_jobs, n_machines=1)["avg_wait"]
    theory_wt = theory_wait(arrival_rate, mean_duration)
    assert abs(theory_wt - simulation_wt) < 0.2


def test_confidence_interval():
    assert confidence_interval([5,5,5]) == [5,5]
    low, high = confidence_interval([1, 2, 3])
    assert abs((low + high) / 2 - 2) < 0.001
    assert abs(low - 0.845) < 0.001


def test_compare_once():
    compare_a = compare_once(0.2, 1, 42, 4)
    assert compare_a["fifo"]["avg_wait"] == compare_a["spt"]["avg_wait"]


def schedule(jobs):
    return [(j.job_id, j.machine, j.start) for j in jobs]

def test_simulate_aging():
    job = generate_jobs(500, 0.2, 4, 40)
    simul_fifo = simulate_fifo(job, 1)
    simul_spt = simulate_spt(job, 1)
    simulate_aging_zero = simulate_aging(job, 0, 1)
    simulate_aging_inf = simulate_aging(job, float("inf"), 1)
    assert simul_fifo == simulate_aging_zero
    assert simul_spt == simulate_aging_inf
    assert len([j.job_id for j in simulate_aging_inf]) == 500

if __name__ == "__main__":
    test_load_jobs()
    test_fifo()
    test_spt()
    test_metrics()
    test_save_report()
    test_generate_jobs()
    test_thoery_wait()
    test_theory_wait_matches_simulation()
    test_confidence_interval()
    test_compare_once()
    test_simulate_aging()
    print("All tests passed.")

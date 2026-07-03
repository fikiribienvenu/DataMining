"""
run_pipeline.py
===============
Master script — runs all 6 phases of the FA2 Preprocessing Pipeline in order.

Usage:
    python run_pipeline.py
    python run_pipeline.py --phase 3        # single phase
    python run_pipeline.py --phase 1 2 3    # multiple phases
"""

import subprocess, sys, os, time, argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NB_DIR   = os.path.join(BASE_DIR, "notebooks")

PHASES = {
    0: ("Generate Raw Data",    os.path.join(BASE_DIR, "raw_data", "generate_raw_data.py")),
    1: ("Load & Profile",       os.path.join(NB_DIR, "01_load_and_profile.py")),
    2: ("Cleaning Pipeline",    os.path.join(NB_DIR, "02_cleaning_pipeline.py")),
    3: ("Transformation",       os.path.join(NB_DIR, "03_transformation.py")),
    4: ("Integration",          os.path.join(NB_DIR, "04_integration.py")),
    5: ("Reduction",            os.path.join(NB_DIR, "05_reduction.py")),
    6: ("Feature Engineering",  os.path.join(NB_DIR, "06_feature_engineering.py")),
}

def run(phase_num: int) -> bool:
    label, script = PHASES[phase_num]
    print(f"\n{'='*65}")
    print(f"  PHASE {phase_num}: {label.upper()}")
    print(f"{'='*65}")
    t0 = time.time()
    result = subprocess.run([sys.executable, script], text=True)
    elapsed = time.time() - t0
    status = "✅ OK" if result.returncode == 0 else "❌ FAILED"
    print(f"\n  {status}  ({elapsed:.1f}s)")
    return result.returncode == 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", nargs="*", type=int, default=None)
    args = parser.parse_args()

    phases = sorted(args.phase) if args.phase else list(PHASES.keys())
    results = {}
    t_start = time.time()

    for p in phases:
        ok = run(p)
        results[p] = ok
        if not ok and p <= 1:
            print("Critical phase failed. Stopping."); break

    print(f"\n{'='*65}")
    print("  PIPELINE SUMMARY")
    print(f"{'='*65}")
    for p, ok in results.items():
        label = PHASES[p][0]
        print(f"  Phase {p} — {label:<30} {'✅ OK' if ok else '❌ FAILED'}")
    print(f"\n  Total time: {time.time()-t_start:.1f}s")

    outputs = [
        "gold_integrated.csv", "gold_features.csv",
        "chart1_missing_values.png", "chart2_mark_distribution.png",
        "chart3_at_risk_by_campus.png",
    ]
    out_dir = os.path.join(BASE_DIR, "outputs")
    if all(results.values()):
        print("\n🎉 Pipeline complete! Key outputs:")
        for f in outputs:
            fp = os.path.join(out_dir, f)
            if os.path.exists(fp):
                size = os.path.getsize(fp) // 1024
                print(f"   {f:<40} {size} KB")
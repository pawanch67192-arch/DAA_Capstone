"""Mini-Courier Planner - run the full pipeline on one dataset.

Usage:  python main.py data/small.json --show-dp
        python main.py data/medium.json
"""
import argparse

from planner import load_dataset, plan_deliveries
from sorting import sort_parcels
from knapsack import parcel_value


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("dataset", help="path to dataset JSON, e.g. data/small.json")
    ap.add_argument("--show-dp", action="store_true",
                    help="print the knapsack DP table of trip 1 (small data only)")
    ap.add_argument("--max-trips", type=int, default=5,
                    help="how many trips to print in detail (default 5)")
    args = ap.parse_args()

    data, graph = load_dataset(args.dataset)
    parcels = data["parcels"]
    print("=" * 70)
    print(f"MINI-COURIER PLANNER   dataset: {data['name']}")
    print(f"delivery points: {graph.n - 1}   parcels: {len(parcels)}   "
          f"van capacity: {data['capacity']} kg   depot: node {data['depot']}")
    print("=" * 70)

    # ---- Phase 2a: sorted parcel list
    print("\n[1] Parcels sorted by urgency (earliest deadline, then priority)")
    print(f"{'rank':<5}{'id':<8}{'dest':<6}{'kg':<4}{'prio':<5}{'deadline':<9}{'value'}")
    for r, p in enumerate(sort_parcels(parcels)[:15], 1):
        print(f"{r:<5}{p['id']:<8}{p['dest']:<6}{p['weight']:<4}{p['priority']:<5}"
              f"{p['deadline_hr']:<9}{parcel_value(p)}")
    if len(parcels) > 15:
        print(f"... ({len(parcels) - 15} more)")

    trips, too_heavy, timings = plan_deliveries(data, graph, args.show_dp)

    # ---- Phase 2b + 3: trips
    print(f"\n[2] Packing plan and routes ({len(trips)} trips needed)")
    for i, t in enumerate(trips[:args.max_trips], 1):
        print(f"\n--- Trip {i} ---")
        print(f"parcels : {', '.join(p['id'] for p in t['parcels'])}")
        print(f"load    : {t['weight']}/{data['capacity']} kg   total value: {t['value']}")
        print(f"stops   : depot -> " + " -> ".join(map(str, t['stop_order'])) + " -> depot")
        print(f"road    : {' > '.join(map(str, t['path']))}")
        print(f"length  : {t['km']} km")
    if len(trips) > args.max_trips:
        print(f"\n... ({len(trips) - args.max_trips} more trips not printed)")

    delivered = sum(len(t["parcels"]) for t in trips)
    total_km = sum(t["km"] for t in trips)
    print("\n[3] Summary")
    print(f"parcels delivered : {delivered}/{len(parcels)}")
    if too_heavy:
        print(f"too heavy for van : {', '.join(too_heavy)}")
    print(f"trips             : {len(trips)}")
    print(f"total distance    : {total_km} km")
    print("runtime per step  :")
    for step, sec in timings.items():
        print(f"   {step:<10} {sec * 1000:9.3f} ms")


if __name__ == "__main__":
    main()

"""Phase 2 (part 2): 0/1 Knapsack by Dynamic Programming.

Each delivery trip = one knapsack.
  capacity  = van capacity (kg)
  weight    = parcel weight (kg)
  value     = parcel value score (priority + urgency bonus)
Goal: choose the parcel subset with maximum total value that fits in the van.
Time O(n*W), space O(n*W) (full table kept so we can rebuild the chosen set
and show the DP table as evidence).
"""


def parcel_value(parcel):
    """Business value of delivering a parcel on this trip.

    priority (1-10) is scaled by 10; parcels with tighter deadlines get a
    bonus (up to 48 points for a 1-hour deadline, 0 for >= 48 hours).
    """
    urgency_bonus = max(0, 48 - parcel["deadline_hr"])
    return parcel["priority"] * 10 + urgency_bonus


def knapsack_dp(weights, values, capacity):
    """Return (best_value, chosen_indices, dp_table). dp[i][w] = best value
    using the first i items with capacity w."""
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = weights[i - 1], values[i - 1]
        prev, cur = dp[i - 1], dp[i]
        for w in range(capacity + 1):
            cur[w] = prev[w]                              # skip item i
            if wi <= w and prev[w - wi] + vi > cur[w]:    # take item i
                cur[w] = prev[w - wi] + vi

    # Back-track through the table to find which items were taken.
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def select_parcels_for_trip(parcels, capacity):
    """Pick the best set of parcels for one trip.
    Returns (chosen_parcels, total_value, total_weight, dp_table)."""
    weights = [p["weight"] for p in parcels]
    values = [parcel_value(p) for p in parcels]
    best, idx, dp = knapsack_dp(weights, values, capacity)
    chosen = [parcels[i] for i in idx]
    return chosen, best, sum(p["weight"] for p in chosen), dp


def format_dp_table(dp, parcels, capacity):
    """Pretty-print the DP table (use only for small inputs)."""
    header = "item\\cap " + " ".join(f"{w:>3}" for w in range(capacity + 1))
    lines = [header]
    for i, row in enumerate(dp):
        label = "none" if i == 0 else parcels[i - 1]["id"]
        lines.append(f"{label:<8} " + " ".join(f"{v:>3}" for v in row))
    return "\n".join(lines)

"""Phase 2 (part 1): Sorting algorithms used to prioritise parcels.

Merge Sort is the algorithm used by the planner:
  * O(n log n) in the best, average AND worst case (no bad inputs)
  * stable -> parcels with equal keys keep their original order
Insertion Sort is implemented only as a benchmark baseline (O(n^2)).
"""


def merge_sort(items, key=lambda x: x):
    """Return a NEW list sorted by key(item). Stable. O(n log n) time, O(n) space."""
    n = len(items)
    if n <= 1:
        return list(items)
    mid = n // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # '<=' keeps equal keys in original order -> stability
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def insertion_sort(items, key=lambda x: x):
    """Baseline O(n^2) sort (used only for runtime comparison)."""
    arr = list(items)
    for i in range(1, len(arr)):
        cur = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(cur):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = cur
    return arr


def parcel_priority_key(parcel):
    """Earliest deadline first; for equal deadlines, higher priority first; then id."""
    return (parcel["deadline_hr"], -parcel["priority"], parcel["id"])


def sort_parcels(parcels):
    """Sort parcels by urgency using Merge Sort."""
    return merge_sort(parcels, key=parcel_priority_key)

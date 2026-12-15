# CSCI 3212 Lab 2 — Completed Written Answers

## Part 1: Bubble Sort and Insertion Sort

### 1.1 Bubble Sort

Starting array: `[5, 2, 9, 1, 5, 6]`. Pass 1 is provided in the lab.

| Pass | j | Values compared | Swap or keep? | Array afterward |
|---|---:|---|---|---|
| 2 | 0 | 2 and 5 | Keep | `[2, 5, 1, 5, 6, 9]` |
| 2 | 1 | 5 and 1 | Swap | `[2, 1, 5, 5, 6, 9]` |
| 2 | 2 | 5 and 5 | Keep | `[2, 1, 5, 5, 6, 9]` |
| 2 | 3 | 5 and 6 | Keep | `[2, 1, 5, 5, 6, 9]` |
| 3 | 0 | 2 and 1 | Swap | `[1, 2, 5, 5, 6, 9]` |
| 3 | 1 | 2 and 5 | Keep | `[1, 2, 5, 5, 6, 9]` |
| 3 | 2 | 5 and 5 | Keep | `[1, 2, 5, 5, 6, 9]` |
| 4 | 0 | 1 and 2 | Keep | `[1, 2, 5, 5, 6, 9]` |
| 4 | 1 | 2 and 5 | Keep | `[1, 2, 5, 5, 6, 9]` |

Sorted suffix after each pass:
- Pass 1: `[9]`
- Pass 2: `[6, 9]`
- Pass 3: `[5, 6, 9]`
- Pass 4: `[1, 2, 5, 5, 6, 9]`

Total comparisons: **14**. Total swaps: **6**.

It stops after Pass 4 because that pass makes no swaps. The `swapped` flag remains false, showing that the array is sorted.

### 1.2 Insertion Sort

Starting array: `[7, 3, 5, 8, 2]`.

| i | Key | Element comparisons in order | Elements shifted | Insertion index | Array after insertion |
|---|---|---|---|---:|---|
| 1 | 3 | `7 > 3` (true) | 7 | 0 | `[3, 7, 5, 8, 2]` |
| 2 | 5 | `7 > 5` (true), `3 > 5` (false) | 7 | 1 | `[3, 5, 7, 8, 2]` |
| 3 | 8 | `7 > 8` (false) | None | 3 | `[3, 5, 7, 8, 2]` |
| 4 | 2 | `8 > 2`, `7 > 2`, `5 > 2`, `3 > 2` (all true) | 8, 7, 5, 3 | 0 | `[2, 3, 5, 7, 8]` |

Total comparisons: **8**. Total shifts: **6**.

### 1.3 Short answers

**1.3A:** On an already sorted array, Bubble Sort makes one pass with `n - 1` comparisons and no swaps, then exits. Insertion Sort compares each key with the preceding element once and makes no shifts. Both take **O(n)** time. Without Bubble Sort's early-exit check, it would run all passes even on sorted input, so its best case would become **O(n²)**.

**1.3B:** Strict `>` comparisons do not swap equal elements, preserving their original relative order. For `[5A, 5B]`, `5A` stays before `5B`. With `>=`, equal elements can be swapped; the result is still sorted by numeric value, but the algorithm is no longer stable.

## Part 2: Lomuto Partition and Quicksort

### 2.1 Partition trace

Input: `[2, 8, 7, 1, 3, 5, 6, 4]`, `low = 0`, `high = 7`, pivot = **4**.

| j | Value examined | <= 4? | Swap indices, or none | i afterward | Array afterward |
|---:|---:|---|---|---:|---|
| Initial | N/A | N/A | None | -1 | `[2, 8, 7, 1, 3, 5, 6, 4]` |
| 0 | 2 | Yes | 0 and 0 | 0 | `[2, 8, 7, 1, 3, 5, 6, 4]` |
| 1 | 8 | No | None | 0 | `[2, 8, 7, 1, 3, 5, 6, 4]` |
| 2 | 7 | No | None | 0 | `[2, 8, 7, 1, 3, 5, 6, 4]` |
| 3 | 1 | Yes | 1 and 3 | 1 | `[2, 1, 7, 8, 3, 5, 6, 4]` |
| 4 | 3 | Yes | 2 and 4 | 2 | `[2, 1, 3, 8, 7, 5, 6, 4]` |
| 5 | 5 | No | None | 2 | `[2, 1, 3, 8, 7, 5, 6, 4]` |
| 6 | 6 | No | None | 2 | `[2, 1, 3, 8, 7, 5, 6, 4]` |
| Final pivot swap | N/A | N/A | 3 and 7 | N/A | `[2, 1, 3, 4, 7, 5, 6, 8]` |

Returned pivot index: **3**. Left subarray: `[2, 1, 3]`. Right subarray: `[7, 5, 6, 8]`.

### 2.2 Implementation

The completed `lomuto_partition` function is in `lab2/morning_session/lab2/quicksort_practice.py`. The provided Quicksort wrapper and check import are preserved.

### 2.3 Short answers

**2.3A:** The pivot is excluded from the scan because it is the reference value stored at `arr[high]`. The final swap places it immediately after all values less than or equal to it, at its final partition index.

**2.3B:** For `[5, 5, 5, 5, 5]`, every scanned value is less than or equal to the pivot. Final `i` = **3**, returned pivot index = **4**, and recursive subproblem sizes are **4** and **0**. Repeating this unbalanced split gives **O(n²)** time. For ascending distinct values with the last element as pivot, the pivot is always the largest, producing subproblem sizes `n - 1` and `0`.

## Part 3: Merge Sort

### 3.1A Splitting and merging

```text
             [7, 2, 6, 3]
              /        \
          [7, 2]       [6, 3]
          /   \        /   \
        [7]   [2]    [6]   [3]

[7] + [2] = [2, 7]
[6] + [3] = [3, 6]
[2, 7] + [3, 6] = [2, 3, 6, 7]
```

Final sorted list: **`[2, 3, 6, 7]`**.

### 3.1B Merge trace

Merge `[2, 5, 8]` and `[1, 5, 9]`. Indices are recorded before each comparison.

| i | j | Values compared | Take from | Result so far |
|---:|---:|---|---|---|
| 0 | 0 | 2 and 1 | Right | `[1]` |
| 0 | 1 | 2 and 5 | Left | `[1, 2]` |
| 1 | 1 | 5 and 5 | Left | `[1, 2, 5]` |
| 2 | 1 | 8 and 5 | Right | `[1, 2, 5, 5]` |
| 2 | 2 | 8 and 9 | Left | `[1, 2, 5, 5, 8]` |

The right list has `[9]` remaining, so append it. Final result: **`[1, 2, 5, 5, 8, 9]`**.

### 3.2 Implementation

The completed `merge` function is in `lab2/morning_session/lab2/mergesort_practice.py`. It uses indices, preserves duplicates, takes from the left on ties, and does not modify either input list.

**3.2A:** When one input is exhausted, the other can still contain elements. Those remaining elements must be appended. Returning immediately would lose them and produce an incomplete result.

## Part 4: Array-Based Heaps and Heapsort

### 4.1 Heap representation

For `[4, 10, 8, 30, 15, 20, 16]`:
- Index 1 has child indices **3** and **4**, with values **30** and **15**.
- Index 6 has parent index **2**, with value **8**.
- Leaf indices: **3, 4, 5, 6**.
- It **is a min-heap**: `4 <= 10, 8`; `10 <= 30, 15`; `8 <= 20, 16`.

### 4.2A Sift-down trace

Starting array: `[25, 10, 8, 30, 15, 20, 16]`, starting at `i = 0`, heap size = 7.

| Step | Comparison | Action | Array |
|---|---|---|---|
| 1 | 25, 10, 8 | Swap indices 0 and 2 | `[8, 10, 25, 30, 15, 20, 16]` |
| 2 | 25, 20, 16 | Swap indices 2 and 6 | `[8, 10, 16, 30, 15, 20, 25]` |

Choose the smaller child so the parent becomes no larger than either child. Stop when the current node is no larger than its children or has no children. Here it stops at index 6.

### 4.2B and 4.3A Implementations

The completed `min_heapify_down` and `heap_sort` functions are in `lab2/morning_session/lab2/heapsort_practice.py`. The provided `build_min_heap` is unchanged. Sift-down returns `None` and does not modify the suffix outside the active heap.

### 4.3B First Heapsort extraction

Starting min-heap: `[4, 10, 8, 30, 15, 20, 16]`.

1. Swap root and last active element: `[16, 10, 8, 30, 15, 20, 4]`.
2. New active heap size: **6**. Sorted suffix: **`[4]`**.
3. Sift down within the first six positions. Swap 16 and 8: `[8, 10, 16, 30, 15, 20, 4]`.
4. At index 2, 16 is smaller than its only active child 20, so stop.

Full array: **`[8, 10, 16, 30, 15, 20, 4]`**. Active heap size: **6**. Sorted suffix: **`[4]`**.

Sift-down excludes the suffix because those values are already in their final sorted positions and must not be moved.

## Complexity summary

| Algorithm | Best case | Average case | Worst case | Auxiliary space |
|---|---|---|---|---|
| Bubble Sort (early exit) | O(n) | O(n²) | O(n²) | O(1) |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) |
| Quicksort | O(n log n) | O(n log n) | O(n²) | O(log n) average recursion |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) |
| Build min-heap | O(n) | O(n) | O(n) | O(1) iterative |
| Heapsort | O(n log n) | O(n log n) | O(n log n) | O(1) |

## Run the instructor's checks

From the directory containing the top-level `lab2` folder, run:

```bash
python3 -m lab2.morning_session.lab2.quicksort_practice
python3 -m lab2.morning_session.lab2.mergesort_practice
python3 -m lab2.morning_session.lab2.heapsort_practice
```

The package layout is included so the provided imports of `lab2.morning_session.lab2.lab_checks` work. `lab_checks.py` is included unchanged.

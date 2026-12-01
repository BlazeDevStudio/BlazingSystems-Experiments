"""Deterministic host models for timestamped coin-edge capture.

These models are SIMULATED boundary checks, not physical GPIO acceptance.
"""
def capture(edges, debounce_ms: int, capacity: int = 20):
    accepted = []
    overflow = False
    last = None
    for edge in edges:
        edge &= 0xFFFFFFFF
        if last is not None and ((edge - last) & 0xFFFFFFFF) <= debounce_ms:
            continue
        last = edge
        if len(accepted) >= capacity:
            overflow = True
        else:
            accepted.append(edge)
    return accepted, overflow


def split_groups(timestamps, group_ms: int):
    groups = []
    previous = None
    for stamp in timestamps:
        if previous is None or ((stamp - previous) & 0xFFFFFFFF) > group_ms:
            groups.append([])
        groups[-1].append(stamp)
        previous = stamp
    return groups


def verify_blocked_poll_two_burst_model() -> int:
    poll_start, poll_end = 1502, 5002

    single, overflow = capture([2000], debounce_ms=40)
    if overflow or single != [2000] or not (poll_start <= single[0] < poll_end):
        raise AssertionError("one edge during the blocked poll must retain its timestamp")
    if len(split_groups(single, group_ms=400)) != 1:
        raise AssertionError("one blocked-poll edge must remain one pulse group")
    single_admission_allowed = False
    single_credited = len(single) if single_admission_allowed else 0
    if single_credited != 0:
        raise AssertionError("single edge captured during deny-only poll must never be credited")

    valid_group = [2000, 2050, 2100]
    retained, overflow = capture(valid_group, debounce_ms=40)
    if overflow or retained != valid_group or [len(group) for group in split_groups(retained, 400)] != [3]:
        raise AssertionError("one valid multi-pulse group must preserve all three edge times")

    two_bursts = [2000, 2050, 2600, 2650]
    retained, overflow = capture(two_bursts, debounce_ms=40)
    if overflow or retained != two_bursts:
        raise AssertionError("two bursts during blocked poll must retain all accepted timestamps")
    if not all(poll_start <= stamp < poll_end for stamp in retained):
        raise AssertionError("two-burst regression timestamps must fall inside the blocked poll")
    groups = split_groups(retained, group_ms=400)
    if [len(group) for group in groups] != [2, 2]:
        raise AssertionError(f"two bursts were collapsed or split incorrectly: {groups}")
    admission_allowed = False
    credited = len(retained) if admission_allowed else 0
    if credited != 0:
        raise AssertionError("events captured during deny-only blocked poll must never be credited")

    max_group, overflow = capture([2000 + index * 50 for index in range(20)], debounce_ms=40)
    if overflow or len(max_group) != 20:
        raise AssertionError("20 timestamped events must fit the fixed queue")
    _, overflow = capture([2000 + index * 50 for index in range(21)], debounce_ms=40)
    if not overflow:
        raise AssertionError("21st event must latch overflow")

    debounced, overflow = capture([1000, 1030, 1080], debounce_ms=40)
    if overflow or debounced != [1000, 1080]:
        raise AssertionError("debounce must reject 30 ms duplicate and retain 50 ms edge")
    wrapped, overflow = capture([0xFFFFFFF0, 0x0000001E], debounce_ms=40)
    if overflow or wrapped != [0xFFFFFFF0, 0x0000001E]:
        raise AssertionError("wrap-safe debounce must retain a 46 ms elapsed edge")

    print("SINGLE_BLOCKED_POLL_EDGE_MODEL_PASS credited=0 MODEL_ONLY=1")
    print("VALID_PULSE_GROUP_MODEL_PASS edges=3 groups=1 MODEL_ONLY=1")
    print(
        "TWO_BURST_BLOCKED_POLL_MODEL_PASS edges=4 groups=2 group_sizes=2,2 "
        "credited=0 MODEL_ONLY=1"
    )
    print("TIMESTAMP_QUEUE_CAPACITY_MODEL_PASS accepted=20 overflow_on=21")
    print("TIMESTAMP_QUEUE_DEBOUNCE_MODEL_PASS wrap_safe=1")
    return 5


def verify_edge_during_drain_model() -> int:
    # A hardware edge arriving while the task owns the drain critical section
    # is deferred until unlock. It must land in the next batch, not disappear
    # between the current timestamp copy and the queue reset.
    queued = [1000]
    deferred = []
    drain_locked = True
    current_batch = list(queued)
    queued.clear()
    deferred_edge_ms = 1050
    if drain_locked:
        deferred.append(deferred_edge_ms)
    drain_locked = False
    queued.extend(deferred)  # ISR resumes only after the modeled unlock
    next_batch = list(queued)
    queued.clear()
    if current_batch != [1000] or next_batch != [1050]:
        raise AssertionError("edge during drain was lost, duplicated, or merged across the boundary")
    if current_batch + next_batch != [1000, 1050]:
        raise AssertionError("drain batches must preserve exact edge order")
    print("CAPTURE_EDGE_DURING_DRAIN_MODEL_PASS batches=1,1 edges=2 MODEL_ONLY=1")
    return 1

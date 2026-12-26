"""Observed MCU read-time grouping; never an ADC synchrony measurement."""
import csv
import math


def describe(values):
    if not values:
        return dict(count=0, mean_us=None, p95_us=None, max_us=None)
    values=sorted(values)
    return dict(count=len(values),mean_us=sum(values)/len(values),
                p95_us=values[math.ceil(.95*len(values))-1],max_us=values[-1])


def read_timing(path, report):
    # Group by consecutive N0 reads. Only windows with exactly one read of
    # every node are eligible. Exclude the partial windows at both endpoints.
    cur=None
    spans,periods=[],[]
    offsets=[[] for _ in range(8)]
    invalid=missing=repeat=0
    with open(path,newline="",encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n,t=int(row["node"]),int(row["mcu_read_begin_us"])
            if n==0:
                if cur is not None:
                    periods.append(t-cur[0][0])
                    m=sum(not x for x in cur);d=sum(len(x)>1 for x in cur)
                    if m or d:
                        invalid+=1;missing+=int(m>0);repeat+=int(d>0)
                    else:
                        times=[x[0] for x in cur]
                        spans.append(max(times)-min(times))
                        for i,v in enumerate(times):
                            offsets[i].append(v-times[0])
                cur=[[t]]+[[] for _ in range(7)]
            elif cur is not None:
                cur[n].append(t)
    return dict(method="N0 consecutive-read windows, exactly one read/node; partial endpoints excluded",
                n0_period_us=describe(periods),complete_group_read_span_us=describe(spans),
                read_offset_from_N0_us={f"N{i}":describe(x) for i,x in enumerate(offsets)},
                invalid_windows=invalid,windows_missing_node=missing,windows_repeated_node=repeat,
                firmware_scan=report.get("timing",{}).get("scan"),
                packet_sequence_check=("PASS" if report.get("gates",{}).get("transport_integrity") else "FAIL_OR_INCOMPLETE"),
                observed_missing_or_duplicate_packets=(0 if report.get("gates",{}).get("transport_integrity") else None),
                note="Window counts are not dropped/duplicate ADC samples or transport loss; decoder stops on first fault. Read-time spread is not ADC synchronization.")

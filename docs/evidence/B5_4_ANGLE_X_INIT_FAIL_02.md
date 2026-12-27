# 27/12 — angle_x_final_02 failed before START

- Uploaded report(20261227-082451).json, serial(6).bin, samples(20261227-082451).csv, workflow(5).json.
- SHA256 serial: 04c595cbbc5fd01b7fa741afe67526f0cc5b75ed3f6bfc582a76dbd7607d6052.
- SHA256 samples: 0a7ebe9e08ddd33af445ddbb607c24648199b026b2066b32763d21f731c5a53c.
- SHA256 report: c2ea5a6bb5d43dc81c32a0e81489a873c23c7911478f9681c15eefb4dfa48ce7.
- All hashes match workflow. CRC-checked decoder: one packet kind=3 (END), session=479931038, seq=0; END duration_us=0, reason=1 (init_failed), node=0, counts=[0,0,0,0,0,0,0,0]. CSV header only.
- Requested 324s / 20s transition accepted; no START. N0 CS GPIO4. Firmware initialization combines BMI270 init, configure, and readback; packet doesn't distinguish substep. Not established that the cable or module is defective.
- Prior terminal log spi8_demo_03 also init_failed N0; subsequent physical demo completed and replay passed.
- No angle data/score. Inspect supply and connectors unpowered, then measure voltage powered, rerun harness 30s; if PASS, angle-x next new directory. No recalibration or reflash necessary solely because of this failure.

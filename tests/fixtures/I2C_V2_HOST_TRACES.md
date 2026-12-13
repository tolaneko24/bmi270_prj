# Frozen I²C V2 host traces

Synthetic wire traces only, generated with the old C++ firmware harness on a
desktop with mocked Arduino, Wire, Bosch API, clock and serial. No user data or
device was used. Preserve these traces to regression-test Python capture,
deserialization, attitude and review code without keeping I²C firmware in the
working SPI branch. The tests no longer build that historical firmware.

Source: [pre-cleanup commit fbf74e8](https://github.com/tolaneko24/bmi270_prj/tree/fbf74e868b3d15f22f61254b4965c6e70a77cc9b)
(`src/main.cpp`, `tests/firmware_host.cpp`, `tests/stubs/` and `include/`).
On that checkout use:

```sh
g++ -std=c++11 -Wall -Wextra -Werror -I tests/stubs -I include \
  -I lib/BoschBMI270SensorAPI/src tests/firmware_host.cpp -o firmware_host
```

Run once for each of `normal`, `read_latency`, `read_latency_60`,
`no_data_latency`, `read_error`, `reset`, and `stopped`; store stdout
byte-for-byte as `<mode>.bin` inside the fixture ZIP. The archive SHA-256 is
`b3a008a2dc18dca51258aecca6a5942c4d97ab3b27915a234f1c93ef25e45879`.

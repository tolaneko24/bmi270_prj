#pragma once
#include <stdint.h>

namespace tung_pins {
// ESP32-S3-DevKitC-1 J1 header. N1 uses GPIO8 after the GPIO5 path failed bench checks.
constexpr int MISO=10, MOSI=11, SCK=12;
#if defined(TUNG_N0_CS3) && TUNG_N0_CS3
#if defined(TUNG_N0_CS9) && TUNG_N0_CS9
#error "Choose only one alternate N0 CS"
#endif
constexpr uint8_t CS[]={3,8,6,7,15,16,17,18}; // GPIO3 trial; logical node IDs unchanged
#elif defined(TUNG_N0_CS9) && TUNG_N0_CS9
constexpr uint8_t CS[]={9,8,6,7,15,16,17,18}; // isolated alternate N0 CS; physical node IDs unchanged
#else
constexpr uint8_t CS[]={4,8,6,7,15,16,17,18}; // indexed by logical node N0...N7
#endif
}

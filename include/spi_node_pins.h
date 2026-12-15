#pragma once
#include <stdint.h>

namespace tung_pins {
// ESP32-S3-DevKitC-1 J1 header. CS occupies positions 4 through 11 in order.
constexpr int MISO=10, MOSI=11, SCK=12;
constexpr uint8_t CS[]={4,5,6,7,15,16,17,18}; // indexed by logical node N0...N7
}

#pragma once
#include <Arduino.h>
#include <SPI.h>

// Bosch bmi2_get_regs supplies the read bit AND len including its one dummy
// byte. Return all received bytes here; do not discard another dummy byte.
struct TungSpiPort {
    SPIClass* spi;
    uint8_t cs;
    uint32_t hz;
};

inline int8_t tungSpiRead(uint8_t reg, uint8_t* data, uint32_t len, void* pointer) {
    auto* port = static_cast<TungSpiPort*>(pointer);
    if (!port || !port->spi || !data || !len) return -1;
    port->spi->beginTransaction(SPISettings(port->hz, MSBFIRST, SPI_MODE0));
    digitalWrite(port->cs, LOW);
    port->spi->transfer(reg);
    for (uint32_t i = 0; i < len; ++i) data[i] = port->spi->transfer(0);
    digitalWrite(port->cs, HIGH);
    port->spi->endTransaction();
    return 0; // SPI has no ACK; identity/config/data checks are separate.
}

inline int8_t tungSpiWrite(uint8_t reg, const uint8_t* data, uint32_t len, void* pointer) {
    auto* port = static_cast<TungSpiPort*>(pointer);
    if (!port || !port->spi || !data || !len) return -1;
    port->spi->beginTransaction(SPISettings(port->hz, MSBFIRST, SPI_MODE0));
    digitalWrite(port->cs, LOW);
    port->spi->transfer(reg);
    for (uint32_t i = 0; i < len; ++i) port->spi->transfer(data[i]);
    digitalWrite(port->cs, HIGH);
    port->spi->endTransaction();
    return 0;
}

inline void tungSpiDelay(uint32_t us, void*) {
    if (us >= 1000) delay(us / 1000);
    if (us % 1000) delayMicroseconds(us % 1000);
}

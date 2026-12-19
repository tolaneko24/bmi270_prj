#pragma once
#include <stdint.h>
#include <stddef.h>
#include <deque>
#include <string>
#include <cstdarg>
#include <cstdio>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
// ESP32 Arduino exposes the default UART TX pin in the global namespace.
static const uint8_t TX = 43;
void delay(uint32_t ms);
void delayMicroseconds(uint32_t us);
void pinMode(int pin,int mode);
void digitalWrite(int pin,int state);
#ifdef TUNG_SPI8_PROFILE_TEST
void pilotWriteDelay(size_t len);
size_t pilotTxBufferSize(size_t requested);
#endif
struct PilotSerial {
    std::deque<unsigned char> input;
    std::string output;
    uint32_t baud=0;
    size_t tx_buffer_size=0;
    size_t setTxBufferSize(size_t value) {
        if (baud) return 0;
#ifdef TUNG_SPI8_PROFILE_TEST
        tx_buffer_size=pilotTxBufferSize(value);
#else
        tx_buffer_size=value;
#endif
        return tx_buffer_size;
    }
    void begin(uint32_t value){baud=value;}
    int available(){return int(input.size());}
    int read(){int c=input.front();input.pop_front();return c;}
    size_t write(const uint8_t* p,size_t len){output.append(reinterpret_cast<const char*>(p),len);
#ifdef TUNG_SPI8_PROFILE_TEST
        pilotWriteDelay(len);
#endif
        return len;}
    void println(const char* p){output+=p;output+='\n';}
    void printf(const char* fmt,...){
        char buffer[2048];va_list args;va_start(args,fmt);
        const int n=vsnprintf(buffer,sizeof(buffer),fmt,args);va_end(args);
        if(n>0 && n<int(sizeof(buffer)))output.append(buffer,size_t(n));
    }
};
extern PilotSerial Serial;



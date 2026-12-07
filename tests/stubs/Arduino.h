#pragma once
#include <stdint.h>
#include <stddef.h>
#include <deque>
#include <vector>
void delay(uint32_t ms);
void delayMicroseconds(uint32_t us);
struct MockSerial {
    std::deque<uint8_t> incoming;
    std::vector<uint8_t> output;
    void begin(uint32_t){}
    int available(){return int(incoming.size());}
    int read(){int c=incoming.front();incoming.pop_front();return c;}
    size_t write(const uint8_t* p,size_t n){output.insert(output.end(),p,p+n);return n;}
    void flush(){}
};
extern MockSerial Serial;

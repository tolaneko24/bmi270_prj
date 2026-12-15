#pragma once
#include <stdint.h>
#include <vector>
#include <cassert>
#define FSPI 0
#define MSBFIRST 1
#define SPI_MODE0 0
uint8_t chipRead(uint8_t address);
void chipWrite(uint8_t address,uint8_t value);
struct SPISettings {
    uint32_t hz;int order,mode;
    SPISettings(uint32_t h,int o,int m):hz(h),order(o),mode(m){}
};
struct SPIClass {
    bool reading=false;uint8_t reg=0;int index=0;
    std::vector<uint8_t> tx;
    explicit SPIClass(int){}
    void begin(int sck,int miso,int mosi,int cs){assert(sck==12 && miso==10 && mosi==11);
#ifdef TUNG_PAIR_TEST
        assert(cs==-1);
#else
        assert(cs==13);
#endif
    }
    void beginTransaction(SPISettings s){assert(s.hz==1000000 && s.order==MSBFIRST && s.mode==0);index=0;tx.clear();}
    void endTransaction(){}
    uint8_t transfer(uint8_t value){
        tx.push_back(value);
        if(index++==0){reg=value&0x7f;reading=(value&0x80)!=0;return 0;}
        if(reading){if(index==2)return 0xa5;return chipRead(reg++);} // Nonzero dummy must be ignored once.
        chipWrite(reg,value);if(reg!=0x5e)++reg;return 0;
    }
};

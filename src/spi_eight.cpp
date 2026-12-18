// B5.2 bench pilot: eight polled BMI270s, compact CRC-protected UART.
#include <Arduino.h>
#include <SPI.h>
#include <cstring>
#include "esp_timer.h"
#include "bmi270_spi_config.h"
#include "protocol8_encoder.h"
#include "spi_port.h"
#include "spi_node_pins.h"

namespace {
constexpr unsigned N=8, MAX_RECORDS=16, RECORD_BYTES=20;
constexpr uint32_t BAUD=250000, SPI_HZ=1000000, DURATION_US=30000000;
constexpr uint64_t FLUSH_US=10000, NO_DATA_US=500000;
constexpr uint8_t ALL_NODES=255;
enum Msg : uint8_t { START=1, BATCH=2, END=3 };
enum Reason : uint8_t { DURATION=0, INIT=1, STATUS=2, DATA=3, NO_DATA=4, TX_ERROR=5, STOP=6, READBACK=7 };

SPIClass bus(FSPI);
struct Node {
    TungSpiPort port;
    bmi2_dev dev;
    uint16_t seq;
    uint64_t last_sample;
};
Node nodes[N]={};
bool running=false;
uint32_t session=0, packet_seq=0;
uint64_t start=0, base_us=0;
uint8_t records[MAX_RECORDS*RECORD_BYTES];
size_t used=0;

uint64_t now() { return static_cast<uint64_t>(esp_timer_get_time()); }
bool checkConfig(Node& n) {
    uint8_t chip=255,status=255,err=255;
    return tung_bmi270::readback(n.dev,chip,status,err);
}
bool initialize(unsigned i) {
    auto& n=nodes[i];
    n=Node{};
    n.port={&bus,tung_pins::CS[i],SPI_HZ};
    auto& d=n.dev;
    d.intf=BMI2_SPI_INTF;
    d.intf_ptr=&n.port;
    d.read=tungSpiRead;
    d.write=tungSpiWrite;
    d.delay_us=tungSpiDelay;
    d.read_write_len=16;
    return bmi270_init(&d)==BMI2_OK && tung_bmi270::configure(d) && checkConfig(n);
}

bool send(Msg type,const uint8_t* payload,size_t len) {
    constexpr size_t MAX_BODY=12+9+sizeof(records)+4;
    uint8_t raw[MAX_BODY], wire[MAX_BODY+MAX_BODY/254+2];
    if (len>MAX_BODY-16) return false;
    size_t pos=0;
    using tung8::put;
    put(raw,pos,'S',1); put(raw,pos,'8',1); put(raw,pos,1,1); put(raw,pos,type,1);
    put(raw,pos,session,4); put(raw,pos,packet_seq++,4);
    memcpy(raw+pos,payload,len); pos+=len;
    const auto crc=tung8::crc32(raw,pos);
    put(raw,pos,crc,4);

    size_t code_at=0, count=1;
    uint8_t code=1;
    for (size_t i=0;i<pos;++i) {
        if (raw[i]==0) { wire[code_at]=code; code_at=count++; code=1; }
        else {
            wire[count++]=raw[i];
            if (++code==255) { wire[code_at]=code; code_at=count++; code=1; }
        }
    }
    wire[code_at]=code;
    wire[count++]=0;
    return Serial.write(wire,count)==count;
}

bool flushBatch() {
    if (!used) return true;
    uint8_t payload[9+sizeof(records)];
    size_t pos=0;
    tung8::put(payload,pos,base_us,8);
    tung8::put(payload,pos,used/RECORD_BYTES,1);
    memcpy(payload+pos,records,used);
    const bool ok=send(BATCH,payload,pos+used);
    used=0;
    return ok;
}

void finish(Reason reason,uint8_t node,uint64_t elapsed) {
    running=false;
    if (reason!=TX_ERROR && !flushBatch()) { reason=TX_ERROR; node=ALL_NODES; }
    uint8_t payload[10+2*N];
    size_t pos=0;
    tung8::put(payload,pos,elapsed,8);
    tung8::put(payload,pos,reason,1);
    tung8::put(payload,pos,node,1);
    for (auto& n:nodes) tung8::put(payload,pos,n.seq,2);
    // Resync delimiter; a short previous write must not hide END in its tail.
    const uint8_t zero=0;
    Serial.write(&zero,1);
    send(END,payload,pos);
}

void begin(uint32_t nonce) {
    session=nonce;
    packet_seq=0;
    used=0;
    for (auto& n:nodes) n.seq=0;
    const uint8_t zero=0;
    Serial.write(&zero,1);
    for (unsigned i=0;i<N;++i) {
        if (!initialize(i)) { finish(INIT,i,0); return; }
    }
    start=now();
    uint8_t payload[12+N];
    size_t pos=0;
    tung8::put(payload,pos,start,8);
    tung8::put(payload,pos,DURATION_US,4);
    for (uint8_t cs:tung_pins::CS) tung8::put(payload,pos,cs,1);
    for (auto& n:nodes) n.last_sample=start;
    if (!send(START,payload,pos)) { finish(TX_ERROR,ALL_NODES,0); return; }
    running=true;
}

void commands() {
    static char chars[13];
    static unsigned count=0;
    static bool too_long=false;
    while (Serial.available()) {
        const int c=Serial.read();
        if (c=='\r') continue;
        if (c!='\n') {
            if (count<sizeof(chars)) chars[count++]=char(c);
            else too_long=true;
            continue;
        }
        const unsigned len=count;
        count=0;
        const bool long_line=too_long;
        too_long=false;
        if (long_line) continue;
        if (running) {
            if (len==4 && memcmp(chars,"STOP",4)==0) finish(STOP,ALL_NODES,now()-start);
            continue;
        }
        if (len!=13 || memcmp(chars,"RUN8,",5)!=0) continue;
        uint32_t nonce=0;
        bool valid=true;
        for (unsigned i=5;i<13;++i) {
            const char h=chars[i];
            if (h>='0' && h<='9') nonce=(nonce<<4)|(h-'0');
            else if (h>='a' && h<='f') nonce=(nonce<<4)|(h-'a'+10);
            else { valid=false; break; }
        }
        if (valid) begin(nonce);
    }
}

bool sample(unsigned i) {
    auto& n=nodes[i];
    uint8_t status=0;
    if (bmi2_get_regs(BMI2_STATUS_ADDR,&status,1,&n.dev)!=BMI2_OK || status==255) {
        finish(STATUS,i,now()-start); return false;
    }
    const uint64_t t=now();
    if (t-start>=DURATION_US) return false;
    if ((status&0xc0)!=0xc0) {
        if (t-n.last_sample>NO_DATA_US) { finish(NO_DATA,i,t-start); return false; }
        return true;
    }
    bmi2_sens_data d={};
    if (bmi2_get_sensor_data(&d,&n.dev)!=BMI2_OK) {
        finish(DATA,i,now()-start); return false;
    }
    if (used && (used==sizeof(records) || t-base_us>=FLUSH_US) && !flushBatch()) {
        finish(TX_ERROR,ALL_NODES,now()-start); return false;
    }
    if (!used) base_us=t;
    n.last_sample=t;
    using tung8::put;
    put(records,used,i,1);
    put(records,used,++n.seq,2);
    put(records,used,t-base_us,2);
    put(records,used,d.sens_time,3);
    const int16_t axes[]={d.acc.x,d.acc.y,d.acc.z,d.gyr.x,d.gyr.y,d.gyr.z};
    for (auto value:axes) put(records,used,uint16_t(value),2);
    return true;
}
} // namespace

void setup() {
    Serial.begin(BAUD);
    for (uint8_t pin:tung_pins::CS) {
        pinMode(pin,OUTPUT);
        digitalWrite(pin,HIGH);
    }
    bus.begin(tung_pins::SCK,tung_pins::MISO,tung_pins::MOSI,-1);
}

void loop() {
    commands();
    if (running) {
        const uint64_t elapsed=now()-start;
        if (elapsed>=DURATION_US) {
            for (unsigned i=0;i<N;++i) {
                if (!checkConfig(nodes[i])) { finish(READBACK,i,elapsed); return; }
            }
            finish(DURATION,ALL_NODES,elapsed);
        } else {
            for (unsigned i=0;i<N && sample(i);++i) {}
            if (running && used && now()-base_us>=FLUSH_US && !flushBatch()) {
                finish(TX_ERROR,ALL_NODES,now()-start);
            }
        }
    }
    delay(1);
}

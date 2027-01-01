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
#if defined(TUNG_SPI8_EXTENDED)
uint32_t run_duration_us=DURATION_US;
uint8_t active_mask=0xff;
#else
constexpr uint32_t run_duration_us=DURATION_US;
constexpr uint8_t active_mask=0xff;
#endif
constexpr uint64_t FLUSH_US=10000, NO_DATA_US=500000;
constexpr uint8_t ALL_NODES=255;
constexpr size_t UART_TX_BUFFER=2048;
bool tx_buffer_ready=false;
enum Msg : uint8_t { START=1, BATCH=2, END=3, PROFILE=4, INIT_DIAG=5, DIAG_END=6 };
enum Reason : uint8_t { DURATION=0, INIT=1, STATUS=2, DATA=3, NO_DATA=4, TX_ERROR=5, STOP=6, READBACK=7, COUNT_LIMIT=8 };

SPIClass bus(FSPI);
struct Node {
    TungSpiPort port;
    bmi2_dev dev;
    uint16_t seq;
    uint64_t last_sample;
};
Node nodes[N]={};
bool running=false, profiling=false, collecting=false;
struct Metric {
    uint32_t count=0, maximum=0;
    uint64_t total=0;
    void add(uint64_t value) {
        ++count; total+=value;
        if (value>maximum) maximum=uint32_t(value);
    }
};
Metric status_time[N], sensor_time[N], service_time[N];
Metric scan_time, delay_time, encode_time, uart_time;

uint32_t session=0, packet_seq=0;
uint64_t start=0, base_us=0;
uint8_t records[MAX_RECORDS*RECORD_BYTES];
size_t used=0;

uint64_t now() { return static_cast<uint64_t>(esp_timer_get_time()); }
struct Scope {
    Metric& metric;
    bool enabled;
    uint64_t began;
    explicit Scope(Metric& m):metric(m),enabled(collecting),began(enabled?now():0) {}
    ~Scope() { if (enabled && collecting) metric.add(now()-began); }
};
void resetMetrics() {
    for (unsigned i=0;i<N;++i) {
        status_time[i]=Metric{}; sensor_time[i]=Metric{}; service_time[i]=Metric{};
    }
    scan_time=Metric{}; delay_time=Metric{}; encode_time=Metric{}; uart_time=Metric{};
}
bool checkConfig(Node& n) {
    uint8_t chip=255,status=255,err=255;
    return tung_bmi270::readback(n.dev,chip,status,err);
}
bool active(unsigned i) { return (active_mask & (1u<<i))!=0; }
struct InitTrace {
    uint8_t chip_reads=0, first_chip=0, second_chip=0;
    int8_t init_rc=tung_bmi270::NOT_RUN;
    uint8_t load_status=0, chip=0, status=0, err=0;
    tung_bmi270::ConfigTrace config;
    tung_bmi270::ReadbackTrace readback;
};
InitTrace* current_trace=nullptr;
// Observe the existing transfers only. Byte zero is Bosch's SPI dummy byte.
// The second CHIP_ID read is the one bmi2_sec_init actually validates.
int8_t diagnosticRead(uint8_t reg,uint8_t* data,uint32_t len,void* ptr) {
    const int8_t rc=tungSpiRead(reg,data,len,ptr);
    if (current_trace && rc==0 && (reg&0x7f)==BMI2_CHIP_ID_ADDR && len==2) {
        auto& t=*current_trace;
        if (t.chip_reads==0) { t.first_chip=data[1]; ++t.chip_reads; }
        else if (t.chip_reads==1) { t.second_chip=data[1]; ++t.chip_reads; }
    }
    return rc;
}
bool initialize(unsigned i, InitTrace* trace=nullptr) {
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
    if (!trace) return bmi270_init(&d)==BMI2_OK && tung_bmi270::configure(d) && checkConfig(n);
    current_trace=trace;
    d.read=diagnosticRead;
    trace->init_rc=bmi270_init(&d);
    d.read=tungSpiRead;
    current_trace=nullptr;
    trace->load_status=d.load_status;
    return trace->init_rc==BMI2_OK && tung_bmi270::configure(d,&trace->config) &&
        tung_bmi270::readback(d,trace->chip,trace->status,trace->err,&trace->readback);
}

bool send(Msg type,const uint8_t* payload,size_t len) {
    constexpr size_t MAX_BODY=12+9+sizeof(records)+4;
    uint8_t raw[MAX_BODY], wire[MAX_BODY+MAX_BODY/254+2];
    if (len>MAX_BODY-16) return false;
    const uint64_t encoding_start=collecting?now():0;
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
    if (collecting) encode_time.add(now()-encoding_start);
    const uint64_t tx_start=collecting?now():0;
    const bool ok=Serial.write(wire,count)==count;
    if (collecting) uart_time.add(now()-tx_start);
    return ok;
}

#if defined(TUNG_SPI8_EXTENDED)
// Separate idle-only transaction, not a sampling run. Always attempt all eight
// nodes after a sensor initialization failure; stop only if UART writing fails.
void runInitDiagnostics(uint32_t nonce) {
    if (!tx_buffer_ready) return;
    collecting=false; profiling=false;
    session=nonce; packet_seq=0;
    const uint8_t zero=0;
    if (Serial.write(&zero,1)!=1) return;
    for (uint8_t i=0;i<N;++i) {
        InitTrace t;
        const bool passed=initialize(i,&t);
        const uint8_t payload[]={
            i,tung_pins::CS[i],uint8_t(passed),t.chip_reads,t.first_chip,t.second_chip,
            uint8_t(t.init_rc),t.load_status,
            uint8_t(t.config.rc[0]),uint8_t(t.config.rc[1]),uint8_t(t.config.rc[2]),uint8_t(t.config.rc[3]),
            uint8_t(t.readback.rc[0]),uint8_t(t.readback.rc[1]),uint8_t(t.readback.rc[2]),
            uint8_t(t.readback.rc[3]),uint8_t(t.readback.rc[4]),
            t.chip,t.status,t.err,t.readback.power,t.readback.checks
        };
        static_assert(sizeof(payload)==22,"INIT_DIAG wire layout");
        if (!send(INIT_DIAG,payload,sizeof(payload))) return;
    }
    const uint8_t count=N;
    send(DIAG_END,&count,1);
}
#endif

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

bool sendMetric(uint8_t id,uint8_t node,const Metric& m,uint64_t window) {
    uint8_t payload[27];
    size_t pos=0;
    using tung8::put;
    put(payload,pos,1,1); put(payload,pos,id,1); put(payload,pos,node,1);
    put(payload,pos,m.count,4); put(payload,pos,m.total,8);
    put(payload,pos,m.maximum,4); put(payload,pos,window,8);
    return send(PROFILE,payload,pos);
}
bool sendProfile(uint64_t window) {
    for (uint8_t i=0;i<N;++i) {
        if (!sendMetric(0,i,status_time[i],window) ||
            !sendMetric(1,i,sensor_time[i],window) ||
            !sendMetric(2,i,service_time[i],window)) return false;
    }
    return sendMetric(3,ALL_NODES,scan_time,window) &&
           sendMetric(4,ALL_NODES,delay_time,window) &&
           sendMetric(5,ALL_NODES,encode_time,window) &&
           sendMetric(6,ALL_NODES,uart_time,window);
}

void finish(Reason reason,uint8_t node,uint64_t elapsed) {
    running=false;
    if (reason!=TX_ERROR && !flushBatch()) { reason=TX_ERROR; node=ALL_NODES; }
    const uint64_t window=collecting?now()-start:0;
    collecting=false;
    if (profiling && window && !sendProfile(window)) { reason=TX_ERROR; node=ALL_NODES; }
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

void begin(uint32_t nonce,bool with_profile) {
    profiling=with_profile; collecting=false; resetMetrics();
    session=nonce;
    packet_seq=0;
    used=0;
    for (auto& n:nodes) n.seq=0;
    if (!tx_buffer_ready) { finish(TX_ERROR,ALL_NODES,0); return; }
    const uint8_t zero=0;
    Serial.write(&zero,1);
    for (unsigned i=0;i<N;++i) {
        if (active(i) && !initialize(i)) { finish(INIT,i,0); return; }
    }
    start=now();
    uint8_t payload[12+N];
    size_t pos=0;
    tung8::put(payload,pos,start,8);
    tung8::put(payload,pos,run_duration_us,4);
    for (uint8_t cs:tung_pins::CS) tung8::put(payload,pos,cs,1);
    for (auto& n:nodes) n.last_sample=start;
    if (!send(START,payload,pos)) { finish(TX_ERROR,ALL_NODES,0); return; }
    running=true;
    collecting=profiling;
}

bool parseNonce(const char* chars,unsigned first,unsigned end,uint32_t& nonce) {
    nonce=0;
    for (unsigned i=first;i<end;++i) {
        const char h=chars[i];
        if (h>='0' && h<='9') nonce=(nonce<<4)|(h-'0');
        else if (h>='a' && h<='f') nonce=(nonce<<4)|(h-'a'+10);
        else return false;
    }
    return true;
}

void commands() {
#if defined(TUNG_SPI8_EXTENDED)
    static char chars[18]; // PROF8,<8 hex>,600
#else
    static char chars[14];
#endif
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
#if defined(TUNG_SPI8_EXTENDED)
        if (len==14 && memcmp(chars,"DIAG8,",6)==0) {
            uint32_t nonce=0;
            if (parseNonce(chars,6,14,nonce)) runInitDiagnostics(nonce);
            continue;
        }
        // Single selected logical node using its final CS. Other CS pins stay HIGH.
        // The raw wire format is unchanged; only N<id> records may appear.
        if (len==17 && memcmp(chars,"MOUNT8,",7)==0 &&
                chars[7]>='0' && chars[7]<='7' && chars[8]==',') {
            uint32_t nonce=0;
            if (parseNonce(chars,9,17,nonce)) {
                run_duration_us=DURATION_US;
                active_mask=uint8_t(1u<<(chars[7]-'0'));
                begin(nonce,false);
            }
            continue;
        }
#endif
        const bool profile=len>=14 && memcmp(chars,"PROF8,",6)==0;
        if (!profile && (len<13 || memcmp(chars,"RUN8,",5)!=0)) continue;
        const unsigned nonce_end=profile?14:13;
#if defined(TUNG_SPI8_EXTENDED)
        uint32_t seconds=30;
        if (len!=nonce_end) {
            if (len<=nonce_end+1 || chars[nonce_end]!=',') continue;
            seconds=0;
            bool digits=true;
            for (unsigned i=nonce_end+1;i<len;++i) {
                if (chars[i]<'0' || chars[i]>'9') { digits=false; break; }
                seconds=seconds*10+uint32_t(chars[i]-'0');
            }
            if (!digits || seconds<30 || seconds>600) continue;
        }
#else
        if (len!=nonce_end) continue;
#endif
        uint32_t nonce=0;
        if (parseNonce(chars,profile?6:5,nonce_end,nonce)) {
#if defined(TUNG_SPI8_EXTENDED)
            active_mask=0xff; // a subsequent normal run must read all eight again
            run_duration_us=seconds*1000000;
#endif
            begin(nonce,profile);
        }
    }
}

bool sample(unsigned i) {
    Scope service(service_time[i]);
    auto& n=nodes[i];
    uint8_t status=0;
    int8_t status_result;
    { Scope timer(status_time[i]); status_result=bmi2_get_regs(BMI2_STATUS_ADDR,&status,1,&n.dev); }
    if (status_result!=BMI2_OK || status==255) {
        finish(STATUS,i,now()-start); return false;
    }
    const uint64_t t=now();
    if (t-start>=run_duration_us) return false;
    if ((status&0xc0)!=0xc0) {
        if (t-n.last_sample>NO_DATA_US) { finish(NO_DATA,i,t-start); return false; }
        return true;
    }
#if defined(TUNG_SPI8_EXTENDED)
    // SPI8 v1 uses uint16 sequences/counts. Never silently wrap on a long run.
    if (n.seq==UINT16_MAX) { finish(COUNT_LIMIT,i,t-start); return false; }
#endif
    bmi2_sens_data d={};
    int8_t data_result;
    { Scope timer(sensor_time[i]); data_result=bmi2_get_sensor_data(&d,&n.dev); }
    if (data_result!=BMI2_OK) {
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
    // HardwareSerial requires configuring its TX ring buffer before begin().
    // The validated pilot uses UART0, not USB CDC.
#if defined(ARDUINO_USB_CDC_ON_BOOT) && ARDUINO_USB_CDC_ON_BOOT
    tx_buffer_ready=false;
#else
    tx_buffer_ready=Serial.setTxBufferSize(UART_TX_BUFFER)==UART_TX_BUFFER;
#endif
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
        if (elapsed>=run_duration_us) {
            for (unsigned i=0;i<N;++i) {
                if (active(i) && !checkConfig(nodes[i])) { finish(READBACK,i,elapsed); return; }
            }
            finish(DURATION,ALL_NODES,elapsed);
        } else {
            { Scope timer(scan_time); for (unsigned i=0;i<N;++i) {
                if (active(i) && !sample(i)) break;
            } }
            if (running && used && now()-base_us>=FLUSH_US && !flushBatch()) {
                finish(TX_ERROR,ALL_NODES,now()-start);
            }
        }
    }
    { Scope timer(delay_time); delay(1); }
}



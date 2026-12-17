// Two independently selected BMI270s on one bus. Diagnostic ASCII, not CRC.
#include <Arduino.h>
#include <SPI.h>
#include <cctype>
#include <cinttypes>
#include <cstring>
#include "esp_timer.h"
#include "bmi270.h"
#include "spi_port.h"
#include "spi_node_pins.h"

namespace {
constexpr char PROTOCOL[]="BMI270_PAIR_V3";
constexpr char PAIR_CODES[][3]={"02","13","46","57"};
constexpr uint32_t SPI_HZ=1000000, BAUD=250000;
constexpr uint32_t PHASE_US[]={3000000,20000000,20000000,10000000,10000000};
constexpr uint64_t NO_DATA_US=1000000;
SPIClass bus(FSPI);
struct Node {
    TungSpiPort port;
    bmi2_dev dev;
    uint32_t seq;
    uint64_t last_good;
};
Node nodes[2]={};
char session[9]={};
int phase=-1;
uint64_t phase_start=0;
uint64_t now() { return static_cast<uint64_t>(esp_timer_get_time()); }

bool configure(bmi2_dev& d) {
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    if (bmi2_get_sensor_config(c,2,&d)!=BMI2_OK) return false;
    auto& acc=c[0].cfg.acc;
    acc.odr=BMI2_ACC_ODR_100HZ;
    acc.range=BMI2_ACC_RANGE_4G;
    acc.bwp=BMI2_ACC_NORMAL_AVG4;
    acc.filter_perf=BMI2_PERF_OPT_MODE;
    auto& gyr=c[1].cfg.gyr;
    gyr.odr=BMI2_GYR_ODR_100HZ;
    gyr.range=BMI2_GYR_RANGE_500;
    gyr.bwp=BMI2_GYR_NORMAL_MODE;
    gyr.noise_perf=BMI2_PERF_OPT_MODE;
    gyr.filter_perf=BMI2_PERF_OPT_MODE;
    uint8_t sensors[]={BMI2_ACCEL,BMI2_GYRO};
    return bmi2_set_sensor_config(c,2,&d)==BMI2_OK &&
        bmi270_sensor_enable(sensors,2,&d)==BMI2_OK &&
        bmi2_set_adv_power_save(BMI2_DISABLE,&d)==BMI2_OK;
}

bool checkNode(int slot, const char* stage) {
    auto& d=nodes[slot].dev;
    uint8_t chip=255, status=255, err=255, power=0;
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    const bool read=bmi2_get_regs(BMI2_CHIP_ID_ADDR,&chip,1,&d)==BMI2_OK &&
        bmi2_get_regs(BMI2_INTERNAL_STATUS_ADDR,&status,1,&d)==BMI2_OK &&
        bmi2_get_regs(0x02,&err,1,&d)==BMI2_OK &&
        bmi2_get_regs(BMI2_PWR_CTRL_ADDR,&power,1,&d)==BMI2_OK &&
        bmi2_get_sensor_config(c,2,&d)==BMI2_OK;
    const auto& a=c[0].cfg.acc;
    const auto& g=c[1].cfg.gyr;
    const bool ok=read && chip==BMI270_CHIP_ID && (status&0x0f)==1 && err==0 && (power&6)==6 &&
        a.odr==BMI2_ACC_ODR_100HZ && a.range==BMI2_ACC_RANGE_4G &&
        a.bwp==BMI2_ACC_NORMAL_AVG4 && a.filter_perf==BMI2_PERF_OPT_MODE &&
        g.odr==BMI2_GYR_ODR_100HZ && g.range==BMI2_GYR_RANGE_500 &&
        g.bwp==BMI2_GYR_NORMAL_MODE && g.noise_perf==BMI2_PERF_OPT_MODE &&
        g.filter_perf==BMI2_PERF_OPT_MODE;
    Serial.printf("I,%s,%d,%u,%u,%u,%d\n",stage,slot,unsigned(chip),unsigned(status),unsigned(err),int(ok));
    return ok;
}

bool initialize(int slot) {
    Node& n=nodes[slot];
    n.dev=bmi2_dev{};
    n.dev.intf=BMI2_SPI_INTF;
    n.dev.intf_ptr=&n.port;
    n.dev.read=tungSpiRead;
    n.dev.write=tungSpiWrite;
    n.dev.delay_us=tungSpiDelay;
    n.dev.read_write_len=16;
    const int result=bmi270_init(&n.dev);
    if (result!=BMI2_OK) {
        Serial.printf("F,init,%d,%d\n",slot,result);
        return false;
    }
    if (!configure(n.dev)) {
        Serial.printf("F,configure,%d\n",slot);
        return false;
    }
    return checkNode(slot,"pre");
}

void finish(const char* reason, int slot=-1) {
    phase=-1;
    Serial.printf("E,%s,%s,%d,%" PRIu32 ",%" PRIu32 "\n",session,reason,slot,nodes[0].seq,nodes[1].seq);
}

void startPhase(int next) {
    phase=next;
    phase_start=now();
    if (next==1) for (auto& n:nodes) n.last_good=phase_start;
    Serial.printf("P,%d,%" PRIu32 "\n",phase,PHASE_US[phase]/1000);
}

bool probeOneCs(uint8_t cs) {
    nodes[0].port={&bus,cs,SPI_HZ};
    const bool ok=initialize(0);
    Serial.printf("CS_PROBE,GPIO%u,%s\n",unsigned(cs),ok?"OK":"FAIL");
    return ok;
}

void probeCs(const char* digits) {
    if (strcmp(digits,"ALL")==0) {
        unsigned passed=0,failed=0;
        for (uint8_t cs:tung_pins::CS) {
            if (probeOneCs(cs)) ++passed;
            else ++failed;
        }
        Serial.printf("CS_PROBE_SUMMARY,OK=%u,FAIL=%u\n",passed,failed);
        return;
    }
    // Only probe configured chip selects; never drive shared SPI or power pins.
    const size_t len=strlen(digits);
    if ((len==1 || len==2) && std::isdigit(static_cast<unsigned char>(digits[0])) &&
        (len==1 || std::isdigit(static_cast<unsigned char>(digits[1])))) {
        const unsigned pin=len==1?digits[0]-'0':10*(digits[0]-'0')+digits[1]-'0';
        for (uint8_t cs:tung_pins::CS) {
            if (pin!=cs) continue;
            probeOneCs(cs);
            return;
        }
    }
    Serial.println("CS_PROBE,INVALID_GPIO");
}

void handle(const char* cmd) {
    if (phase>=0) {
        if (strcmp(cmd,"STOP")==0) finish("stopped");
        return;
    }
    if (strncmp(cmd,"PROBE,",6)==0) { probeCs(cmd+6); return; }
    // Command: PAIR,<two node digits>,<eight hex characters>.
    if (strlen(cmd)!=16 || strncmp(cmd,"PAIR,",5)!=0 || cmd[7]!=',') return;
    bool supported=false;
    for (const auto& code:PAIR_CODES) {
        if (strncmp(cmd+5,code,2)==0) { supported=true; break; }
    }
    if (!supported) return;
    for (const char* p=cmd+8; *p; ++p) if (!std::isxdigit(static_cast<unsigned char>(*p))) return;
    memcpy(session,cmd+8,sizeof(session));
    const int node_ids[]={cmd[5]-'0',cmd[6]-'0'};
    for (int i=0;i<2;++i) {
        nodes[i].port={&bus,tung_pins::CS[node_ids[i]],SPI_HZ};
        nodes[i].seq=0;
    }
    Serial.printf("B,%s,%s,%d,%d,%u,%u\n",PROTOCOL,session,node_ids[0],node_ids[1],
        unsigned(nodes[0].port.cs),unsigned(nodes[1].port.cs));
    for (int i=0;i<2;++i) if (!initialize(i)) { finish("init_failed",i); return; }
    startPhase(0);
}

void pollCommands() {
    static char buffer[24];
    static size_t used=0;
    static bool overflow=false;
    while (Serial.available()) {
        const int c=Serial.read();
        if (c=='\r') continue;
        if (c=='\n') {
            if (!overflow && used) { buffer[used]=0; handle(buffer); }
            used=0;
            overflow=false;
        } else if (used<sizeof(buffer)-1 && !overflow) buffer[used++]=char(c);
        else overflow=true;
    }
}

bool sample(int slot) {
    Node& n=nodes[slot];
    uint8_t status=0;
    const uint64_t t=now();
    if (bmi2_get_regs(BMI2_STATUS_ADDR,&status,1,&n.dev)!=BMI2_OK || status==255) {
        finish("status_error",slot);
        return false;
    }
    if ((status&0xc0)==0xc0) {
        bmi2_sens_data d={};
        if (bmi2_get_sensor_data(&d,&n.dev)!=BMI2_OK) {
            finish("data_error",slot);
            return false;
        }
        n.last_good=now();
        Serial.printf("D,%d,%" PRIu32 ",%d,%" PRIu64 ",%u,%d,%d,%d,%d,%d,%d\n",
            slot,++n.seq,phase,t,unsigned(d.sens_time&0xffffff),
            d.acc.x,d.acc.y,d.acc.z,d.gyr.x,d.gyr.y,d.gyr.z);
    } else if (t-n.last_good>NO_DATA_US) {
        finish("no_data",slot);
        return false;
    }
    return true;
}
} // namespace

void setup() {
    Serial.begin(BAUD);
    // Deselect all planned nodes before the first SPI clock, including the six not under test.
    for (uint8_t cs:tung_pins::CS) {
        pinMode(cs,OUTPUT);
        digitalWrite(cs,HIGH);
    }
    bus.begin(tung_pins::SCK,tung_pins::MISO,tung_pins::MOSI,-1);
    Serial.printf("R,%s\n",PROTOCOL);
}

void loop() {
    pollCommands();
    if (phase>=0 && now()-phase_start>=PHASE_US[phase]) {
        if (phase<4) startPhase(phase+1);
        else {
            for (int i=0;i<2;++i) {
                if (!checkNode(i,"post")) { finish("postflight_failed",i); return; }
            }
            finish("duration");
        }
    }
    if (phase>=1 && sample(0)) sample(1);
    delay(1);
}

// B5.0 isolated one-SPI functional pilot. ASCII, no CRC, no bias correction/AHRS.
#include <Arduino.h>
#include <SPI.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <inttypes.h>
#include "esp_timer.h"
#include "esp_system.h"
#include "bmi270.h"
#include "spi_port.h"

// J1 GPIO10–13 match the module order: MISO, MOSI, SCK, CS.
constexpr int PIN_CS=13, PIN_MOSI=11, PIN_SCK=12, PIN_MISO=10;
constexpr uint32_t SPI_HZ=1000000, SERIAL_BAUD=115200;
constexpr uint8_t PILOT_ERR_REG_ADDR=0x02; // BMI270 ERR_REG (datasheet register map).
constexpr uint64_t WAIT_US=3000000, RUN_US=20000000, NO_DATA_US=1000000;
const char* PILOT_FW="bmi270_spi_one_pilot_v2";
SPIClass sensorSpi(FSPI);
TungSpiPort port={&sensorSpi,PIN_CS,SPI_HZ};
bmi2_dev bmi={};
bool ready=false;
int node_id=-1;
uint32_t boot_id=0, samples=0, read_errors=0, rails=0;
uint64_t phase_start=0, first_read=0, last_read=0, last_fresh=0, last_progress=0;
enum PilotPhase { IDLE, WAIT_STATIC, STATIC_RUN };
PilotPhase phase=IDLE;
double means[7]={};
uint64_t nowUs(){return uint64_t(esp_timer_get_time());}

void errorEvent(const char* code,int result=0) {
    Serial.printf("# {\"event\":\"error\",\"fw\":\"%s\",\"code\":\"%s\",\"api_result\":%d}\n",PILOT_FW,code,result);
}
bool apiOK(int8_t result,const char* code) {
    if(result==BMI2_OK)return true;
    errorEvent(code,result);return false;
}

bool readback() {
    bmi2_sens_config cfg[2]={};cfg[0].type=BMI2_ACCEL;cfg[1].type=BMI2_GYRO;
    uint8_t power=0;
    if(bmi2_get_sensor_config(cfg,2,&bmi)!=BMI2_OK ||
       bmi2_get_regs(BMI2_PWR_CTRL_ADDR,&power,1,&bmi)!=BMI2_OK)return false;
    return cfg[0].cfg.acc.odr==BMI2_ACC_ODR_100HZ && cfg[0].cfg.acc.range==BMI2_ACC_RANGE_4G &&
        cfg[0].cfg.acc.bwp==BMI2_ACC_NORMAL_AVG4 && cfg[0].cfg.acc.filter_perf==BMI2_PERF_OPT_MODE &&
        cfg[1].cfg.gyr.odr==BMI2_GYR_ODR_100HZ && cfg[1].cfg.gyr.range==BMI2_GYR_RANGE_500 &&
        cfg[1].cfg.gyr.bwp==BMI2_GYR_NORMAL_MODE && cfg[1].cfg.gyr.noise_perf==BMI2_PERF_OPT_MODE &&
        cfg[1].cfg.gyr.filter_perf==BMI2_PERF_OPT_MODE && (power&0x06)==0x06;
}

bool configure() {
    bmi2_sens_config cfg[2]={};cfg[0].type=BMI2_ACCEL;cfg[1].type=BMI2_GYRO;
    if(!apiOK(bmi2_get_sensor_config(cfg,2,&bmi),"get_config"))return false;
    cfg[0].cfg.acc.odr=BMI2_ACC_ODR_100HZ;cfg[0].cfg.acc.range=BMI2_ACC_RANGE_4G;
    cfg[0].cfg.acc.bwp=BMI2_ACC_NORMAL_AVG4;cfg[0].cfg.acc.filter_perf=BMI2_PERF_OPT_MODE;
    cfg[1].cfg.gyr.odr=BMI2_GYR_ODR_100HZ;cfg[1].cfg.gyr.range=BMI2_GYR_RANGE_500;
    cfg[1].cfg.gyr.bwp=BMI2_GYR_NORMAL_MODE;cfg[1].cfg.gyr.noise_perf=BMI2_PERF_OPT_MODE;
    cfg[1].cfg.gyr.filter_perf=BMI2_PERF_OPT_MODE;
    uint8_t sensors[]={BMI2_ACCEL,BMI2_GYRO};
    return apiOK(bmi2_set_sensor_config(cfg,2,&bmi),"set_config") &&
        apiOK(bmi270_sensor_enable(sensors,2,&bmi),"enable_sensors") &&
        apiOK(bmi2_set_adv_power_save(BMI2_DISABLE,&bmi),"disable_aps") && readback();
}

void info(const char* event) {
    uint8_t chip=0,status=0,err=255;
    if(ready) {
        if(bmi2_get_regs(BMI2_CHIP_ID_ADDR,&chip,1,&bmi)!=BMI2_OK ||
           bmi2_get_regs(BMI2_INTERNAL_STATUS_ADDR,&status,1,&bmi)!=BMI2_OK ||
           bmi2_get_regs(PILOT_ERR_REG_ADDR,&err,1,&bmi)!=BMI2_OK ||
           chip!=BMI270_CHIP_ID || (status&0x0f)!=1 || err!=0 || !readback())ready=false;
    }
    Serial.printf("# {\"event\":\"%s\",\"fw\":\"%s\",\"boot_id\":%u,\"bus\":\"SPI\","
        "\"ready\":%s,\"chip_id\":%u,\"internal_status\":%u,\"err_reg\":%u,\"node_id\":%d,"
        "\"spi_hz\":%u,\"spi_mode\":0,\"cs\":%d,\"mosi\":%d,\"sck\":%d,\"miso\":%d,"
        "\"serial_baud\":115200,\"odr_hz\":100,\"accel_range_g\":4,\"gyro_range_dps\":500,"
        "\"accel_counts_per_g\":8192,\"gyro_counts_per_dps\":65.536,\"bias_correction\":false,"
        "\"sensorapi_commit\":\"41129fcfe39c583ee5462d79195741945d51c1fe\"}\n",
        event,PILOT_FW,boot_id,ready?"true":"false",chip,status,err,node_id,SPI_HZ,
        PIN_CS,PIN_MOSI,PIN_SCK,PIN_MISO);
}

void initialize() {
    ready=false;node_id=-1;bmi=bmi2_dev{};
    bmi.intf=BMI2_SPI_INTF;bmi.intf_ptr=&port;bmi.read=tungSpiRead;bmi.write=tungSpiWrite;
    bmi.delay_us=tungSpiDelay;bmi.read_write_len=16;bmi.config_file_ptr=nullptr;
    if(apiOK(bmi270_init(&bmi),"bmi270_init") && configure())ready=true;
    info("ready");
}

void endRun(const char* reason) {
    phase=IDLE;
    const double span=samples>1?double(last_read-first_read)*1e-6:0.;
    Serial.printf("# {\"event\":\"run_end\",\"fw\":\"%s\",\"boot_id\":%u,\"node_id\":%d,"
        "\"reason\":\"%s\",\"records\":%u,\"read_errors\":%u,\"raw_rail_values\":%u,"
        "\"span_s\":%.6f,\"host_read_hz\":%.6f,\"mean_acc_g\":[%.7f,%.7f,%.7f],"
        "\"mean_gyro_dps\":[%.7f,%.7f,%.7f],\"mean_acc_norm_g\":%.7f}\n",
        PILOT_FW,boot_id,node_id,reason,samples,read_errors,rails,span,
        span>0?(samples-1)/span:0.,means[0],means[1],means[2],means[3],means[4],means[5],means[6]);
    Serial.println("# Ket thuc. Day la kiem chuc nang, chua ket luan accuracy/bias dat. Doi script dong cong truoc khi rut nguon.");
}

void command(const char* line) {
    if(strcmp(line,"STOP")==0) {
        if(phase!=IDLE)endRun("stopped");
        return;
    }
    if(phase!=IDLE){errorEvent("busy");return;}
    if(strcmp(line,"INFO")==0){info("info");return;}
    if(strcmp(line,"INIT")==0){initialize();return;}
    if(strlen(line)==2 && line[0]=='N' && line[1]>='0' && line[1]<='7') {
        node_id=line[1]-'0';
        Serial.printf("# {\"event\":\"node_selected\",\"fw\":\"%s\",\"boot_id\":%u,\"node_id\":%d}\n",PILOT_FW,boot_id,node_id);
        return;
    }
    if(strcmp(line,"STATIC")==0) {
        info("preflight");
        if(!ready || node_id<0){errorEvent("need_ready_and_node_label");return;}
        samples=read_errors=rails=0;first_read=last_read=0;
        memset(means,0,sizeof(means));
        phase=WAIT_STATIC;phase_start=nowUs();
        Serial.printf("# {\"event\":\"wait_static\",\"fw\":\"%s\",\"boot_id\":%u,\"node_id\":%d,\"wait_ms\":3000,\"duration_ms\":20000}\n",PILOT_FW,boot_id,node_id);
        Serial.println("# CHO 3 GIAY. Dat module yen tren ban, khong cham module/day khi dang do.");
        return;
    }
    errorEvent("unknown_command");
}

void pollCommands() {
    static char buffer[24];static size_t used=0;static bool overflow=false;
    while(Serial.available()) {
        const int c=Serial.read();if(c=='\r')continue;
        if(c=='\n') {
            if(overflow)errorEvent("command_too_long");
            else if(used){buffer[used]=0;command(buffer);}
            used=0;overflow=false;
        } else if(used<sizeof(buffer)-1 && !overflow)buffer[used++]=char(c);
        else overflow=true;
    }
}

void setup() {
    Serial.begin(SERIAL_BAUD);delay(1000);boot_id=esp_random();
    Serial.printf("# {\"event\":\"boot\",\"fw\":\"%s\",\"boot_id\":%u}\n",PILOT_FW,boot_id);
    pinMode(PIN_CS,OUTPUT);digitalWrite(PIN_CS,HIGH);
    sensorSpi.begin(PIN_SCK,PIN_MISO,PIN_MOSI,PIN_CS);
    initialize();
    Serial.println("# San sang lenh: INFO, N0..N7, STATIC, STOP, INIT. Chua co test nao tu dong chay.");
}

void loop() {
    pollCommands();uint64_t now=nowUs();
    if(phase==WAIT_STATIC && now-phase_start>=WAIT_US) {
        phase=STATIC_RUN;phase_start=last_fresh=last_progress=now;
        Serial.printf("# {\"event\":\"run_begin\",\"fw\":\"%s\",\"boot_id\":%u,\"node_id\":%d,\"duration_ms\":20000}\n",PILOT_FW,boot_id,node_id);
        Serial.println("# DANG DO 20 GIAY. Khong cham module/day. Cho SAVED tu script.");
    }
    if(phase==STATIC_RUN) {
        if(now-phase_start>=RUN_US){info("postflight");endRun(ready?"duration":"postflight_failed");}
        else {
            uint8_t status=0;const uint64_t read_begin=nowUs();
            const int8_t result=bmi2_get_regs(BMI2_STATUS_ADDR,&status,1,&bmi);
            if(result!=BMI2_OK || status==255) {
                ++read_errors;ready=false;errorEvent("status_read_invalid",result);endRun("read_error");
            } else if((status&0xc0)==0xc0) {
                bmi2_sens_data data={};
                const int8_t result_data=bmi2_get_sensor_data(&data,&bmi);
                if(result_data!=BMI2_OK) {
                    ++read_errors;ready=false;errorEvent("data_read",result_data);endRun("read_error");
                } else {
                    const int16_t raw[]={data.acc.x,data.acc.y,data.acc.z,data.gyr.x,data.gyr.y,data.gyr.z};
                    ++samples;if(samples==1)first_read=read_begin;last_read=read_begin;last_fresh=nowUs();
                    double v[7];for(int i=0;i<6;++i){v[i]=raw[i]/(i<3?8192.:65.536);if(raw[i]==-32768 || raw[i]==32767)++rails;}
                    v[6]=sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);
                    for(int i=0;i<7;++i)means[i]+=(v[i]-means[i])/samples;
                    Serial.printf("D,%d,%u,%" PRIu64 ",%u,%d,%d,%d,%d,%d,%d\n",node_id,samples,read_begin,
                        unsigned(data.sens_time&0xffffff),raw[0],raw[1],raw[2],raw[3],raw[4],raw[5]);
                }
            }
            now=nowUs();
            if(phase==STATIC_RUN && now-last_fresh>NO_DATA_US){ready=false;endRun("no_data");}
            if(phase==STATIC_RUN && now-last_progress>=5000000) {
                Serial.printf("# Dang do: %u mau. Tiep tuc giu yen.\n",samples);last_progress=now;
            }
        }
    }
    delay(1);
}

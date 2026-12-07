// B4.4: one physical I2C BMI270, seven explicit OFFLINE slots. No SPI yet.
#include <Arduino.h>
#include <Wire.h>
#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
#include "esp_timer.h"
#include "esp_system.h"
#include "bmi270.h"
#include "event_encoder.h"

constexpr uint32_t BAUD=460800;
constexpr uint64_t CAL_US=60000000, WAIT_US=3000000;
const char* FW="bmi270_crc_i2c_one_v2";
const char* API_REV="41129fcfe39c583ee5462d79195741945d51c1fe";
uint8_t address=0x68;
bmi2_dev bmi={};
bool sensor_ready=false, config_ok=false, bias_ready=false, bias_verified=false;
uint8_t internal_status=0;
uint32_t boot_id=0, event_seq=0, frame_seq=0, read_seq=0;
char session_id[33]={};
double bias[3]={};
enum Phase { IDLE, WAIT_BIAS, BIAS, WAIT_VERIFY, VERIFY, RUN };
Phase phase=IDLE;
uint64_t phase_start=0,last_progress=0,last_fresh=0,last_emit=0,run_start=0;
uint32_t run_seconds=60, frames_sent=0, valid_sent=0, read_errors=0, tx_failures=0;
uint32_t cal_count=0;
double means[7]={}, m2[7]={};
static char json_buffer[tung8::kMaxJson+1];
static uint8_t event_wire[tung8::kEventWire];

uint64_t nowUs(){return uint64_t(esp_timer_get_time());}
bool event(const char* fields,...) {
    const int prefix=snprintf(json_buffer,sizeof(json_buffer),"{\"session_id\":\"%s\",",session_id);
    if(prefix<0 || size_t(prefix)>=sizeof(json_buffer)) return false;
    va_list args;va_start(args,fields);
    const int result=vsnprintf(json_buffer+prefix,sizeof(json_buffer)-size_t(prefix),fields,args);
    va_end(args);
    if(result<0 || size_t(result)>=sizeof(json_buffer)-size_t(prefix)) return false;
    const size_t len=tung8::encodeEvent(event_seq++,boot_id,nowUs(),false,json_buffer,event_wire,sizeof(event_wire));
    return len && Serial.write(event_wire,len)==len;
}
void error(const char* code){event("\"event\":\"error\",\"code\":\"%s\"}",code);}
int8_t busRead(uint8_t reg,uint8_t* data,uint32_t len,void* ctx){
    const uint8_t a=*static_cast<uint8_t*>(ctx);
    Wire.beginTransmission(a);Wire.write(reg);
    if(Wire.endTransmission(false)!=0) return -1;
    if(Wire.requestFrom(a,size_t(len),true)!=len) return -1;
    for(uint32_t i=0;i<len;++i)data[i]=uint8_t(Wire.read());
    return 0;
}
int8_t busWrite(uint8_t reg,const uint8_t* data,uint32_t len,void* ctx){
    Wire.beginTransmission(*static_cast<uint8_t*>(ctx));Wire.write(reg);
    if(Wire.write(data,len)!=len){Wire.endTransmission();return -1;}
    return Wire.endTransmission()==0?0:-1;
}
void busDelay(uint32_t us,void* ctx){
    (void)ctx;if(us>=1000)delay(us/1000);if(us%1000)delayMicroseconds(us%1000);
}
bool apiOK(int8_t result,const char* code){if(result==BMI2_OK)return true;error(code);return false;}
bool readback(){
    bmi2_sens_config c[2]={};c[0].type=BMI2_ACCEL;c[1].type=BMI2_GYRO;
    if(bmi2_get_sensor_config(c,2,&bmi)!=BMI2_OK)return false;
    uint8_t power=0;
    if(bmi2_get_regs(0x7D,&power,1,&bmi)!=BMI2_OK)return false;
    return c[0].cfg.acc.odr==BMI2_ACC_ODR_100HZ && c[0].cfg.acc.range==BMI2_ACC_RANGE_4G &&
        c[0].cfg.acc.bwp==BMI2_ACC_NORMAL_AVG4 && c[0].cfg.acc.filter_perf==BMI2_PERF_OPT_MODE &&
        c[1].cfg.gyr.odr==BMI2_GYR_ODR_100HZ && c[1].cfg.gyr.range==BMI2_GYR_RANGE_500 &&
        c[1].cfg.gyr.bwp==BMI2_GYR_NORMAL_MODE && c[1].cfg.gyr.noise_perf==BMI2_PERF_OPT_MODE &&
        c[1].cfg.gyr.filter_perf==BMI2_PERF_OPT_MODE && (power&0x06)==0x06;
}
bool configure(){
    bmi2_sens_config c[2]={};c[0].type=BMI2_ACCEL;c[1].type=BMI2_GYRO;
    if(!apiOK(bmi2_get_sensor_config(c,2,&bmi),"get_config"))return false;
    c[0].cfg.acc.odr=BMI2_ACC_ODR_100HZ;c[0].cfg.acc.range=BMI2_ACC_RANGE_4G;
    c[0].cfg.acc.bwp=BMI2_ACC_NORMAL_AVG4;c[0].cfg.acc.filter_perf=BMI2_PERF_OPT_MODE;
    c[1].cfg.gyr.odr=BMI2_GYR_ODR_100HZ;c[1].cfg.gyr.range=BMI2_GYR_RANGE_500;
    c[1].cfg.gyr.bwp=BMI2_GYR_NORMAL_MODE;c[1].cfg.gyr.noise_perf=BMI2_PERF_OPT_MODE;
    c[1].cfg.gyr.filter_perf=BMI2_PERF_OPT_MODE;
    if(!apiOK(bmi2_set_sensor_config(c,2,&bmi),"set_config"))return false;
    uint8_t sensors[]={BMI2_ACCEL,BMI2_GYRO};
    if(!apiOK(bmi270_sensor_enable(sensors,2,&bmi),"enable"))return false;
    if(!apiOK(bmi2_set_adv_power_save(BMI2_DISABLE,&bmi),"disable_aps"))return false;
    busDelay(450,nullptr);return readback();
}
void info(const char* name){
    event("\"event\":\"%s\",\"firmware\":\"%s\",\"sensorapi_commit\":\"%s\","
          "\"sensor_ready\":%s,\"config_ok\":%s,\"chip_id\":%u,\"internal_status\":%u,"
          "\"transport_baud\":460800,\"bus\":\"I2C\",\"i2c_hz\":100000,\"sda\":8,\"scl\":9,"
          "\"address\":104,\"odr_hz\":100,\"accel_range_g\":4,\"gyro_range_dps\":500,"
          "\"accel_counts_per_g\":8192,\"gyro_counts_per_dps\":65.536,"
          "\"active_nodes\":[0],\"offline_nodes\":[1,2,3,4,5,6,7],"
          "\"raw_before_app_bias\":true,\"timestamp_kind\":\"mcu_read_begin_us_not_adc\"}",
          name,FW,API_REV,sensor_ready?"true":"false",config_ok?"true":"false",unsigned(bmi.chip_id),unsigned(internal_status));
}
// Returns fresh / not-ready / API failure. Timestamp immediately precedes data read.
int readFresh(bmi2_sens_data& d,uint64_t& timestamp,int8_t& api_result){
    uint8_t status=0;timestamp=nowUs();
    api_result=bmi2_get_regs(0x03,&status,1,&bmi);
    if(api_result!=BMI2_OK)return -1;
    if((status&0xC0)!=0xC0)return 0;
    timestamp=nowUs();api_result=bmi2_get_sensor_data(&d,&bmi);
    return api_result==BMI2_OK?1:-1;
}
void beginCal(bool verify){
    if(!sensor_ready || !config_ok || !session_id[0]){error("not_ready_for_calibration");return;}
    if(verify && !bias_ready){error("bias_required");return;}
    if(!verify){bias_ready=false;for(double& v:bias)v=0;}
    bias_verified=false;cal_count=0;
    for(unsigned i=0;i<7;++i){means[i]=0;m2[i]=0;}
    phase=verify?WAIT_VERIFY:WAIT_BIAS;phase_start=nowUs();last_progress=phase_start;
    event("\"event\":\"measure_begin\",\"kind\":\"%s\",\"wait_s\":3,\"duration_s\":60}",verify?"verify":"bias");
}
void finishCal(){
    const bool verify=phase==VERIFY;phase=IDLE;
    if(cal_count<2){error("too_few_calibration_samples");return;}
    double sd[7]={};for(unsigned k=0;k<7;++k)sd[k]=sqrt(m2[k]/(cal_count-1));
    const bool still=sd[3]<0.1 && sd[4]<0.1 && sd[5]<0.1 && sd[6]<0.01 &&
        fabs(means[3])<1 && fabs(means[4])<1 && fabs(means[5])<1 && fabs(means[6]-1)<0.03;
    if(!verify && still){for(unsigned k=0;k<3;++k)bias[k]=means[k+3];bias_ready=true;}
    double residual[3]={};for(unsigned k=0;k<3;++k)residual[k]=means[k+3]-bias[k];
    if(verify)bias_verified=still && fabs(residual[0])<.05 && fabs(residual[1])<.05 && fabs(residual[2])<.05;
    event("\"event\":\"%s\",\"pass\":%s,\"count\":%" PRIu32 ",\"duration_s\":60,"
          "\"stillness_gate\":%s,\"bias_dps\":[%.9f,%.9f,%.9f],"
          "\"residual_dps\":[%.9f,%.9f,%.9f],\"gyro_std_dps\":[%.9f,%.9f,%.9f],"
          "\"acc_norm_mean_g\":%.9f,\"acc_norm_std_g\":%.9f,\"target_dps\":0.05}",
          verify?"bias_verified":"bias_updated",(verify?bias_verified:bias_ready)?"true":"false",cal_count,
          still?"true":"false",bias[0],bias[1],bias[2],residual[0],residual[1],residual[2],
          sd[3],sd[4],sd[5],means[6],sd[6]);
}
void stopRun(const char* reason){
    phase=IDLE;
    event("\"event\":\"run_end\",\"reason\":\"%s\",\"frames_sent\":%" PRIu32 ","
          "\"valid_n0_sent\":%" PRIu32 ",\"read_errors\":%" PRIu32 ",\"tx_failures\":%" PRIu32 ","
          "\"start_us\":%" PRIu64 ",\"end_us\":%" PRIu64 "}",
          reason,frames_sent,valid_sent,read_errors,tx_failures,run_start,nowUs());
}
void startRun(uint32_t seconds){
    if(!session_id[0] || !bias_verified || !sensor_ready){error("verified_bias_required");return;}
    config_ok=readback();if(!config_ok){error("config_changed");return;}
    frame_seq=0;read_seq=0;frames_sent=0;valid_sent=0;read_errors=0;tx_failures=0;
    run_seconds=seconds;
    if(!event("\"event\":\"run_start\",\"requested_seconds\":%" PRIu32 ","
              "\"active_nodes\":[0],\"bias_dps\":[%.9f,%.9f,%.9f],\"raw_before_app_bias\":true}",
              seconds,bias[0],bias[1],bias[2]))return;
    Serial.flush();run_start=nowUs();last_fresh=run_start;last_emit=run_start;phase=RUN;
}
void command(const char* text){
    if(strcmp(text,"STOP")==0){
        if(phase==RUN)stopRun("stopped");
        else {phase=IDLE;event("\"event\":\"idle\"}");}
        return;
    }
    if(strcmp(text,"HELLO")==0){info("info");return;}
    if(phase!=IDLE){error("busy");return;}
    if(strncmp(text,"OPEN ",5)==0){
        if(strlen(text+5)!=32){error("bad_session_id");return;}
        for(unsigned i=5;i<37;++i)if(!((text[i]>='0'&&text[i]<='9')||(text[i]>='a'&&text[i]<='f'))){error("bad_session_id");return;}
        memcpy(session_id,text+5,32);session_id[32]=0;bias_ready=false;bias_verified=false;
        config_ok=sensor_ready && readback();info("session");return;
    }
    if(strcmp(text,"BIAS")==0){beginCal(false);return;}
    if(strcmp(text,"VERIFY")==0){beginCal(true);return;}
    if(strncmp(text,"START ",6)==0){
        const char* p=text+6;if(!*p){error("bad_duration");return;}
        for(const char* c=p;*c;++c)if(*c<'0'||*c>'9'){error("bad_duration");return;}
        const unsigned long seconds=strtoul(p,nullptr,10);
        if(seconds<1 || seconds>600){error("bad_duration");return;}
        startRun(uint32_t(seconds));return;
    }
    error("unknown_command");
}
void setup(){
    Serial.begin(BAUD);delay(1000);boot_id=esp_random();
    const uint8_t delimiter=0;Serial.write(&delimiter,1);
    Wire.begin(8,9,100000);Wire.setTimeOut(20);
    bmi.intf=BMI2_I2C_INTF;bmi.intf_ptr=&address;bmi.read=busRead;bmi.write=busWrite;
    bmi.delay_us=busDelay;bmi.read_write_len=16;bmi.config_file_ptr=nullptr;
    if(!apiOK(bmi270_init(&bmi),"bmi270_init"))return;
    if(!apiOK(bmi2_get_regs(0x21,&internal_status,1,&bmi),"internal_status"))return;
    if((internal_status&15)!=1){error("config_image_not_initialized");return;}
    config_ok=configure();if(!config_ok){error("configuration_readback");return;}
    delay(100);sensor_ready=true;info("ready");
}
void loop(){
    static char line[96];static size_t used=0;static bool dropping=false;
    while(Serial.available()){
        const char c=char(Serial.read());
        if(c=='\r')continue;
        if(c=='\n'){
            if(dropping){error("command_too_long");dropping=false;used=0;}
            else {line[used]=0;if(used)command(line);used=0;}
        } else if(!dropping){if(used+1<sizeof(line))line[used++]=c;else dropping=true;}
    }
    uint64_t now=nowUs();
    if(phase==WAIT_BIAS || phase==WAIT_VERIFY){
        if(now-phase_start>=WAIT_US){phase=phase==WAIT_BIAS?BIAS:VERIFY;phase_start=now;last_fresh=now;}
    }
    if(phase==BIAS || phase==VERIFY){
        if(now-phase_start>=CAL_US)finishCal();
        else {
            bmi2_sens_data data={};uint64_t t=0;int8_t result=0;
            const int fresh=readFresh(data,t,result);
            if(fresh<0){phase=IDLE;error("calibration_read_error");}
            else if(fresh){
                last_fresh=t;
                double v[7]={data.acc.x/8192.,data.acc.y/8192.,data.acc.z/8192.,
                             data.gyr.x/65.536,data.gyr.y/65.536,data.gyr.z/65.536,0};
                v[6]=sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);++cal_count;
                for(unsigned k=0;k<7;++k){const double d=v[k]-means[k];means[k]+=d/cal_count;m2[k]+=d*(v[k]-means[k]);}
            } else if(now-last_fresh>1000000){phase=IDLE;error("calibration_no_data");}
        }
    }
    if((phase==WAIT_BIAS || phase==BIAS || phase==WAIT_VERIFY || phase==VERIFY) && now-last_progress>=1000000){
        last_progress=now;event("\"event\":\"progress\",\"kind\":\"%s\",\"count\":%" PRIu32 "}",
                              (phase==WAIT_VERIFY||phase==VERIFY)?"verify":"bias",cal_count);
    }
    if(phase==RUN){
        if(now-run_start>=uint64_t(run_seconds)*1000000)stopRun("duration");
        else {
            tung8::Frame f={};f.seq=frame_seq;f.boot_id=boot_id;f.t_frame_us=now;f.synthetic=false;
            for(unsigned i=0;i<8;++i){f.nodes[i].id=uint8_t(i);f.nodes[i].status=tung8::OFFLINE;f.nodes[i].t_read_us=now;}
            bmi2_sens_data d={};uint64_t timestamp=0;int8_t result=0;
            const int fresh=readFresh(d,timestamp,result);
            if(fresh || now-last_emit>=50000){
                tung8::Node& n=f.nodes[0];n.t_read_us=timestamp;n.read_seq=read_seq;
                n.status=fresh>0?tung8::OK:(fresh<0?tung8::IO_ERROR:tung8::NOT_READY);n.api_result=result;
                if(fresh>0){n.read_seq=++read_seq;n.sensor_time=uint32_t(d.sens_time)&0xffffffu;
                    n.axes[0]=d.acc.x;n.axes[1]=d.acc.y;n.axes[2]=d.acc.z;
                    n.axes[3]=d.gyr.x;n.axes[4]=d.gyr.y;n.axes[5]=d.gyr.z;last_fresh=timestamp;}
                uint8_t wire[tung8::kMaxWire];const size_t length=tung8::encode(f,wire,sizeof(wire));
                if(!length || Serial.write(wire,length)!=length){++tx_failures;stopRun("tx_error");}
                else {++frame_seq;++frames_sent;if(fresh>0)++valid_sent;last_emit=now;}
                if(fresh<0){++read_errors;if(phase==RUN)stopRun("read_error");}
            }
            // I2C and Serial calls consume time: last_fresh can be newer than the
            // loop-start 'now'. Reusing it here underflows uint64_t and falsely
            // stops a healthy run after its first packet. Take a post-I/O time.
            const uint64_t timeout_now=nowUs();
            if(phase==RUN && timeout_now>=last_fresh && timeout_now-last_fresh>1000000)
                stopRun("no_data");
        }
    }
    delay(1);
}

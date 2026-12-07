// HOST MOCK ONLY: actual main.cpp, mocked Arduino/Wire/clock/Bosch calls.
// Output intentionally uses hardware-claim flags to test the live receiver contract.
// This does NOT execute Bosch SensorAPI or access a physical device.
#include "../src/main.cpp"
#include <cstdio>
#include <string>
MockSerial Serial;
MockWire Wire;
static uint64_t clock_us=0,last_data=0;
static bool fail_read=false;
static bool simulate_i2c_latency=false;
static bool starve_data=false;
static uint64_t last_adc_tick=0;
static bmi2_sens_config saved[2]={};
void delay(uint32_t ms){clock_us+=uint64_t(ms)*1000;}
void delayMicroseconds(uint32_t us){clock_us+=us;}
int64_t esp_timer_get_time(){return int64_t(clock_us);}
uint32_t esp_random(){return 0x1234abcd;}
extern "C" {
int8_t bmi270_init(bmi2_dev* dev){dev->chip_id=0x24;saved[0].type=BMI2_ACCEL;saved[1].type=BMI2_GYRO;return 0;}
int8_t bmi2_get_sensor_config(bmi2_sens_config* c,uint8_t n,bmi2_dev*){if(n!=2)return -1;memcpy(c,saved,sizeof(saved));return 0;}
int8_t bmi2_set_sensor_config(bmi2_sens_config* c,uint8_t n,bmi2_dev*){if(n!=2)return -1;memcpy(saved,c,sizeof(saved));return 0;}
int8_t bmi270_sensor_enable(const uint8_t*,uint8_t,bmi2_dev*){return 0;}
int8_t bmi2_set_adv_power_save(uint8_t,bmi2_dev*){return 0;}
int8_t bmi2_get_regs(uint8_t reg,uint8_t* p,uint16_t n,bmi2_dev*){
    if(simulate_i2c_latency && reg==0x03)clock_us+=150;
    if(fail_read && reg==0x03)return -1;
    if(n!=1)return -1;
    const bool fresh=!starve_data && (simulate_i2c_latency?clock_us/10000>last_adc_tick:clock_us-last_data>=10000);
    *p=reg==0x21?1:(reg==0x7D?6:(reg==0x03 && fresh?0xC0:0));return 0;
}
int8_t bmi2_get_sensor_data(bmi2_sens_data* data,bmi2_dev*){
    if(fail_read)return -1;
    if(simulate_i2c_latency)clock_us+=750;
    data->acc.x=20;data->acc.y=-15;data->acc.z=8192;
    data->gyr.x=-8;data->gyr.y=-24;data->gyr.z=-11;
    data->sens_time=uint32_t((clock_us*256/10000)&0xffffffu);last_data=clock_us;last_adc_tick=clock_us/10000;return 0;
}
}
void send(const char* command){for(const char* c=command;*c;++c)Serial.incoming.push_back(uint8_t(*c));Serial.incoming.push_back('\n');loop();}
bool untilIdle(uint64_t max_us){const uint64_t end=clock_us+max_us;while(phase!=IDLE && clock_us<end)loop();return phase==IDLE;}
int main(int argc,char** argv){
    const std::string mode=argc>1?argv[1]:"normal";
    simulate_i2c_latency=mode=="read_latency" || mode=="read_latency_60" || mode=="no_data_latency";
    setup();if(!sensor_ready)return 10;
    send("STOP");send("HELLO");send("OPEN 0123456789abcdef0123456789abcdef");
    send("BIAS");if(!untilIdle(65000000)||!bias_ready)return 11;
    send("VERIFY");if(!untilIdle(65000000)||!bias_verified)return 12;
    send(mode=="read_latency_60"?"START 60":"START 2");
    const uint64_t end=clock_us+(mode=="read_latency_60"?61000000:3000000);
    while(phase!=IDLE && clock_us<end){
        if(mode=="read_error" && frames_sent>=50)fail_read=true;
        if(mode=="no_data_latency" && valid_sent>=50)starve_data=true;
        if(mode=="reset" && frames_sent>=50){++boot_id;phase=IDLE;info("ready");}
        if(mode=="stopped" && frames_sent>=50)send("STOP");
        loop();
    }
    if(phase!=IDLE)return 13;
    return std::fwrite(Serial.output.data(),1,Serial.output.size(),stdout)==Serial.output.size()?0:14;
}

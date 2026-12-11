// HOST EMULATOR ONLY. Actual pilot + actual vendored Bosch C code; no ESP32/device.
#include "../spi_one_pilot/src/main.cpp"
#include <cassert>
#include <string>
#include <cstdio>
PilotSerial Serial;
static uint64_t clock_us=0,last_sample=0;
static uint8_t registers_[256]={};
static bool disconnected=false,starved=false;
static int low_edges=0,high_edges=0;
void delay(uint32_t ms){clock_us+=uint64_t(ms)*1000;}
void delayMicroseconds(uint32_t us){clock_us+=us;}
void pinMode(int pin,int mode){assert(pin==10 && mode==OUTPUT);}
void digitalWrite(int pin,int state){assert(pin==10);if(state==LOW)++low_edges;else ++high_edges;}
int64_t esp_timer_get_time(){return int64_t(clock_us);}
uint32_t esp_random(){return 0x1234abcd;}
uint8_t chipRead(uint8_t address){
    if(disconnected)return 255;
    if(address==0x03)return !starved && (registers_[0x7d]&6)==6 && clock_us-last_sample>=10000?0xc0:0;
    if(address==0x0c)last_sample=clock_us;
    if(address>=0x1c && address<=0x1e)return uint8_t((clock_us*256/10000)>>((address-0x1c)*8));
    return registers_[address];
}
void chipWrite(uint8_t address,uint8_t value){
    if(disconnected)return;
    registers_[address]=value;
    if(address==0x7e && value==0xb6){
        const uint8_t id=registers_[0];memset(registers_,0,sizeof(registers_));
        registers_[0]=id;registers_[0x7c]=1;registers_[0x11]=0x20;registers_[0x12]=8;
    }
    if(address==0x59 && value==1)registers_[0x21]=1;
}
void send(const std::string& text){for(char c:text)Serial.input.push_back(uint8_t(c));Serial.input.push_back('\n');loop();}
int main(int argc,char** argv){
    const std::string mode=argc>1?argv[1]:"normal";
    registers_[0]=mode=="wrong_chip"?0x42:0x24;
    setup();
    if(mode=="wrong_chip"){assert(!ready);send("N0");send("STATIC");assert(phase==IDLE);}
    else {
        assert(ready);
        if(mode=="bus_contract") {
            uint8_t id=0;const int old_low=low_edges,old_high=high_edges;
            assert(bmi2_get_regs(0,&id,1,&bmi)==BMI2_OK && id==0x24);
            assert(sensorSpi.tx.size()==3 && sensorSpi.tx[0]==0x80);
            assert(low_edges==old_low+1 && high_edges==old_high+1);
            assert(tungSpiRead(0,&id,1,nullptr)==-1);
            const uint8_t value=0x55;
            assert(bmi2_set_regs(0x60,&value,1,&bmi)==BMI2_OK && registers_[0x60]==value);
            assert(sensorSpi.tx.size()==2 && sensorSpi.tx[0]==0x60 && sensorSpi.tx[1]==0x55);
            return 0;
        }
        send("INFO");send("N0");send("STATIC");
        if(mode=="busy"){send("N7");assert(node_id==0);}
        if(mode=="no_data")starved=true;
        const uint64_t end=clock_us+25000000;
        while(phase!=IDLE && clock_us<end){
            if(mode=="unplug" && samples>=25)disconnected=true;
            if(mode=="stopped" && samples>=25)send("STOP");
            loop();
        }
        assert(phase==IDLE);
        if(mode=="normal" || mode=="busy"){assert(samples>1900 && samples<2100);assert(ready);}
        if(mode=="unplug"){assert(!ready && read_errors==1);}
        if(mode=="no_data"){assert(samples==0 && !ready);}
    }
    return fwrite(Serial.output.data(),1,Serial.output.size(),stdout)==Serial.output.size()?0:1;
}

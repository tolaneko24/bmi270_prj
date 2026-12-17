// Host emulator for actual firmware and vendored Bosch API, never a physical result.
#define TUNG_PAIR_TEST
#include "../src/spi_pair.cpp"
#include <cassert>
#include <cstdio>
#include <string>
PilotSerial Serial;
static uint64_t clock_us=0;
static int active_cs=-1;
// Header layout independent of firmware constants: catch accidental renumbering.
static constexpr int expected_cs[]={4,8,6,7,15,16,17,18};
static bool inactive[8]={};
static bool initialized_output[8]={};
static bool observed_select[8]={};
static bool probe_all=false;
static int expected_nodes[2]={0,2};

static int nodeForPin(int pin) {
    for (int i=0;i<8;++i) if (expected_cs[i]==pin) return i;
    assert(false && "Unexpected CS GPIO");
    return -1;
}
static void assertAllDeselected() {
    for (int i=0;i<8;++i) assert(initialized_output[i] && inactive[i]);
}
struct FakeChip { uint8_t regs[256]={}; uint64_t last_sample=0; };
static FakeChip chips[8];
static std::string mode;
static void set16(FakeChip& c,int reg,int value) {
    c.regs[reg]=uint8_t(value);
    c.regs[reg+1]=uint8_t(uint16_t(value)>>8);
}
void delay(uint32_t ms){clock_us+=uint64_t(ms)*1000;}
void delayMicroseconds(uint32_t us){clock_us+=us;}
void pinMode(int pin,int m) {
    assert(m==OUTPUT);
    initialized_output[nodeForPin(pin)]=true;
}
void digitalWrite(int pin,int state) {
    const int node=nodeForPin(pin);
    const int slot=probe_all?node:(node==expected_nodes[0]?0:(node==expected_nodes[1]?1:-1));
    if(state==LOW) {
        assert(active_cs==-1 && slot>=0 && slot<(probe_all?8:2));
        assertAllDeselected();
        active_cs=slot;
        inactive[node]=false;
        observed_select[slot]=true;
    } else {
        assert(active_cs==-1 || active_cs==slot);
        active_cs=-1;
        inactive[node]=true;
    }
}
int64_t esp_timer_get_time(){return int64_t(clock_us);}
uint8_t chipRead(uint8_t addr) {
    assert(active_cs>=0);
    if (mode=="disconnect" && active_cs==1 && nodes[1].seq>30) return 255;
    FakeChip& c=chips[active_cs];
    if(addr==0x03) return (c.regs[0x7d]&6)==6 && clock_us-c.last_sample>=10000 ? 0xc0:0;
    if(addr==0x0c) {
        c.last_sample=clock_us;
        const int base=active_cs==0?8:-22;
        const int pulse=(phase==3+active_cs || (mode=="coupled" && phase>=3))?1000:0;
        set16(c,0x12,base+pulse);
        set16(c,0x10,8192);
    }
    if(addr>=0x1c && addr<=0x1e)return uint8_t((clock_us*256/10000)>>((addr-0x1c)*8));
    return c.regs[addr];
}
void chipWrite(uint8_t addr,uint8_t value) {
    assert(active_cs>=0);
    auto& c=chips[active_cs];
    c.regs[addr]=value;
    if(addr==0x7e && value==0xb6){
        const uint8_t id=c.regs[0];
        memset(c.regs,0,sizeof(c.regs));
        c.regs[0]=id;
        c.regs[0x7c]=1;
        c.regs[0x11]=0x20;
        c.regs[0x12]=8;
    }
    if(addr==0x59 && value==1)c.regs[0x21]=1;
}
int main(int argc,char** argv) {
    mode=argc>1?argv[1]:"normal";
    chips[0].regs[0]=mode=="probe_bad_chip"?0x42:0x24;
    chips[1].regs[0]=mode=="bad_chip"?0x42:0x24;
    const std::string arg=argc>2?argv[2]:"02";
    probe_all=mode=="probe_all" || mode=="probe_all_partial";
    if (probe_all) {
        for(auto& chip:chips) chip.regs[0]=0x24;
        if(mode=="probe_all_partial") chips[1].regs[0]=0x42;
    }
    const bool probe=probe_all || mode=="probe" || mode=="probe_bad_chip" || mode=="probe_invalid";
    if (probe) {
        if (!probe_all && mode!="probe_invalid") {
            expected_nodes[0]=nodeForPin(std::stoi(arg));
            expected_nodes[1]=-1;
        }
    } else if (mode!="invalid") {
        assert(arg.size()==2);
        expected_nodes[0]=arg[0]-'0';
        expected_nodes[1]=arg[1]-'0';
    }
    setup();
    assert(Serial.baud==250000);
    assertAllDeselected();
    const std::string cmd=probe?"PROBE,"+arg+"\n":"PAIR,"+arg+",abc12345\n";
    for(char c:cmd)Serial.input.push_back(uint8_t(c));
    loop();
    const uint64_t limit=clock_us+68000000;
    while(phase>=0 && clock_us<limit)loop();
    assert(phase==-1 && active_cs==-1);
    assertAllDeselected();
    if (probe_all) {
        for(bool used:observed_select) assert(used);
    } else if (mode=="invalid" || mode=="probe_invalid") assert(!observed_select[0] && !observed_select[1]);
    else if (probe) assert(observed_select[0] && !observed_select[1]);
    else assert(observed_select[0] && observed_select[1]);
    return fwrite(Serial.output.data(),1,Serial.output.size(),stdout)==Serial.output.size()?0:1;
}

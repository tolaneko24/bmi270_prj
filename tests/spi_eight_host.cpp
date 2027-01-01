// Exercise the real sketch and Bosch API against independent emulated SPI devices.
#define TUNG_PAIR_TEST
#define TUNG_SPI8_PROFILE_TEST
#include "../src/spi_eight.cpp"
#include <cassert>
#include <cstdio>
#include <string>

PilotSerial Serial;
static uint64_t clock_us=0;
static int selected=-1;
#if defined(TUNG_N0_CS3) && TUNG_N0_CS3
static constexpr int physical_cs[]={3,8,6,7,15,16,17,18};
#elif defined(TUNG_N0_CS9) && TUNG_N0_CS9
static constexpr int physical_cs[]={9,8,6,7,15,16,17,18};
#else
static constexpr int physical_cs[]={4,8,6,7,15,16,17,18};
#endif
static bool configured[8]={};
static bool deselected[8]={};
static std::string mode;

struct Chip { uint8_t regs[256]={}; uint64_t last=0; uint32_t counter=0; };
static Chip chips[8];
static int nodeForPin(int pin) {
    for (int i=0;i<8;++i) if (physical_cs[i]==pin) return i;
    assert(false && "Unexpected CS GPIO");
    return -1;
}
static void assertAllDeselected() {
    for (int i=0;i<8;++i) assert(configured[i] && deselected[i]);
}
void pinMode(int pin,int mode_value) {
    assert(mode_value==OUTPUT);
    configured[nodeForPin(pin)]=true;
}
void digitalWrite(int pin,int state) {
    const int node=nodeForPin(pin);
    if (state==LOW) {
        assert(selected==-1);
        assertAllDeselected();
        selected=node;
        deselected[node]=false;
    } else {
        assert(selected==-1 || selected==node);
        selected=-1;
        deselected[node]=true;
    }
}
size_t pilotTxBufferSize(size_t requested) {
    return mode=="tx_buffer_rejected"?0:requested;
}
void pilotWriteDelay(size_t) {
    if (mode=="profile_uart" && collecting) clock_us+=4000;
}
void delay(uint32_t ms){clock_us+=uint64_t(ms)*1000;}
void delayMicroseconds(uint32_t us){clock_us+=us;}
int64_t esp_timer_get_time(){return int64_t(clock_us);}

static void set16(Chip& chip,int reg,int value) {
    chip.regs[reg]=uint8_t(value);
    chip.regs[reg+1]=uint8_t(uint16_t(value)>>8);
}
uint8_t chipRead(uint8_t addr) {
    assert(selected>=0);
    clock_us+=8; // 1 MHz simulated byte clock; no emulated UART contention.
    auto& chip=chips[selected];
    if (mode=="diag_mixed" && selected==3 && addr==0x00 && (chip.regs[0x7d]&6)==6) return 0xff;
    if (addr==0x03) {
        if (mode=="disconnect" && selected==7 && nodes[7].seq>30) return 255;
        if (mode=="stall" && selected==4 && nodes[4].seq>30) return 0;
        return (chip.regs[0x7d]&6)==6 && clock_us-chip.last>=10000 ? 0xc0:0;
    }
    if (addr==0x0c) {
        chip.last=clock_us;
        set16(chip,0x10,8192);
        set16(chip,0x12,-50+selected);
    }
    if (addr==0x18) chip.counter=uint32_t((clock_us-start)*256/10000)+0xfff000u;
    if (addr>=0x18 && addr<=0x1a) return uint8_t(chip.counter>>((addr-0x18)*8));
    return chip.regs[addr];
}
void chipWrite(uint8_t addr,uint8_t value) {
    assert(selected>=0);
    clock_us+=8;
    auto& chip=chips[selected];
    chip.regs[addr]=value;
    if (addr==0x7e && value==0xb6) {
        const uint8_t id=chip.regs[0];
        memset(chip.regs,0,sizeof(chip.regs));
        chip.regs[0]=id;
        chip.regs[0x7c]=1;
        chip.regs[0x11]=0x20;
        chip.regs[0x12]=8;
    }
    if (addr==0x59 && value==1) chip.regs[0x21]=(mode=="diag_mixed" && selected==2)?0:1;
}
int main(int argc,char** argv) {
    mode=argc>1?argv[1]:"normal";
    for (auto& chip:chips) chip.regs[0]=0x24;
    if (mode=="bad_chip") chips[6].regs[0]=0x42;
    if (mode=="diag_mixed") { chips[0].regs[0]=0xff; chips[1].regs[0]=0; }
    if (mode=="mount_n0") {
        for (int i=1;i<8;++i) chips[i].regs[0]=0x42;
    }
    if (mode=="mount" || mode=="mount_bad_chip") {
        for (int i=0;i<8;++i) if (i!=3 || mode=="mount_bad_chip") chips[i].regs[0]=0x42;
    }
    setup();
    assert(Serial.baud==250000);
    assert(Serial.tx_buffer_size==(mode=="tx_buffer_rejected"?0:2048));
    assertAllDeselected();
    const bool profile=mode=="profile" || mode=="profile_uart" || mode=="long60";
    std::string command=profile?"PROF8,1234abcd":"RUN8,1234abcd";
    if (mode=="long60") command+=",60";
    if (mode=="long600") command+=",600";
    if (mode=="invalid_duration") command+=",601";
    if (mode=="mount" || mode=="mount_bad_chip" || mode=="mount_then_all") command="MOUNT8,3,1234abcd";
    if (mode=="mount_n0" || mode=="mount_quick_n0") command="MOUNT8,0,1234abcd";
    if (mode=="mount_bad_id") command="MOUNT8,8,1234abcd";
    if (mode=="diag_mixed" || mode=="diag_good" || mode=="diag_then_all") command="DIAG8,1234abcd";
    command+="\n";
    for (char c:command) Serial.input.push_back(uint8_t(c));
    loop();
#if defined(TUNG_SPI8_EXTENDED)
    if (mode=="count_limit") { assert(running); nodes[0].seq=UINT16_MAX; }
    const uint64_t limit=clock_us+(mode=="long600"?602000000ULL:mode=="long60"?62000000ULL:32000000ULL);
#else
    const uint64_t limit=clock_us+32000000;
#endif
    // The short diagnostic uses the existing STOP command in the real sketch.
    while (running && clock_us<limit) {
        if (mode=="mount_quick_n0" && clock_us-start>=5030000) {
            for (char c:std::string("STOP\n")) Serial.input.push_back(uint8_t(c));
        }
        loop();
    }
    assert(!running && selected==-1);
    assertAllDeselected();
#if defined(TUNG_SPI8_EXTENDED)
    if (mode=="mount_then_all" || mode=="diag_then_all") {
        if (mode=="mount_then_all") {
            assert(nodes[3].seq>0);
            for (unsigned i=0;i<N;++i) if (i!=3) assert(nodes[i].seq==0);
        } else {
            for (unsigned i=0;i<N;++i) assert(nodes[i].seq==0);
        }
        // Run normal acquisition after mount in same boot. Discard first output
        // only in the host fixture, not in the real firmware.
        Serial.output.clear();
        for (char c:std::string("RUN8,1234abcd\n")) Serial.input.push_back(uint8_t(c));
        loop();
        const uint64_t later=clock_us+32000000;
        while (running && clock_us<later) loop();
        assert(!running && selected==-1);
        for (unsigned i=0;i<N;++i) assert(nodes[i].seq>0);
    }
#endif
    return fwrite(Serial.output.data(),1,Serial.output.size(),stdout)==Serial.output.size()?0:1;
}



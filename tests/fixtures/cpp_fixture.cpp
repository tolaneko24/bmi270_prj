#include "protocol8_encoder.h"
#include <cstdio>
#include <cstring>

int main() {
    const uint8_t known[]="123456789";
    if(tung8::crc32(known,9)!=0xcbf43926u) return 1;
    for(unsigned index=0;index<256;++index) {
        tung8::Frame frame={};
        frame.seq=0xfffffff0u+index;
        frame.boot_id=0x1234abcdu;
        frame.t_frame_us=(uint64_t(1)<<40)+index*10000u;
        frame.synthetic=true;
        for(unsigned id=0;id<8;++id) {
            tung8::Node& n=frame.nodes[id];
            const bool bad=(index%17==0 && id==3);
            n.id=uint8_t(id); n.status=bad?tung8::IO_ERROR:tung8::OK;
            n.api_result=bad?-1:0;
            n.read_seq=frame.seq;
            n.t_read_us=frame.t_frame_us+id*200u;
            n.sensor_time=bad?0:((0xffffe0u+index*256u+id)&0xffffffu);
            for(unsigned j=0;j<6;++j) n.axes[j]=bad?0:int16_t(int((index*997+id*811+j*10711)&0xffffu)-32768);
        }
        uint8_t out[tung8::kMaxWire+2];
        std::memset(out,0xa5,sizeof out);
        if(tung8::encode(frame,out,100)!=0) return 2;
        const size_t count=tung8::encode(frame,out,tung8::kMaxWire);
        if(!count || count>tung8::kMaxWire || out[tung8::kMaxWire]!=0xa5) return 3;
        if(out[count-1]!=0) return 4;
        for(size_t i=0;i<count-1;++i) if(out[i]==0) return 5;
        if(std::fwrite(out,1,count,stdout)!=count) return 6;
    }
    return 0;
}

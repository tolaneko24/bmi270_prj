#ifndef TUNG_EVENT_ENCODER_H
#define TUNG_EVENT_ENCODER_H
#include "protocol8_encoder.h"
#include <string.h>
namespace tung8 {
static const size_t kMaxJson=2048, kEventBody=24+kMaxJson+4;
static const size_t kEventWire=kEventBody+kEventBody/254+2;
// RAW8 type 1 is unchanged. Type 2 carries a bounded UTF-8 JSON object.
inline size_t encodeEvent(uint32_t seq, uint32_t boot, uint64_t time,
                         bool synthetic, const char* json, uint8_t* out, size_t cap) {
    if(!json || !out || cap<kEventWire) return 0;
    const size_t length=strlen(json);
    if(length==0 || length>kMaxJson) return 0;
    uint8_t raw[kEventBody]; size_t pos=0;
    put(raw,pos,'T',1);put(raw,pos,'8',1);put(raw,pos,1,1);put(raw,pos,2,1);
    put(raw,pos,seq,4);put(raw,pos,boot,4);put(raw,pos,time,8);
    put(raw,pos,0,1);put(raw,pos,synthetic?1:0,1);put(raw,pos,length,2);
    memcpy(raw+pos,json,length);pos+=length;
    const uint32_t checksum=crc32(raw,pos);put(raw,pos,checksum,4);
    size_t used=1,code_at=0;uint8_t code=1;
    for(size_t i=0;i<pos;++i) {
        if(raw[i]==0){out[code_at]=code;code_at=used++;code=1;}
        else {out[used++]=raw[i];if(++code==255){out[code_at]=code;code_at=used++;code=1;}}
    }
    out[code_at]=code;out[used++]=0;return used;
}
}
#endif

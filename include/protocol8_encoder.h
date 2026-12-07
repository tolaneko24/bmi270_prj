#ifndef TUNG_PROTOCOL8_ENCODER_H
#define TUNG_PROTOCOL8_ENCODER_H
// Portable C++11 encoder prototype. No Arduino, bus, scheduler, or sensor access.
#include <stddef.h>
#include <stdint.h>

namespace tung8 {
static const size_t kBody = 284, kMaxWire = 287;
enum Status : uint8_t { OK=0, NOT_READY=1, IO_ERROR=2, OFFLINE=3, STALE=4 };
struct Node {
    uint8_t id, status;
    int8_t api_result;
    uint32_t read_seq;
    uint64_t t_read_us;
    uint32_t sensor_time;
    int16_t axes[6];
};
struct Frame {
    uint32_t seq, boot_id;
    uint64_t t_frame_us;
    bool synthetic;
    Node nodes[8]; // canonical order id == array index
};
inline uint32_t crc32(const uint8_t* data, size_t size) {
    uint32_t crc=0xffffffffu;
    for(size_t i=0;i<size;++i) {
        crc^=data[i];
        for(unsigned j=0;j<8;++j) crc=(crc>>1)^((crc&1u)?0xedb88320u:0u);
    }
    return crc^0xffffffffu;
}
inline void put(uint8_t* data, size_t& pos, uint64_t value, unsigned bytes) {
    for(unsigned i=0;i<bytes;++i) { data[pos++]=uint8_t(value&255u); value>>=8; }
}
inline bool valid(const Frame& f) {
    for(unsigned i=0;i<8;++i) {
        const Node& n=f.nodes[i];
        if(n.id!=i || n.status>STALE || n.sensor_time>0xffffffu || n.t_read_us<f.t_frame_us) return false;
        if(n.status==OK && n.api_result!=0) return false;
        if(n.status==IO_ERROR && n.api_result==0) return false;
        if(n.status!=OK) {
            if(n.sensor_time) return false;
            for(unsigned j=0;j<6;++j) if(n.axes[j]) return false;
        }
    }
    return true;
}
inline size_t encode(const Frame& f, uint8_t* out, size_t capacity) {
    if(!out || capacity<kMaxWire || !valid(f)) return 0;
    uint8_t raw[kBody];
    size_t pos=0;
    put(raw,pos,'T',1); put(raw,pos,'8',1); put(raw,pos,1,1); put(raw,pos,1,1);
    put(raw,pos,f.seq,4); put(raw,pos,f.boot_id,4); put(raw,pos,f.t_frame_us,8);
    put(raw,pos,8,1); put(raw,pos,f.synthetic?1:0,1); put(raw,pos,32,2);
    for(unsigned i=0;i<8;++i) {
        const Node& n=f.nodes[i];
        put(raw,pos,n.id,1); put(raw,pos,n.status,1);
        put(raw,pos,uint8_t(n.api_result),1); put(raw,pos,0,1);
        put(raw,pos,n.read_seq,4); put(raw,pos,n.t_read_us,8); put(raw,pos,n.sensor_time,4);
        for(unsigned j=0;j<6;++j) put(raw,pos,uint16_t(n.axes[j]),2);
    }
    const uint32_t checksum=crc32(raw,pos);
    put(raw,pos,checksum,4);
    if(pos!=kBody) return 0;
    size_t code_at=0, used=1;
    uint8_t code=1;
    for(size_t i=0;i<kBody;++i) {
        if(raw[i]==0) { out[code_at]=code; code_at=used++; code=1; }
        else {
            out[used++]=raw[i];
            if(++code==255) { out[code_at]=code; code_at=used++; code=1; }
        }
    }
    out[code_at]=code;
    out[used++]=0;
    return used;
}
} // namespace tung8
#endif

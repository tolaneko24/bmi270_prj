#pragma once
#include "bmi270.h"

namespace tung_bmi270 {
// 127 is outside the Bosch API result range: call not reached.
constexpr int8_t NOT_RUN=127;
struct ConfigTrace { int8_t rc[4]={NOT_RUN,NOT_RUN,NOT_RUN,NOT_RUN}; };
struct ReadbackTrace {
    int8_t rc[5]={NOT_RUN,NOT_RUN,NOT_RUN,NOT_RUN,NOT_RUN};
    uint8_t power=0, checks=0;
};
inline bool ok(int8_t rc, int8_t* trace=nullptr) {
    if (trace) *trace=rc;
    return rc==BMI2_OK;
}

inline bool configure(bmi2_dev& d, ConfigTrace* trace=nullptr) {
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    if (!ok(bmi2_get_sensor_config(c,2,&d),trace?&trace->rc[0]:nullptr)) return false;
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
    return ok(bmi2_set_sensor_config(c,2,&d),trace?&trace->rc[1]:nullptr) &&
        ok(bmi270_sensor_enable(sensors,2,&d),trace?&trace->rc[2]:nullptr) &&
        ok(bmi2_set_adv_power_save(BMI2_DISABLE,&d),trace?&trace->rc[3]:nullptr);
}

inline bool readback(bmi2_dev& d, uint8_t& chip, uint8_t& status, uint8_t& err, ReadbackTrace* trace=nullptr) {
    uint8_t power=0;
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    const bool read=ok(bmi2_get_regs(BMI2_CHIP_ID_ADDR,&chip,1,&d),trace?&trace->rc[0]:nullptr) &&
        ok(bmi2_get_regs(BMI2_INTERNAL_STATUS_ADDR,&status,1,&d),trace?&trace->rc[1]:nullptr) &&
        ok(bmi2_get_regs(0x02,&err,1,&d),trace?&trace->rc[2]:nullptr) &&
        ok(bmi2_get_regs(BMI2_PWR_CTRL_ADDR,&power,1,&d),trace?&trace->rc[3]:nullptr) &&
        ok(bmi2_get_sensor_config(c,2,&d),trace?&trace->rc[4]:nullptr);
    if (trace) trace->power=power;
    if (!read) return false;
    const auto& a=c[0].cfg.acc;
    const auto& g=c[1].cfg.gyr;
    const bool acc_ok=a.odr==BMI2_ACC_ODR_100HZ && a.range==BMI2_ACC_RANGE_4G &&
        a.bwp==BMI2_ACC_NORMAL_AVG4 && a.filter_perf==BMI2_PERF_OPT_MODE;
    const bool gyr_ok=g.odr==BMI2_GYR_ODR_100HZ && g.range==BMI2_GYR_RANGE_500 &&
        g.bwp==BMI2_GYR_NORMAL_MODE && g.noise_perf==BMI2_PERF_OPT_MODE &&
        g.filter_perf==BMI2_PERF_OPT_MODE;
    const uint8_t checks=uint8_t((chip==BMI270_CHIP_ID ? 1 : 0) |
        ((status&0x0f)==1 ? 2 : 0) | (err==0 ? 4 : 0) |
        ((power&6)==6 ? 8 : 0) | (acc_ok ? 16 : 0) | (gyr_ok ? 32 : 0));
    if (trace) trace->checks=checks;
    return checks==63;
}
} // namespace tung_bmi270

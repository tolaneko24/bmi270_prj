#pragma once
#include "bmi270.h"

namespace tung_bmi270 {
inline bool configure(bmi2_dev& d) {
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    if (bmi2_get_sensor_config(c,2,&d)!=BMI2_OK) return false;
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
    return bmi2_set_sensor_config(c,2,&d)==BMI2_OK &&
        bmi270_sensor_enable(sensors,2,&d)==BMI2_OK &&
        bmi2_set_adv_power_save(BMI2_DISABLE,&d)==BMI2_OK;
}

inline bool readback(bmi2_dev& d, uint8_t& chip, uint8_t& status, uint8_t& err) {
    uint8_t power=0;
    bmi2_sens_config c[2]={};
    c[0].type=BMI2_ACCEL;
    c[1].type=BMI2_GYRO;
    const bool read=bmi2_get_regs(BMI2_CHIP_ID_ADDR,&chip,1,&d)==BMI2_OK &&
        bmi2_get_regs(BMI2_INTERNAL_STATUS_ADDR,&status,1,&d)==BMI2_OK &&
        bmi2_get_regs(0x02,&err,1,&d)==BMI2_OK &&
        bmi2_get_regs(BMI2_PWR_CTRL_ADDR,&power,1,&d)==BMI2_OK &&
        bmi2_get_sensor_config(c,2,&d)==BMI2_OK;
    const auto& a=c[0].cfg.acc;
    const auto& g=c[1].cfg.gyr;
    return read && chip==BMI270_CHIP_ID && (status&0x0f)==1 && err==0 && (power&6)==6 &&
        a.odr==BMI2_ACC_ODR_100HZ && a.range==BMI2_ACC_RANGE_4G &&
        a.bwp==BMI2_ACC_NORMAL_AVG4 && a.filter_perf==BMI2_PERF_OPT_MODE &&
        g.odr==BMI2_GYR_ODR_100HZ && g.range==BMI2_GYR_RANGE_500 &&
        g.bwp==BMI2_GYR_NORMAL_MODE && g.noise_perf==BMI2_PERF_OPT_MODE &&
        g.filter_perf==BMI2_PERF_OPT_MODE;
}
} // namespace tung_bmi270

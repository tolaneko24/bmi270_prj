"""B5.0 one-SPI ASCII functional pilot. Separate from the existing CRC logger.

Captures raw SensorAPI integers and readable events; no CRC or angle/bias claim.
"""
import argparse
import csv
import json
from pathlib import Path
import time

FW='bmi270_spi_one_pilot_v2'
FIELDS=['node_id','seq','t_read_us','sensor_time','ax_raw','ay_raw','az_raw','gx_raw','gy_raw','gz_raw']


def checked_info(event):
    expected=dict(fw=FW,bus='SPI',ready=True,chip_id=0x24,spi_hz=1000000,spi_mode=0,
                  cs=13,mosi=11,sck=12,miso=10,serial_baud=115200,odr_hz=100,
                  accel_range_g=4,gyro_range_dps=500,accel_counts_per_g=8192,
                  gyro_counts_per_dps=65.536,bias_correction=False,err_reg=0)
    for key,value in expected.items():
        if key not in event or event[key]!=value or type(event[key]) is not type(value):
            raise ValueError('Firmware/config không phù hợp: '+key)
    if type(event.get('internal_status')) is not int or event['internal_status']&15!=1:
        raise ValueError('Cấu hình BMI270 chưa init_ok')
    boot=event.get('boot_id')
    if type(boot) is not int or not 0<=boot<=0xffffffff:raise ValueError('boot_id không hợp lệ')


def capture(serial,out,node,clock=time.monotonic):
    if type(node) is not int or node not in range(8):raise ValueError('Node phải từ0 đến7')
    out=Path(out)
    if out.exists():raise FileExistsError('Thư mục đã có; đổi tên lượt mới để giữ kết quả cũ')
    out.mkdir(parents=True)
    report=dict(schema='tung.spi_one.ascii_pilot.v1',status='recording',node_id=node,
                firmware=FW,records=0,error=None,configuration=None,run_end=None,
                interpretation='Kiểm thu dữ liệu chức năng một SPI; ASCII không CRC. Không chấm bias/angle accuracy, ADC completeness hoặc hệ8 đồng thời.')
    state='INFO';deadline=clock()+30.;last_request=clock();boot=None;postflight=False
    first_time=None;last_time=None;sums=[0]*6;rails=0
    try:
        with (out/'serial.txt').open('xb') as log,(out/'samples.csv').open('x',encoding='utf-8',newline='') as table:
            writer=csv.writer(table,lineterminator='\n');writer.writerow(FIELDS)
            serial.write(b'INFO\n')
            print('Đang kiểm firmware SPI. Chưa bắt đầu đo; giữ module trên bàn.')
            while True:
                if clock()>deadline:raise TimeoutError('Hết thời gian chờ '+state+'; kiểm đúng firmware/cổng và nguồn')
                if state=='INFO' and clock()-last_request>1:
                    serial.write(b'INFO\n');last_request=clock()
                line=serial.readline(2048)
                if not line:continue
                log.write(line)
                text=line.decode('utf-8',errors='replace').strip()
                if text.startswith('# {'):
                    event=json.loads(text[2:]);kind=event.get('event')
                    if event.get('fw')!=FW:
                        raise ValueError(f'Firmware không khớp: cần {FW}, nhận {event.get("fw")!r}. Kiểm tra bản đã nạp.')
                    if kind=='boot':
                        if state!='INFO':raise ValueError('ESP32 reset trong lượt thử; không ghép dữ liệu')
                        continue
                    if kind=='error':raise ValueError('Mạch báo lỗi: '+str(event.get('code'))+' / '+str(event.get('api_result')))
                    if boot is not None and event.get('boot_id')!=boot:
                        raise ValueError('boot/source đổi giữa lượt thử')
                    if kind in ('ready','info') and state=='INFO':
                        checked_info(event);boot=event['boot_id'];report['configuration']=event
                        serial.write(('N'+str(node)+'\n').encode('ascii'));state='NODE';deadline=clock()+5
                    elif kind=='node_selected' and state=='NODE':
                        if event.get('node_id')!=node:raise ValueError('Mạch chọn nhầm nhãn node')
                        serial.write(b'STATIC\n');state='START';deadline=clock()+10
                    elif kind=='preflight':
                        checked_info(event)
                        if event.get('node_id')!=node:raise ValueError('Node preflight không khớp')
                    elif kind=='wait_static':
                        if state!='START' or event.get('node_id')!=node or event.get('duration_ms')!=20000 or event.get('wait_ms')!=3000:
                            raise ValueError('Thông báo chờ không phù hợp')
                        print('CHỜ 3 GIÂY. Giữ module và dây yên; sau đó máy tự đo 20 giây.')
                    elif kind=='run_begin':
                        if state!='START' or event.get('node_id')!=node or event.get('duration_ms')!=20000:
                            raise ValueError('Bắt đầu lượt không phù hợp')
                        state='RUN';deadline=clock()+30
                        print('ĐANG ĐO 20 GIÂY — không chạm module/dây. Chờ dòng SAVED.')
                    elif kind=='postflight':
                        if state!='RUN' or event.get('node_id')!=node:raise ValueError('Postflight ngoài lượt thử')
                        checked_info(event);postflight=True
                    elif kind=='run_end':
                        report['run_end']=event
                        if state!='RUN' or event.get('node_id')!=node or event.get('reason')!='duration':
                            raise ValueError('Lượt chưa hoàn tất bình thường: '+str(event.get('reason')))
                        if not postflight or event.get('records')!=report['records'] or report['records']<2:
                            raise ValueError('Số mẫu/cuối lượt không khớp log hoặc thiếu postflight')
                        if event.get('read_errors')!=0 or event.get('raw_rail_values')!=rails:
                            raise ValueError('Có lỗi đọc hoặc bộ đếm rail không khớp')
                        report['status']='complete';break
                elif text.startswith('D,'):
                    if state!='RUN':raise ValueError('Dữ liệu ngoài pha đo')
                    fields=text.split(',')
                    if len(fields)!=11:raise ValueError('Dòng dữ liệu sai định dạng')
                    values=[int(x) for x in fields[1:]];n,seq,timestamp,sensor_time=values[:4];raw=values[4:]
                    if n!=node or seq!=report['records']+1:raise ValueError('Sai node hoặc thiếu/lặp thứ tự mẫu')
                    if not 0<=timestamp<2**63 or (last_time is not None and timestamp<=last_time):
                        raise ValueError('Thời gian MCU không tăng')
                    if not 0<=sensor_time<2**24 or any(not -32768<=v<=32767 for v in raw):
                        raise ValueError('Raw/sensor_time vượt miền biểu diễn')
                    if first_time is None:first_time=timestamp
                    last_time=timestamp;report['records']+=1
                    sums=[a+b for a,b in zip(sums,raw)];rails+=sum(v in (-32768,32767) for v in raw)
                    writer.writerow(values)
                    if report['records']%500==0:print('Đã nhận',report['records'],'mẫu; tiếp tục giữ yên.')
            log.flush();table.flush()
    except KeyboardInterrupt:
        report['status']='cancelled';report['error']='Người dùng dừng; giữ dữ liệu dở dang'
        try:serial.write(b'STOP\n')
        except Exception:pass
    except (OSError,ValueError,TimeoutError) as error:
        report['status']='failed';report['error']=str(error)
        try:serial.write(b'STOP\n')
        except Exception:pass
    finally:
        count=report['records'];span=(last_time-first_time)*1e-6 if count>1 else 0.
        report.update(observed_span_s=span,mcu_read_hz=(count-1)/span if span>0 else None,
                      raw_rail_values=rails,
                      mean_acc_g=[v/count/8192 for v in sums[:3]] if count else None,
                      mean_gyro_dps=[v/count/65.536 for v in sums[3:]] if count else None,
                      module_unique_identity_verified=False,crc_present=False)
        (out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',required=True);parser.add_argument('--node',type=int,choices=range(8),required=True)
    parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    try:
        if args.out.exists():raise FileExistsError('Thư mục đã tồn tại; hãy chọn tên mới')
        import serial
        with serial.Serial(args.port,115200,timeout=1,write_timeout=2) as port:
            result=capture(port,args.out,args.node)
    except (OSError,ValueError) as error:parser.exit(1,'ERROR: '+str(error)+'\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))
    print('SAVED:',args.out,'— đã đóng cổng và các file. Có thể rút nguồn để đổi module.')
    if result['status']!='complete':parser.exit(1,'Lượt chưa hoàn chỉnh; giữ các file để kiểm tra.\n')


if __name__=='__main__':main()

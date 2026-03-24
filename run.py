# coding=utf-8
import os,json,time
import argparse
import sys_info  
import schedule

class Monitor():
    def __init__(self, args):
        self.args = args
    
    def run_sysdata(self):         
        # 获取监控数据
        sys_data = sys_info.GetFullSystemData()
        case_sys_log = self.args.log_name + '.json' if self.args.log_name else time.strftime('%Y%m%d', time.localtime()) + '.json'
        case_log_json = os.path.join(self.args.monitor_dir,case_sys_log)
        
        # 文件存在
        if os.path.exists(case_log_json):
            # 读取数据
            with open(case_log_json, "r") as f:
                save_monitor_data = json.load(f)
            # 追加本次数据
            save_monitor_data.append(sys_data)

        # 文件不存在
        else:
            save_monitor_data = [sys_data]
                
        # 写入文件
        with open(case_log_json, "w") as f:
            json.dump(save_monitor_data, f)


    def run_osinfo(self):         
        osinfo = sys_info.GetFullSysInfo()
        case_osinfo = "OS_Info.json"
        case_osinfo_json = os.path.join(self.args.monitor_dir,case_osinfo)
        with open(case_osinfo_json, "w") as f:
            json.dump(osinfo, f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--monitor_dir", default="", type=str)
    parser.add_argument("--log_name", default="",type=str)
    parser.add_argument("--time_interval",default="", type=int, required=False)  
    args = parser.parse_args()

    # 获取pid并写入文件
    case_pid_file = "pid.log"
    with open(os.path.join(args.monitor_dir,case_pid_file), "w") as f:
        f.write(str(os.getpid()))

    # 运行程序
    run_monitor = Monitor(args)
    run_osinfo = run_monitor.run_osinfo()
    schedule.every(args.time_interval).seconds.do(run_monitor.run_sysdata)

    while True:
        schedule.run_pending()





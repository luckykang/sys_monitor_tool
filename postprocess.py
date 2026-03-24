
import json,re,os


def run(date_str):  # 接收外部传递的date_str参数，删除内部固定定义
    # 读取json文件
    with open(f"{date_str}.json",'r',encoding='utf-8') as f:
        data = json.load(f)  
    with open('OS_Info.json','r',encoding='utf-8') as f:
        device_info = json.load(f) 

        # os_info
        device_data = [i for i in device_info.values()]
        # time
        datatime = [ i['Datetime'] for i in data ]
        # NPU Used
        npu_core0_used = [ int(re.match(r'(\d+)%', i['NpuUsed_Core0']).group(1)) for i in data ]
        npu_core1_used = [ int(re.match(r'(\d+)%', i['NpuUsed_Core1']).group(1))  for i in data ]   
        npu_core2_used = [ int(re.match(r'(\d+)%', i['NpuUsed_Core2']).group(1))  for i in data ]
        # Cpu Used
        Cpu_Used = [i['Cpu_UsedPercent(%)']['used']  for i in data]  
        # Mem_Used
        Mem_Used = [round(i['Sys_Mem']['memUsedPercent(%)'])  for i in data] 
        # Disk_Used
        Disk_Used = [ int(re.match(r'(\d+)%', i['disk'][-1]['size'][-1]).group(1)) for i in data]  
        
        # npu_temp
        npu_temp = [ float(re.search(r'([-+]?\d+\.\d+)', i['npu_temp']).group(0)) for i in data]
        # cpu_temp
        cpu_temp = [ float(re.search(r'([-+]?\d+\.\d+)', i['cpu_temp']).group(0)) for i in data]
        # gpu_temp
        gpu_temp = [ float(re.search(r'([-+]?\d+\.\d+)', i['gpu_temp']).group(0)) for i in data]
        # device_temp 
        device_temp = [round(float(re.search(r'-?\d+\.?\d*', i['DeviceTemp']).group()) / 1000, 1) for i in data]
        disk_temp = [round(float(match.group()), 1) if (match := re.search(r'-?\d+\.?\d*', i['DiskTemp'])) else None for i in data]
        # io_read
        io_read = [ i['io']['read'] for i in data] 
        # io_write
        io_write = [ i['io']['write'] for i in data]
        # npu_freq
        npu_freq = [i['NpuFreq'] for i in data if isinstance(i['NpuFreq'], int)]
        # cpu_frep
        cpu0_freq = [i['cpu0']['cur_MHz'] for i in data if isinstance(i['cpu0']['cur_MHz'], int)]
        cpu1_freq = [i['cpu1']['cur_MHz'] for i in data if isinstance(i['cpu1']['cur_MHz'], int)]
        cpu2_freq = [i['cpu2']['cur_MHz'] for i in data if isinstance(i['cpu2']['cur_MHz'], int)]
        cpu3_freq = [i['cpu3']['cur_MHz'] for i in data if isinstance(i['cpu3']['cur_MHz'], int)]
        cpu4_freq = [i['cpu4']['cur_MHz'] for i in data if isinstance(i['cpu4']['cur_MHz'], int)]
        cpu5_freq = [i['cpu5']['cur_MHz'] for i in data if isinstance(i['cpu5']['cur_MHz'], int)]
        cpu6_freq = [i['cpu6']['cur_MHz'] for i in data if isinstance(i['cpu6']['cur_MHz'], int)]
        cpu7_freq = [i['cpu7']['cur_MHz'] for i in data if isinstance(i['cpu7']['cur_MHz'], int)]
        # network_up 
        net_up = [ i['network']['up'] for i in data] 
        # network_down  
        net_down = [ i['network']['down'] for i in data]
        # load_one
        load_one = [ i['load']['one'] for i in data] 
        # load_five
        load_five = [ i['load']['five'] for i in data]
        # load_fifteen
        load_fifteen = [ i['load']['fifteen'] for i in data]
        # load_max
        load_max = [ i['load']['max'] for i in data]
        # load_limit
        load_limit = [ i['load']['limit'] for i in data]
        # load_safe
        load_safe = [ i['load']['safe'] for i in data]
        
        data_list = [datatime,npu_core0_used,npu_core1_used,npu_core2_used,Cpu_Used,Mem_Used,Disk_Used,npu_temp,cpu_temp,gpu_temp,device_temp,disk_temp,io_read,io_write,npu_freq,cpu0_freq,cpu1_freq,cpu2_freq,cpu3_freq,cpu4_freq,cpu5_freq,cpu6_freq,cpu7_freq,net_up,net_down,load_one,load_five,load_fifteen,load_max,load_limit,load_safe,date_str]
    
    return data_list,device_data





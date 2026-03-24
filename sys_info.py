
# -*- coding: utf-8 -*-

from typing import List, Dict, Any

import os
import time
import psutil
import platform
import hashlib
import re
import sys


from cachelib import SimpleCache
cache = SimpleCache()


UNIX: bool = os.name == 'posix'
SYS: str = platform.system()


class CpuConstants:
    def __init__(self):
        self.initialed: bool = False
        # self.cpuCount: int = 0 # 物理cpu数量
        self.cpuCore: int = 0 # cpu物理核心数
        self.cpuThreads: int = 0 # cpu逻辑核心数
        self.cpuName: str = '' # cpu型号
        self.Update(True)


    def Update(self, update: bool = False) -> None:
        self.GetCpuConstantsUnix(update)
        self.initialed: bool = True


    @property
    def getDict(self) -> Dict[int, str]:
        if not self.initialed: self.Update()
        return {
            # 'cpu_count': self.cpuCount,
            # 'cpu_name': self.cpuName,
            'cpu_core': self.cpuCore,
            'cpu_threads': self.cpuThreads
        }


    def GetCpuConstantsUnix(self, update: bool = False) -> None:
        if update or not self.initialed:
            ids: list = re.findall("physical id.+", readFile('/proc/cpuinfo'))

            # 物理cpu个数
            # self.cpuCount: int = len(set(ids))

            # cpu型号（名称）
            self.cpuName: str = self.getCpuTypeUnix()


            self.GetCpuConstantsBoth()


    def GetCpuConstantsBoth(self, update: bool = False) -> None:
        if update or not self.initialed:

            # cpu逻辑核心数
            self.cpuThreads: int = psutil.cpu_count()

            # cpu物理核心数
            self.cpuCore: int = psutil.cpu_count(logical=False)



    @staticmethod
    def getCpuTypeUnix() -> str:
        cpuinfo: str = readFile('/proc/cpuinfo')
        rep: str = 'model\s+name\s+:\s+(.+)'
        tmp = re.search(rep,cpuinfo,re.I)
        cpuType: str = ''
        if tmp:
            cpuType: str = tmp.groups()[0]
        else:
            cpuinfo = ExecShellUnix('LANG="en_US.UTF-8" && lscpu')[0]
            rep = 'Model\s+name:\s+(.+)'
            tmp = re.search(rep,cpuinfo,re.I)
            if tmp: cpuType = tmp.groups()[0]
        return cpuType


def GetCpuInfo(interval: int = 1) -> Dict[str, Any]:
    time.sleep(0.5)
    used: float = psutil.cpu_percent(interval)
    return {**cpuConstants.getDict}


def GetCpuUsed(interval: int = 1) -> Dict[str, Any]:
    time.sleep(0.5)
    used: float = psutil.cpu_percent(interval)
    return {'used': used}

def GetSensors():
    try: 
        TEMP = ''.join(ExecShellUnix(f"sensors"))
        pattern = r'(npu_thermal-virtual-0|gpu_thermal-virtual-0|bigcore0_thermal-virtual-0)\n.*?temp1:\s*([+-]?\d+\.\d+)°C'
        matches = re.findall(pattern, TEMP, re.DOTALL)
        sensors: list = [match[1] + "degC" for match in matches]
        sensors_data: dict = {i: sensors[idx] for idx, i in enumerate(('npu_temp', 'gpu_temp', 'cpu_temp'))}
    except Exception as err:
        print('获取sensors信息失败，错误：', err)
        
    return sensors_data

def GetNpuUsed():
    try: 
        NpuUsed = ''.join(ExecShellUnix(f"cat /sys/kernel/debug/rknpu/load"))
        pattern = r'(\w+):\s+(\d+%)'
        matches = re.findall(pattern, NpuUsed)
        NpuUsed_dict = {"NpuUsed_" + key: value for key, value in matches}
    except Exception as err:
        print('获取NpuUsed信息失败，错误：', err)
        
    return NpuUsed_dict


def GetDeviceTemp():
    try: 
        DeviceTemp = (''.join(ExecShellUnix(f"cat /sys/bus/i2c/devices/3-0048/hwmon/hwmon7/temp1_input"))).strip()
        DeviceTemp_dict = {'DeviceTemp' : DeviceTemp + "degC"}
    except Exception as err:
        print('获取DeviceTemp信息失败，错误：', err)
        DeviceTemp_dict = {'DeviceTemp': 'Error'}
        
    return DeviceTemp_dict

def GetDiskTemp():
    try:
        out = ''.join(ExecShellUnix("sudo smartctl -a /dev/sda"))
        temp_match = re.search(r"194\s+Temperature_Celsius\s+.*?\s+(\d+)\s*$", out, re.MULTILINE)
        # 匹配成功则提取温度数值，失败则标记为Unknown
        disk_temp = temp_match.group(1) if temp_match else "Unknown"
        # 组装返回格式（与原有DiskTemp字段格式保持一致：数值+degC，异常标识也按此格式统一）
        disk_temp_dict = {'DiskTemp': f"{disk_temp}degC"}

    except Exception as err:
        # 捕获所有异常（如命令执行失败、权限不足、设备不存在等），打印错误日志并返回Error标识
        print(f'获取DiskTemp信息失败，错误详情：{str(err)}')
        disk_temp_dict = {'DiskTemp': 'ErrordegC'}  # 统一格式，便于后续解析处理

    return disk_temp_dict


def GetNpuFreq():
    try: 
        freq_str = ''.join(ExecShellUnix("cat /sys/class/devfreq/fdab0000.npu/cur_freq")).strip()
        freq_mhz = int(int(freq_str) / 1_000_000)  # 转为 MHz
        NpuFreq_dict = {'NpuFreq': freq_mhz}
    except Exception as err:
        print('获取NpuFreq信息失败，错误：', err)
        NpuFreq_dict = {'NpuFreq': None}
        
    return NpuFreq_dict

def GetCpuFreq():
    CpuFreq_dict = {}
    try:
        for i in range(8):  # 遍历 CPU0-7
            base_path = f"/sys/devices/system/cpu/cpu{i}/cpufreq"
            try:
                cur_freq = int(open(f"{base_path}/cpuinfo_cur_freq").read().strip())
                max_freq = int(open(f"{base_path}/cpuinfo_max_freq").read().strip())
                min_freq = int(open(f"{base_path}/cpuinfo_min_freq").read().strip())
                # 转 MHz
                cur_mhz = cur_freq // 1000
                max_mhz = max_freq // 1000
                min_mhz = min_freq // 1000

                CpuFreq_dict[f"cpu{i}"] = {
                    "cur_MHz": cur_mhz,
                    "max_MHz": max_mhz,
                    "min_MHz": min_mhz
                }
            except FileNotFoundError:
                # 如果某些 CPU 没有 cpufreq 目录（可能被关闭），跳过
                CpuFreq_dict[f"cpu{i}"] = {
                    "cur_MHz": None,
                    "max_MHz": None,
                    "min_MHz": None
                }
    except Exception as err:
        print("获取 CpuFreq 信息失败，错误：", err)

    return CpuFreq_dict


def GetNpuDrive():
    try: 
        NpuDrive = ''.join(ExecShellUnix(f"cat /sys/kernel/debug/rknpu/version"))
        version_pattern = r'RKNPU driver: v(\d+\.\d+\.\d+)'
        match = re.search(version_pattern, NpuDrive)
        NpuDriver_dict = {'NpuDrive' : match.group(1)}
    except Exception as err:
        print('获取NpuFreq信息失败，错误：', err)
        
    return NpuDriver_dict

def GetCpuName():
    try: 
        CpuName = ''.join(ExecShellUnix(f"strings /proc/device-tree/compatible")).strip()
        cpu_type_info = r'rk\d{4}'
        match = re.search(cpu_type_info, CpuName)
        Cpu_name_dict = {'CpuName' : match.group(0)}
    except Exception as err:
        print('获取CpuName信息失败，错误：', err) 
    return Cpu_name_dict

def GetKernelVersion():
    try: 
        kernel_cmd = ''.join(ExecShellUnix("uname -r")).strip()
        Kernel_Version_dict = {'Kernel Version': kernel_cmd}
    except Exception as err:
        print('获取KernelVersion信息失败，错误：', err)
        Kernel_Version_dict = {'Kernel Version': 'Unknown'}
    return Kernel_Version_dict


def GetIpaddress():
    try:
        output, error = ExecShellUnix("ifconfig eth0")
        ifconfig_output = output.strip()
        match = re.search(r'\binet (\d+\.\d+\.\d+\.\d+)\b', ifconfig_output)
        if match:
            ip_address_dict = {'ip address': match.group(1)}
        else:
            ip_address_dict = {'ip address': 'Unknown'}
    except Exception as err:
        print('获取ip信息失败，错误：', err)
        ip_address_dict = {'ip address': 'Unknown'}
    return ip_address_dict


def GetLoadAverage() -> dict:
    try: c: list = os.getloadavg()
    except: c: list = [0,0,0]
    data: dict = {i: c[idx] for idx, i in enumerate(('one', 'five', 'fifteen'))}
    data['max'] = psutil.cpu_count() 
    data['limit'] = data['max']
    data['safe'] = data['max'] * 0.75
    return data

def readFile(filename: str) -> str:
    try:
        with open(filename, 'r', encoding='utf-8') as file: return file.read()
    except:
        pass

    return ''


def GetMemInfo() -> dict:
    return GetMemInfoUnix()



def GetMemInfoUnix() -> Dict[str, int]:
    mem = psutil.virtual_memory()
    memInfo: dict = {
        'memTotal(MB)': ToSizeInt(mem.total, 'MB'),
        # 空闲
        'memFree(MB)': ToSizeInt(mem.free, 'MB'),
        # 缓冲
        'memBuffers(MB)': ToSizeInt(mem.buffers, 'MB'),
        # 缓存
        'memCached(MB)': ToSizeInt(mem.cached, 'MB'),
    }
    # 已用内存大小 = 总数 - 空闲 - 缓冲 - 缓存
    memInfo['memRealUsed(MB)'] = \
        memInfo['memTotal(MB)'] - \
        memInfo['memFree(MB)'] - \
        memInfo['memBuffers(MB)'] - \
        memInfo['memCached(MB)']

    # 内存使用率 =  (物理内存大小 - 可用内存大小) / 物理内存大小 * 100
    memInfo['memUsedPercent(%)'] = memInfo['memRealUsed(MB)'] / memInfo['memTotal(MB)'] * 100
    
    return memInfo




def ToSizeInt(byte: int, target: str) -> int:
    return int(byte/1024**(('KB','MB','GB','TB').index(target) + 1))


def ToSizeString(byte: int) -> str:
    units: tuple = ('b','KB','MB','GB','TB')
    re = lambda: '{:.2f} {}'.format(byte, u)
    for u in units:
        if byte < 1024: return re()
        byte /= 1024
    return re()


def GetDiskInfo() -> list:
    try:
        return GetDiskInfoUnix()
    except Exception as err:
        print('获取磁盘信息异常（unix: {}）：'.format(UNIX), err)
        return []

def GetDiskInfoUnix() -> list:
     temp: list = (
         ExecShellUnix("df -h -P|grep '/'|grep -v tmpfs")[0]).split('\n')
     diskInfo: list = []
     n: int = 0
     cuts: list = [
         '/mnt',
         '/run/user'
     ]
     for tmp in temp:
         n += 1
         try:
             disk: list = tmp.split()
             if len(disk) < 5: continue
             if disk[1].find('M') != -1: continue
             if disk[1].find('K') != -1: continue
             if len(disk[5].split('/')) > 10: continue
             if disk[5] in cuts: continue
             if disk[5].find('docker') != -1: continue
             arr = {}
             arr['path'] = disk[5]
             tmp1 = [disk[1],disk[2],disk[3],disk[4]]
             arr['size'] = tmp1
             diskInfo.append(arr)
         except Exception as ex:
             print('信息获取错误：', str(ex))
             continue
     return diskInfo


def md5(strings: str) -> str:
    m = hashlib.md5()
    m.update(strings.encode('utf-8'))
    return m.hexdigest()


def GetErrorInfo() -> str:
    import traceback
    errorMsg = traceback.format_exc()
    return errorMsg

def gen_md5(text: str) -> str:
    from hashlib import md5
    return md5(text.encode('utf-8')).hexdigest()

def ExecShellUnix(cmdstring: str, shell=True):
    a: str = ''
    e: str = ''
    import subprocess,tempfile

    try:
        rx = gen_md5(cmdstring)
        succ_f = tempfile.SpooledTemporaryFile(
            max_size = 4096,
            mode = 'wb+',
            suffix = '_succ',
            prefix = 'btex_' + rx ,
            dir = '/dev/shm'
        )
        err_f = tempfile.SpooledTemporaryFile(
            max_size = 4096,
            mode = 'wb+',
            suffix = '_err',
            prefix = 'btex_' + rx ,
            dir = '/dev/shm'
        )
        sub = subprocess.Popen(
            cmdstring,
            close_fds = True,
            shell = shell,
            bufsize = 128,
            stdout = succ_f,
            stderr = err_f
        )
        sub.wait()
        err_f.seek(0)
        succ_f.seek(0)
        a = succ_f.read()
        e = err_f.read()
        if not err_f.closed: err_f.close()
        if not succ_f.closed: succ_f.close()
    except Exception as err:
        print(err)
    try:
        if type(a) == bytes: a = a.decode('utf-8')
        if type(e) == bytes: e = e.decode('utf-8')
    except Exception as err:
        print(err)

    return a,e


def GetIoReadWrite() -> Dict[str, int]:
    ioDisk = psutil.disk_io_counters()
    ioTotal: dict = {}
    ioTotal['write'] = GetIoWrite(ioDisk.write_bytes)
    ioTotal['read'] = GetIoRead(ioDisk.read_bytes)
    return ioTotal

def GetIoWrite(ioWrite: int) -> float:
    diskWrite: float = 0
    oldWrite: int = cache.get('io_write')
    if not oldWrite:
        cache.set('io_write', ioWrite)
        return diskWrite

    oldTime: float = cache.get('io_time')
    newTime: float = time.time()
    if not oldTime:
        oldTime = newTime
    ioEnd: int = ioWrite - oldWrite
    timeEnd: float = newTime - oldTime
    if ioEnd > 0:
        if timeEnd < 1:
            timeEnd = 1
        diskWrite = (ioEnd / timeEnd) / (1024 ** 2)  # 转换为 MB/s
    cache.set('io_write', ioWrite)
    cache.set('io_time', newTime)
    if diskWrite > 0:
        return round(diskWrite, 2)
    return 0.0


def GetIoRead(ioRead: int) -> float:
    diskRead: float = 0
    oldRead: int = cache.get('io_read')
    if not oldRead:
        cache.set('io_read', ioRead)
        return diskRead

    oldTime: float = cache.get('io_time')
    newTime: float = time.time()
    if not oldTime:
        oldTime = newTime
    ioEnd: int = ioRead - oldRead
    timeEnd: float = newTime - oldTime
    if ioEnd > 0:
        if timeEnd < 1:
            timeEnd = 1
        diskRead = (ioEnd / timeEnd) / (1024 ** 2)  # 转换为 MB/s
    cache.set('io_read', ioRead)
    if diskRead > 0:
        return round(diskRead, 2)
    return 0.0

def GetSystemVersion() -> str:
    try:
        version: str = readFile('/etc/redhat-release')
        if not version:
            version = readFile(
                '/etc/issue'
            ).strip().split("\n")[0].replace('\\n','').replace('\l','').strip()
        else:
            version = version.replace(
                'release ',''
            ).replace('Linux','').replace('(Core)','').strip()
        v = sys.version_info
        
        return {
            'os': version
        }
    
    except Exception as err:
        print('获取系统版本失败，错误：', err)
        return {
            'os': '未知版本'
        }


def GetTime() -> dict:
    return {
        # 'Time': time.time(),
        'Datetime': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())
        
    }

def GetCpuConstants() -> dict:
    return cpuConstants.getDict



def GetNetWork() -> dict:
    networkIo: list = [0,0,0,0]
    cache_timeout: int = 86400
    try:
        networkIo = psutil.net_io_counters()[:4]
    except:
        pass

    otime = cache.get("otime")
    if not otime:
        otime = time.time()
        cache.set('up',networkIo[0],cache_timeout)
        cache.set('down',networkIo[1],cache_timeout)
        cache.set('otime',otime ,cache_timeout)

    ntime = time.time()
    networkInfo: dict = {'up': 0, 'down': 0}
    networkInfo['upTotal']   = networkIo[0]
    networkInfo['downTotal'] = networkIo[1]
    try:
        networkInfo['up'] = round(
            float(networkIo[0] - cache.get("up")) / 1024 / 1024 / (ntime - otime),
            2
        )
        networkInfo['down'] = round(
            float(networkIo[1] - cache.get("down")) / 1024 / 1024 / (ntime - otime),
            2
        )

    except:
        pass

    networkInfo['downPackets'] = networkIo[3]
    networkInfo['upPackets'] = networkIo[2]

    cache.set('up',networkIo[0],cache_timeout)
    cache.set('down',networkIo[1],cache_timeout)
    cache.set('otime', time.time(),cache_timeout)

    return networkInfo


def GetFullSysInfo() -> dict:
    systemInfo: dict = {
        **GetSystemVersion(),
        **GetKernelVersion(),
        **GetCpuName(),
        **GetCpuInfo(),
        **GetNpuDrive(),
        **GetIpaddress(),
    }
    return systemInfo

def GetSystemInfo() -> dict:
    systemInfo: dict = {}
    systemInfo['Cpu_UsedPercent(%)'] = GetCpuUsed()
    systemInfo['Sys_Mem'] = GetMemInfo()
    systemInfo['load'] = GetLoadAverage()
    systemInfo['disk'] = GetDiskInfo()
    systemInfo['network'] = GetNetWork()
    systemInfo['io'] = GetIoReadWrite() 
    return systemInfo
 
def GetFullSystemData() -> dict:
    '''
    获取完全的系统信息
    '''
    systemData: dict = {
        **GetTime(),
        **GetSystemInfo(),
        **GetSensors(),
        **GetNpuUsed(),
        **GetDeviceTemp(),
        **GetDiskTemp(),
        **GetNpuFreq(),
        **GetCpuFreq(),
    }
    return systemData

cpuConstants = CpuConstants()


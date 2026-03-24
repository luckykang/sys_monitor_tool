from pyecharts import options as opts
from pyecharts.charts import Line, Tab
from pyecharts.components import Table
from postprocess import run
import argparse  # 导入命令行参数解析模块


# 新增：解析命令行参数
def parse_args():
    parser = argparse.ArgumentParser(description="指定日期字符串，格式如20260114")
    # 添加-n参数，必填，用于指定日期
    parser.add_argument('-n', '--date', required=True, type=str, help='日期字符串（格式：YYYYMMDD，如20260114）')
    args = parser.parse_args()
    return args

def os_info() -> Table:
    table = Table()
    headers = ["os_version","kernel_version","cpu_name","cpu_core_num","cpu_threads_num","npu_driver_version","ip address"]
    rows = [device_data,]    
    table.add(headers, rows)
    table.title_opts={"style": "font-size:59px; font-weight:bold;"}
    return table

def device_used() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "Cpu_Used",
            data_list[4],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "Mem_Used",
            data_list[5],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "npu_core0_used",
            data_list[1],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "npu_core1_used",
            data_list[2],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "npu_core2_used",
            data_list[3],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "Disk_Used",
            data_list[6],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:%"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c


def temp() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "cpu_temp",
            data_list[8],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "gpu_temp",
            data_list[9],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "npu_temp",
            data_list[7],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "device_temp",
            data_list[10],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "disk_temp",
            data_list[11],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:℃"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c

def io_info() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "io_read",
            data_list[12],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "io_write",
            data_list[13],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:MB/s"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c

def npufreq_info() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "npu_freq",
            data_list[14],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:MHz",subtitle="极值300~950MHz"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c

def cpufreq_info() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "cpu0_freq",
            data_list[15],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu1_freq",
            data_list[16],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu2_freq",
            data_list[17],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu3_freq",
            data_list[18],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu4_freq",
            data_list[19],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu5_freq",
            data_list[20],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu6_freq",
            data_list[21],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "cpu7_freq",
            data_list[22],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:MHz",subtitle="0-3核组极值408~1704MHz,4-7核组极值408~2016MHz"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c

def network_info() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "net_up",
            data_list[23],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "net_down",
            data_list[24],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="单位:MB/s"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c


def load_info() -> Line:
    c = (
        Line()
        .add_xaxis(data_list[0])
        .add_yaxis(
            "load_one",
            data_list[25],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "load_five",
            data_list[26],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "load_fifteen",
            data_list[27],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .add_yaxis(
            "load_max",
            data_list[28],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )      
        .add_yaxis(
            "load_limit",
            data_list[29],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )     
        .add_yaxis(
            "load_safe",
            data_list[30],
            markpoint_opts=opts.MarkPointOpts(data=[opts.MarkPointItem(type_="max")]),
        )
        .set_global_opts(title_opts=opts.TitleOpts(title="系统负载"),
        datazoom_opts=[opts.DataZoomOpts()],)
    )
    return c

# 新增：执行参数解析并调用run函数
if __name__ == "__main__":
    args = parse_args()  # 解析命令行参数
    data_list, device_data = run(args.date)  # 将解析到的日期传递给run函数
    print(f"Please see {data_list[31]}_show.html !")

    # 初始化Tab并渲染
    tab = Tab()
    tab.add(os_info(),"设备系统信息")
    tab.add(device_used(), "设备使用率")
    tab.add(temp(), "温度信息")
    tab.add(cpufreq_info(),"CPU频率")
    tab.add(npufreq_info(),"NPU频率")
    tab.add(io_info(), "IO读写")
    tab.add(network_info(),"网络吞吐")
    tab.add(load_info(),"系统负载")
    tab.render(f"{data_list[31]}_show.html")
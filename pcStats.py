import os

def get_stat(stat:str):
    if "cputemp" in stat.lower():
        return "cpu temperature: " + str(get_cpu_temp())+" °C"
    elif "cpuutil" in stat.lower():
        return "cpu utilization: "+str(get_cpu_util())+" %"
    elif "ram" in stat.lower():
        total, available = get_ram_info()
        return "Total ram: "+str(total)+" Gb\n" + "Available ram: "+str(available)+" Gb"
    elif "swap" in stat.lower():
        total, available = get_swap_used()
        return "Total swap: "+str(total)+" Gb\n" + "Available swap: "+str(available)+" Gb"
    elif "power" in stat.lower():
        return "power_used: " + str(get_usage_watts()) + " W"
    return None


def get_cpu_temp() -> float:
    temp=-1.0
    x = '0'
    while os.path.exists("/sys/class/thermal/thermal_zone"+ x +"/temp"):
        with open("/sys/class/thermal/thermal_zone"+x+"/temp") as f:
            content=int(f.readline().strip())
            if temp == -1.0:
                temp = content / 1000
            else:
                temp = (temp + content / 1000) / 2
            x = str(int(x)+1)
    return temp


#code from https://rosettacode.org/wiki/Linux_CPU_utilization#Python
def get_cpu_util() -> float:
    with open('/proc/stat') as f:
        fields = [float(column) for column in f.readline().strip().split()[1:]]
    idle, total = fields[3], sum(fields)
    idle_delta, total_delta = idle, total
    utilisation = round(100.0 * (1.0 - idle_delta / total_delta),2)
    return utilisation


def get_ram_info()->(float,float):
    with open('/proc/meminfo') as f:
        total = round(float(f.readline().replace(" ","").split(':')[1].replace("kB\n",""))/1000000,2)
        f.readline()
        available = round(float(f.readline().replace(" ", "").split(':')[1].replace("kB\n","")) / 1000000,2)
        return total,available


def get_usage_watts():
    file = os.popen("ls /sys/class/power_supply")
    buf = file.readlines()
    i=""
    folder = ""
    for i in buf:
        if "BAT" in i:
            folder = i.strip().replace("\n","")
    with open('/sys/class/power_supply/'+folder+'/current_now') as f:
        current = float(f.readline().strip())/pow(10,6)
    with open('/sys/class/power_supply/'+folder+'/voltage_now') as f:
        voltage = float(f.readline().strip())/pow(10,6)
    return round(current*voltage,1)


def get_swap_used():
    with open('/proc/meminfo') as f:
        content = f.readline()
        while "SwapTotal" not in content:
            content=f.readline()
        total = round(float(content.replace(" ", "").split(':')[1].replace("kB\n", "")) / 1000000,2)
        content = f.readline()
        available = round(float(content.replace(" ", "").split(':')[1].replace("kB\n", "")) / 1000000,2)
        return total, available
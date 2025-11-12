import psutil

# 1. Contar procesos
processes = []
for proc in psutil.process_iter(['pid']):
    try:
        processes.append(proc.info['pid'])
    except psutil.NoSuchProcess:
        pass

print(f"Numero de procesos: {len(processes)}")


# 2. Contar número total de hilos en el sistema
threads_num = sum(proc.num_threads() for proc in psutil.process_iter())
print(f"Numero total de hilos: {threads_num}")


# 3. Obtener estadisticas de I/O de disco
disk_io = psutil.disk_io_counters(perdisk=True)
print("Estadísticas de I/O por disco:")
print(disk_io)

import time

io1 = psutil.disk_io_counters()
time.sleep(1)
io2 = psutil.disk_io_counters()

read_speed = (io2.read_bytes - io1.read_bytes) / 1024 / 1024  # MB/s
write_speed = (io2.write_bytes - io1.write_bytes) / 1024 / 1024  # MB/s

print(f"Lectura: {read_speed:.2f} MB/s   |   Escritura: {write_speed:.2f} MB/s")

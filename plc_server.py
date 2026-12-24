# Programma, kura izveido PLC serveri, izmantojot klasisko S7 protokolu. Pieņem ienākošus savienojumus un ļauj klientiem lasīt un rakstīt datus PLC atmiņā.

#todo launch window with camera turned on (ai vision) connect ai to it that will sent data to plc server, display result in camera window PASS/REJECT and answer from PLC.

from s7 import Server, SrvArea, util
import time

server_port=1102

server = Server()

def increment(data, offset, size):
    value = int.from_bytes(data[offset:offset+size], byteorder='big')
    data[offset:offset+size] = (value+1).to_bytes(size, byteorder='big')

def read_int(data, offset):
    return int.from_bytes(data[offset:offset+2], byteorder='big')

def write_int(data, offset, value):
    data[offset:offset+2]=value.to_bytes(2, byteorder='big')

try:
    db1_size=5 #5 baiti
    db1_data=bytearray(db1_size) #datu baitu masīvs 5 baitu garumā
    server.register_area(SrvArea.DB, 1, db1_data) #reģistrē datu bloku DB1 ar 5 baitu lielu masīvu
    db2_size=32 #32 baiti
    db2_data=bytearray(db2_size) #datu baitu masīvs 32 baitu garumā
    server.register_area(SrvArea.DB, 2, db2_data) #reģistrē datu bloku DB2 ar 32 baitu lielu masīvu

    write_int(db2_data, 2, 1)
    server.start(tcp_port=server_port)
    print(f"PLC simulācijas serveris klausās portu: {server_port}.")

    step="next"
    step_start=time.time()
    part_id=0
    command=0

    while True:
        time.sleep(0.05)
        write_int(db2_data, 0, (read_int(db2_data, 0) + 1)%32768)
        elapsed=time.time()-step_start

        if step=="next" and elapsed>1:
            part_id=part_id%32767+1
            db1_data[4]=0
            util.set_bool(db2_data, 4, 0, False) #ack to false
            util.set_bool(db2_data, 4, 1, True) #part at inspection
            write_int(db2_data, 6, part_id)
            print(f"Dēlis nr.{part_id} gaida pārbaudi.")
            step="inspection"
        elif step=="inspection" and db1_data[4]==1:
            command = read_int(db1_data, 0)
            detail_num = read_int(db1_data, 2)
            db1_data[4] = 0
            if detail_num!=part_id:
                print("NEZINĀMA DETAĻA")
                write_int(db2_data, 20, 2)
            elif command not in (1,2):
                print("NEZINĀMA KOMANDA")
                write_int(db2_data, 20, 4)
            else:
                write_int(db2_data, 20, 0) #kļūdas nav
                write_int(db2_data, 6, 0)
                util.set_bool(db2_data, 4, 1, False)
                util.set_bool(db2_data, 4, 0, True) #ack
                step="moving"
                step_start=time.time()
        elif step=="moving" and elapsed>1:
            util.set_bool(db2_data, 4, 2, True)
            if command==2:
                util.set_bool(db2_data, 4, 3, True)
            step="gate"
            step_start=time.time()
        elif step=="gate" and elapsed>1:
            util.set_bool(db2_data, 4, 2, False)
            util.set_bool(db2_data, 4, 3, False)
            write_int(db2_data, 8, part_id)
            write_int(db2_data, 10, command)
            if command==1:
                print("PASS")
                increment(db2_data, 12, 4)
            else:
                print("REJECT")
                increment(db2_data, 16, 4)
            step="next"
            step_start=time.time() 
except Exception as e:
    print(f"Kļūda PLC simulācijas serverī: {e}")
except KeyboardInterrupt:
    print("PLC simulācijas serveris tiek apturēts.")
finally:
    server.stop()
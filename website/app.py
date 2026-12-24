from flask import Flask, render_template, jsonify
from s7 import Client, util
import threading
import time
import logging

client = Client()
app = Flask(__name__)
logging.getLogger("werkzeug").setLevel(logging.ERROR)

UPDATE_INTERVAL = 0.2

plc_stats = {}
plc_connected = False
lock = threading.Lock()


def fetchAndPackData():
    data = client.db_read(2, 0, 22)
    return {
        "heartbeat": util.get_int(data, 0),
        "line_state": util.get_int(data, 2),
        "cmd_ack": util.get_bool(data, 4, 0),
        "part_at_inspection": util.get_bool(data, 4, 1),
        "part_at_gate": util.get_bool(data, 4, 2),
        "pusher_active": util.get_bool(data, 4, 3),
        "waiting_part_id": util.get_int(data, 6),
        "last_part_id": util.get_int(data, 8),
        "last_result": util.get_int(data, 10),
        "count_passed": util.get_dint(data, 12),
        "count_rejected": util.get_dint(data, 16),
        "fault_code": util.get_int(data, 20),
    }


def plcLoop():
    global plc_stats, plc_connected
    connected = False

    while True:
        try:
            if not connected:
                client.connect("127.0.0.1", 0, 1, tcp_port=1102)
                connected = True
                print("Savienojums ar PLC serveri ir izveidots.")

            new_stats = fetchAndPackData()
            with lock:
                plc_stats = new_stats
                plc_connected = True

        except Exception as e:
            print(f"PLC kļūda: {e}")
            connected = False
            with lock:
                plc_connected = False
            try:
                client.disconnect()
            except Exception:
                pass

        time.sleep(UPDATE_INTERVAL)


@app.route("/")
def main():
    return render_template("main.html")


@app.route("/api/stats")
def api_stats():
    with lock:
        return jsonify(connected=plc_connected, stats=plc_stats)


if __name__ == "__main__":
    threading.Thread(target=plcLoop, daemon=True).start()
    app.run(debug=False, use_reloader=False)
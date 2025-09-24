import threading
from openant.easy.node import Node
from openant.devices import ANTPLUS_NETWORK_KEY
from openant.devices.heart_rate import HeartRate, HeartRateData
from datetime import datetime


hr = {"value": 0, "time": int(datetime.now().timestamp() * 1000)}
hr_lock = threading.Lock()


def read_bpm(device_id=0):
    node = Node()
    node.set_network_key(0x00, ANTPLUS_NETWORK_KEY)

    device = HeartRate(node, device_id=device_id)

    def on_found():
        print(f"Device {device} found and receiving")

    def on_device_data(page: int, page_name: str, data):
        print(f"Device {device} broadcast {page_name} data: {data}")
        if isinstance(data, HeartRateData):
            print(f"Heart rate update {data.heart_rate} bpm")
            with hr_lock:
                hr["value"] = data.heart_rate
                hr["time"] = int(datetime.now().timestamp() * 1000)

    device.on_found = on_found
    device.on_device_data = on_device_data

    try:
        print(f"Starting {device}, press Ctrl-C to finish")
        node.start()
    except KeyboardInterrupt:
        print("Closing ANT+ device...")
    finally:
        device.close_channel()
        node.stop()


from datetime import datetime
from flask import Flask, render_template, jsonify

app = Flask(__name__, template_folder="templates")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/data")
def get_data():
    with hr_lock:
        new_data = {**hr}
    return jsonify(new_data)


if __name__ == "__main__":
    t1 = threading.Thread(target=read_bpm, args=(52433,))
    t2 = threading.Thread(target=app.run, args=("0.0.0.0", 5000, False))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

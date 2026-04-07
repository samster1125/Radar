
### 
# import statements for GUI and bluetooth functionality
###
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import asyncio
import threading
import queue

from bleak import BleakClient

### 
# To use the bleak library, the device address for the HM-10 is needed
# The UUID is also needed, which we found on the data sheet for the HM-10
###    
DEVICE_ADDRESS = "84:C6:92:DF:0F:52"
CHARACTERISTIC_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"



### 
# We use a queue here to update GUI properly with FIFO behavior
# Our try/except block prevents malformed data that would crash the program
# Our data is coming in the format 'angle,distance' and we parse it here
###
data_queue = queue.Queue(maxsize=1)
def notification_handler(sender: int, data: bytearray):
    try:
        line = data.decode(errors="ignore").strip()

        if "," not in line:
            return

        angle_str, dist_str = line.split(",", 1)

        angle = int(angle_str)
        dist  = float(dist_str)

        
        while not data_queue.empty():
            data_queue.get_nowait()
        data_queue.put_nowait((angle, dist))
    except Exception as e:
        dist = 0.0


###
# We use an asynchronous task to connect to the Bluetooth module without blocking
# incoming notifications are handled by the registered callback function
###
async def ble_client_task():
    print(f"Connecting to BLE device {DEVICE_ADDRESS} ...")
    try:
        async with BleakClient(DEVICE_ADDRESS) as client:
            print("Connected to BLE device")
            await client.start_notify(CHARACTERISTIC_UUID, notification_handler)

            while True:
                await asyncio.sleep(0.01)

    except Exception as e:
        print("BLE Error:", e)


def start_ble_thread():
    t = threading.Thread(target=lambda: asyncio.run(ble_client_task()), daemon=True)
    t.start()

start_ble_thread()


###
# Configures the polar plot for the radar GUI
# Defines axis ranges, grid layout, and visual styling
###

fig = plt.figure(facecolor='k')
fig.set_dpi(150)
ax = fig.add_subplot(111, polar=True, facecolor='#006d70')
R_MAX = 50.0
ax.set_ylim([0.0, R_MAX])
ax.set_xlim([0.0, np.pi])
ax.tick_params(axis='both', colors='w')
ax.grid(color='w', alpha=.5)
ax.set_rticks(np.linspace(0.0, R_MAX, 5))
ax.set_thetagrids(np.linspace(0.0, 180.0, 10))
angles = np.arange(0, 181, 1)
theta = angles * (np.pi / 180.0)
dists = np.zeros(len(angles))

pols, = ax.plot([], linestyle='', marker='o',
                markerfacecolor='w',
                markeredgecolor='#EFEFEF',
                markeredgewidth=1.0,
                markersize=10.0,
                alpha=0.9)

line1, = ax.plot([], color='w', linewidth=10.0)
fig.canvas.manager.set_window_title("Radar GUI")



###
# We create buttons that allow the user to stop the program
# When pressed, the plot is closed and the application exits
###
stop_bool = False
close_bool = False


def close_event(event):
    global stop_bool, close_bool
    close_bool = True
    stop_bool = True

close_ax = fig.add_axes([0.025, 0.025, 0.125, 0.05])
close_but = Button(close_ax, "Close Plot", color="#FCFCFC", hovercolor="w")
close_but.on_clicked(close_event)
fig.show()



start_word = True

### 
# Main GUI update loop.
# We continuously pulls the latest angle/distance data from the queue,
# updates the polar radar plot at a controlled refresh rate,
# and handles shutdown on window close
###
while True:
    try:
        if stop_bool:
            if close_bool:
                plt.close('all')
            break

        angle, dist = data_queue.get(timeout=1.0)
        print(f"{angle},{dist}")     

        if dist > R_MAX:
            dist = 0.0               

        angle_i = int(angle)
        if 0 <= angle_i <= 180:
            dists[angle_i] = dist
            
            if angle_i % 5 == 0:     
                pols.set_data(theta, dists)

                line1.set_data(
                    np.repeat(angle * (np.pi / 180.0), 2),
                    np.linspace(0, R_MAX, 2)
                )

                fig.canvas.draw_idle()
                fig.canvas.flush_events()

    except queue.Empty:
        continue
    except KeyboardInterrupt:
        plt.close('all')
        break

print("Program terminated.")

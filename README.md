# Wood plank quality control system
## On AI vision based wood plank quality control system, with AI model training, defect detection, Siemens PLC Simulation (using S7 protocol) and statistic webpage that works in real time.

[Latviešu valodā README](README-LV.md)

### Default PLC server port is set to 1102.
### Default PLC stats website is on http://127.0.0.1:5000
### Used Python 3.15

## PLC Interface Map (DB1 - Commands)

| Offset | Name     | Type | Who writes | Description               |
|--------|----------|------|------------|---------------------------|
| 0      | cmd_code | INT  | Client     | 0=nothing, 1=PASS, 2=DROP |
| 2      | part_id  | INT  | Client     | Detail number             |
| 4.0 | new_cmd | BOOL | Client | Set to 1 when command is ready, PLC resets to 0 |

## PLC Interface Map (DB2 - Status)

| Offset | Name | Type | Who writes | Description |
|--------|------|------|------------|-------------|
| 0 | heartbeat | INT | PLC | Increments every cycle, shows that simulator is alive |
| 2 | line_state | INT | PLC | 0=stopped, 1=working, 2=error, 3=E-stop |
| 4.0 | cmd_ack | BOOL | PLC | Command accepted |
| 4.1 | part_at_inspection | BOOL | PLC | Detail is in inspection place |
| 4.2 | part_at_gate | BOOL | PLC | Detail is next to the pushing gates |
| 4.3 | pusher_active | BOOL | PLC | Pusher is currently active |
| 6 | waiting_part_id | INT | PLC | Detail that waits for result (0=no one) |
| 8 | last_part_id | INT | PLC | Last processed detail |
| 10 | last_result | INT | PLC | 1=passed, 2=pushed, 3=missed |
| 12 | count_passed | DINT | PLC | Passed detail count |
| 16 | count_rejected | DINT | PLC | Pushed detail count |
| 20 | fault_code | INT | PLC | 0=nothing, 1=command late, 2=unknown detail, 3=pushing failed, 4=unknown command |

> Not simulated yet: line_state 0, 2, 3; last_result 3; fault_code 1 and 3.

## Installing all needed requirements for the project
``pip install -r requirements.txt``

## Read this before starting the scripts
Decide whether you want to manually create dataset or use existing assets (pretrained dataset and AI model). If existing, then just copy dataset and plank_model.pth from **Ready assets** folder to project root folder. If you would like to create dataset manually then, please read instructions under this section.

## Manually creating and preparing datasets
In project there is folder called "photos". Inside photos folder, there are two types of photos - original (uncropped) and for training (cropped). First mark all your good photos using *L_{i}.jpg* (i increment with every photo) and for bad photos use *B_{i}.jpg*. Crop them and put in **DELI_Train/DELI** folder. Crop *L_{i}.jpg* photos into a different segments with filename like this - *L_{i}_s{y}.jpg*, where i stands for number of image that you cropped and y stands for segment number (0,1) and put them in L_segments folder. When training data is marked and cropped, launch **preparations/prepare_dataset.py** script to prepare your dataset for training. Then launch **preparations/train_model.py** to train AI model based on your dataset. In output you should get plank_model.pth in root folder of this project. Then you are ready to start the project.

## How to start this project?
There are two options how to start everything - manually and automatically.
The easiest option is automatically for that just start **start_all.py** script.
For manual starting, you have to start **plc_server.py** first, then choose which vision client want to use, fake just takes images from folder to test and real turns on camera on your laptop or IP, for instance we will use **vision_client_fake.py** and then you can also start **website/app.py** to see realtime stats about results. If you decide to use real client, then, please change camera or IP in **vision_client_real.py** script lines 54-56.

![Statistics website](demo_pictures/website-screenshot.png)
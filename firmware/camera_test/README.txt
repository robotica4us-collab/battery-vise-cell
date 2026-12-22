CAMERA TEST FOR THE HAAS
========================
Can a cheap camera read the QR codes on the Haas screen, and how does the green light flash?
The camera only watches. Nothing goes from it to the Haas, the vises or the gripper.

1  THE CAMERA   Sonoff CAM-PT2
   Set it up in its app (eWeLink) and put it on the same network as your PC. Better a spare router
   than the shop's network. In the app: Device Settings, More Settings, ONVIF/RTSP, turn it on.
   Write down the address, the user name and the password it shows.
   Turn night vision off. Its infrared lights mirror in the screen's glass.

2  THE PC
   Install Python 3 from python.org. On Windows tick "Add python.exe to PATH".
   Then type once:           python -m pip install opencv-python

3  THE HAAS     nothing moves in this program
   Copy the folder VISETEST to the USB stick and to the control, all files in one folder.
   Put the camera about 2 ft in front of the screen, so that it sees the screen and the light on top.

4  THE TEST
   Type, with your address:  python camera_test.py rtsp://USER:PASSWORD@192.168.1.50:554/av_stream/ch0
   Click on the light on top of the Haas in the picture. A ring shows the place it watches.
   Load O08190 and press CYCLE START. The pictures say what to do next. At each stop let the light
   flash for ten seconds before you go on.
   Press Q in the picture when you are done.

Every run saves a text file and a picture, camera_test_ with the date and time. Send me both.

Two cameras?  Start the program a second time in another command window, with the other address.

No pet camera yet?  Film the screen and the light with your phone while O08190 runs, copy the clip
to the PC, and type:         python camera_test.py clip.mp4
A webcam works too:          python camera_test.py 0

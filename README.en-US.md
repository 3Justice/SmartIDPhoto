Smart ID Photo
==========

This project was developed based on the requirements of the Programming Experiment course at BUPT.

Overview
--------

To meet the needs of users who want to generate ID photos of various sizes and background colors from the comfort of their own homes, we have built an intelligent ID photo generation system. Users can upload a casual photo of themselves and select the required ID photo size and background color within the system. The system also implements features such as portrait beautification and clothing replacement. Through this intelligent system, users can obtain ID photos that meet specific requirements, and the system provides preview and download functions. Supported image formats include common formats such as png, jpg, and bmp to meet the needs of users on different devices.


Dependencies
------------

- All code is written in Python 3.
- Main libraries:
  - • PyQt5: Used for frontend interface development.
  - • OpenCV: Used for image processing.
  - • NumPy: Used for numerical computation.
  - • PIL/Pillow: Used for image operations.
  - • Dlib: Used for face detection.
  - • mediapipe: Used for eye recognition.

File Descriptions
--------------------

Non-Python files:

Filename                         | Description
----------------------------------|------------------------------------------------------------------------------------
README.md                         | Text file describing the project (markdown format).
shape_predictor_68_face_landmarks.dat             | Training dataset for portrait segmentation model.
u2net.pth           | Trained model.
shape_predictor_68_face_landmarks.dat             | Training dataset for portrait segmentation model.
balance.txt          | User balance storage.
permanent_log.txt          | Used to record the currently logged-in user for display on the main page.
registered_users.txt          | Used to record registered users' usernames, passwords, and avatars.
haarcascade_frontalface_default.xml        | Portrait detection for whitening.

Python scripts:

Filename                       | Description
----------------------------------|------------------------------------------------------------------------------------
login.py            | Handles user registration and login.
mainform.py           | Main program interface and some portrait processing functions.
mainform.py          | Handles the parameters and flow for image cropping and background replacement.
u2net.py              | Portrait segmentation model training.
data_loader.py              | Dataset loading for model training.
my_u2net_test.py          | Calls the generated model for segmentation.
to_background.py                | Background replacement.
to_standard_trimap.py            | Generation of portrait segmentation maps.
web.py           | Website deployment.
web_main.py           | Website deployment.
upload.py           | Website deployment image loading.
ai_crop.py          | Image cropping.
face_marks.py          | Face and keypoint detection.
face_detect.py         | Face detection.
ellipse_skin_model.py        | Skin detection.
beauty.py        | Contains beautification functions like skin smoothing and eye enlargement.


How to Run the Program Correctly
------------------------
First, run the `login.py` file to register and log in as a user. After entering the main program interface, proceed in order: upload the image, select the background color and size, and optionally use beautification and clothing replacement. Finally, complete the image download (please follow the operational steps as closely as possible to avoid errors; image processing may take some time, so please wait for the preview image to appear before proceeding to the next step).

Note that you must first top up your balance in the User Center before you can download images; each download consumes 10 credits. You can also modify your password and avatar in the User Center.

Effect Demonstrations
------------------------

![Skin Smoothing](show_1.png)

![Eye Enlargement](show_2.png)

![Whitening](show_3.png)

![Clothing Replacement](show_4.png)

Images
------------------------
There are many sample portrait images to try in the `face_picture` library (please remove if infringing).

Future Extensions
------------------------
1. More beautification features.
2. Fully deploy the website online.


Face Dataset and Trained Models
------------------------

Link: https://pan.baidu.com/s/1MG8IFymIweS1KsmN-hSk3g?pwd=39pq 
Extraction code: 39pq  

Place the `shape_predictor_68_face_landmarks` file in the `m_dlib` directory, and place `u2net.pth` in the `\u_2_net\saved_models\u2net\u2net.pth` directory.

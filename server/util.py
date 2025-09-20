import pickle
import json
import numpy as np
import base64
import cv2
from wavelet import w2d

__class_name_to_number = {}

__class_number_to_name = {}
__model = None

def classify_image(image_base64_data, file_path=None):
    imgs = get_cropped_image_if_2_eyes(file_path, image_base64_data)
    result = []

    if imgs is None or len(imgs) == 0:
        return result

    for img in imgs:
        # raw image resized to 32x32
        scaled_raw_img = cv2.resize(img, (32, 32))
        # wavelet image resized to 32x32
        img_har = w2d(img, 'db1', 5)
        scaled_img_har = cv2.resize(img_har, (32, 32))

        # stack like your sir's code
        combined_img = np.vstack((
            scaled_raw_img.reshape(32 * 32 * 3, 1),
            scaled_img_har.reshape(32 * 32, 1)
        ))
        len_image_array = 32*32*3 + 32*32

        final = combined_img.reshape(1, len_image_array).astype(float)
        probabilities = __model.predict_proba(final)[0]
        best_class_num = np.argmax(probabilities)   # <-- pick the index of max prob
        best_class_name = class_number_to_name(best_class_num)

        result.append({
            'class': best_class_name,
            'class_probability': np.round(probabilities * 100, 2).tolist(),
            'class_dictionary': __class_name_to_number
        })
    return result


def load_saved_artifacts():
    print("Loading Saved Artifacts...start")
    global __class_name_to_number
    global __class_number_to_name
    global __model

    # Load class dictionary
    with open("./artifacts/class_dictionary.json","r") as f:
        __class_name_to_number = json.load(f)
        __class_number_to_name = {v:k for k,v in __class_name_to_number.items()}

    # Load trained model
    if __model is None:
        with open("./artifacts/face_recognition_model.pkl","rb") as f:
            __model = pickle.load(f)

    print("Loading Saved Artifacts...done")

def class_number_to_name(class_num):
    return __class_number_to_name[class_num]

def get_cv2_image_from_base64_string(b64str):
    encoded_data = b64str.split(',')[-1]  # safer than [1]
    nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    return img

def get_cropped_image_if_2_eyes(image_path=None, image_base64_data=None):
    """
    Returns list of cropped faces if at least one face with 2 eyes is detected, else empty list.
    """
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

    img = None
    if image_path is not None:
        img = cv2.imread(image_path)
    if img is None and image_base64_data is not None:
        img = get_cv2_image_from_base64_string(image_base64_data)

    if img is None:
        print("Could not read image (invalid path or base64 data).")
        return []

    cropped_faces = []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        roi_color = img[y:y+h, x:x+w]
        roi_gray = gray[y:y+h, x:x+w]
        eyes = eye_cascade.detectMultiScale(roi_gray)
        if len(eyes) >= 2:
            cropped_faces.append(roi_color)

    return cropped_faces

def get_b64_test_image_for_malhotra():
    with open("b64.txt") as f:
        return f.read()

if __name__ == '__main__':
    load_saved_artifacts()
    print(classify_image(get_b64_test_image_for_malhotra(), None))
    print(classify_image(None,"./test_images/mahesh_test.jpeg"))
    print(classify_image(None,"./test_images/siddu_test.jpg"))
    print(classify_image(None,"./test_images/khan_test.jpg"))
    print(classify_image(None,"./test_images/khan2.jpg"))
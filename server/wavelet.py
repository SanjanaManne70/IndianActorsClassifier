import pywt
import numpy as np
import cv2

def w2d(img, mode='haar', level=5):
    """Convert to gray, apply wavelet transform, return high-frequency edge image."""
    imArray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    imArray = np.float32(imArray) / 255.0

    coeffs = pywt.wavedec2(imArray, mode, level=level)
    coeffs_H = list(coeffs)
    coeffs_H[0] *= 0   # zero out low-frequency components

    imArray_H = pywt.waverec2(coeffs_H, mode)
    imArray_H *= 255
    return np.uint8(np.clip(imArray_H, 0, 255))

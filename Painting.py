import os, subprocess, sys, threading, time 
HERE = os.path.dirname(os.path.abspath(_file_))

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", os.path.join(HERE, "requirements.txt")]) 
import cv2                                      # opencv-python, numpy and onnxruntime: installed by the line above
import numpy as np
import onnxruntime 

HALF, PAINT_SIZE, FONT, WHITE = (320, 240), 180, cv2.FONT_HERSHEY_SIMPLEX, (255, 255, 255) # halves are 320x240; paintings 180 high
PAINTINGS = np.load(os.path.join(HERE, "style_vectors.npz"))                               # 100 style numbers of each famous painting 
STYLES = ["candy", "mosaic", "udnie", "rain-princess"] + list(PAINTINGS.files) + ["rules filter (no AI)"]
shared = {"picture": None, "painted": None, "matte": None, "style": 0, "painted_count": 0, "matte_count": 0, "running": True}
options = onnxruntime.SessionOptions()
options.intra_op_num_threads = 1
options.add_session_config_entry("session.intra_op.allow_spinning", "0") # idle AI threads rest, so the camera stays smooth 
painters =[[onnxruntime.InferenceSession(os.path.join(HERE, name + "_style.onnx"), options) for name in STYLES][:4]]
any_style = onnxruntime.InferenceSession(os.path.join(HERE, "any_style_transfer.onnx"), options) # one AI, any painting
cutter = onnxruntime.InferenceSession(os.path.join(HERE, "modnet.onnx"), options) # MODNet, from Lesson 2


def paint(picture, style):
    if STYLES[style] in PAINTINGS.files:            # one AI + a painting's 100 style numbers
        x = cv2.cvtColor(picture, cv2.COLOR_BGR2RGB).astype(np.float32)[None] / 255
        y = any_style.run(None, {"content_image": x, any_style.get_inputs()[1].name: PAINTINGS[STYLES[style]]})[0][0]
        return cv2.cvtColor((np.clip(y, 0, 1) * 255).astype(np.uit8), cv2.COLOR_RGB2BGR)
    if style == len(STYLES) - 1:    # rules written by people: smooth colours black lines on the edges
        edges = cv2.adaptiveThreshold(cv2.medianBlur(cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY), 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4)
        return cv2.bilateralFilter(picture, 7, 60, 60) * (edges[:, :, None] > 0)
    small = cv2.resize(picture, (round(HALF[0] * PAINT_SIZE / HALF[1] / 4) * 4, PAINT_SIZE))
    x = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None]
    y = painters[style].run(None, {painters[style.].get_inputs})
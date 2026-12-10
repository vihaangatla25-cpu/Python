# Smart Recorder: records only while someone is speaking and cuts out the silence (Codingal AI Expert, Module 6 Lesson 2)
# Run: python smart_recorder.py (microphone) or python smart_recorder.py --file test_talk.wav (add --test: no window)
import os, subprocess, sys
PACKAGES = ["numpy", "onnxruntime", "opencv-python", "soundfile", "sounddevice"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])
import collections, queue, threading, time, urllib.request, zipfile
import cv2, numpy as np, onnxruntime, soundfile
MODEL_URL = "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_silero_vad-3183.zip" # the Shared Module 6 model download(1.9 MB), set once it is on S3
Here = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "silero_vad", "silero_vad.onnx")
if not os.path.exists(MODEL):                   # first run only: download the model once, then work offline
    zipfile.ZipFile(urllib.request.urlretrieve(MODEL_URL)[0]).extractall(os.path.join(HERE, "models"))
RATE, FRAME = 16000, 512                        # 16,000 numbers a second; one frame = 512 numbers = 32 ms
START, STOP, HOLD = 0.5, 0.35, 6                # speech starts above 50%, stops beloq 35%, held for 6 frames (0.2 s)
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv
options = onnxruntime.SessionOptions()
options.intra_op_threads = 1                    # the model is tiny: one core is plenty
vad = onnxruntime.InferenceSession(MODEL, options)
state = {"memory": np.zeros((2, 1, 128), np.float32), "before": np.zeros(64, np.float32), "speaking": False, "hold": 0, 
         "kept": [], "pieces": 0, "frames": 0, "chances": collections.deque([0.0] * 150, maxlen=150), "saved": "", "running": True}

def sounds(path):                               # the microphone, or a recording(--file): one frame at a time
    if path:
        audio, rate = soundfile.read
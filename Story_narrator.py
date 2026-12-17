# Story Narrator: an AI that reads your story aloud and saves it as an audiobook (Codingal AI Expert, Module 6 Lesson 4)
# Run: python story_narrator.py (type a story) or python story_narrator.py --file my_story.txt (add --test: no questions, no sound)
import os, subprocess, sys

PACKAGES = ["numpy", "onnxruntime", "soundfile", "sounddevice", "phonemizer", "espeakng-loader"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])

import json, re, time, urllib.request, zipfile
import espeakng_loader
import numpy as np
import onnxruntime
import soundfile
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper

MODEL_URL = "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_kitten-tts-micro-ee18.zip"     # Codingal's shared Module 6 voice model (36 MB, first run only)
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.environ.get("M6_MODELS", os.path.join(HERE, "models"))
MODEL = os.path.join(MODELS, "kitten-tts-micro")        # Kitten TTS micro 0.8: 8 voices, 24,000 numbers a second
RATE, PAUSE = 24000, 0.4                                # the voice's sample rate; a 0.4 s breath after each sentence
SPEEDS = {"slow": 0.8, "normal": 1.0, "fast": 1.3}
END = r"(?<=[.!?])\s+"                                  # where a sentence ends: the spaces straight after . ! or ?
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv                             # --test: no questions and no sound, just print and save

if not os.path.exists(os.path.join(MODEL, "config.json")):  # first run only: download the model, the work offline
    print("First run: downloading the voice model (36 MB). Please wait...")
    zipfile.ZipFile(urllib.request.urlretrieve(MODEL_URL)[0]).extractall(MODELS)
EspeakWrapper.set_library(espeakng_loader.get_library_path()) # espeak-ng: installed by pip, it knows how English words sound
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
PHONEMES = EspeakBackend(language="en-us", preserve_punctuation=True, with_stress=True)
SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwyxyz"
TOKEN = {symbol: number for number, symbol in enumerate(SYMBOLS)} # Kitten TTS 0.8's list: every symbol
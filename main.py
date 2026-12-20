from fastapi.staticfiles import StaticFiles
from email.mime import text
from importlib.resources import path
import os
import shutil
import imageio_ffmpeg

ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
ffmpeg_dir = os.path.dirname(ffmpeg_path)
os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ["PATH"]

ffmpeg_standard = os.path.join(ffmpeg_dir, "ffmpeg.exe")

if not os.path.exists(ffmpeg_standard):
    shutil.copyfile(ffmpeg_path, ffmpeg_standard)

from fastapi import FastAPI
app = FastAPI()
@app.get("/menu")
def home():
    return {"message": "Welcome to the AI Voice Assistant"}
from fastapi import FastAPI

app = FastAPI()

@app.get("/menu")
def home():
    return {
        "message": "Welcome to the AI Voice Assistant",
        "menu": {
            "1": "Start Voice Assistant",
            "2": "Compose a Message",
            "3": "Help",
            "4": "Repeat Response",
            "5": "Exit"
        }
    }
@app.get("/help")
def help_menu():
    return {
        "message": "How to use the Voice Assistant",
        "instructions": {
            "1": "Start the voice assistant",
            "2": "Compose a message using your voice",
            "3": "Get help",
            "4": "Repeat the previous response",
            "5": "Exit the assistant"
        }
    }
from fastapi import UploadFile, File
import whisper
import tempfile

model = whisper.load_model("base")

@app.post("/speech-to-text")
async def speech_to_text(audio: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(
        suffix=".m4a", delete=False
    ) as temp:
         temp.write(await audio.read())
         path = temp.name

    try:
        result = model.transcribe(path, fp16=False)
        return {"recognized_text": result["text"]}
    finally:
       os.remove(path)
@app.post("/understand")
def understand(text: str):
  text = text.lower()

  if "hello" in text or "hi" in text:
    return {"intent": "Greeting", "response": "Hello! How can I help you?"}

  elif "help" in text:
    return {"intent": "Help", "response": "I can help you compose a message."}

  elif "message" in text:
    return {"intent": "Compose", "response": "What is your message?"}

  elif "repeat" in text:
    return {"intent": "Repeat", "response": "Repeat requested."}

  elif "bye" in text:
    return {"intent": "Exit", "response": "Goodbye!"}

  else:
    return {"intent": "Unknown",
             "response": "I heard you. please tell me what you need help with."}
from fastapi.responses import FileResponse
import pyttsx3

@app.get("/speak")
def speak(text: str):
    with tempfile.NamedTemporaryFile(
        suffix=".wav", delete=False
    ) as temp:
        path = temp.name

    engine = pyttsx3.init()
    engine.save_to_file(text, path)
    engine.runAndWait()
    engine.stop()

    return FileResponse(path, media_type="audio/wav")
@app.post("/voice-assistant")
async def voice_assistant(audio: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(
        suffix=".m4a", delete=False
    ) as temp:
        temp.write(await audio.read())
        path = temp.name

    try:
         result = model.transcribe(path, fp16=False)
         recognized_text = result["text"]

         response = understand(recognized_text)
 
         return {
             "recognized_text": recognized_text,
             "intent": response["intent"],
             "response": response["response"]
    }

    finally:
        os.remove(path)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

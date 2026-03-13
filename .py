language ='pt'

from IPython.display import Audio, display, Javascript
from google.colab import output
from base64 import b64decode


RECORD = """
const sleep = time => new Promise(resolve => setTimeout(resolve, time))
const b2text = blob => new Promise(resolve => {
  const reader = new FileReader()
  reader.onloadend = e => resolve(e.srcElement.result)
  reader.readAsDataURL(blob)
})
var record = time => new Promise(async resolve => {
  stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    recorder = new MediaRecorder(stream)
    chuncks = []
  recorder.ondataavailable = e => chuncks.push(e.data)
    recorder.start()
    await sleep(time)
    recorder.onstop = async () => {
      blob = new Blob(chuncks)
      text = await b2text(blob)
      resolve(text)
    }
    recorder.stop()
})
"""

def record(sec=5):
    display(Javascript(RECORD))
    js_result = output.eval_js('record(%s)' % (sec * 1000))
    audio = b64decode(js_result.split(',')[1])
    file_name = 'recorded.wav'
    with open(file_name, 'wb') as f:
        f.write(audio)
    return f'/content/{file_name}'


record_file = record()
display(Audio(record_file, autoplay=True))

!pip install git+https://github.com/openai/whisper.git -q

import whisper

model = whisper.load_model("small")
result = model.transcribe(record_file, fp16=False, language=language)
transcription = result["text"]
print(transcription)

!pip install openai

from openai import OpenAI
#client = OpenAI(api_key="API_KEY_WAS_DISABBLED")

import openai

#client = OpenAI(api_key="API_KEY_WAS_DISABBLED")

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "user", "content": transcription}
    ]
)

chatgpt_response = response.choices[0].message.content
print(chatgpt_response)

!pip install gTTS

from gtts import gTTS

gtts_objetc = gTTS(text=chatgpt_response, lang="pt", slow=False)
response_audio = "/content/response_audio.wav"
gtts_object.save(response_audio)
display(Audio(response_audio, autoplay=True))

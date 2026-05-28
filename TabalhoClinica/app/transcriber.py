import whisper

def transcrever_audio(caminho_audio: str) -> str:
    model = whisper.load_model("small")
    result = model.transcribe(caminho_audio, language="pt")
    return result["text"]
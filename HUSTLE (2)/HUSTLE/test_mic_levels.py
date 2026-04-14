import pyaudio
import numpy as np

def test_mic():
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=44100, input=True, frames_per_buffer=1024)
    print("Speak or CLAP now to see your volume levels (Ctrl+C to stop)...")
    try:
        while True:
            data = np.frombuffer(stream.read(1024, exception_on_overflow=False), dtype=np.int16)
            peak = np.average(np.abs(data)) * 2
            print(f"Volume Level: {int(peak)}")
    except KeyboardInterrupt:
        pass
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()

if __name__ == "__main__":
    test_mic()

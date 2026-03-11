import numpy as np
import pyaudio
from PySide6.QtCore import QThread, Signal

class AudioListenerThread(QThread):
    soundDetected = Signal()

    def __init__(self, threshold=0.01, chunk_size=1024):
        super().__init__()
        self.threshold = threshold # 소리 감지 민감도 (0.0~1.0 사이, 낮을수록 민감)
        self.chunk_size = chunk_size
        self.running = True
        self.p = pyaudio.PyAudio()
        self.stream = None

    def set_threshold(self, value):
        """민감도(임계값)를 실시간으로 변경합니다."""
        self.threshold = value

    def run(self):
        try:
            self.stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=44100,
                input=True,
                frames_per_buffer=self.chunk_size
            )

            while self.running:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                # 바이트 데이터를 numpy 배열로 변환
                audio_data = np.frombuffer(data, dtype=np.int16)
                # 정규화하여 볼륨 계산 (RMS)
                volume = np.sqrt(np.mean(audio_data.astype(float)**2)) / 32768.0
                
                # 설정값 이상의 소리가 나면 신호 발생
                if volume > self.threshold:
                    self.soundDetected.emit()
                    # 너무 잦은 반응을 방지하기 위해 아주 잠깐 대기
                    self.msleep(50) 

        except Exception as e:
            print(f"Audio Error: {e}")
        finally:
            self.stop()

    def stop(self):
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.p.terminate()
        self.quit()
        self.wait()

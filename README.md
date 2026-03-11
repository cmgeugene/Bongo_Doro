# 🐱 Bongo Doro (봉고 도로)
---
**Bongo Cat**(봉고 캣)에서 영감을 받아 만들어진 프로그램입니다.
**DORO**가 키보드 입력과 마이크 입력에 반응하여 화면 위를 미친 듯이 뛰어다니는 데스크톱 오버레이 프로그램입니다.

![Image](https://github.com/user-attachments/assets/8a503b8e-af56-4471-ba26-2877e421f243)

## ✨ 주요 기능

- **무작위 순간이동:** 사용자의 입력이 있을 때마다 지정된 영역 내에서 무작위 포즈로 순간이동합니다.
- **시스템 트레이 제어:** 우측 하단 트레이 아이콘을 통해 모든 옵션을 간편하게 설정하고 종료할 수 있습니다.
- **마이크 반응 모드:** 소리 크기에 따라 반응합니다. 트레이 메뉴에서 4단계 민감도 조절이 가능합니다. 트레이 메뉴에서 끌 수 있습니다.
- **키보드 반응 모드:** 키보드 입력에 반응합니다. 트레이 메뉴에서 끌 수 있습니다.
- **자유로운 영역 설정 (Move Mode):** 시스템 트레이 메뉴의 '이동 모드'를 통해 도로롱이 표시되는 구역의 위치와 크기를 드래그로 조절할 수 있습니다.


## 🚀 시작하기

### 실행 방법 (빌드된 파일)
1. `Release` 에서 빌드된 파일을 받아서 실행해주세요.
2. 시스템 트레이(우측 하단)에 생성된 도로롱 아이콘을 확인하세요.
(단일 파일이며, 순수 파이썬이라 기능에 비해 용량이 좀 큽니다..)

### 개발 환경 설정 (Python)
직접 코드를 수정하거나 변화하는 이미지를 수정하려면 다음 단계를 따르세요.

```powershell
# 가상환경 생성 및 활성화
python -m venv venv
.\venv\Scripts\Activate.ps1

# 필수 라이브러리 설치
pip install PySide6 pynput numpy pyaudio

# 프로그램 실행
python main.py
```

## 🛠 기술 스택
- **Language:** Python 3.13+
- **UI Framework:** PySide6 (Qt for Python)
- **Input Sensing:** pynput (Keyboard), PyAudio (Microphone)
- **Graphics:** QPainter (Manual rendering for high performance)

## 📁 폴더 구조
- `assets/`: 도로롱의 다양한 포즈 PNG 파일들 
(`base.png`는 필수 입니다.)
- `main.py`: 프로그램 진입점 및 시스템 트레이 제어
- `bongo_widget.py`: 메인 UI 및 렌더링/이동 로직
- `input_listener.py`: 전역 키보드 입력 감지 스레드
- `audio_listener.py`: 실시간 마이크 입력 감지 스레드

## 📝 참고 사항
- **이미지 교체:** `assets/` 폴더에 PNG 이미지를 추가하면 자동으로 로드되어 순간이동 시 무작위로 나타납니다.
    - 스탠딩 이미지인 `base.png` 외엔 확장자만 `.png`이면 인식합니다.
    - 배경이 투명한 이미지를 추천합니다.
- **보안 권한:** 마이크 반응 모드를 사용하려면 윈도우 설정에서 마이크 액세스 권한이 허용되어 있어야 합니다.


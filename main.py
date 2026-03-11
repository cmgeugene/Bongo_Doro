import sys
import os
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction, QActionGroup
from bongo_widget import BongoWidget
from input_listener import KeyboardListenerThread
from audio_listener import AudioListenerThread

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    bongo = BongoWidget()
    bongo.show()

    # 스레드들 초기화
    listener_thread = KeyboardListenerThread()
    audio_thread = AudioListenerThread(threshold=0.01) # 기본값: 보통

    tray = QSystemTrayIcon(app)
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'base.png')
    if os.path.exists(icon_path):
        tray.setIcon(QIcon(icon_path))

    # 트레이 우클릭 메뉴
    menu = QMenu()
    
    title_action = QAction("Bongo Doro Options")
    title_action.setEnabled(False)
    menu.addAction(title_action)
    menu.addSeparator()

    # [입력 방식 선택]
    keyboard_action = QAction("키보드 반응 (Keyboard)", menu)
    keyboard_action.setCheckable(True)
    keyboard_action.setChecked(True)
    keyboard_action.triggered.connect(lambda checked: setattr(bongo, 'listen_keyboard', checked))
    menu.addAction(keyboard_action)

    audio_action = QAction("마이크 반응 (Audio)", menu)
    audio_action.setCheckable(True)
    audio_action.setChecked(True)
    audio_action.triggered.connect(lambda checked: setattr(bongo, 'listen_audio', checked))
    menu.addAction(audio_action)

    # [마이크 민감도 서브메뉴]
    sensitivity_menu = menu.addMenu("마이크 민감도 (Sensitivity)")
    sens_group = QActionGroup(sensitivity_menu)
    
    # 민감도 단계 정의 (라벨, 임계값)
    sens_levels = [
        ("매우 예민 (Very High)", 0.003),
        ("예민 (High)", 0.007),
        ("보통 (Normal)", 0.015),
        ("둔함 (Low)", 0.05)
    ]

    for label, val in sens_levels:
        act = QAction(label, sensitivity_menu, checkable=True)
        if val == 0.015: act.setChecked(True) # 보통을 기본 선택으로
        act.triggered.connect(lambda v=val: audio_thread.set_threshold(v))
        sens_group.addAction(act)
        sensitivity_menu.addAction(act)

    menu.addSeparator()

    # 이동 모드 토글
    move_mode_action = QAction("이동 모드 (Move Mode)", menu)
    move_mode_action.setCheckable(True)
    move_mode_action.triggered.connect(lambda checked: bongo.set_move_mode(checked))
    menu.addAction(move_mode_action)

    menu.addSeparator()

    quit_action = QAction("종료 (Quit)")
    quit_action.triggered.connect(app.quit)
    menu.addAction(quit_action)

    tray.setContextMenu(menu)
    tray.setToolTip("Bongo Doro")
    tray.show()
    
    # 시그널 연결 및 시작
    listener_thread.keyPressed.connect(bongo.handle_key_press)
    listener_thread.keyReleased.connect(bongo.handle_key_release)
    audio_thread.soundDetected.connect(bongo.handle_sound)
    
    app.aboutToQuit.connect(listener_thread.stop)
    app.aboutToQuit.connect(audio_thread.stop)
    
    listener_thread.start()
    audio_thread.start()
    
    exit_code = app.exec()
    sys.exit(exit_code)

if __name__ == '__main__':
    main()

import os
from PIL import Image, ImageSequence

def make_gif_transparent(input_path, output_path, transparent_color=(255, 255, 255)):
    """
    GIF 파일의 특정 색상을 투명하게 변환합니다.
    기본값은 흰색(255, 255, 255)입니다.
    """
    img = Image.open(input_path)
    
    frames = []
    for frame in ImageSequence.Iterator(img):
        # RGBA로 변환
        frame = frame.convert("RGBA")
        datas = frame.getdata()
        
        new_data = []
        for item in datas:
            # 특정 색상과 일치하면 투명(0)으로 변경
            # 약간의 오차 범위를 허용하려면 조건을 수정할 수 있습니다.
            if item[0] >= transparent_color[0]-10 and item[1] >= transparent_color[1]-10 and item[2] >= transparent_color[2]-10:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        
        frame.putdata(new_data)
        frames.append(frame)

    # 투명도가 적용된 GIF로 다시 저장
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        optimize=False,
        duration=img.info.get('duration', 100),
        loop=0,
        disposal=2 # 이전 프레임을 지우고 새 프레임을 그림 (투명도 유지 핵심)
    )
    print(f"완료: {output_path}")

if __name__ == "__main__":
    # 예시: input.gif -> output.gif (흰색 배경 제거)
    # 실제 파일명에 맞게 수정해서 사용하세요.
    # make_gif_transparent("assets/doro_animation.gif", "assets/doro_transparent.gif")
    pass

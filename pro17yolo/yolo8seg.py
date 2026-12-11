# YOLO 이미지 세그멘테이션은 단일 신경망으로 객체 탐지와 인스턴스 분할(Instance Segmentation)을 동시에 처리해, 바운딩 박스뿐 아니라 개별 객체의 픽셀 단위 마스크·클래스·신뢰도를 실시간으로 뽑아내는 방식

# 세그멘테이션 장점
# • 실시간 속도: 2단계 계열이나 무거운 별도 분할 조합보다 추론 속도가 빨라 영상 스트림 처리에 유리합니다.
# • 정밀한 형태 파악: 단순 박스만으로는 어려운 윤곽·점유 영역 파악이 가능해 로봇 파지, 구역 분리, 결함 위치 특정 등에 도움이 됩니다.
# • 운영·배포 단순성: 모델 크기(n/s/m/l/x 등) 선택과 학습·검증·추론 일원화가 쉬워 엣지 환경이나 프로토타이핑에 적합합니다

import os, cv2, numpy as np
from ultralytics import YOLO

IMG_PATH = 'yolo_images/image1.jpg'
OUT_DIR = 'seg_mean_out'
os.makedirs(OUT_DIR, exist_ok=True)

im = cv2.imread(IMG_PATH)
assert im is not None, f'이미지 읽기 실패:{IMG_PATH}'

H, W = im.shape[:2]  # 원본 이미지 높이, 너비
print(H, W) # 175 287

# YOLO 세그멘테이션 모델
model = YOLO('yolo11n-seg.pt')
res = model(im)[0]
imsi = res
print('탐지 박스 정보 : ', imsi.boxes)
print('세그멘테이션 마스크 정보 : ', imsi.masks) # data(개별 마스크 이미지 자료), 

annotated = res.plot()
cv2.imwrite(os.path.join(OUT_DIR, '00_anno.jpg'), annotated)
# res.plot() : 원본 이미지 위에 바운딩 박스, 클래스명, 신뢰도, 마스크를 한번에 그려 BGR 이미지 반환
#            : 박스와 마스크를 이미지 위에 자동으로 그려준다.

if res.masks is None or len(res.masks.data) == 0:
    print('마스크가 없음(세그 결과x)')
    cv2.imshow('Segmentation result', annotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    raise SystemExit

m_small = res.masks.data.cpu().numpy() # 각 객체 마스크를 (N,H,W) 크기의 텐서로 반환
masks = np.stack([
    # 각 인스턴스 마스크를 원본크기로 (H,W)로 리사이즈 후 0 / 1 로 이진화  
    cv2.resize(m, (W, H), interpolation=cv2.INTER_NEAREST) > 0.5 for m in m_small
    # cv2.INTER_NEAREST : 흐림방지용 보간법
], axis=0)

# 세그 전 단계 : 마스크 프리 뷰
# 모든 인스턴스에 대해 or 연산
mask_union = (masks.any(axis=0).astype(np.uint8)* 255)
cv2.imwrite(os.path.join(OUT_DIR, '01_mask_preview.png'), mask_union)

# 최종 세그멘테이션 작업 : 컬러 오버레이 + 외곽선
def colorFunc(i):
    return((37 * i) % 256, (17 * i) % 256, (91 * i) % 256)
    # 각 채널은 다른 계수로 곱하고 256으로 나눈 나머지를 취하는 방식

final = im.copy() # 최종 합성곱 캔버스(원본 복사)
blend = np.zeros_like(im)  # 오버레이 색 채우기용 캔버스

for i, m in enumerate(masks):
    blend[m] = colorFunc(i) # 마스크 영역에 컬러 오버레이
    cnts, _ = cv2.findContours( # 마스크 경계 추출
        (m.astype(np.uint8) * 255), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    # 원본 이미지 복사본에 외곽선(흰색)만 얹어 경계를 시각화
    cv2.drawContours(final , cnts, -1, (255,255,255), 2, cv2.LINE_AA)

# 반투명 합성 : 원본(외곽선 포함) + 컬러 오버레이
final = cv2.addWeighted(final, 1.0, blend, 0.45, 0.0)
cv2.imwrite(os.path.join(OUT_DIR, '02_final_seg.jpg'), final)
cv2.imshow('final_seg', final)
cv2.waitKey(0)
cv2.destroyAllWindows()
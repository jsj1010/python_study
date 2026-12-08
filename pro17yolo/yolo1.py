# YOLO(You Only Look Once)는 이미지나 영상 속 물체의 위치와 종류를 실시간으로 탐지하는 
# 대표 딥러닝 객체 탐지(Object Detection) 모델
# 핵심특징:
# 1) 단일 단계 처리: 이미지를 여러 번 스캔하거나 후보 영역을 따로 뽑지 않고, 신경망에 한 번만 통과시켜 위치(Bounding Box)와 종류(Class)를 동시에 예측합니다.
# 2) 빠른 속도: 기존 2단계 방식(R-CNN 계열 등)보다 속도가 훨씬 빨라 실시간 영상 분석이나 저사양·엣지 환경에도 잘 맞습니다.
# 3) 기능 확장: 초기 객체 탐지 중심에서 발전해 객체 분할(Segmentation), 포즈 추정, 이미지 분류, 회전 객체 탐지(OBB) 등 다양한 컴퓨터 비전 작업으로 넓어졌습니다.

# 작동 원리 요약
# 1. 입력 이미지를 격자(Grid) 형태로 나눕니다.
# 2. 각 격자 셀이 물체의 중심 위치, 경계 상자 좌표, 신뢰도, 클래스 확률을 예측합니다.
# 3. 겹치는 박스 중 중복을 걸러내는 과정(NMS 등)을 거쳐 최종 탐지 결과를 만듭니다.

import os
from pathlib import Path

os.environ['KMP_DUPLICATE_LIB_OK'] = "True"
PROJECT_DIR = Path(__file__).resolve().parent
os.environ.setdefault('YOLO_CONFIG_DIR', str(PROJECT_DIR / '.ultralytics'))

# pip install ultralytics opencv-python

import ultralytics
ultralytics.checks()
import koreanize_matplotlib
from ultralytics import YOLO

model = YOLO(str(PROJECT_DIR / 'yolo11n.pt')) # nano 버전(가벼움)
print(model.names, len(model.names)) # {0: 'person', 1: 'bicycle', 2: 'ca...
# 참고 coco dataset 사용 - COCO 데이터셋(Common Objects in Context)은 컴퓨터 비전 모델의 학습과 성능 평가에 널리 쓰이는 대규모 이미지 데이터셋
# 주요 특징
# • 규모: 총 약 33만 장의 이미지로 구성되며, 이 중 약 20만 장에 어노테이션이 제공됩니다.
# • 클래스: 사람, 자동차, 동물, 가구, 스포츠 용품 등 일상 속 80개 객체 범주(class)를 다룹니다.
# • 지원 작업: 객체 탐지(Object Detection), 인스턴스 세그멘테이션(Instance Segmentation), 키포인트 탐지(Keypoint Detection), 이미지 캡셔닝(Captioning) 등에 활용됩니다.
# • 평가 지표: 평균 정밀도(mAP)와 평균 재현율(AR) 같은 표준 지표를 사용해 모델 성능을 비교하기 좋습니다.
from torchvision.ops import box_iou
print()
# 이미지 읽기 
from PIL import Image
import matplotlib.pyplot as plt
import sys

image_path = PROJECT_DIR / 'yolo_images' / 'dog.jpg'

try:
    image= Image.open(image_path)
    plt.imshow(image)
    plt.axis('off')
    plt.title('이미지 보기')
    plt.show()
except Exception as e:
    print(f'에러:{e}')
    sys.exit()

# 욜로 모델을 이용하여 객체 감지
import cv2
import numpy as np
try:
    # results = model(image)
    results = model(image, conf=0.25) # 신뢰도 25% 이상이면 객체 감지
    # print('results :', results)
except Exception as e:
    print(f'에러:{e}')
    sys.exit()

# pillow 이미지를 numpy배열로 변환 
image = np.array(image)
print('image shape : ', image.shape)        # (183, 275, 3)
print('image[:5, :5]의 픽셀값:', image[:5, :5]) # [[[ 70  61  30]....
print('image[0, 0]의 픽셀값:', image[0, 0]) # [70 61 30]

# 이미지 영역 자르기
cropped = image[:100, :100]
# print('cropped :', cropped)
plt.imshow(cropped)
plt.axis('off')
plt.show()

print()
# 모델 성능 지표 알아보기
# IoU 계산코드 : torchvision.box_iou() 함수를 사용하면 간단하게 계산가능
# 실제 정답 Bounding Box (직접 지정해야 함): 좌표형식 : x1, y1, x2, y2
from torchvision.ops import box_iou
import torch

true_box = torch.tensor([[50, 40, 400, 350]], dtype=torch.float32)
pred_boxes= results[0].boxes.xyxy.cpu() # 욜로모델이 예측한 Bounding box
iou = box_iou(true_box, pred_boxes)
print('IoU (Intersection over Union : 교집합영역 / 합집합 영역): ', iou)

from ultralytics import settings
settings.update({"datasets_dir": str(PROJECT_DIR / 'datasets')})

# YOLO nano모델의 mAP확인 : model.val()를 이용해 모델성능 평가
metrics = model.val(data='coco8.yaml', project=str(PROJECT_DIR / 'runs' / 'detect'))
print('precision :', metrics.box.mp)   # Mean Precision    0.570468
print('recall :', metrics.box.mr)      # Mean Recall       0.85
print('mAP@50 :', metrics.box.map50)   # IoU 0.50 기준 mAP 0.8605916
print('mAP@75 :', metrics.box.map75)   # IoU 0.75 기준 mAP 0.6964977
print('mAP@50:95 :', metrics.box.map)  # IoU 0.50 ~ 0.95 기준 mAP 0.636638
print('-------------------------------------')

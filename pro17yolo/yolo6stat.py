# 복수 이미지 탐지 결과를 DataFrame에 저장 후 통계, csv로 저장...

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import ultralytics
from ultralytics import YOLO
import koreanize_matplotlib
import matplotlib.pyplot as plt
import cv2
import numpy as np
from datetime import datetime
from pathlib import Path
import pandas as pd

model = YOLO('yolo11n.pt')
img_dir = 'yolo_images'
img_paths = [os.path.join(img_dir, f) for f in os.listdir(img_dir) if f.lower().endswith(('.jpg','.jpeg','.png'))]

print(img_paths)
# ['yolo_images\\dog.jpg', 'yolo_images\\image1.jpg', 'yolo_images\\image2.jpg', 'yolo_images\\image3.jpg', 'yolo_images\\petimage.jpg', 'yolo_images\\street_cat.jpg', 'yolo_images\\street_dog.jpg']

records = []

for path in img_paths:
    results = model(path, conf=0.25, verbose=False)[0]
    boxes = results.boxes
    names = results.names

    if len(boxes) == 0:
        records.append({
            'image': os.path.basename(path),
            'object_count':0,
            'classes':'',
            'avg_confidence':0.0
        })
        continue
    cls_ids = boxes.cls.cpu().numpy().astype(int)
    # print(cls_ids) # [5 0 0 0 0] [16 16]
    confs= boxes.conf.cpu().numpy()
    # print(confs)  # [0.94015 0.88822] 
    classes = [names[i] for i in cls_ids]
    # print(classes) # ['dog', 'dog'] ['person', 'person']
    avg_conf = float(confs.mean())

    records.append({
        'image': os.path.basename(path),
        'object_count':len(cls_ids),
        'classes':','.join(sorted(set(classes))),
        'avg_confidence':round(avg_conf,3)
    })

df = pd.DataFrame(records)
pd.set_option('display.max_columns', None)
# print(df)
# csv로 저장
df.to_csv('yolo6_report.csv', index=False, encoding='utf-8-sig')
print('csv 파일로 저장 : yolo6_report.csv ')
# ------------------------------------------------------------

# 저장된 csv 읽어 처리
df = pd.read_csv('yolo6_report.csv')
print(df.head(3))

num_images = len(df)
total_objects = df['object_count'].sum() # 총 탐지 건수
print('total_object : ', total_objects)

# 전체 신뢰도 평균
overall_avg_conf = df.loc[df['avg_confidence'] > 0, 'avg_confidence'].mean() if total_objects > 0 else 0.0

print('overall_avg_conf : ', overall_avg_conf)

# 클래스 별 등장 빈도 
class_counts = {}
for cls_str in df['classes']:
    if cls_str:
        for c in cls_str.split(","):
            class_counts[c] = class_counts.get(c, 0) + 1

# 출력
print('처리결고 요약 정리')
print(f'총 이미지 수 : {num_images}')
print(f'총 탐지 객체 수 : {total_objects}')
print(f'총 전체 신뢰도 평균 : {overall_avg_conf:.3f}')
print(f'총 클래스 별 등장 이미지 수 : ')
for k, v in sorted(class_counts.items()):
    print(f'- {k}: {v}')

print()
print(df[['object_count', 'avg_confidence']].describe())
#        object_count  avg_confidence
# count      7.000000        7.000000
# mean       3.000000        0.693286
# std        1.632993        0.111033

max_obj = df.loc[df['avg_confidence'].idxmax()]
print('가장 많이 감지된 객체는 ', max_obj)
# 가장 많이 감지된 객체는  image             street_dog.jpg
# object_count                   1
# classes                      dog
# avg_confidence             0.924

# 평균 신뢰도 막대 그래프
plt.figure(figsize=(8,4))
plt.bar(df['image'], df['avg_confidence'])
plt.title('이미지 신뢰도 평균')
plt.xlabel('이미지')
plt.ylabel('평균 신뢰도')
plt.ylim(0, 1)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
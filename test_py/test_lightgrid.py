import cv2
import numpy as np
import time

cap = cv2.VideoCapture(1)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
# 读取第一帧并转换为灰度图像
ret, prev_frame = cap.read()
prev_frame = cv2.resize(prev_frame, (160, 120))
prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)

# 初始化总体向量和有效向量计数器
total_vector = np.array([0, 0], dtype=np.float64)
valid_vector_count = 0
last_time = time.time()
while True:
    ret, frame = cap.read()
    frame = cv2.resize(frame, (160, 120))
    if not ret:
        break
    print("fps", 1/(time.time()-last_time))
    last_time = time.time()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 使用 Farneback 光流算法计算光流
    flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    # print(np.mean(flow, axis=(0, 1)))
    # print(flow.mean())
    avenue_a = np.mean(flow, axis=(0, 1))

    
    print("before:",avenue_a)

    # total_vector += np.sum(filtered_flow, axis=0)
    # valid_vector_count += len(filtered_flow)

    prev_gray = gray.copy()
    # print(total_vector)

cap.release()

print("Estimated total vector:", total_vector)
print("Valid vector count:", valid_vector_count)
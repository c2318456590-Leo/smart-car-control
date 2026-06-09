#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
import yaml

# 读取yaml文件
def get_yaml(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.load(f, Loader=yaml.FullLoader)
    except Exception as e:
        print('{} not found'.format(path))
        print(e)
        return None
    
def save_yaml(path, data):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)
    except Exception as e:
        print('{} not found'.format(path))
        print(e)

def limit_val(val, min_val, max_val):
    return max(min(val, max_val), min_val)

# 次数记录进行简单滤波，到达一定次数为真
class CountRecord:
    def __init__(self, stop_count=2) -> None:
        self.last_record = None
        self.count = 0
        self.stop_cout = stop_count

    def get_count(self, val):
        try:
            if val == self.last_record:
                self.count += 1
            else:
                self.count=0
                self.last_record = val
            return self.count
        except Exception as e:
            print(e)
    
    def __call__(self, val):
        self.get_count(val)
        # print("count:{}, val:{}".format(self.count, val))
        # 检测val的类型
        if self.count >= self.stop_cout:
            if type(val) == bool:
                return val
            return True
        else:
            return False
        
class KalmanFilter:
    def __init__(self):
        self.Pk_ = 0
        self.Pk = 0.2
        self.Xk_last = 0
        self.Gk = 0
        self.Q = 0.1
        self.R = 0.543

    def filter(self, real_input):
        self.Pk_ = self.Pk + self.Q
        self.Gk = self.Pk_ / (self.Pk + self.R)
        xk_next = self.Xk_last + self.Gk * (real_input - self.Xk_last)
        self.Pk = (1 - self.Gk) * self.Pk_
        self.Xk_last = xk_next
        return xk_next


if __name__ == '__main__':
    raw_data = [0.1, 0.5, 0.5, 0.5, 0.4, 0.5, -0.1, 0.4, 0.5, 0.4]
    filter_t = KalmanFilter()
    # for x in text:
    #     raw_data.append(int(x))
    x_hat = []
    for data_in in raw_data:
        x_hat.append(filter_t.filter(data_in))
    print(x_hat)

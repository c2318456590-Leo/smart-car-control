#!/usr/bin/python
# -*- coding: utf-8 -*-
import json


# 保存json文件
def save_json(data_name, data_j):
    with open(data_name, "w", encoding="utf-8") as fp:
        json.dump(data_j, fp, ensure_ascii=False)


def read_json(json_path):
    with open(json_path, encoding='utf-8', mode='r') as f:
        f_read = f.read()  # f_read是字符串
    json_data = json.loads(f_read)
    return json_data


if __name__ == "__main__":
    # s = {"init": [92, 86, 32, 55], "car_basket": {"state": True}}
    # save_json("car_set.json", s)
    j_data = read_json("car_set.json")
    print(j_data)

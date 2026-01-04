import random
from time import sleep
import requests
import json
import datetime
import csv
import os  # 用于检查文件是否存在
from chinese_calendar import is_workday, is_holiday

# 打卡接口配置
url = "https://wdk.chinasoftinc.com:18020/ehr_daka/icss/web/attEmpLog/saveAttEmpLog.welinkEmp"
payload = {
    "versionCode": 58,
    "checkType": 1,
    "type": 1,
    "longitude": 113.569515,
    "latitude": 22.372315,
    "altitude": "Android",
    "verticalAccuracy": "Android",
    "openId": "0000360787@csi"
}
headers = {
    'Host': "wdk.chinasoftinc.com:18020",
    'User-Agent': "Mozilla/5.0 (Linux; Android 15; NX769J Build/AQ3A.240812.002; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/127.0.6533.103 Mobile Safari/537.36 HuaWei-AnyOffice/1.0.0/com.huawei.welink",
    'Accept': "application/json, text/javascript, */*; q=0.01",
    'Accept-Encoding': "gzip, deflate, br, zstd",
    'sec-ch-ua': "\"Not)A;Brand\";v=\"99\", \"Android WebView\";v=\"127\", \"Chromium\";v=\"127\"",
    'sec-ch-ua-platform': "\"Android\"",
    'X-Requested-With': "XMLHttpRequest",
    'sec-ch-ua-mobile': "?1",
    'Content-Type': "application/json;charset=UTF-8",
    'Origin': "https://wdk.chinasoftinc.com:18020",
    'Sec-Fetch-Site': "same-origin",
    'Sec-Fetch-Mode': "cors",
    'Sec-Fetch-Dest': "empty",
    'Referer': "https://wdk.chinasoftinc.com:18020/daka/",
    'Accept-Language': "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7"
}

# CSV文件路径（本目录下）
CSV_FILE_PATH = r"C:\Users\Administrator\Desktop\xyf_py\daka_records.csv"


def is_workday_advanced():
    """判断今天是否是工作日（考虑法定节假日、调休）"""
    today = datetime.datetime.now().date()
    return is_workday(today)


def save_daka_record(record_data):
    """
    将打卡记录保存到CSV文件（持久化，递增追加）
    :param record_data: 字典格式的打卡记录，包含：日期、打卡状态、响应信息、打卡时间
    """
    # 定义CSV表头
    csv_headers = ["日期", "打卡状态", "响应信息", "打卡时间"]

    # 检查文件是否存在，不存在则创建并写入表头，存在则追加
    file_exists = os.path.exists(CSV_FILE_PATH)

    with open(CSV_FILE_PATH, mode='a', newline='', encoding='utf-8') as f:
        # 创建CSV写入器
        writer = csv.DictWriter(f, fieldnames=csv_headers)

        # 如果文件不存在，先写入表头
        if not file_exists:
            writer.writeheader()

        # 追加写入本次打卡记录
        writer.writerow(record_data)


if __name__ == "__main__":
    # 获取当前时间相关信息
    now = datetime.datetime.now()
    today = now.date()
    today_str = today.strftime("%Y-%m-%d")
    current_time_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # 初始化打卡记录字典
    daka_record = {
        "日期": today_str,
        "打卡状态": "",
        "响应信息": "",
        "打卡时间": current_time_str
    }

    if is_workday_advanced():
        # 工作日：执行打卡并记录
        sleep(random.randint(60, 120))
        try:
            response = requests.post(url, data=json.dumps(payload), headers=headers)
            response_text = response.text
            print(response_text)
            print(f"✅ 今天({today_str})是工作日（含调休），打卡请求已发送")

            # 填充打卡记录
            daka_record["打卡状态"] = "打卡成功"
            daka_record["响应信息"] = response_text
        except Exception as e:
            # 捕获打卡过程中的异常（如网络错误）并记录
            error_msg = f"打卡失败：{str(e)}"
            print(error_msg)
            daka_record["打卡状态"] = "打卡失败"
            daka_record["响应信息"] = error_msg
    else:
        # 非工作日：区分周末/节假日并记录
        if today.weekday() >= 5:  # 5=周六，6=周日
            status = "跳过打卡（周末）"
            print(f"❌ 今天({today_str})不是工作日（周末），跳过打卡")
        else:
            status = "跳过打卡（法定节假日）"
            print(f"❌ 今天({today_str})不是工作日（法定节假日），跳过打卡")

        # 填充跳过打卡的记录
        daka_record["打卡状态"] = status
        daka_record["响应信息"] = "非工作日，无需打卡"

    # 保存本次打卡记录到CSV（核心新增功能）
    save_daka_record(daka_record)
    print(f"📝 本次打卡记录已保存到 {CSV_FILE_PATH}")
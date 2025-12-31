import os
import re
import pdfplumber
import tkinter as tk
from tkinter import filedialog
from pypdf import PdfWriter, PdfReader

# ================= 选择文件夹 =================
def select_directory():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="请选择PDF文件夹")

# ================= 提取PDF文本 =================
def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text

# ================= check if meal receipt =================
def is_catering_invoice(text):
    keywords = [
        "*餐饮服务*",
        "餐饮服务",
        "餐饮",
        "*其他食品*",
        "其他食品",
        "食品"
    ]
    return any(k in text for k in keywords)

# =================  Extract amount including tax  =================
def extract_total_amount(text):
    pattern = r"价税合计.*?小写.*?[¥￥]?\s*([0-9]+\.[0-9]{2})"
    match = re.search(pattern, text, re.S)
    return float(match.group(1)) if match else None

# ================= Main =================
def main():
    folder = select_directory()
    if not folder:
        print("未选择文件夹，程序结束")
        return

    writer = PdfWriter()
    total_sum = 0.0
    count = 0

    for file in os.listdir(folder):
        if not file.lower().endswith(".pdf"):
            continue
        
        if file == "餐饮发票汇总.pdf": #if new receipt added re-caculte the amount and skip exsiting file 
            continue

        pdf_path = os.path.join(folder, file)
        text = extract_text(pdf_path)

        # 只处理餐饮发票
        if not is_catering_invoice(text):
            print(f"跳过（非餐饮）：{file}")
            continue

        amount = extract_total_amount(text)
        print(f"餐饮发票：{file} -> {amount}")

        if amount is None:
            print(f"⚠ 未识别价税合计：{file}")
            continue

        # 累加金额
        total_sum += amount
        count += 1

        # 合并PDF（逐页）
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            writer.add_page(page)

    if count == 0:
        print("未找到可用的餐饮发票")
        return

    output_pdf = os.path.join(folder, "餐饮发票汇总.pdf")
    with open(output_pdf, "wb") as f:
        writer.write(f)

    print("\n✅ 处理完成")
    print(f"餐饮发票数量：{count}")
    print(f"餐饮发票价税合计总额：{round(total_sum, 2)}")
    print(f"合并后的PDF：{output_pdf}")

# ================= 入口 =================
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"发生错误: {e}")
    finally:
        input("\n按回车键退出...")

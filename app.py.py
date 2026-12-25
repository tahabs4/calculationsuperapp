from flask import Flask, render_template, jsonify, request
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as p
import uuid
import os
import time
import threading
import sympy as sp

from sympy.parsing.sympy_parser import (
    standard_transformations,
    implicit_multiplication_application
)

from openai import OpenAI

transformations = standard_transformations + (
    implicit_multiplication_application,
)

app = Flask(__name__)

os.makedirs("javascript/static", exist_ok=True)


# حذف تصاویر پس از مدت مشخص
def dfl(filepath, delay=80):

    def delete():
        time.sleep(delay)

        if os.path.exists(filepath):
            os.remove(filepath)

    threading.Thread(
        target=delete,
        daemon=True
    ).start()


# صفحه اصلی
@app.route("/")
def home():
    return render_template("test.html")


# اتحاد مربع سه جمله‌ای
@app.route("/u2", methods=["POST"])
def u2():

    data = request.get_json()

    number1 = str(data["number1"])
    number2 = str(data["number2"])
    number3 = str(data["number3"])

    ui = number1.replace("^", "**")
    ui2 = number2.replace("^", "**")
    ui3 = number3.replace("^", "**")

    try:
        ui = sp.parse_expr(ui, transformations=transformations)
        ui2 = sp.parse_expr(ui2, transformations=transformations)
        ui3 = sp.parse_expr(ui3, transformations=transformations)

    except Exception as e:
        print(e)

        return jsonify({
            "success": False,
            "error": "لطفا عبارت‌ها را درست وارد کنید."
        })

    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join("javascript/static", filename)

    f = (ui + ui2 + ui3)**2
    r = sp.expand(f)

    f = sp.latex(f)
    r = sp.latex(r)

    p.figure(figsize=(10, 5))

    p.text(0.1, 0.7, r"$(a+b+c)^2$", fontsize=20)
    p.text(0.1, 0.5, r'${}$'.format(f), fontsize=20)
    p.text(0.1, 0.3, r'${}$'.format(r), fontsize=20)

    p.axis("off")
    p.savefig(filepath, dpi=150, bbox_inches="tight")
    p.close()

    dfl(filepath, 80)

    return jsonify({
        "success": True,
        "image": f"/static/{filename}"
    })


# اتحاد مربع دو جمله‌ای
@app.route("/u1", methods=["POST"])
def u1():

    data = request.get_json()

    number4 = str(data["number4"])
    number5 = str(data["number5"])
    which = str(data["which"])

    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join("javascript/static", filename)

    ui = number4.replace("^", "**")
    ui2 = number5.replace("^", "**")

    try:
        ui = sp.parse_expr(ui, transformations=transformations)
        ui2 = sp.parse_expr(ui2, transformations=transformations)

    except Exception as e:
        print(e)

        return jsonify({
            "success": False,
            "error": "لطفا عبارت‌ها را درست وارد کنید."
        })

    if which == "+":
        f = (ui + ui2)**2
        r = sp.expand(f)

    else:
        f = (ui - ui2)**2
        r = sp.expand(f)

    f = sp.latex(f)
    r = sp.latex(r)

    p.figure(figsize=(10, 5))

    if which == "+":
        p.text(0.1, 0.7, r"$(a+b)^2$", fontsize=20)

    else:
        p.text(0.1, 0.7, r"$(a-b)^2$", fontsize=20)

    p.text(0.1, 0.5, r'${}$'.format(f), fontsize=20)
    p.text(0.1, 0.3, r'${}$'.format(r), fontsize=20)

    p.axis("off")
    p.savefig(filepath, dpi=150, bbox_inches="tight")
    p.close()

    dfl(filepath, 80)

    return jsonify({
        "success": True,
        "image": f"/static/{filename}"
    })


# اتحاد یاب با هوش مصنوعی
@app.route("/u4", methods=["POST"])
def u4():

    data = request.get_json()

    n6 = str(data["number6"])

    filename = f"{uuid.uuid4()}.png"
    filepath = os.path.join("javascript/static", filename)

    res = ""
    error = ""
    s = True

    ui2 = n6.replace("^", "**")

    # بررسی عبارت ورودی
    try:
        ui2 = sp.parse_expr(
            ui2,
            transformations=transformations
        )

    except Exception as e:
        print(e)

        return jsonify({
            "success": False,
            "error": "لطفا عبارت را درست وارد کنید."
        })

    # اتصال به هوش مصنوعی
    try:

        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key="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"
        )

        completion = client.chat.completions.create(

            model="nvidia/nemotron-3.5-super-vl:free",

            messages=[
                {
                    "role": "user",

                    "content": f"""
گر عبارت داده‌شده را بتوان به شکل **مربع یا مکعب دو متغیره به اضافه عبارت خطی باقیمانده** یا **مزدوج ((a+b)(a-b))به اضافه عبارت خطی باقیمانده** یا ** مربع یا مکعب دو متغیره به اضافه عبارت خطی باقیمانده **نوشت، آن را دقیقاً به شکل (دوجمله‌ای)^2یا3 + عبارات خطی بدون فاصله اضافی (مثلاً (a+b)^2+3a) یا (دو جمله ای جمع)(دو جمله ای تفاضل) + عبارت خطی باقیمانده برگردان. در غیر این صورت فقط False بگو. قوانین:  

1از نماد ^ برای توان استفاده کن 

2 (بدون توضیحات اضافی یا لَتَخ/فورملت ریاضی یا علامت ها اطراف جواب (فقط خروجی ساده

3. نام‌متغیرها حتماً به صورت a,b,c,d,e,f,g,h,I,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z,A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z باشند  

4. ترم‌های خطی را ساده‌شده و به ترتیب حروف الفبا بنویس (مثلاً 2a + 3b) 

5. اگر نتیجه False  بود فقط و فقط بنویس False 

عبارت :  {ui2}
"""
                }
            ]
        )

        res = (
            completion.choices[0].message.content or ""
        ).strip()

    except Exception as e:

        print(e)
        s = False

        if "403" in str(e):
            error = "دسترسی به سرویس هوش مصنوعی مسدود شده است."

        elif "404" in str(e):
            error = "مدل هوش مصنوعی در دسترس نیست."

        elif "Connection" in str(e):
            error = "لطفا اتصال خود به اینترنت را بررسی کنید."

        elif "timed out" in str(e):
            error = "زمان پاسخ‌گویی سرور به پایان رسید."

        elif "429" in str(e):
            error = "تعداد درخواست‌ها بیش از حد مجاز است."

        else:
            error = "خطایی در ارتباط با هوش مصنوعی رخ داده است."

    # بررسی وضعیت درخواست
    if not s:
        return jsonify({
            "success": False,
            "error": error
        })

    # بررسی پاسخ خالی
    if not res:
        return jsonify({
            "success": False,
            "error": "پاسخی از هوش مصنوعی دریافت نشد."
        })

    # بررسی پیدا نشدن اتحاد
    if res == "False":
        return jsonify({
            "success": False,
            "error": "هیچ اتحادی برای این عبارت پیدا نشد."
        })

    # پردازش پاسخ هوش مصنوعی
    try:

        res = res.replace("^", "**")

        r = sp.parse_expr(
            res,
            transformations=transformations
        )

        # بررسی صحت جبری پاسخ
        if sp.simplify(sp.expand(r - ui2)) != 0:

            return jsonify({
                "success": False,
                "error": "پاسخ هوش مصنوعی از نظر جبری صحیح نیست."
            })

        r = sp.latex(r)
        f = sp.latex(ui2)

        p.figure(figsize=(10, 5))

        p.text(
            0.1, 0.5,
            r'${}$'.format(f),
            fontsize=20
        )

        p.text(
            0.1, 0.3,
            r'${}$'.format(r),
            fontsize=20
        )

        p.axis("off")

        p.savefig(
            filepath,
            dpi=150,
            bbox_inches="tight"
        )

        p.close()

        dfl(filepath, 80)

        return jsonify({
            "success": True,
            "image": f"/static/{filename}"
        })

    except Exception as e:

        print(e)

        return jsonify({
            "success": False,
            "error": "پاسخ دریافتی از هوش مصنوعی معتبر نیست."
        })


if __name__ == "__main__":
    app.run(debug=True)
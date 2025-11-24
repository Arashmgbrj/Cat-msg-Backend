from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import random
import os
import requests  
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import string
from sqlalchemy import or_,and_,desc

app = Flask(__name__)

application = app

# تنظیمات پایگاه داده SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydatabase.db'  # فایل دیتابیس در همان پوشه برنامه ایجاد می‌شود
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # برای جلوگیری از هشدارها
app.config['UPLOAD_FOLDER'] = 'images'  # تغییر نام پوشه به images
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}  # فرمت‌های مجاز

# ایجاد شیء SQLAlchemy
db = SQLAlchemy(app)
# تعریف مدل User
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    bio = db.Column(db.String(120), nullable=False, default='bio')
    img = db.Column(db.String(120), nullable=False, default='/images/img.jpg')  # مسیر فایل عکس
    active_code = db.Column(db.String(120), nullable=False, unique=True)
    status = db.Column(db.String(120), nullable=False)
    token = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'
# تعریف مدل User
class Chat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender = db.Column(db.String(120) ,nullable=False)
    recever = db.Column(db.String(120), nullable=False)
    text = db.Column(db.Text, nullable=False)



    def __repr__(self):
        return f'<Id {self.id}>'

# ایجاد جداول در پایگاه داده (فقط یک بار اجرا شود)
with app.app_context():
    db.create_all()


def SendSms(name,code):
    # اطلاعات حساب کاربری
    username = "username"
    password = "pass"  # اینجا پسورد رو قرار بدهید

# تنظیمات سرور SMTP
    smtp_server = "mail.yourserver"
    smtp_port = 465

# ساخت پیام ایمیل
    to_address = name
    subject = "catmessager "
    body = f"logincode {code}"

    msg = MIMEMultipart()
    msg['From'] = username
    msg['To'] = to_address
    msg['Subject'] = subject

    msg.attach(MIMEText(body, 'plain'))

# اتصال به سرور SMTP و ارسال ایمیل
    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(username, password)
            server.sendmail(username, to_address, msg.as_string())
        print("ایمیل با موفقیت ارسال شد.")
    except Exception as e:
        print("err", e)

# تابع برای تولید رشته تصادفی
def generate_random_string(length=20):
    characters = string.ascii_letters + string.digits  # حروف بزرگ و کوچک و اعداد
    random_string = ''.join(random.choice(characters) for _ in range(length))
    return random_string

# تابع برای تولید عدد تصادفی
def generate_random_number(length=20):
    characters = string.digits  # فقط اعداد
    random_string = ''.join(random.choice(characters) for _ in range(length))
    return random_string

# تابع برای بررسی فرمت فایل
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


# مسیر اصلی
@app.route("/")
def home():
    return jsonify({"message": "Ok"}), 200

# مسیر برای افزودن کاربر جدید
@app.route('/adduser', methods=['POST'])
def add_user():
    data = request.json  # دریافت داده‌ها از درخواست JSON

    # بررسی وجود ایمیل در دیتابیس
    existing_user = User.query.filter_by(email=data.get('email')).first() is not None
    act = generate_random_number(4)


    if existing_user:
        user = User.query.filter_by(email=data.get('email')).first()
        user.active_code = act
        db.session.commit()



        
        SendSms(data.get('email'),act)
        return jsonify({"exist": act}), 201


    # اگر همه چیز درست بود، کاربر جدید را اضافه کنید
    new_user = User(
        username=data.get('email'),
        email=data.get('email'),
        bio="bio",
        img="img.jpg",
        active_code=act,
        status="nactive",
        token=generate_random_string(20)
    )
    db.session.add(new_user)
    db.session.commit()
    SendSms(data.get("email"),act)
    return jsonify({"message": act}), 201

# مسیر برای بررسی توکن
@app.route('/check_token', methods=['POST'])
def check_token():
    data = request.json
    token = data.get('token')

    if not token:
        return jsonify({"error": "Token is required"}), 400

    # بررسی وجود توکن در دیتابیس
    user = User.query.filter_by(token=token).first()

    if user:
        if user.status == "ok":
            return jsonify({"result": True}), 200
        elif user.status == "ban":
            return jsonify({"result": False, "message": "User is banned"}), 500
    else:
        return jsonify({"result": False, "message": "User not found"}), 400

# مسیر برای بررسی کد فعال‌سازی
@app.route('/validatecode', methods=['POST'])
def validatecode():
    data = request.json
    code = data.get('code')
    email_re = data.get('email')
    


    if not code:
        return jsonify({"error": "Token is required"}), 400
    

    # بررسی وجود کاربر در دیتابیس
    user = User.query.filter_by(email=email_re).first()
    
 

    ac = generate_random_number(4)
    if user:
        if user.active_code == code:
            user.active_code = ac
            db.session.commit()
            return jsonify({"result": user.token}), 200
        else:
            return jsonify({"result": False}), 400
    else:
        return jsonify({"result": False, "message": "User not found"}), 400



@app.route('/resetcode', methods=['POST'])
def resetcode():
    data = request.json
    email_re = data.get('email')
    

    # بررسی وجود کاربر در دیتابیس
    user = User.query.filter_by(email=email_re).first()
    
 

    ac = generate_random_number(4)
    if user:
        user.active_code = ac
        db.session.commit()
        SendSms(email_re,ac)
        return  jsonify({"result": ac}),200


        
      
    else:
        return jsonify({"result": False, "message": "User not found"}), 400








# مسیر برای جستجوی کاربران
@app.route("/finduser/<name>")
def finduser(name):
    try:
        # جستجو برای کاربرانی که username شبیه name باشد
        users = User.query.filter(
            or_(
                User.username.ilike(f'%{name}%'),
            )
        ).all()

        # تبدیل نتایج به فرمت JSON و بازگشت به کاربر
        users_list = [{
            "username": user.username,
            "bio": user.bio,
            "img": f"/images/{user.img}",  # تغییر مسیر به images
            "id": user.id
        } for user in users]

        return jsonify(users_list), 200

    except Exception as e:
        return jsonify({"result": "fail", "error": str(e)}), 400

# مسیر برای ویرایش کاربر
@app.route("/edituser", methods=['POST'])
def edituser():
    # دریافت داده‌ها از فرم
    bio = request.form.get('bio')
    username = request.form.get('username')
    file = request.files.get('img')  # دریافت فایل عکس
    token = request.form.get('token')  # دریافت توکن

    user = User.query.filter_by(token=token).first()

    if not user:
        return jsonify({"error": "User not found"}), 404

    # به‌روزرسانی bio اگر ارسال شده باشد
    if bio:
        user.bio = bio

    # اگر نام کاربری تغییر کرده باشد
    if username and username != user.username:
        old_username = user.username
        user.username = username

        # به‌روزرسانی چت‌هایی که receiver یا sender برابر با نام کاربری قدیمی است
        chats_receiver = Chat.query.filter_by(recever=old_username).all()
        chats_sender = Chat.query.filter_by(sender=old_username).all()

        for chat in chats_receiver:
            chat.recever = username

        for chat in chats_sender:
            chat.sender = username

    # اگر فایل عکس ارسال شده باشد
    if file and allowed_file(file.filename):
        # تولید نام منحصر به فرد برای فایل
        filename = generate_random_string(20) + '.' + file.filename.rsplit('.', 1)[1].lower()
        try:
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            user.img = filename  # ذخیره مسیر فایل در فیلد img
        except Exception as e:
            return jsonify({"error": f"Error saving file: {str(e)}"}), 500

    db.session.commit()

    return jsonify({"message": "User updated successfully"}), 200
@app.route("/userinfo", methods=['POST'])
def userinfo():
    # دریافت داده‌ها از JSON
    data = request.json
    token = data.get('token')

    # بررسی وجود توکن
    if not token:
        return jsonify({"result": "Token is required"}), 400

    # جستجوی کاربر بر اساس توکن
    user = User.query.filter_by(token=token).first()

    # اگر کاربر وجود داشت، اطلاعاتش را بازگردان
    if user:
        user_data = {
            "name": user.username,
            "bio": user.bio,
            "img": f"/images/{user.img}",  # مسیر کامل عکس
            "ph": user.email
        }
        return jsonify({"result": user_data}), 200
    else:
        return jsonify({"result": "User not found"}), 404

@app.route('/images/<filename>')  # تغییر مسیر به images
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)




@app.route('/getchats/<token>')
def getchats(token):
    if not token:
        return jsonify({"error": "Token is required"}), 400

    user = User.query.filter_by(token=token).first()

    if not user:
        return jsonify({"error": "User not found"}), 404

    try:
        # دریافت تمام چت‌هایی که کاربر در آن‌ها به عنوان sender یا receiver حضور دارد
        chats = Chat.query.filter(
            or_(
                Chat.sender == user.username,
                Chat.recever == user.username
            )
        ).order_by(desc(Chat.id)).all()

        # تبدیل چت‌ها به فرمت JSON
        chats_list = [{"id": chat.id, "sender": chat.sender, "receiver": chat.recever, "message": chat.text} for chat in chats]

        # ایجاد لیست منحصربه‌فرد از کاربران (sender و receiver)
        l = []
        unique_ids = set()  # برای نگهداری id‌های منحصربه‌فرد

        for chat in chats_list:
            # بررسی receiver
            receiver_username = chat['receiver']
            user_d = User.query.filter_by(username=receiver_username).first()
            if user_d and user_d.id not in unique_ids:
                l.append({
                    "username": receiver_username,
                    'img': user_d.img,
                    "id": user_d.id,
                    "bio":user_d.bio
                })
                unique_ids.add(user_d.id)  # اضافه کردن id به مجموعه

            # بررسی sender
            sender_username = chat['sender']
            user_d = User.query.filter_by(username=sender_username).first()
            if user_d and user_d.id not in unique_ids:
                l.append({
                    "username": sender_username,
                    'img': user_d.img,
                    "id": user_d.id,
                    "bio":user_d.bio
                })
                unique_ids.add(user_d.id)  # اضافه کردن id به مجموعه

        return jsonify({"result": l}), 200

    except Exception as e:
        # در صورت بروز خطا، خطا را لاگ کرده و پاسخ مناسب برگردانید
        app.logger.error(f"Error fetching chats: {e}")
        return jsonify({"error": "Internal server error"}), 500




@app.route('/getchatsuser/<token>/<id>')
def getchatsuser(token, id):
    # return jsonify({"error": "Token is required"}), 200

    if not token:
        return jsonify({"error": "Token is required"}), 400

    # یافتن کاربر بر اساس توکن
    user_gh = User.query.filter_by(token=token).first()
    # یافتن کاربر بر اساس id
    user_h = User.query.filter_by(id=id).first()

    # بررسی وجود کاربران
    if not user_gh or not user_h:
        return jsonify({"error": "User not found"}), 404

    try:
        # دریافت تمام چت‌هایی که بین دو کاربر اتفاق افتاده است
        chats = Chat.query.filter(
            or_(
                and_(
                    Chat.sender == user_gh.username,
                    Chat.recever == user_h.username
                ),
                and_(
                    Chat.sender == user_h.username,
                    Chat.recever == user_gh.username
                )
            )
        ).all()

        # تبدیل چت‌ها به فرمت JSON
        chats_list = [{"id": chat.id, "sender": chat.sender, "receiver": chat.recever, "message": chat.text} for chat in chats]

        return jsonify({"result": chats_list}), 200

    except Exception as e:
        # در صورت بروز خطا، خطا را لاگ کرده و پاسخ مناسب برگردانید
        app.logger.error(f"Error fetching chats: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/receverinfo/<id_r>")
def receverinfo(id_r):
    try:
        user_find = User.query.filter_by(id = id_r ).first()
        data = {
            "username":user_find.username,
            "bio":user_find.bio,
            "img":user_find.img
        }
        return jsonify({"result":data}),200

    except:
        return jsonify({"result":"no"}),400







@app.route("/addchat" ,  methods=['POST'])
def addchat():
    data = request.json

    user_base = User.query.filter_by(token=data.get("token")).first()
    user_guest = User.query.filter_by(id=data.get("id")).first()
    text_re= data.get("text")
    new_chat = Chat(
        sender = user_base.username,
        recever = user_guest.username,
        text = text_re
       
    )
    db.session.add(new_chat)
    db.session.commit()
    return jsonify({"message": "act"}), 201








# اجرای برنامه
if __name__ == '__main__':
    # ایجاد پوشه images اگر وجود ندارد
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    app.run(debug=True, host='0.0.0.0', port=5000)


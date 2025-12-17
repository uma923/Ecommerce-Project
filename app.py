from flask import Flask,request,redirect,url_for,render_template,session,flash,make_response 
from flask_session import Session
from werkzeug.utils import secure_filename # it checks wheather filename consists of extra '/'',' or '.'
from mysql.connector import (connection)
from otp import genotp
from cmail import send_mail
from xhtml2pdf import pisa
from stoken import endata,dndata
import bcrypt
import os
import re
from io import BytesIO
import razorpay
client = razorpay.Client(auth=("rzp_test_Rp3z0SpmaO7JHR", "syEy7yFk1Ypf0R4jHVB5401a"))
BASE_DIR=os.path.abspath(os.path.dirname(__file__)) #return current file directory path 
UPLOAD_FOLDER=os.path.join(BASE_DIR,'static','uploads')
ALLOWED_EXTENSIONS={"png","jpeg","gif","webp","jpg"}
MAX_CONTENT_LENGTH=6*1024*1024 #6MB
os.makedirs(UPLOAD_FOLDER,exist_ok=True)
mydb= connection.MySQLConnection(user='root',host='localhost',password='Mysql',db='ecom_data')
app=Flask(__name__)
app.secret_key='code@8989'
app.config['SESSION_TYPE']='filesystem'
app.config['UPLOAD_FOLDER']=UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH']=MAX_CONTENT_LENGTH
@app.route('/')
def index():
    return render_template('welcome.html')
@app.route('/home')
def home():
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items')
        allitems_data=cursor.fetchall()
        cursor.close()
    except Exception as e:
        app.logger.exception(f'DB error failed to store data{e}')
        flash('Could not fetch items')
        return redirect(url_for('index'))
    else:
        return render_template('index.html',allitems_data=allitems_data)
@app.route('/admincreate',methods=['GET','POST'])
def admincreate():
    if request.method=='POST':
        username=request.form['username'].strip()
        useremail=request.form['email'].strip()
        userpassword=request.form['password'].strip()
        useraddress=request.form['address'].strip()
        userphone=request.form['phone_no'].strip()
        useragree=request.form['agree'].strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where admin_email=%s',[useremail])
            count_email=cursor.fetchone() #(0,) #(1,)
        except Exception as e :
            print(e)
            flash('could not connect to server')
            return redirect(url_for('admincreate'))
        else:
            if count_email[0]==0:
                otp=genotp()
                userdata={'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'userphone':userphone,'useragree':useragree,'userotp':otp}
                subject='Verifying Mail for Ecommi-App'
                body=f'Use the given OTP for Email verification {otp}'
                send_mail(to=useremail,subject=subject,body=body)
                flash('OTP has been sent given mail')
                return redirect(url_for('otpverify',data=endata(userdata)))
            elif count_email[0]==1:
                flash('User already existed. pls check user details or login')
                return redirect(url_for('admincreate'))
    return render_template('admincreate.html')
@app.route('/otpverify/<data>',methods=['GET','POST'])
def otpverify(data):
    try:
        de_userdata=dndata(data) #{'username':'anusha','useremail':'anusha@gmail.com','userpassword':'1223','useraddress':'xyz','userphone':'1231231231','useragree':'on','userotp':'F6hJ8i'}
    except Exception as e:
        print(e)
        flash('could not verify otp')
        return redirect(url_for('otpverify',data=data))
    else:
        if request.method=='POST':
            user_otp=request.form['otp'] #'F6hJ8i'
            if de_userdata['userotp']==user_otp:
                byte_password=de_userdata['userpassword'].encode('utf-8')
                salt=bcrypt.gensalt()
                hash_password=bcrypt.hashpw(byte_password,salt)
                print(hash_password)
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into admindata(adminid,admin_username,admin_email,admin_phone,admin_address,admin_password,agree) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s)',[de_userdata['username'],de_userdata['useremail'],de_userdata['userphone'],de_userdata['useraddress'],hash_password,de_userdata['useragree']])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('Could not connect server')
                    return redirect(url_for('otpverify',data=data))
                else:
                    flash('Admin User registration successfully done')
                    return 'login'
            else:
                flash('Password was wrong')
                return redirect(url_for('otpverify',data=data))
        return render_template('adminotp.html')
@app.route('/adminlogin',methods=['GET','POST'])
def adminlogin():
    if request.method=='POST':
        login_email=request.form['email']
        login_password=request.form['password'].encode('utf-8')
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where admin_email=%s',[login_email])
            count_email=cursor.fetchone() #(0,) #(1,)
        except Exception as e :
            print(e)
            flash('could not connect to server')
            return redirect(url_for('adminlogin'))
        else:
            if count_email[0]==1:
                cursor.execute('select admin_password from admindata where admin_email=%s',[login_email])
                stored_password=cursor.fetchone()[0]
                if bcrypt.checkpw(login_password,stored_password):
                    session['admin']=login_email
                    return redirect(url_for('admindashboard'))
                else:
                    flash('password was wrong pls check')
                    return redirect(url_for('adminlogin'))
            else:
                flash('Email not found pls check')
                return redirect(url_for('adminlogin'))
    return render_template('adminlogin.html')
@app.route('/adminpanel')
def admindashboard():
    if session.get('admin'):
        return render_template('adminpanel.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
def allowed_file(filename:str):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS
@app.route('/additem',methods=['GET','POST'])
def additem():
    if session.get('admin'):
        if request.method=='POST':
            item_name=request.form['title'].strip()
            item_desc=request.form['Description'].strip()
            item_about=request.form['item_about'].strip()
            item_price=request.form['price'].strip()
            item_category=request.form['category'].strip()
            item_quantity=request.form['quantity'].strip()
            item_imagedata=request.files['file']
            print(item_imagedata)
            print(item_imagedata.filename)
            if item_imagedata and item_imagedata.filename:
                if not allowed_file(item_imagedata.filename):
                    flash('File Type not allowed. Give : png,jpg,webp,gif')
                    return redirect(url_for('additem'))
                orig_secure=secure_filename(item_imagedata.filename)
                ext=os.path.splitext(orig_secure)[1] #'anusha.txt' --->'.txt'
                filename=genotp()+ext # --->'S8yF5r.txt'
                save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                try:
                    item_imagedata.save(save_path)
                except Exception as e:
                    app.logger.exception("Failed to save upload file")
                    flash('Could not save file')
                    return redirect(url_for('additem'))
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
                admin_id=cursor.fetchone()[0]
                cursor.execute('insert into items(itemid,item_name,description,about,item_price,item_quantity,item_category,item_imgname,added_by) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s,uuid_to_bin(%s))',[item_name,item_desc,item_about,item_price,item_quantity,item_category,filename,admin_id])
                mydb.commit()
                cursor.close()
            except Exception as e:
                app.logger.exception(f'DB error failed to store data{e}')
                flash('Could not add item')
                if filename:
                    try:
                        os.remove(save_path)
                    except Exception:
                        flash("couldn't remove image")
                    return redirect(url_for('additem'))
            else:
                flash("Item details stored successfully")
                return redirect(url_for('additem'))
        return render_template('additem.html')
    else:
        flash('Login first to add item')
        return redirect(url_for('adminlogin'))
@app.route('/viewallitems')
def viewallitems():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
            admin_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where added_by =uuid_to_bin(%s)',[admin_id])
            allitems_data=cursor.fetchall()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('admindashboard'))
        else:
            return render_template('viewall_items.html',allitems_data=allitems_data)
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/viewitem/<itemid>')
def viewitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
            admin_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where added_by =uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[admin_id,itemid])
            item_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('admindashboard'))
        else:
            return render_template('view_item.html',item_data=item_data)
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/deleteitem/<itemid>')
def deleteitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
            admin_id=cursor.fetchone()[0]
            cursor.execute('select item_imgname from items where added_by =uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[admin_id,itemid])
            item_imagedata=cursor.fetchone()[0]
            delete_path=os.path.join(app.config['UPLOAD_FOLDER'],item_imagedata)
            os.remove(delete_path)
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not delete items')
            return redirect(url_for('admindashboard'))

        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
            admin_id=cursor.fetchone()[0]
            cursor.execute('delete from items where added_by =uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[admin_id,itemid])
            mydb.commit()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not delete item in DB')
            return redirect(url_for('admindashboard'))
        else:
            flash('item deleted successfully')
            return redirect(url_for('viewallitems'))
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/updateitem/<itemid>',methods=['GET','POST'])
def updateitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
            admin_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where added_by =uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[admin_id,itemid])
            item_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                updateditem_name=request.form['title'].strip()
                updateditem_desc=request.form['Description'].strip()
                updateditem_about=request.form['item_about'].strip()
                updateditem_price=request.form['price'].strip()
                updateditem_category=request.form['category'].strip()
                updateditem_quantity=request.form['quantity'].strip()
                updateditem_imagedata=request.files['file']
                print(updateditem_imagedata)
                print(updateditem_imagedata.filename)
                if updateditem_imagedata.filename=='':
                    filename=item_data[7]
                else:
                    if updateditem_imagedata and updateditem_imagedata.filename:
                        if not allowed_file(updateditem_imagedata.filename):
                            flash('File Type not allowed. Give : png,jpg,webp,gif')
                            return redirect(url_for('viewallitems'))
                        orig_secure=secure_filename(updateditem_imagedata.filename)
                        ext=os.path.splitext(orig_secure)[1] #'anusha.txt' --->'.txt'
                        filename=genotp()+ext # --->'S8yF5r.txt'
                        save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                        try:
                            updateditem_imagedata.save(save_path)
                        except Exception as e:
                            app.logger.exception("Failed to save upload file")
                            flash('Could not save file')
                            return redirect(url_for('viewallitems'))
                        #removing old item image from static
                        try:
                            remove_path=os.path.join(app.config['UPLOAD_FOLDER'],item_data[7])
                            os.remove(remove_path)
                        except Exception:
                            flash("couldn't remove image")
                            return redirect(url_for('viewallitems'))

                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
                    admin_id=cursor.fetchone()[0]
                    cursor.execute('update items set item_name=%s,description=%s,about=%s,item_price=%s,item_quantity=%s,item_category=%s,item_imgname=%s where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[updateditem_name,updateditem_desc,updateditem_about,updateditem_price,updateditem_quantity,updateditem_category,filename,admin_id,itemid])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB error failed to store data{e}')
                    flash('Could not update item')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception:
                            flash("couldn't remove image")
                            return redirect(url_for('viewallitems'))
                else:
                    flash("Item details updated successfully")
                    return redirect(url_for('updateitem',itemid=itemid))

            return render_template('updateitem.html',storeditem_data=item_data)
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/adminprofile',methods=['GET','POST'])
def adminprofile():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(adminid),admin_username,admin_address,admin_phone,admin_profilepic  from admindata where admin_email=%s',[session.get('admin')])
            admin_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            print(e)
            flash('could not connect to DB')
            return redirect(url_for('admindashboard'))
        else:
            if request.method=='POST':
                updated_username=request.form['adminname'].strip()
                updated_useraddress=request.form['address'].strip()
                updated_userphone=request.form['ph_no'].strip()
                updated_image=request.files['file']
                print(updated_image)
                print(updated_image.filename)
                if updated_image.filename=='':
                    filename=admin_data[4]
                else:
                    if updated_image and updated_image.filename:
                        if not allowed_file(updated_image.filename):
                            flash('File Type not allowed. Give : png,jpg,webp,gif')
                            return redirect(url_for('admindashboard'))
                        orig_secure=secure_filename(updated_image.filename)
                        ext=os.path.splitext(orig_secure)[1] #'anusha.txt' --->'.txt'
                        filename=genotp()+ext # --->'S8yF5r.txt'
                        save_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
                        try:
                            updated_image.save(save_path)
                        except Exception as e:
                            app.logger.exception("Failed to save upload file")
                            flash('Could not save file')
                            return redirect(url_for('admindashboard'))
                        try:
                          if admin_data[4]:
                              remove_path=os.path.join(app.config['UPLOAD_FOLDER'],admin_data[4])
                              os.remove(remove_path)
                        except Exception:
                            flash("couldn't remove image data")
                            return redirect(url_for('admindashboard')) 
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select bin_to_uuid(adminid) from admindata where admin_email=%s',[session.get('admin')])
                    admin_id=cursor.fetchone()[0]
                    cursor.execute('update admindata set admin_username=%s,admin_address=%s,admin_phone=%s,admin_profilepic=%s  where adminid=uuid_to_bin(%s)',[updated_username,updated_useraddress,updated_userphone,filename,admin_id])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB error failed to store data{e}')
                    flash('Could not update admin profile')
                    if filename:
                        try:
                            if save_path:
                                os.remove(save_path)
                        except Exception:
                            flash("couldn't remove image")
                            return redirect(url_for('admindashboard'))
                else:
                    flash("details updated successfully")
                    return redirect(url_for('adminprofile')) 
            return render_template('adminupdate.html',admin_data=admin_data)
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/adminlogout')
def adminlogout():
    if session.get('admin'):
        session.pop('admin')
        return redirect(url_for('adminlogout'))
    else:
        flash('pls login to logout')
        return redirect(url_for('adminlogin'))

@app.route('/usercreate',methods=['GET','POST'])
def usercreate():
    if request.method=='POST':
        username=request.form['name'].strip()
        useremail=request.form['email'].strip()
        userpassword=request.form['password'].strip()
        useraddress=request.form['address'].strip()
        userphone=request.form['phone_no'].strip()
        usergender=request.form['usergender'].strip()
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[useremail])
            count_email=cursor.fetchone() #(0,) #(1,)
        except Exception as e :
            print(e)
            flash('could not connect to server')
            return redirect(url_for('usercreate'))
        else:
            if count_email[0]==0:
                otp=genotp()
                userdata={'username':username,'useremail':useremail,'userpassword':userpassword,'useraddress':useraddress,'userphone':userphone,'usergender':usergender,'userotp':otp}
                subject='Verifying Mail for Ecommi-App'
                body=f'Use the given OTP for Email verification {otp}'
                send_mail(to=useremail,subject=subject,body=body)
                flash('OTP has been sent given mail')
                return redirect(url_for('userotpverify',data=endata(userdata)))
            elif count_email[0]==1:
                flash('User already existed. pls check user details or login')
                return redirect(url_for('usercreate'))
    return render_template('usersignup.html')

@app.route('/userotpverify/<data>',methods=['GET','POST'])
def userotpverify(data):
    try:
        de_userdata=dndata(data)
    except Exception as e:
        print(e)
        flash('could not verify otp')
        return redirect(url_for('userotpverify',data=data))
    else:
        if request.method=='POST':
            user_otp=request.form['otp'] #'F6hJ8i'
            if de_userdata['userotp']==user_otp:
                byte_password=de_userdata['userpassword'].encode('utf-8')
                salt=bcrypt.gensalt()
                hash_password=bcrypt.hashpw(byte_password,salt)
                print(hash_password)
                try:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('insert into userdata(userid,username,useremail,userphone_no,usergender,useraddress,userpassword) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s)',[de_userdata['username'],de_userdata['useremail'],de_userdata['userphone'],de_userdata['usergender'],de_userdata['useraddress'],hash_password])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash('Could not connect server')
                    return redirect(url_for('userotpverify',data=data))
                else:
                    flash('User registration successfully done')
                    return 'login'
            else:
                flash('Password was wrong')
                return redirect(url_for('userotpverify',data=data))
        return render_template('userotp.html')
@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if request.method=='POST':
        login_email=request.form['email']
        login_password=request.form['password'].encode('utf-8')
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[login_email])
            count_email=cursor.fetchone() #(0,) #(1,)
        except Exception as e :
            print(e)
            flash('could not connect to server')
            return redirect(url_for('userlogin'))
        else:
            if count_email[0]==1:
                cursor.execute('select userpassword from userdata where useremail=%s',[login_email])
                stored_password=cursor.fetchone()[0]
                if bcrypt.checkpw(login_password,stored_password):
                    session['user']=login_email
                    if not session.get(login_email):
                        session[login_email]={} #this dict is used as cart where we storecart items.
                    return redirect(url_for('home'))
                else:
                    flash('password was wrong pls check')
                    return redirect(url_for('userlogin'))
            else:
                flash('Email not found pls check')
                return redirect(url_for('userlogin'))
    return render_template('userlogin.html')
@app.route('/category/<ctype>')
def category(ctype):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where item_category=%s',[ctype])
            item_data=cursor.fetchall()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('home'))
        else:
            return render_template('dashboard.html',categoryitems_data=item_data)
@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.pop('user')
        return redirect(url_for('userlogin'))
    else:
        flash('pls login to logout')
        return redirect(url_for('userlogin'))
@app.route('/addcart/<itemid>')
def addcart(itemid): 
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where itemid=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('home'))
        else: 
            print(session)
            if itemid not in session[session.get('user')]:
                session[session.get('user')][itemid]=[item_data[1],1,item_data[4],item_data[6],item_data[7]]
                session.modified=True
                flash('Item added to cart')
                return redirect(url_for('home'))
            else:
                session[session.get('user')][itemid][1]+=1
                session.modified=True
                print(session)
                flash('Item uppdate in cart')    
        return redirect(url_for('home'))
    else:
        flash('pls login to addcart')
        return redirect('userlogin')
@app.route('/viewcart')
def viewcart():
    if session.get('user'):
        items=session[session.get('user')]
        items_total=0
        items_for_display=[]
        for itemid,data in items.items():
            name=data[0]
            price=float(data[2])
            qty=int(data[1])
            img=data[4] if len(data)>3 else none
            category=data[3] if len(data) >4 else none
            subtotal=price*qty
            items_total += subtotal

            items_for_display.append({
                'id':itemid,
                'name':name,
                'price':price,
                'img':img,
                'category':category,
                'subtotal':subtotal
            })
        #delivery charge+tax
        delivery=40
        tax=round(items_total *0.05,2)
        grand_total=items_total+delivery+tax
        return render_template('cart.html',items=items,grand_total=grand_total,delivery=delivery,tax=tax,items_total=items_total,data=items_for_display)
    else:
        flash('pls login to view cart items')
        return redirect(url_for('userlogin'))     
@app.route('/forgotpassword',methods=['GET','POST'])
def forgotpassword():
    if request.method=='POST':
        email_id=request.form['email']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('SELECT count(*) FROM userdata WHERE useremail=%s', [email_id])
            count_email=cursor.fetchone()
            cursor.close()
        except Exception as e:
            print(e)
            flash('Could not take user details. Please try again later.')
            return redirect(url_for('userlogin'))
        else:
            if count_email[0]==1:
                subject='Rest link for Ecommi App forget password'
                body=f"Click the link for {url_for('newpassword',data=endata(email_id),_external=True)}"
                send_mail(to=email_id,subject=subject,body=body)
                flash('successfully send link to your email.')
                return redirect(url_for('forgotpassword'))
            elif count_email[0]==0:
                flash('Email id not found. please register first.')      
    return render_template('forgotpassword.html')  
@app.route('/newpassword/<data>',methods=['GET','PUT'])
def newpassword(data):
    try:
        email_data=dndata(data)
    except Exception as e:
                print(e)
                flash('Invalid or expired link. Please try again.')
                return redirect(url_for('newpassword',data=data))
    else:
        if request.method=='PUT':
            new_password=request.get_json()['password']
            try:
                cursor=mydb.cursor(buffered=True)
                hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
                cursor.execute('UPDATE userdata SET userpassword=%s WHERE useremail=%s',[hashed_password, email_data])
                mydb.commit()
                cursor.close()
            except Exception as e:
                print(e)
                flash('Error while updating password. Please try again.')
                return redirect(url_for('newpassword',data=data))
            else:
                return 'ok'
        return render_template('newpassword.html',data=data)
@app.route('/removecart/<itemid>')
def removecart(itemid):
    if session.get('user'):
        if itemid in session[session.get('user')]:
            session[session.get('user')].pop(itemid)
            session.modified=True
            flash('Item removed from cart')
            return redirect(url_for('viewcart'))
        else:
            flash('Item not in cart pls check')
            return redirect(url_for('viewcart'))
    else:
        flash('pls login to remove cart item')
        return redirect(url_for('userlogin'))
@app.route('/updatecart/<itemid>',methods=['POST'])
def updatecart(itemid):
    if session.get('user'):
        qty=int(request.form['quantity'])
        print(qty)
        if itemid in session[session.get('user')]:
            session[session.get('user')][itemid][1]=qty
            session.modified=True
            flash('Cart item updated successfully')
            return redirect(url_for('viewcart'))
        else:
            flash('Item not in cart pls check')
            return redirect(url_for('viewcart'))
    else:
        flash('pls login first to update cart')
        return redirect(url_for('userlogin'))
@app.route('/descitem/<itemid>')
def descitem(itemid):
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where itemid=uuid_to_bin(%s)',[itemid])
        item_data=cursor.fetchone()
        cursor.close()
    except Exception as e:
        app.logger.exception(f'DB error failed to store data{e}')
        flash('Could not fetch items')
        return redirect(url_for('home'))
    else:
        return render_template('desc.html',item_data=item_data)
@app.route('/pay_cart',methods=['GET','POST'])
def pay_cart():
    if not session.get('user'):
        flash('pls login to buy')
        return redirect(url_for('userlogin'))
    try:
        #fetch all the cart items in cart
        cart=session.get(session.get('user'),{})
        #check if single buy exists
        if 'single_buy' in session:
            cart=session['single_buy']
        if not cart:
            flash("Your cart is empty")
            return redirect(url_for('home'))
        items_total=0
        items_for_display=[]
        for itemid,data in cart.items():
            name=data[0]
            price=float(data[2])
            qty=int(data[1])
            img=data[4] if len(data)>3 else None
            category=data[3] if len(data) >4 else none

            subtotal=price*qty
            items_total += subtotal

            items_for_display.append({
                'id':itemid,
                'name':name,
                'price':price,
                'qty':qty,
                'img':img,
                'category':category,
                'subtotal':subtotal
            })
        #delivery+tax
        delivery=40
        tax=round(items_total *0.05,2)
        grand_total=items_total+delivery+tax
        #razorpay order
        razorpay_amount=int(grand_total*100) #converts into paise
        #creating razorpay order
        order=client.order.create({
            "amount":razorpay_amount,
            "currency":'INR',
            "receipt":f"receipt_cart_{session.get('user')}",
            "payment_capture":"1"
        })
        print(f'created cart order:',order)
        return render_template('pay.html',order=order,cart_items=items_for_display,items_total=items_total,delivery=delivery,tax=tax,grand_total=grand_total)
    except Exception as e:
        app.logger.exception(f"payment error:{e}")
        flash('could not start payment')
        return redirect(url_for('home'))
@app.route('/success_cart',methods=['POST'])
def success_cart():
    try:
        payment_id=request.form['razorpay_payment_id']
        order_id=request.form['razorpay_order_id']
        signature=request.form['razorpay_signature']
        grand_total=request.form['grand_total']
        #verifying razorpay details
        params_dict={
            'razorpay_order_id':order_id,
            'razorpay_payment_id':payment_id,
            'razorpay_signature':signature,
        }   
        try:
            client.utility.verify_payment_signature(params_dict)
        except Exception as e:
            print(e)
            flash('payment failed')
            return redirect(url_for('home'))
        cart=session.get(session.get('user'),{})
        #check if single buy exists
        if 'single_buy' in session:
            cart=session['single_buy'] 
        if not cart:
            flash("your cart is empty")
            return redirect(url_for('home'))
        items_total=sum(int(v[1]) * float(v[2]) for v in cart.values())
        #Delivery + Tax
        delivery=40
        tax=round(items_total * 0.05,2)
        final_grand_total=items_total+delivery+tax
            #---save order in orders table---#
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
            user=cursor.fetchone()[0]
            cursor.execute('insert into orders(razorpay_orderid,razorpay_paymentid,user,total_amount,delivery,tax,grand_total) values(%s,%s,%s,%s,%s,%s,%s)',[order_id,payment_id,user,items_total,delivery,tax,final_grand_total])
            order_table_id=cursor.lastrowid
            insert_item='''insert into order_items(order_id,itemid,item_name,item_price,quantity,subtotal,category,img_name) values(%s,uuid_to_bin(%s),%s,%s,%s,%s,%s,%s)'''  
            for itemid,data in cart.items():
                name=data[0]
                price=float(data[2])
                qty=int(data[1])
                img=data[4] if len(data)>3 else None
                category=data[3] if len(data)>4 else None
                subtotal=price*qty
                cursor.execute(insert_item,[order_table_id,itemid,name,price,qty,subtotal,category,img])
            mydb.commit()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Error order storage {e}')
            flash('could not store order details')
            return redirect(url_for('pay_cart'))
        #clear cart after successfully payment
        session[session.get('user')]={}
        #------- remove temp single item data---
        if 'single_buy' in session:
            session.pop('single_buy')
        flash('payment successful')
        return redirect(url_for('home'))
    except Exception as e:
        app.logger.exception("payment verification failed")
        flash("payment failed!")
        return redirect(url_for('home'))
@app.route('/buy_now',methods=['POST'])
def buy_now():
    if session.get('user'):
        itemid=request.form.get('itemid')
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where itemid=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'DB error failed to store data{e}')
            flash('Could not fetch items')
            return redirect(url_for('home'))
        else:
            session['single_buy']={itemid:[item_data[1],1,item_data[4],item_data[6],item_data[7]]}
            session.modified=True
            print(session)
            return redirect(url_for('pay_cart'))
    else:
        flash('pls login to buy')
        return redirect(url_for('userlogin'))
@app.route('/myorders')
def myorders():
    if not session.get('user'):
        flash('pls login first')
        return redirect(url_for('userlogin'))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("could not find the user details",e)
        flash('could not find the user')
        return redirect(url_for('home'))
    else:
        if user:
            cursor.execute('select * from orders where user=%s order by created_at desc',[user])
            order_data=cursor.fetchall()
            cursor.close()
            return render_template('myorders.html',order_data=order_data)
        else:
            flash('user not found')
            return redirect(url_for('userlogin'))
@app.route('/order_details/<ordid>')
def order_details(ordid):
    if not session.get('user'):
        flash('pls login first')
        return redirect(url_for('userlogin'))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("Couldnot find the user details",e)
        flash('couldz not find the user')
        return redirect(url_for('home'))
    else:
        if user:
            cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ordid])
            order_data=cursor.fetchone()
            cursor.execute('select id,order_id,bin_to_uuid(itemid),item_name,item_price,quantity,subtotal,category,img_name from order_items where order_id=%s',[ordid])
            orders_itemsdata=cursor.fetchall()
            cursor.close()
            return render_template('order_details.html',order_data=order_data,orders_itemsdata=orders_itemsdata)
        else:
            flash('user details not found')
            return redirect(url_for('home'))
@app.route('/get_invoice/<int:ordid>')
def get_invoice(ordid):
    if not session.get('user'):
        flash('pls login first')
        return redirect(url_for('userlogin'))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("Couldnot find the user details",e)
        flash('could not find the user')
        return redirect(url_for('home'))
    else:
        if user:
            cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ordid])
            order_data=cursor.fetchone()
            cursor.execute('select id,order_id,bin_to_uuid(itemid),item_name,item_price,quantity,subtotal,category,img_name from order_items where order_id=%s',[ordid])
            orders_itemsdata=cursor.fetchall()
            cursor.close()
            html=render_template('invoice.html',order=order_data,items=orders_itemsdata)
            #generate pdf
            pdf=BytesIO()
            pisa_status=pisa.CreatePDF(html,dest=pdf)
            if pisa_status.err:
                return 'Error Generating pdf'
            response=make_response(pdf.getvalue())
            response.headers['Content-Type']='application/pdf'
            response.headers['Content-Disposition']=f'attachment; filename=invoice_{ordid}.pdf'
            return response
        else:
            flash('user details not found')
            return redirect(url_for('home'))
@app.route('/search',methods=['POST'])
def search():
    if session.get('user'):
        search_data=request.form['q']
        strg=['A-Za-z0-9']
        pattern=re.compile(f'^{strg}',re.IGNORECASE)
        if pattern.match(search_data):
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where item_name like %s or description like %s or about like %s or item_price like %s or item_category like %s',[search_data+'%',search_data+'%',search_data+'%',search_data+'%',search_data+'%'])
                search_result=cursor.fetchall()
                cursor.close()
            except Exception as e:
                print(e)
                flash('could not the search the details')
                return redirect(url_for('home'))
            else:
                return render_template('dashboard.html',categoryitems_data=search_result) 
        else:
            flash('Invalid search data')
            return redirect(url_for('dashboard'))
@app.route('/addreview/<itemid>',methods=['GET','POST'])
def addreview(itemid):
    if session.get('user'):
        if request.method=='POST':
            itemrating=request.form['rating']
            reviewtext=request.form['review_text']
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user=cursor.fetchone()[0]
            except Exception as e:
                app.logger.exception("Couldnot find the user details",e)
                flash('couldz not find the user')
                return redirect(url_for('home'))
            else:
                if user:
                    cursor.execute('insert into itemreviews(rating,reviewtext,itemid,userid) values (%s,%s,uuid_to_bin(%s),%s)',[itemrating,reviewtext,itemid,user])
                    mydb.commit()
                    cursor.close()
                    flash('review added successfully')
                    return redirect(url_for('descitem',itemid=itemid))
                else:
                    flash('Could not user details')
        return render_template('addreview.html')
    else:
        flash('pls login first')
        return redirect(url_for('userlogin'))
@app.route('/readreview/<itemid>')
def readreview(itemid):
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select rating,reviewtext,created_at,username from itemreviews join userdata on userdata.userid=itemreviews.userid where itemid=uuid_to_bin(%s)',[itemid])
                review_data=cursor.fetchall()
                cursor.execute('select bin_to_uuid(itemid),item_name,description,about,item_price,item_quantity,item_category,item_imgname from items where itemid=uuid_to_bin(%s)',[itemid])
                item_data=cursor.fetchone()
                cursor.close()
            except Exception as e:
                print(e)
                flash('Couldnot fetch item reviews')
                return redirect(url_for('descitem',itemid=itemid))
            else:
                    return render_template('read_review.html',review_data=review_data,item_data=item_data)
if __name__=='__main__':
    app.run(debug=True,use_reloader=True)